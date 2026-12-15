"""Append-only bulk7. Identify existing positions against pinned original and prior ledgers; no extraction."""
import collections as C,csv,gzip,hashlib,io,json,pathlib,sqlite3,shutil,sys
root=pathlib.Path(sys.argv[1]); base=root/'baseline.sqlite'; out=root/'result';out.mkdir(exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
BASE='ff06210d11a5bf1d026a777f4d05fcca32ecb748a225f628be35c5a300e66dce';assert sha(base)==BASE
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
def table(i):
 if i not in tables:
  r=csv.reader(io.StringIO(raw(i).decode('utf-8-sig')));fields=next(r);assert len(fields)==len(set(fields)); records={str(n):v for n,v in enumerate(r,1)};f=json.loads(b.execute("select fields from extraction_section where source_id=? and section='table'",(i,)).fetchone()[0]);assert f==fields,(i,f,fields)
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
 rows=list(b.execute('select section,locator,column_index,field,pointer,value from org3bm_pending where source_id=?',(i,)));reviewed[i]=len(rows);return rows
def jadd(i,l,p,co,key,ev,status='BULK8_RELATION'):
 jr.append((i,'json',l,p,co,js(key),status,js(ev)));stats[i,co]+=1
def tadd(i,l,col,co,key,ev,status='BULK8_RELATION'):
 tr.append((i,'table',l,col,co,js(key),status,js(ev)));stats[i,co]+=1
P='1.21.11/assets/minecraft/'
def model(n):return P+'models/block/'+n+'.json'
def state(n):return P+'blockstates/'+n+'.json'
def png(n):return P+'textures/block/'+n+'.png'
def tf(v):return str(bool(v)).lower()
EL=idx([1386,1387,1388],lambda r:(r['leaf_path'],r['leaf_sha'],r['element_index']))
def pick(r,*names):return next(r[n] for n in names if n in r)
mp={}
for dest,srcs in {'rotation_present':'rotation_declared rotation_present','raw_dimensions':'source_dimensions_pre_rotation dimensions_pre_rotation raw_dimensions','outside_0_16':'out_of_0_16_source_coordinates outside_0_16','negative_axes':'negative_dimension_axes_source negative_dimension_axes source_negative_dimension_axes negative_axes','zero_thickness_axes':'source_zero_thickness_axes zero_thickness_axes','face_count':'declared_faces source_face_declarations declared_face_count source_face_count face_count','face_directions':'face_directions source_face_directions declared_face_dirs face_dirs','cullface_refs':'explicit_cullface_face_count source_faces_with_cullface source_cullface_refs cullface_refs','inherited':'geometry_inherited inherited_element_instance element_geometry_is_inherited inherited_from_parent inherited','runtime_verified':'source_runtime_certified runtime_certified runtime_verified','raw_faces':'raw_faces'}.items():
 for x in srcs.split():mp[x]=dest
def same(a,z,field):
 if field in ('raw_dimensions','raw_faces') and a and z:return json.loads(a)==json.loads(z)
 if field in ('face_directions','zero_thickness_axes','negative_axes'):return set(a.replace(';',',').split(','))==set(z.replace(';',',').split(','))
 return a==z
for i in [1365,1406,1419,1432,1449,1463,1477,1491,1507,1385]:
 f,z=table(i)
 for _,l,col,field,p,v in pending(i):
  r=z[l][0];k=(pick(r,'leaf_path','leaf_full_source_path'),pick(r,'leaf_sha','leaf_git_blob_sha'),pick(r,'element_index','original_element_index'));x=one(EL,k)
  if not x:reject['B_no_unique']+=1;continue
  a=x[2];gp=pick(r,'provider_path','effective_source_path','source_geometry_provider_path','effective_provider_path','geometry_provider_path','source_provider_path');gh=pick(r,'provider_sha','effective_source_git_blob_sha','source_geometry_provider_sha','effective_provider_sha','geometry_provider_git_sha','source_provider_sha')
  if not pin(*k[:2]) or not pin(gp,gh) or (gp,gh)!=(a['provider_path'],a['provider_sha']) or r['priority']!=a['priority'] or json.loads(pick(r,'raw_from','source_from','from','original_from'))!=json.loads(a['raw_from']) or json.loads(pick(r,'raw_to','source_to','to','original_to'))!=json.loads(a['raw_to']):reject['B_scope']+=1;continue
  if field=='zero_thickness':ok=r[field]==tf(bool(a['zero_thickness_axes']))
  elif field=='source_only_no_runtime':ok=r[field]=='true' and a['runtime_verified']=='false'
  elif field in mp:ok=same(r[field],a[mp[field]],mp[field])
  else:ok=False
  if not ok:reject['B_field:'+field]+=1;continue
  assert v==r[field];tadd(i,l,col,'B_ELEMENT_PROJECTION',['B-recorded-element','1.21.11',list(k),[gp,gh],field],{'full_B_element':[x[0],x[1]]},'BULK8_INSTANCE')
 print('B',i,len(tr),flush=True)
o=obj(1998);assert all(o[k]==info[i][1] for k,i in [('prior_C_scope_sha',1572),('queue_sha',2005),('E_scope_sha',1778),('prior_C_PNG_catalog_sha',1571)])
look={'queue':idx([2005],lambda r:(r['source_path'],r['git_blob_sha'])),'C_rows':idx([1572],lambda r:(r['source_path'],r['git_blob_sha'])),'E_rows':idx([1778],lambda r:(r['model_path'],r['model_git_sha']))}
for _,l,col,field,p,v in pending(1998):
 t=toks(p);branch=t[0];r=o[branch][int(t[1])];assert ptr(o,t)==json.loads(v)
 if branch=='parents':
  if 'sha' not in r or 'json_text' not in r:reject['F_parent_missing']+=1;continue
  k=(r['path'],r['sha']);s=r['json_text']
  if not pin(*k) or blob(s.encode())!=k[1]:reject['F_parent_pin']+=1;continue
  jadd(1998,l,p,'F_CONTEXT_PARENT',['F-recorded-parent','1.21.11',list(k),t[2:]],{'raw_text_git_blob':k[1]},'BULK8_INSTANCE');continue
 if branch not in look:reject['F_context_unhandled:'+branch]+=1;continue
 k=(r['model_path'],r['model_git_sha']) if branch=='E_rows' else (r['source_path'],r['git_blob_sha']);x=one(look[branch],k)
 if not pin(*k) or not x or x[2]!=r:reject['F_context_mismatch:'+branch]+=1;continue
 jadd(1998,l,p,'F_CONTEXT_LEDGER',['F-context-ledger','1.21.11',branch,list(k),t[2:]],{'matched_ledger':[x[0],x[1]]},'BULK8_INSTANCE')
print('F context',len(jr),flush=True)
F={i:idx([i],lambda r:(r['model_path'],r['model_sha'])) for i in [1992,1997,2013,2014,2018,2020]}
visualmap={'F_visual_vs_geometry':'F3_visual_vs_geometry_interpretation','F3_visual_type':'F3_visual_vs_geometry_type','F3_linked_PNG_count':'observed_first_frame_png'}
for i in [2020,2021]:
 f,z=table(i)
 for _,l,col,field,p,v in pending(i):
  r=z[l][0];k=(r['model_path'],r['model_sha']);gp=(r['geometry_provider_path'],r['geometry_provider_sha'])
  if not pin(*k) or (gp[0] and not pin(*gp)):reject['F_style_scope']+=1;continue
  candidates=[]
  for si in (2013,2014,2018,1997,1992) if i==2021 else (2013,2014,2018,1997):
   x=one(F[si],k)
   if not x:continue
   a=x[2];m=visualmap.get(field,field) if si==1992 and i==2021 else field
   if 'geometry_provider_path'in a and (a['geometry_provider_path'],a['geometry_provider_sha'])!=gp:continue
   if m in a and a[m]==r[field]:candidates.append([si,x[1],m])
  if i==2021:
   x=one(F[2020],k)
   if x and field in x[2] and x[2][field]==r[field] and (x[2]['geometry_provider_path'],x[2]['geometry_provider_sha'])==gp:candidates.append([2020,x[1],field])
  if field=='parent_chain_json' and not all(pin(a['path'],a['sha']) for a in json.loads(r[field])):candidates=[]
  if not candidates:reject['F_style_field:'+field]+=1;continue
  assert r[field]==v;tadd(i,l,col,'F_STYLE_RECORDED',['F-recorded-style','1.21.11',list(k),list(gp),i,field],{'prior_records':candidates,'not_new_visual_or_runtime':True},'BULK8_INSTANCE')
 print('F style',i,len(tr),flush=True)
CI=idx([i for i,(p,_,_) in info.items() if '/phase_1-2-C/' in p and p.endswith('/FACE_UV_EVIDENCE.csv')],lambda r:(r['leaf_path'],r['leaf_sha'],r['geometry_path'],r['geometry_sha'],r['element_index'],r['direction']))
i=2514;f,z=table(i)
for _,l,col,field,p,v in pending(i):
 r=z[l][0];k=tuple(r[q] for q in ('leaf_full_source_path','leaf_git_blob_sha','geometry_source_path','geometry_source_git_sha','source_element_index','source_face_side'));x=one(EL,(*k[:2],k[4]))
 if not pin(*k[:2]) or not pin(*k[2:4]) or not x or (x[2]['provider_path'],x[2]['provider_sha'])!=k[2:4]:reject['v50_scope']+=1;continue
 a=x[2];face=json.loads(a['raw_faces']).get(k[5])
 if not face:reject['v50_face']+=1;continue
 ev={'B_element':[x[0],x[1]]};checks={'source_uv_key_present':tf('uv'in face),'source_uv_original_json':face.get('uv'),'source_texture_ref':face.get('texture'),'source_element_from':json.loads(a['raw_from']),'source_element_to':json.loads(a['raw_to']),'source_element_rotation':json.loads(a['rotation_raw_json']) if a['rotation_raw_json'] else None,'source_tint_index_key_present':tf('tintindex'in face),'source_cullface_key_present':tf('cullface'in face),'source_declared_face_is_inherited':a['inherited']}
 if field=='resolved_texture_source_ref':
  cs=[y for y in CI.get(k,[]) if y[2]['resolved_texture']==r[field] and y[2]['face_texture']==r['source_texture_ref']];ok=bool(cs);ev['C_face']=[[y[0],y[1]] for y in cs]
 elif field in checks:
  expected=checks[field];ok=json.loads(r[field])==expected if field in ('source_uv_original_json','source_element_from','source_element_to','source_element_rotation') else r[field]==expected
 else:ok=False
 if not ok:reject['v50_field:'+field]+=1;continue
 assert v==r[field];tadd(i,l,col,'V50_FACE_APPLICATION',['v50-source-face','1.21.11',list(k),field],ev,'BULK8_RELATION')
print('v50',len(tr),flush=True)
assert len(set(x[:4] for x in jr))==len(jr) and len(set(x[:4] for x in tr))==len(tr)
contracts={'B_ELEMENT_PROJECTION':'Historical B element exact pinned census field projection.','F_CONTEXT_PARENT':'Original parent raw text verified against pinned Git blob.','F_CONTEXT_LEDGER':'Exact F context row matched to pinned original ledger.','F_STYLE_RECORDED':'Pinned model/provider and exact prior recorded field; not new visual or runtime observation.','V50_FACE_APPLICATION':'Pinned B original face and C binding with field-specific checks.'}
db=out/'minecraft_research_master.sqlite';assert not db.exists();shutil.copyfile(base,db);c=sqlite3.connect(db);c.execute('pragma foreign_keys=on');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3bn_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bn_tabular(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,contract TEXT NOT NULL REFERENCES org3bn_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE TABLE org3bn_json(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,contract TEXT NOT NULL REFERENCES org3bn_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,pointer),FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json) WITHOUT ROWID;
CREATE VIEW org3bn_provisional AS SELECT p.*,coalesce(t.status,j.status,p.bulk7_status) bulk8_status,coalesce(t.contract,j.contract,p.bulk7_contract) bulk8_contract,coalesce(t.subject_key,j.subject_key,p.bulk7_subject_key) bulk8_subject_key FROM org3bm_provisional p LEFT JOIN org3bn_tabular t USING(source_id,section,locator,column_index) LEFT JOIN org3bn_json j ON (j.source_id,j.section,j.locator,j.pointer)=(p.source_id,p.section,p.locator,p.pointer);
CREATE VIEW org3bn_pending AS SELECT * FROM org3bn_provisional WHERE bulk8_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE','BULK4_RELATION','BULK5_RELATION','BULK5_VALUE','BULK5_INSTANCE','BULK6_RELATION','BULK6_VALUE','BULK6_INSTANCE','BULK7_RELATION','BULK7_VALUE','BULK7_INSTANCE','BULK8_RELATION','BULK8_VALUE','BULK8_INSTANCE');''')
c.executemany('insert into org3bn_contract values(?,?)',contracts.items());c.executemany('insert into org3bn_tabular values(?,?,?,?,?,?,?,?)',tr);c.executemany('insert into org3bn_json values(?,?,?,?,?,?,?,?)',jr);c.commit();c.close();b.close();n=len(jr)+len(tr)
a=dict(baseline_commit='eb728619d790d0e6638dead5caa8bcbdb4e6fde6',baseline_sha256=BASE,database_sha256=sha(db),database_bytes=db.stat().st_size,new_positions=n,new_by_source=[(s,info[s][0],co,n) for (s,co),n in sorted(stats.items())],reviewed_pending=reviewed,rejections=dict(reject),source_body_git_blob_checks=checked,previous_positions=3035535,exact_total_positions=3035535+n,remaining_positions=780012-n,status='PARTIAL_3B_BULK8',limitations=['Identity/recorded context only; no new extraction, PNG decode, renderer or semantic merge.','Unmatched fields remain pending.','Original research and official encyclopedia untouched.']);(out/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print('DONE',n,a['database_sha256'],flush=True)
