"""Verify immutable btrees byte-for-byte, address coverage and SQLite checks."""
import sqlite3,sys,json,hashlib,collections,mmap,pathlib
base,work,out=map(pathlib.Path,sys.argv[1:4]);out.mkdir(exist_ok=True,parents=True)
B='8aa18190930e75112a8489b39e57856d6b7e02c37cd22f23bcf42c1cca3ef91b'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)==B
b=sqlite3.connect(base.resolve().as_uri()+'?mode=ro',uri=True); c=sqlite3.connect(work.resolve().as_uri()+'?mode=ro',uri=True)
for db in (b,c): db.execute('pragma cache_size=-150000')
news=c.execute('select source_id,section,locator,column_index,contract,status from org3bi_tabular').fetchall(); by=collections.defaultdict(set)
for s,sec,loc,col,ct,st in news:by[s].add((sec,loc,col));
assert len(news)==sum(map(len,by.values()))
receipt={'baseline_sha256':B,'database_sha256':sha(work),'new_addresses':len(news),'address_checks':{},'preserved_btrees':{},'foreign_keys':{}}
if (out/'verification.json').exists():
 saved=json.loads((out/'verification.json').read_text())
 if saved['baseline_sha256']==B and saved['database_sha256']==receipt['database_sha256']: receipt=saved
def save():
 p=out/'verification.json';tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');tmp.replace(p)
for s,keys in by.items():
 if str(s) in receipt['address_checks']:continue
 rows=b.execute('select section,locator,column_index,bulk2_status from org3bh_pending where source_id=? and section="table"',(s,)).fetchall(); old={(a,z,i):status for a,z,i,status in rows}; assert keys<=old.keys(),s
 receipt['address_checks'][s]={'new':len(keys),'previous_pending':len(rows),'transitions':dict(collections.Counter(old[k] for k in keys))};save()
print('address checks',len(by),flush=True)
bs={n:(t,sql) for n,t,sql in b.execute('select name,type,sql from sqlite_master')}; cs={n:(t,sql) for n,t,sql in c.execute('select name,type,sql from sqlite_master')};assert all(cs.get(n)==v for n,v in bs.items());receipt['preserved_schema_objects']=len(bs)
page_size=b.execute('pragma page_size').fetchone()[0];assert c.execute('pragma page_size').fetchone()[0]==page_size
# For append-only changes, identical page-number/path sets and all old btree page bytes prove exact preservation of all stored records, including overflow data.
with base.open('rb') as bf,work.open('rb') as wf,mmap.mmap(bf.fileno(),0,access=mmap.ACCESS_READ) as bm,mmap.mmap(wf.fileno(),0,access=mmap.ACCESS_READ) as wm:
 for n,(kind,sql) in bs.items():
  if kind not in ('table','index') or n in receipt['preserved_btrees']:continue
  p=b.execute('select path,pageno from dbstat where name=? order by path',(n,)).fetchall();q=c.execute('select path,pageno from dbstat where name=? order by path',(n,)).fetchall();assert p==q,n
  for _,i in p:
   start=(i-1)*page_size;assert bm[start:start+page_size]==wm[start:start+page_size],(n,i)
  receipt['preserved_btrees'][n]={'pages':len(p),'kind':kind};save()
print('preserved btrees',len(receipt['preserved_btrees']),flush=True)
for n,(t,_) in cs.items():
 if t=='table' and n not in receipt['foreign_keys']:
  assert c.execute('pragma foreign_key_check("'+n.replace('"','""')+'")').fetchone() is None,n;receipt['foreign_keys'][n]=0;save()
print('foreign keys',len(receipt['foreign_keys']),flush=True)
assert c.execute('pragma integrity_check').fetchall()==[('ok',)];receipt['integrity']='ok';receipt['complete']=True;save();print('integrity ok',flush=True)
