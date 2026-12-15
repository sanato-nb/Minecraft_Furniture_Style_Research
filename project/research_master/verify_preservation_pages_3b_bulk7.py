"""Read-only exact SQLite btree/overflow page preservation, independent of build script."""
import sqlite3,hashlib,json,pathlib,sys,itertools
root=pathlib.Path(sys.argv[1]);base=root/'baseline.sqlite';db=root/'result/minecraft_research_master.sqlite';a=json.loads((root/'result/audit.json').read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)==a['baseline_sha256'] and sha(db)==a['database_sha256']
B,D=[sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) for p in (base,db)]
old=B.execute('select name,type,sql,rootpage from sqlite_master order by name').fetchall(); assert all(D.execute('select type,sql,rootpage from sqlite_master where name=?',(n,)).fetchone()==(t,s,p) for n,t,s,p in old)
oldnames={n for n,t,s,p in old if p>0};print('old btrees',len(oldnames),flush=True)
# Compare exact page membership of every old table/index, excluding sqlite_schema which legitimately grows.
bs={p:(n,path,typ) for n,path,p,typ in B.execute('select name,path,pageno,pagetype from dbstat') if n in oldnames}
ds={p:(n,path,typ) for n,path,p,typ in D.execute('select name,path,pageno,pagetype from dbstat') if n in oldnames}
assert bs==ds,(len(bs),len(ds));ps=B.execute('pragma page_size').fetchone()[0];assert ps==D.execute('pragma page_size').fetchone()[0];n=0;changed=[]
# Sequential runs reduce I/O; compare old pages only, including overflow payloads.
with base.open('rb') as f,db.open('rb') as g:
 for k,group in itertools.groupby(enumerate(sorted(bs)),lambda z:z[1]-z[0]):
  run=[p for _,p in group];f.seek((run[0]-1)*ps);g.seek((run[0]-1)*ps)
  for start in range(0,len(run),2048):
   subset=run[start:start+2048];size=len(subset)*ps;x=f.read(size);y=g.read(size)
   if x!=y:changed.extend(p for i,p in enumerate(subset) if x[i*ps:(i+1)*ps]!=y[i*ps:(i+1)*ps])
   n+=len(subset)
assert not changed,changed[:20]
r={'schema_objects_equal':len(old),'old_tables':sum(t=='table' for _,t,_,_ in old),'old_btree_objects':len(oldnames),'page_size':ps,'identical_old_pages':n,'changed_old_pages':len(changed),'page_membership_equal':True,'baseline_sha256':a['baseline_sha256'],'database_sha256':a['database_sha256']};(root/'page_preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(r,flush=True)
