"""Append-only bulk11. Identify existing positions against pinned original and prior ledgers; no extraction."""
import lzma,collections as C,csv,gzip,hashlib,io,json,pathlib,sqlite3,shutil,sys
root=pathlib.Path(sys.argv[1]); base=root/'baseline.sqlite'; out=root/'result';out.mkdir(exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
BASE='8cfc5b54581c32dea19fa6aa1c6e36cd9bb59bccdac0e0cc3ba7ed25038ffa15';assert sha(base)==BASE
b=sqlite3.connect(base.resolve().as_uri()+'?mode=ro&immutable=1',uri=True);b.execute('pragma cache_size=-131072')
info={i:(p,h,stage) for i,p,h,stage in b.execute('select id,path,git_blob,stage from source')}; byhash=C.defaultdict(list)
for i,(p,h,_) in info.items():byhash[h].append(i)
assets={p:h for p,h in b.execute("select a.path,a.blob from org3b_vanilla_asset a join org3bf_vanilla_tree t on t.asset_id=a.id where t.status='EXACT_REPOSITORY_BLOB'")};checked={};reject=C.Counter();rawcache={};tables={};jcache={};stats=C.Counter();reviewed={}; jr=[];tr=[]
def pin(p,h):return isinstance(p,str) and bool(h) and assets.get(p)==h
def raw(i):
 if i not in rawcache:
  codec,data=b.execute('select codec,body from source_body where source_id=?',(i,)).fetchone();data=gzip.decompress(data) if codec=='gzip' else data;assert blob(data)==info[i][1],i;checked[i]=info[i][:2];rawcache[i]=data
 return rawcache[i]
def obj(i):
 if i not in jcache:jcache[i]=json.loads(raw(i));assert jcache[i]==json.loads(b.execute("select payload from source_record where source_id=? and section='json' and locator=''",(i,)).fetchone()[0])
 return jcache[i]
def decoded(i):
 data=raw(i);return lzma.decompress(data) if info[i][0].endswith(".xz") else gzip.decompress(data) if info[i][0].endswith(".gz") else data
def table(i):
 if i not in tables:
  r=csv.reader(io.StringIO(decoded(i).decode('utf-8-sig')));fields=next(r);assert len(fields)==len(set(fields)); records={str(n):v for n,v in enumerate(r,1)};f=json.loads(b.execute("select fields from extraction_section where source_id=? and section='table'",(i,)).fetchone()[0]);assert f==fields,(i,f,fields)
  z={}
  for loc,payload,roles in b.execute("select r.locator,r.payload,t.roles from source_record r join extraction_tabular t using(source_id,section,locator) where r.source_id=? and r.section='table'",(i,)):
   v=json.loads(payload);assert v==records[loc] and len(v)==len(roles)==len(f),(i,loc);z[loc]=(dict(zip(f,v)),roles)
  assert len(records)==len(z),(i,len(records),len(z));tables[i]=(fields,z)
 return tables[i]
def idx(ids,k):
 d=C.defaultdict(list)
 for i in ids:
  for l,(r,_) in table(i)[1].items():d[k(r)].append((i,l,r))
 return d
def one(d,k):
 a=d.get(k,[]);return a[0] if len(a)==1 else None
def ptr(o,p):
 for t in p:o=o[int(t)] if isinstance(o,list) else o[t]
 return o
def toks(p):return [x.replace('~1','/').replace('~0','~') for x in p.split('/')[1:]]
def pending(i):
 rows=list(b.execute('select section,locator,column_index,field,pointer,value from org3bp_pending where source_id=?',(i,)));reviewed[i]=len(rows);return rows
def jadd(i,l,p,co,key,ev,status='BULK11_RELATION'):
 jr.append((i,'json',l,p,co,js(key),status,js(ev)));stats[i,co]+=1
def tadd(i,l,col,co,key,ev,status='BULK11_RELATION'):
 tr.append((i,'table',l,col,co,js(key),status,js(ev)));stats[i,co]+=1
P='1.21.11/assets/minecraft/'
def model(n):return P+'models/block/'+n+'.json'
def state(n):return P+'blockstates/'+n+'.json'
def png(n):return P+'textures/block/'+n+'.png'
def tf(v):return str(bool(v)).lower()

# B direct evidence records: compare full source JSON with pinned final cache,
# and identify only the recorded original declaration fields (not report metadata).
proofs=[1418,1431,1448,1462,1476,1490,1506,1392,1395]
cache=obj(1397); assert cache['all_unique']==2360
source_index={}
for ri,r in enumerate(cache['source_records']):
 k=(r['path'],r['sha'])
 assert k not in source_index
 source_index[k]=(ri,r['source'])
for i in proofs:
 o=obj(i)
 for sec,l,col,field,p,v in pending(i):
  t=toks(p)
  if len(t)<4 or not isinstance(o.get(t[0]),list):reject['B_metadata']+=1;continue
  r=o[t[0]][int(t[1])]
  if not isinstance(r,dict) or t[2] not in ('source','original_json') or not all(x in r for x in ('path','sha')):reject['B_metadata']+=1;continue
  k=(r['path'],r['sha']);x=source_index.get(k)
  if not pin(*k) or x is None or js(x[1])!=js(r[t[2]]):reject['B_cache_mismatch']+=1;continue
  if js(ptr(o,t))!=js(json.loads(v)):raise AssertionError((i,p))
  jadd(i,l,p,'B_DIRECT_CACHE',['vanilla-recorded-original-declaration','1.21.11',list(k),t[3:]],{'final_cache':[1397,x[0]],'source_record':[i,t[0],int(t[1])],'not_new_raw_asset_fetch':True},'BULK11_INSTANCE')
 print('B proof',i,len(jr),flush=True)
# G face texture links: exact B effective geometry and C face evidence.
EL=idx([1386,1387,1388],lambda r:(r['leaf_path'],r['leaf_sha'],r['element_index']))
CI=idx([1519,1529,1542,1555,1575],lambda r:(r['leaf_path'],r['leaf_sha'],r['geometry_path'],r['geometry_sha'],r['element_index'],r['direction']))
for i in [2138,2139,2140,2141]:
 f,z=table(i)
 for sec,l,col,field,p,v in pending(i):
  r=z[l][0]; k=tuple(r[q] for q in ('model_path','model_sha','provider_path','provider_sha','element_index','face_direction'));e=one(EL,(*k[:2],k[4]))
  if not pin(*k[:2]) or not pin(*k[2:4]) or not e or (e[2]['provider_path'],e[2]['provider_sha'])!=k[2:4]:reject['G_scope']+=1;continue
  face=json.loads(e[2]['raw_faces']).get(k[5])
  if not face or js(face)!=js(json.loads(r['face_raw_json'])) or r['face_texture_original']!=face.get('texture'):reject['G_face']+=1;continue
  matches=[x for x in CI.get(k,[]) if x[2]['face_texture']==r['face_texture_original'] and x[2]['slot_chain']==r['texture_alias_chain'] and x[2]['png_path']==r['resolved_source_texture_path']]
  if not matches or not r['resolved_source_texture_path'] or r['resolved_source_texture_path'] not in assets or r['G_PNG_bound']!='YES' or field not in ('texture_alias_chain','resolved_source_texture_path'):reject['G_binding']+=1;continue
  assert v==r[field];tadd(i,l,col,'G_C_FACE_TEXTURE',['G-recorded-face-binding','1.21.11',list(k),field],{'B_element':[e[0],e[1]],'C_face':[[x[0],x[1]] for x in matches],'png_path_sha':[r['resolved_source_texture_path'],assets[r['resolved_source_texture_path']]]},'BULK11_RELATION')
 print('G face',i,len(tr),flush=True)
assert len(set(x[:4] for x in jr))==len(jr) and len(set(x[:4] for x in tr))==len(tr)
contracts={'B_DIRECT_CACHE':'Pinned original JSON evidence matches complete final B source-cache record; recorded source declaration identity only, not new raw asset read.', 'G_C_FACE_TEXTURE':'Pinned B effective raw face and exact C face texture chain/path; no new texture measurement.'}
db=out/'minecraft_research_master.sqlite';assert not db.exists();shutil.copyfile(base,db);c=sqlite3.connect(db);c.execute('pragma foreign_keys=on');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3bq_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bq_tabular(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,contract TEXT NOT NULL REFERENCES org3bq_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE TABLE org3bq_json(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,contract TEXT NOT NULL REFERENCES org3bq_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,pointer),FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json) WITHOUT ROWID;
CREATE VIEW org3bq_provisional AS SELECT p.*,coalesce(t.status,j.status,p.bulk10_status) bulk11_status,coalesce(t.contract,j.contract,p.bulk10_contract) bulk11_contract,coalesce(t.subject_key,j.subject_key,p.bulk10_subject_key) bulk11_subject_key FROM org3bp_provisional p LEFT JOIN org3bq_tabular t USING(source_id,section,locator,column_index) LEFT JOIN org3bq_json j ON (j.source_id,j.section,j.locator,j.pointer)=(p.source_id,p.section,p.locator,p.pointer);
CREATE VIEW org3bq_pending AS SELECT * FROM org3bq_provisional WHERE bulk11_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE','BULK4_RELATION','BULK5_RELATION','BULK5_VALUE','BULK5_INSTANCE','BULK6_RELATION','BULK6_VALUE','BULK6_INSTANCE','BULK7_RELATION','BULK7_VALUE','BULK7_INSTANCE','BULK8_RELATION','BULK8_VALUE','BULK8_INSTANCE','BULK9_RELATION','BULK9_VALUE','BULK9_INSTANCE','BULK10_RELATION','BULK11_RELATION','BULK11_INSTANCE');''')
c.executemany('insert into org3bq_contract values(?,?)',contracts.items());c.executemany('insert into org3bq_tabular values(?,?,?,?,?,?,?,?)',tr);c.executemany('insert into org3bq_json values(?,?,?,?,?,?,?,?)',jr);c.commit();c.close();b.close();n=len(jr)+len(tr)
a=dict(baseline_commit='d45f356cc0e21318d14df918f2b5244712c9edf3',baseline_sha256=BASE,database_sha256=sha(db),database_bytes=db.stat().st_size,new_positions=n,new_by_source=[(s,info[s][0],co,n) for (s,co),n in sorted(stats.items())],reviewed_pending=reviewed,rejections=dict(reject),source_body_git_blob_checks=checked,previous_positions=3201142,exact_total_positions=3201142+n,remaining_positions=614405-n,status='PARTIAL_3B_BULK11',limitations=['Identity/recorded context only; no new extraction, PNG decode, renderer or semantic merge.','Unmatched fields remain pending.','Original research and official encyclopedia untouched.']);(out/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print('DONE',n,a['database_sha256'],flush=True)
