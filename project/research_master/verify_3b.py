import sqlite3,hashlib,json,time,itertools,pathlib,sys
root=pathlib.Path(sys.argv[1]); base=root/'baseline.sqlite'; db=root/'result/minecraft_research_master.sqlite'; out=root/'verification.json'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
a=json.loads((root/'result/audit.json').read_text()); assert digest(base)==a['baseline_sha256']; assert digest(db)==a['database_sha256']
B=sqlite3.connect(f'file:{base}?mode=ro',uri=True); D=sqlite3.connect(f'file:{db}?mode=ro',uri=True)
for c in (B,D):c.execute('pragma cache_size=-65536');c.execute('pragma temp_store=file')
old=B.execute('select name,type,sql from sqlite_master where sql is not null order by name').fetchall(); assert all(D.execute('select type,sql from sqlite_master where name=?',(n,)).fetchone()==(t,s) for n,t,s in old)
results={'baseline_sha256':a['baseline_sha256'],'database_sha256':a['database_sha256'],'schema_equal':len(old),'row_comparison':{},'foreign_key_check':{}}
def save():
 tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(results,indent=2)+'\n');tmp.replace(out)
if out.exists():
 r=json.loads(out.read_text());assert all(r[k]==results[k] for k in ('baseline_sha256','database_sha256','schema_equal'));results=r
for n,t,s in old:
 if t!='table' or n in results['row_comparison']:continue
 start=time.monotonic(); q='"'+n.replace('"','""')+'"'; cols=B.execute('pragma table_info('+q+')').fetchall(); keys=sorted((r[5],r[1]) for r in cols if r[5]); order=','.join('"'+k.replace('"','""')+'"' for _,k in keys) or 'rowid'; sql='select * from '+q+' order by '+order
 sentinel=object(); num=0
 for x,y in itertools.zip_longest(B.execute(sql),D.execute(sql),fillvalue=sentinel):
  if x!=y:raise ValueError('row mismatch: '+n)
  num+=1
 results['row_comparison'][n]=num;save();print('EQUAL',n,num,round(time.monotonic()-start,2),flush=True)
for n, in D.execute("select name from sqlite_master where type='table' order by name").fetchall():
 if n in results['foreign_key_check']:continue
 q='"'+n.replace('"','""')+'"'; start=time.monotonic(); errors=D.execute('pragma foreign_key_check('+q+')').fetchall(); assert not errors,(n,errors[:10]); results['foreign_key_check'][n]=0;save();print('FK',n,round(time.monotonic()-start,2),flush=True)
assert len(results['row_comparison'])==78 and len(results['foreign_key_check'])==82
results['complete']=True;save();print('PASS',flush=True)
