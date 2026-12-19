"""Read-only exact old non-schema page comparison, resumable by pinned hashes.
Both databases must have zero free pages and no auto vacuum; old schema and rootpages must match.
"""
import sqlite3, pathlib, hashlib, json, sys
root=pathlib.Path(sys.argv[1]); base=root/'baseline.sqlite'; db=root/'result/minecraft_research_master.sqlite'; a=json.loads((root/'result/audit.json').read_text()); receipt=root/'page_preservation.json'
B,D=[sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) for p in (base,db)]
old=B.execute('select name,type,sql,rootpage from sqlite_master order by name').fetchall();assert all(D.execute('select type,sql,rootpage from sqlite_master where name=?',(n,)).fetchone()==(t,s,p) for n,t,s,p in old)
ps=B.execute('pragma page_size').fetchone()[0];assert ps==D.execute('pragma page_size').fetchone()[0]
for c in (B,D):assert c.execute('pragma freelist_count').fetchone()[0]==0 and c.execute('pragma auto_vacuum').fetchone()[0]==0
n=B.execute('pragma page_count').fetchone()[0]; schema={p for p, in B.execute("select pageno from dbstat where name='sqlite_schema'")};new_schema={p for p, in D.execute("select pageno from dbstat where name='sqlite_schema'")};assert all(p>n or p in schema for p in new_schema)
r={'baseline_sha256':a['baseline_sha256'],'database_sha256':a['database_sha256'],'schema_objects_equal':len(old),'old_tables':sum(t=='table' for _,t,_,_ in old),'page_size':ps,'old_page_count':n,'old_schema_pages':sorted(schema),'freelist_pages':0,'auto_vacuum':0,'next_page':1,'identical_old_non_schema_pages':0,'changed_old_non_schema_pages':0,'complete':False}
# Exact file digest confirmation is included each invocation; no reuse of checkpoints across changed DBs.
for p,key in ((base,'baseline_sha256'),(db,'database_sha256')):
 with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r[key]
if receipt.exists():
 prev=json.loads(receipt.read_text());assert all(r[k]==prev[k] for k in ('baseline_sha256','database_sha256','schema_objects_equal','old_page_count','old_schema_pages'));r=prev
limit=int(sys.argv[2]) if len(sys.argv)>2 else n
with base.open('rb') as f,db.open('rb') as g:
 start=r['next_page'];f.seek((start-1)*ps);g.seek((start-1)*ps);end=min(n+1,start+limit)
 while start<end:
  count=min(4096,end-start);size=count*ps;x=f.read(size);y=g.read(size);assert len(x)==len(y)==size
  if x!=y:
   diff=[p for p in range(start,start+count) if p not in schema and x[(p-start)*ps:(p-start+1)*ps]!=y[(p-start)*ps:(p-start+1)*ps]];assert not diff,diff[:10]
  r['identical_old_non_schema_pages']+=count-sum(p in schema for p in range(start,start+count));start+=count;r['next_page']=start
  if start%65536==1 or start==end:receipt.write_text(json.dumps(r,indent=2)+'\n')
r['complete']=r['next_page']==n+1
if r['complete']:assert r['identical_old_non_schema_pages']==n-len(schema)
receipt.write_text(json.dumps(r,indent=2)+'\n');print(r,flush=True)
