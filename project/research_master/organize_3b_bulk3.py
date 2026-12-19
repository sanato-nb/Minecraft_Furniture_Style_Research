"""Append scoped identities for v19 applied RGBA and v54/v55 historical sample aggregates.
Run on a copy of verified bulk2 database. No new research values or merges.
"""
import sqlite3, json, gzip, hashlib, csv, io, sys, collections, pathlib
BASE='8aa18190930e75112a8489b39e57856d6b7e02c37cd22f23bcf42c1cca3ef91b'
EXACT=('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE')
CONTRACTS={'AF19_GEOM':'AF 4.0.3 pinned leaf/provider, element and declared face; v19 original UV rect crosswalk and original face ledger agree.', 'AF19_RASTER':'AF19_GEOM plus pinned F PNG, v19 PNG manifest dimensions/hash/checkpoint, original UV and integer rectangle; historical source texels only, no rendered pixel claim.', 'V_P1_RASTER_HISTORY':'Pinned vanilla model path/blob, explicit v54 or v55 historical sample cohort and matching origin ledger value; independent tally from recorded face applications, not new PNG measurements. Zero denotes zero recorded samples only.'}
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
base,work,out=map(pathlib.Path,sys.argv[1:4]);out.mkdir(exist_ok=True,parents=True)
with base.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==BASE
c=sqlite3.connect(work);c.execute('pragma foreign_keys=on'); c.execute('pragma temp_store=memory')
assert c.execute("select count(*) from sqlite_master where type='table'").fetchone()[0]==103
assert c.execute("select count(*) from sqlite_master where name like 'org3bi_%'").fetchone()[0]==0
source_checks={}; transitions=collections.Counter(); rejections=collections.Counter(); coverage=collections.Counter()
def read(s):
    path,blob,n,records=c.execute('select path,git_blob,byte_count,records from source where id=?',(s,)).fetchone()
    codec,body=c.execute('select codec,body from source_body where source_id=?',(s,)).fetchone(); raw=gzip.decompress(body) if codec=='gzip' else body
    assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==blob,(s,codec,len(raw),n)
    cols=json.loads(c.execute('select definition from source_schema where source_id=? and section="table"',(s,)).fetchone()[0])['columns']
    rows=[(loc,dict(zip(cols,json.loads(p)))) for loc,p in c.execute('select locator,payload from source_record where source_id=? and section="table"',(s,))]
    assert len(rows)==records
    source_checks[s]=dict(path=path,blob=blob,records=records)
    return rows
def index(rows, key):
    m=collections.defaultdict(list)
    for loc,r in rows:m[key(r)].append((loc,r))
    return m
def one(m,k):
    v=m.get(k,[]);return v[0] if len(v)==1 else (None,None)
assets={(p,h): (k,rel) for k,rel,p,h,status in c.execute('select * from org3bf_assets')}
modroot='common/src/main/resources/assets/another_furniture/'
pin='57eb624cbb7f408d43398c7434b0d38d312cb55d'
models=index(read(149),lambda r:(r['model_id'],r['source_hash']))
faces=index(read(144),lambda r:(r['source_key'],r['element_index'],r['direction']))
pngs=index(read(181),lambda r:(r['resource_id'],r['source_sha'],r['minecraft'],r['source_id']))
manifest=index(read(316),lambda r:(r['texture'],r['sha']))
rects=index(read(300),lambda r:(r['leaf'],r['template'],r['element_index'],r['face'],r['leaf_sha'],r['template_sha']))
full=index(read(303),lambda r:tuple(r.values()))
# Verify report and audit source body pins too.
for s in (298,318,2620,2634):
 path,blob,n=c.execute('select path,git_blob,byte_count from source where id=?',(s,)).fetchone();codec,b=c.execute('select codec,body from source_body where source_id=?',(s,)).fetchone(); b=gzip.decompress(b) if codec=='gzip' else b; assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==blob;source_checks[s]=dict(path=path,blob=blob)
c.executescript('''CREATE TABLE org3bi_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bi_tabular(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,contract TEXT NOT NULL REFERENCES org3bi_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL CHECK(status IN ('BULK3_RELATION','BULK3_INSTANCE')),evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE VIEW org3bi_provisional AS SELECT p.*,coalesce(t.status,p.bulk2_status) bulk3_status,coalesce(t.contract,p.bulk2_contract) bulk3_contract,coalesce(t.subject_key,p.bulk2_subject_key) bulk3_subject_key FROM org3bh_provisional p LEFT JOIN org3bi_tabular t ON (t.source_id,t.section,t.locator,t.column_index)=(p.source_id,p.section,p.locator,p.column_index) WHERE p.pointer IS NULL OR t.column_index IS NULL;
CREATE VIEW org3bi_pending AS SELECT p.* FROM org3bh_pending p WHERE NOT EXISTS(SELECT 1 FROM org3bi_tabular t WHERE (t.source_id,t.section,t.locator,t.column_index)=(p.source_id,p.section,p.locator,p.column_index));''')
c.executemany('insert into org3bi_contract values(?,?)',CONTRACTS.items())
def pending(s):
 m=collections.defaultdict(dict)
 for loc,i,f,role,v,status in c.execute('select locator,column_index,field,role,value,bulk2_status from org3bh_pending where source_id=? and section="table"',(s,)):
  assert role in 'VCKR';m[loc][f]=(i,v,status)
 return m
def add(s,loc,r,pend,fields,contract,key,status,evidence):
 for f in fields:
  if f not in pend.get(loc,{}):continue
  i,v,old=pend[loc][f];assert str(v)==r[f],(s,loc,f,v,r[f]);c.execute('insert into org3bi_tabular values(?,?,?,?,?,?,?,?)',(s,'table',loc,i,contract,J(key),status,J(evidence)));transitions[(old,status)]+=1;coverage[(s,contract)]+=1
geomfields='parent face uv_reversed uv_zero_area face_uv_rotation source_face_uv_rotation'.split()
rasterfields='pixel_x0 pixel_y0 pixel_x1 pixel_y1 rect_texels visible_texels transparent_texels partial_alpha_texels visible_rgba_colors mean_visible_r mean_visible_g mean_visible_b'.split()
for s in range(303,309):
 pend=pending(s)
 for loc,r in read(s):
  fl,fr=one(full,tuple(r.values())); rl,rr=one(rects,(r['leaf'],r['template'],r['element_index'],r['face'],r['original_leaf_sha'],r['original_template_sha']))
  if fr is None or rr is None:rejections[(s,'full_or_rect_not_unique')]+=1;continue
  ml,m=one(models,('another_furniture:block/'+r['leaf'],r['original_leaf_sha'])); pl,p=one(models,('another_furniture:block/template/'+r['template'],r['original_template_sha']))
  if not m or not p or m['geometry_source_key']!=p['model_key'] or r['parent']!=r['template']:rejections[(s,'provider')]+=1;continue
  leaf=assets.get((m['path'],m['source_hash'])); provider=assets.get((p['path'],p['source_hash']))
  if not leaf or not provider or leaf[1]!=provider[1] or pin not in leaf[1]:rejections[(s,'asset_pin')]+=1;continue
  dl,d=one(faces,(p['model_key'],r['element_index'],r['face']))
  uv=[rr['uv_'+k] for k in ('u1','v1','u2','v2')]
  if not d or d['texture_slot']!=rr['raw_slot'] or list(map(float,d['uv'].split('|')))!=list(map(float,uv)) or not d['uv_rotation']==r['face_uv_rotation']==r['source_face_uv_rotation']==rr['face_uv_rotation'] or r['uv_reversed']!=rr['uv_reversed'] or r['uv_zero_area']!=rr['zero_area']:rejections[(s,'declared_face')]+=1;continue
  g=['AF-v19-applied-face',leaf,provider,m['path'],m['source_hash'],p['path'],p['source_hash'],int(r['element_index']),r['face'],rr['raw_slot'],uv]
  ev={'full':[303,fl],'rect':[300,rl],'model':[149,ml],'provider':[149,pl],'face':[144,dl]}
  add(s,loc,r,pend,geomfields,'AF19_GEOM',g,'BULK3_RELATION',ev)
  ql,q=one(pngs,(r['png_name'],r['png_sha'],'1.21.1','AF')); tl,t=one(manifest,(r['png_name'],r['png_sha']))
  if not q or not t or q['path']!=modroot+'textures/'+r['png_name'].split(':',1)[1]+'.png' or q['source_hash_kind']!='GIT_BLOB_SHA1' or q['texture_status']!='PINNED_MOD_PNG' or r['png_name']!=rr['texture_ref'] or r['png_sha']!=rr['original_png_sha'] or r['png_checkpoint']!=t['source_collection']:rejections[(s,'png_pin')]+=1;continue
  box=[int(r[k]) for k in ('pixel_x0','pixel_y0','pixel_x1','pixel_y1')]; w,h=int(t['width']),int(t['height']); x0,y0,x1,y1=box
  if any(r[k]!=rr[k] for k in ('pixel_x0','pixel_y0','pixel_x1','pixel_y1')) or (w,h)!=(int(rr['original_png_w']),int(rr['original_png_h'])) or not (0<=x0<=x1<=w and 0<=y0<=y1<=h):rejections[(s,'box')]+=1;continue
  area=(x1-x0)*(y1-y0); visible=int(r['visible_texels']); transparent=int(r['transparent_texels']); partial=int(r['partial_alpha_texels'])
  if area!=int(r['rect_texels']) or visible+transparent!=area or not 0<=partial<=visible or not 0<=int(r['visible_rgba_colors'])<=visible or any(not 0<=float(r[f])<=255 for f in ('mean_visible_r','mean_visible_g','mean_visible_b') if r[f]!=''):rejections[(s,'sample_counts')]+=1;continue
  key=['AF-v19-source-raster',g,q['path'],r['png_sha'],r['png_checkpoint'],[w,h],box,'RGBA8 source rectangle; no runtime; v19']
  add(s,loc,r,pend,rasterfields,'AF19_RASTER',key,'BULK3_RELATION',dict(ev,png=[181,ql],manifest=[316,tl]))
# P1 historical v54/v55 measurement summaries: independently count the already recorded sample ledger.
vkey=lambda r:(r['source_path'],r['source_git_blob_sha'])
a54=index(read(2603),vkey);a55=index(read(2630),vkey)
f54=index(read(2616),lambda r:(r['model_full_source_path'],r['model_git_blob_sha']));f55=index(read(2627),lambda r:(r['source_model_path'],r['source_model_blob_SHA']))
fields=['v54_source_png_original_UV_rectangle_RGBA_pixel_observations','v55_new_source_PNG_explicit_UV_face_refs','v55_new_source_PNG_derived_implicit_UV_face_refs','v55_new_source_PNG_face_refs_total','v55_new_source_PNG_weighted_pixel_observations','v55_cumulative_v54_v55_source_PNG_face_refs','v55_cumulative_v54_v55_source_PNG_weighted_pixels']
for s,path in c.execute("select id,path from source where stage='1-2' and (path like '%P1_544_EVIDENCE_LEDGER.csv') and id>=2603 order by id").fetchall():
 pend=pending(s)
 for loc,r in read(s):
  k=vkey(r);asset=assets.get(k); l54,r54=one(a54,k);l55,r55=one(a55,k)
  if not asset or asset[1]!='["vanilla-tree","1.21.11"]' or not r54 or not r55:rejections[(s,'van_pin')]+=1;continue
  old=f54.get(k,[]);new=f55.get(k,[])
  if any(z['source_PNG_UV_rectangle_bytes_measured']!='true' or (z['source_PNG_path'],z['PNG_git_blob_sha']) not in assets for _,z in old) or any(z['source_UV_rectangle_sample_verified']!='true' or (z['PNG_source_path'],z['PNG_original_blob_SHA']) not in assets or z['original_UV_key_present'] not in ('true','false') for _,z in new):rejections[(s,'van_sample_pin')]+=1;continue
  if len({(z['element_index'],z['face_side']) for _,z in old})!=len(old) or len({(z['source_element_index'],z['face_direction']) for _,z in new})!=len(new):rejections[(s,'van_face_unique')]+=1;continue
  n54=sum(int(z['source_rect_sampled_pixels']) for _,z in old);n55=sum(int(z['sampled_RGBA_pixel_count_per_face']) for _,z in new)
  exp=sum(z['original_UV_key_present']=='true' for _,z in new)
  vals=dict(zip(fields,[n54,exp,len(new)-exp,len(new),n55,len(old)+len(new),n54+n55]))
  for f,num in vals.items():
   orig=r54 if f.startswith('v54_') else r55
   if f not in r or r[f]!=orig.get(f) or r[f]!=str(num):
    if f in pend.get(loc,{}):rejections[(s,'van_aggregate_mismatch:'+f)]+=1
    continue
   scope='v54' if f.startswith('v54_') else ('v54+v55' if 'cumulative' in f else 'v55')
   key=['vanilla-P1-recorded-raster-study',asset,k,scope,'selected-cohort source rectangle repeated face uses; no runtime',f]
   add(s,loc,r,pend,[f],'V_P1_RASTER_HISTORY',key,'BULK3_INSTANCE',{'origin':[2603,l54] if scope=='v54' else [2630,l55],'v54_face_locators':[x[0] for x in old] if scope!='v55' else [],'v55_face_locators':[x[0] for x in new] if scope!='v54' else []})
c.commit()
# Ensure every new address corresponds to exactly one previously pending address; FK and total.
count=c.execute('select count(*) from org3bi_tabular').fetchone()[0];assert count==sum(coverage.values())
for s in sorted({k[0] for k in coverage}):
 n=c.execute('select count(*) from org3bi_tabular where source_id=?',(s,)).fetchone()[0]
 old={(sec,loc,i) for sec,loc,i in c.execute('select section,locator,column_index from org3bh_pending where source_id=?',(s,))}
 actual={(sec,loc,i) for sec,loc,i in c.execute('select section,locator,column_index from org3bi_tabular where source_id=?',(s,))}
 assert len(actual)==n and actual<=old
assert c.execute('pragma foreign_key_check(org3bi_tabular)').fetchone() is None
report=dict(baseline_sha256=BASE,scope_status='PARTIAL_3B_BULK3',new_addresses=count,coverage=[[*k,v] for k,v in sorted(coverage.items())],transitions=[[*k,v] for k,v in transitions.items()],rejections=[[*k,v] for k,v in sorted(rejections.items())],source_checks=source_checks,old_overlap=0)
(out/'audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='source_checks'},ensure_ascii=False));c.close()
