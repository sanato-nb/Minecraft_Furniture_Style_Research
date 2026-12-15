"""Read-only independent audit: full prior rows, full schema, touched addresses and integrity."""
import collections as C,hashlib,itertools,json,pathlib,sqlite3,sys
root=pathlib.Path(sys.argv[1]);a=json.loads((root/'result/audit.json').read_text()); base=root/'baseline.sqlite';db=root/'result/minecraft_research_master.sqlite';receipt=root/'verification.json'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)==a['baseline_sha256'] and sha(db)==a['database_sha256']
B,D=[sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) for p in (base,db)]
for c in (B,D):c.execute('pragma cache_size=-131072');c.execute('pragma temp_store=file')
old=B.execute('select name,type,sql from sqlite_master where sql is not null order by name').fetchall();assert all(D.execute('select type,sql from sqlite_master where name=?',(n,)).fetchone()==(t,s) for n,t,s in old)
r={'baseline_sha256':a['baseline_sha256'],'database_sha256':a['database_sha256'],'schema_equal':len(old),'row_comparison':{},'foreign_key_check':{}}
if receipt.exists():
 x=json.loads(receipt.read_text());assert all(x[k]==r[k] for k in ('baseline_sha256','database_sha256','schema_equal'));r=x
def save():
 p=receipt.with_suffix('.tmp');p.write_text(json.dumps(r,indent=2)+'\n');p.replace(receipt)
if 'address_check' not in r:
 new=C.Counter();trans=C.Counter();stages=C.Counter();source_matches={};pending_counts={};types=C.Counter();seen=set()
 for sid,reported in a['reviewed_pending'].items():
  sid=int(sid); prior={(t,l,i,p):(stage,s) for t,l,i,p,stage,s in B.execute('select section,locator,column_index,pointer,stage,bulk10_status from org3bp_pending where source_id=?',(sid,))}; assert len(prior)==reported
  pending_counts[sid]=len(prior)
  found={}
  for tbl,col in [('org3bq_tabular','column_index'),('org3bq_json','pointer')]:
   for t,l,k,s in D.execute(f'select section,locator,{col},status from {tbl} where source_id=?',(sid,)):
    addr=(t,l,k,None) if col=='column_index' else (t,l,None,k);assert addr in prior and addr not in found;found[addr]=s
    stage,before=prior[addr];new[sid]+=1;trans[before,s]+=1;stages[stage]+=1;types[s]+=1;seen.add((sid,*addr))
  post={(t,l,i,p) for t,l,i,p in D.execute('select section,locator,column_index,pointer from org3bq_pending where source_id=?',(sid,))};assert post==set(prior)-set(found),(sid,len(post),len(prior)-len(found));source_matches[sid]=len(found)
  print('ADDRESS',sid,len(found),len(post),flush=True)
 assert len(seen)==a['new_positions']==sum(new.values())==sum(D.execute(f'select count(*) from {t}').fetchone()[0] for t in ('org3bq_tabular','org3bq_json'))
 r['address_check']={'new_distinct_addresses':len(seen),'overlap_previous_exact':0,'transitions':[[*k,v] for k,v in sorted(trans.items())],'new_by_stage':dict(stages),'source_matches':source_matches,'source_pending_before':pending_counts,'new_by_type':dict(types)};save()
if 'addresses' in sys.argv:sys.exit(0)
for n,t,s in old:
 if t!='table' or n in r['row_comparison']:continue
 q='"'+n.replace('"','""')+'"';cols=B.execute('pragma table_info('+q+')').fetchall();keys=sorted((x[5],x[1]) for x in cols if x[5]);order=','.join('"'+k.replace('"','""')+'"' for _,k in keys) or 'rowid';sql='select * from '+q+' order by '+order
 sentinel=object();num=0
 for x,y in itertools.zip_longest(B.execute(sql),D.execute(sql),fillvalue=sentinel):
  if x!=y:raise ValueError('row mismatch: '+n)
  num+=1
 r['row_comparison'][n]=num;save()
print('OLD TABLES EQUAL',len(r['row_comparison']),flush=True)
for n, in D.execute("select name from sqlite_master where type='table' order by name").fetchall():
 if n in r['foreign_key_check']:continue
 q='"'+n.replace('"','""')+'"';err=D.execute('pragma foreign_key_check('+q+')').fetchall();assert not err,(n,err[:10]);r['foreign_key_check'][n]=0;save()
print('FOREIGN KEYS',len(r['foreign_key_check']),flush=True)
if 'integrity' not in r:
 assert D.execute('pragma integrity_check').fetchall()==[('ok',)];r['integrity']='ok';save()
assert len(r['row_comparison'])==124 and len(r['foreign_key_check'])==127
r['complete']=True;save();print('PASS',flush=True)
