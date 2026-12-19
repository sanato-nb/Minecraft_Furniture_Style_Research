"""Independent read-only preservation and address audit; resumable by exact DB digests."""
import sqlite3,pathlib,hashlib,json,itertools,sys,time,collections,csv
root=pathlib.Path(sys.argv[1]);base=root/'baseline.sqlite';db=root/'result/minecraft_research_master.sqlite';audit=root/'result/audit.json';receipt=root/'verification.json'
a=json.loads(audit.read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)==a['baseline_sha256'];assert sha(db)==a['database_sha256']
B,D=[sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True) for p in (base,db)]
for c in (B,D):c.execute('pragma cache_size=-65536');c.execute('pragma temp_store=file')
old=B.execute('select name,type,sql from sqlite_master where sql is not null order by name').fetchall();assert all(D.execute('select type,sql from sqlite_master where name=?',(n,)).fetchone()==(t,s) for n,t,s in old)
r={'baseline_sha256':a['baseline_sha256'],'database_sha256':a['database_sha256'],'schema_equal':len(old),'row_comparison':{},'foreign_key_check':{}}
if receipt.exists():
 o=json.loads(receipt.read_text());assert all(o[k]==r[k] for k in ('baseline_sha256','database_sha256','schema_equal'));r=o
def save():
 p=receipt.with_suffix('.tmp');p.write_text(json.dumps(r,indent=2)+'\n');p.replace(receipt)
# Independently check actual cell addresses in old overlay, using targeted source filters.
if 'address_check' not in r:
 D.execute('CREATE TEMP TABLE new_addresses(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,status TEXT,PRIMARY KEY(source_id,section,locator,column_index)) WITHOUT ROWID')
 D.execute('INSERT INTO new_addresses SELECT source_id,section,locator,column_index,status FROM org3bj_tabular')
 assert D.execute('select count(*) from new_addresses').fetchone()[0]==a['new_positions']
 assert D.execute("select count(*) from new_addresses n join extraction_tabular e using(source_id,section,locator) where substr(e.roles,n.column_index+1,1) not in ('V','C','R','K') or n.column_index<0 or n.column_index>=length(e.roles)").fetchone()[0]==0
 # Use actual prior view for touched sources, not just generated counters.
 oldexact={'MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE'}
 transitions=collections.Counter();stages=collections.Counter();matched=0;source_matches=collections.Counter()
 for sid, in D.execute('select distinct source_id from new_addresses order by source_id').fetchall():
  q='''select p.stage,p.bulk3_status,n.status,count(*) from org3bi_provisional p join new_addresses n on (p.source_id,p.section,p.locator,p.column_index)=(n.source_id,n.section,n.locator,n.column_index) where p.source_id=? group by p.stage,p.bulk3_status,n.status'''
  for stage,before,after,n in D.execute(q,(sid,)):
   assert before not in oldexact,(sid,before);transitions[before,after]+=n;stages[stage]+=n;matched+=n;source_matches[sid]+=n
  print('ADDRESS',sid,source_matches[sid],flush=True)
 assert matched==a['new_positions'];assert sum(source_matches.values())==matched
 r['address_check']={'new_distinct_addresses':matched,'overlap_previous_exact':0,'transitions':[[*k,v] for k,v in sorted(transitions.items())],'new_by_stage':dict(stages),'source_matches':dict(source_matches)};save()
if 'crosswalk_check' not in r:
 q="""SELECT count(*) FROM org3bj_checkpoint_crosswalk x JOIN org3bi_tabular t USING(source_id,section,locator) WHERE t.contract=x.chat_contract AND t.status=x.status AND EXISTS(SELECT 1 FROM json_each(t.columns_json) WHERE value=x.column_index)"""
 assert D.execute(q).fetchone()[0]==D.execute('SELECT count(*) FROM org3bj_checkpoint_crosswalk').fetchone()[0]==86584
 assert D.execute('SELECT count(*) FROM org3bj_checkpoint_crosswalk x JOIN org3bj_tabular y USING(source_id,section,locator,column_index)').fetchone()[0]==0
 r['crosswalk_check']={'matched_chat_addresses':86584,'new_address_overlap':0};save()
for n,t,s in old:
 if t!='table' or n in r['row_comparison']:continue
 q='"'+n.replace('"','""')+'"';cols=B.execute('pragma table_info('+q+')').fetchall();keys=sorted((x[5],x[1]) for x in cols if x[5]);order=','.join('"'+k.replace('"','""')+'"' for _,k in keys) or 'rowid';sql='select * from '+q+' order by '+order
 sentinel=object();num=0
 for x,y in itertools.zip_longest(B.execute(sql),D.execute(sql),fillvalue=sentinel):
  if x!=y:raise ValueError('row mismatch: '+n)
  num+=1
 r['row_comparison'][n]=num;save();print('EQUAL',n,num,flush=True)
for n, in D.execute("select name from sqlite_master where type='table' order by name").fetchall():
 if n in r['foreign_key_check']:continue
 q='"'+n.replace('"','""')+'"';err=D.execute('pragma foreign_key_check('+q+')').fetchall();assert not err,(n,err[:10]);r['foreign_key_check'][n]=0;save();print('FK',n,flush=True)
if 'integrity' not in r:
 assert D.execute('pragma integrity_check').fetchall()==[('ok',)];r['integrity']='ok';save()
assert len(r['row_comparison'])==105 and len(r['foreign_key_check'])==109
r['complete']=True;save();print('PASS',flush=True)
