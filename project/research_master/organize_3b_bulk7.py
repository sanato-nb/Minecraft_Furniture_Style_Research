"""Append-only bulk7. Identify existing positions against pinned original and prior ledgers; no extraction."""
import collections as C,csv,gzip,hashlib,io,json,pathlib,sqlite3,shutil,sys
root=pathlib.Path(sys.argv[1]); base=root/'baseline.sqlite'; out=root/'result';out.mkdir(exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
BASE='3a9fb27d0f1171d8bf35688e346829128458f522c6ba197c708e84f132f4002c';assert sha(base)==BASE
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
 rows=list(b.execute('select section,locator,column_index,field,pointer,value from org3bl_pending where source_id=?',(i,)));reviewed[i]=len(rows);return rows
def jadd(i,l,p,co,key,ev,status='BULK7_RELATION'):
 jr.append((i,'json',l,p,co,js(key),status,js(ev)));stats[i,co]+=1
def tadd(i,l,col,co,key,ev,status='BULK7_RELATION'):
 tr.append((i,'table',l,col,co,js(key),status,js(ev)));stats[i,co]+=1
P='1.21.11/assets/minecraft/'
def model(n):return P+'models/block/'+n+'.json'
def state(n):return P+'blockstates/'+n+'.json'
def png(n):return P+'textures/block/'+n+'.png'
def tf(v):return str(bool(v)).lower()
# F merged joins: independently match each sub-ledger, not merely parent row.
f=obj(1863); assert [info[i][1] for i in (1862,1394,1817,1572,1854)]==[f[k] for k in ('source_aggregate_sha','B_geometry_sha','E_exception_sha','C_scope_sha','queue_sha')];assert [info[i][1] for i in (1386,1387,1388)]==f['B_elements_sha']
agg={r['path']:r for r in obj(1862)['sources']}; B=idx([1394],lambda r:(r['full_source_path'],r['git_blob_sha'])); E=idx([1817],lambda r:(r['model_path'],r['model_sha'])); CC=idx([1572,1854],lambda r:(r['source_path'],r['git_blob_sha'])); EL=idx([1386,1387,1388],lambda r:(r['leaf_path'],r['leaf_sha'],r['element_index']))
# Keep only exact, uniquely mapped ledger entries. F original JSON bytes have their own SHA.
for section,l,col,field,p,v in pending(1863):
 t=toks(p);r=f['rows'][int(t[1])];k=(r['path'],r['git_sha']);a=agg.get(k[0]);branch=t[2];x=None;key=None;ev={}
 if not a or not pin(*k) or a['git_blob_sha']!=k[1] or blob(a['raw_json_text'].encode())!=k[1] or json.loads(a['raw_json_text'])!=r['source_json']:reject['F_raw_pin']+=1;continue
 if branch=='source_json':
  key=['vanilla-original-declaration','1.21.11',list(k),t[3:]];ev={'original_aggregate':1862,'path_sha':list(k)};co='F_ORIGINAL';status='BULK7_VALUE'
 else:
  if branch=='B':x=one(B,k);scope=['model-geometry',list(k)]
  elif branch in ('C','queue'):
   cand=[x for x in CC.get(k,[]) if x[0]==(1572 if branch=='C' else 1854)];x=cand[0] if len(cand)==1 else None;scope=['recorded-'+branch,list(k)]
  elif branch=='E':x=one(E,k);scope=['recorded-exception',list(k)]
  elif branch=='B_effective_elements':
   e=r[branch][int(t[3])];x=one(EL,(*k,e['element_index']));scope=['effective-element',list(k),[e['provider_path'],e['provider_sha']],int(e['element_index'])]
   if not pin(e['provider_path'],e['provider_sha']) or (e['leaf_path'],e['leaf_sha'])!=k:x=None
  else:reject['F_unhandled_branch']+=1;continue
  if not x or x[2]!=(r[branch][int(t[3])] if branch=='B_effective_elements' else r[branch]):reject['F_ledger_mismatch:'+branch]+=1;continue
  key=['F-pinned-ledger-field','1.21.11',scope,t[4:] if branch=='B_effective_elements' else t[3:],x[0],x[1]];ev={'matched_ledger':[x[0],x[1]],'original_aggregate':1862};co='F_LEDGER';status='BULK7_INSTANCE'
 assert ptr(f,t)==json.loads(v);jadd(1863,l,p,co,key,ev,status)
print('F',len(jr),dict(reject),flush=True)
# G rollups: row exact to pinned original source batch and own explicit declaration scopes.
for i in (2158,2156,2157,2159):
 g=obj(i);refs={}
 for item in g['source_sha_list']:
  ids=byhash[item['sha']];assert len(ids)==1;si=ids[0];batch=obj(si);assert batch['offset']==item['start'];
  for ri,a in enumerate(batch['records']):assert a['index'] not in refs;refs[a['index']]=(si,ri,a)
 for sec,l,col,field,p,v in pending(i):
  t=toks(p);r=g['rows'][int(t[1])];entry=refs.get(r['index']);branch=t[2]
  if not entry:reject['G_batch_absent']+=1;continue
  si,ri,a=entry;k=(r['path'],r['sha']);typ=r['type'];orig=a.get('content');an=r['analysis'];
  if not (pin(*k) and r['computed_sha']==k[1]==a['expected_git_sha']==a['connector_git_sha']==a['git_sha_computed'] and r['path']==a['path'] and typ==a['type'] and r['ok'] is True and a['original_read_ok'] is True and a['source_content_direct_fetched'] is True and r['errors']==a['errors']==[] and r['analysis']==a['analysis'] and r.get('raw_json')==orig):reject['G_row_mismatch']+=1;continue
  scope=[typ,list(k)];sub=t[3:];status='BULK7_INSTANCE';co='G_RECORDED_CHECK';ev={'source_batch':[si,ri],'original_readback_sha':k[1]}
  if branch=='raw_json' and isinstance(orig,dict):
   key=['vanilla-original-declaration','1.21.11',list(k),sub];co='G_ORIGINAL';status='BULK7_VALUE'
  elif branch=='analysis' and sub:
   if typ=='BLOCK_MODEL_JSON' and isinstance(orig,dict):
    es=orig.get('elements',[]);faces=[f for e in es for f in e.get('faces',{}).values()];field0=sub[0]
    tests={'parent':orig.get('parent'),'own_elements_key_explicit':'elements' in orig,'own_element_count':len(es),'own_face_count':len(faces),'own_uv_explicit':sum('uv'in f for f in faces),'own_uv_implicit':sum('uv' not in f for f in faces),'own_texture_defs':orig.get('textures',{}),'own_texture_keys':list(orig.get('textures',{})),'own_display_parts':list(orig.get('display',{})),'ambientocclusion_explicit':'ambientocclusion'in orig}
    if field0 in tests:
     if an[field0]!=tests[field0]:reject['G_model_recount']+=1;continue
     co='G_MODEL_DECLARATION';status='BULK7_VALUE';scope=['model-own-source',list(k)]
    elif field0=='texture_slot_refs' and len(sub)>=3:
     fref=an[field0][int(sub[1])];ei=fref['element_index'];side=fref['direction'];face=es[ei]['faces'][side];expected={'element_index':ei,'direction':side,'texture':face.get('texture'),'uv_key_explicit':'uv'in face,'uv':face.get('uv'),'tintindex_explicit':'tintindex'in face,'cullface_explicit':'cullface'in face}
     if any(fref.get(x)!=y for x,y in expected.items()):reject['G_face_recount']+=1;continue
     co='G_MODEL_DECLARATION';status='BULK7_VALUE';scope=['model-own-face',list(k),ei,side];sub=sub[2:]
    else:scope=['recorded-model-recheck',list(k),si,ri]
   elif typ=='BLOCKSTATE_JSON' and isinstance(orig,dict):
    rules=[]
    for n,(cond,apply) in enumerate(orig.get('variants',{}).items()):
     aa=apply if isinstance(apply,list) else [apply]
     rules.extend(('variants',n,cond,j,len(aa),x) for j,x in enumerate(aa))
    for n,rule in enumerate(orig.get('multipart',[])):
     aa=rule['apply'] if isinstance(rule['apply'],list) else [rule['apply']]
     rules.extend(('multipart',n,rule.get('when'),j,len(aa),x) for j,x in enumerate(aa))
    choices=an['choices'];assert len(choices)==len(rules)
    if any((x['kind'],x['rule_index'],x['condition'],x['alternative_index'],x['alternative_count'],x['apply'])!=y or x['explicit']!={q:q in y[-1] for q in ('x','y','uvlock','weight')} for x,y in zip(choices,rules)):reject['G_state_recount']+=1;continue
    if sub[0]=='choices' and len(sub)>=3:
     x=choices[int(sub[1])];scope=['state-original-rule-choice',list(k),x['kind'],x['rule_index'],x['condition'],x['alternative_index']];sub=sub[2:];co='G_STATE_CHOICE';status='BULK7_RELATION'
    else:scope=['recorded-state-recheck',list(k),si,ri]
   elif typ=='BLOCK_TEXTURE_PNG':
    if not (an.get('original_git_sha_match') and an.get('rgba_full_decoded') and an.get('png_valid_signature_crc_adler') and an.get('original_sha1_git')==k[1] and an['width']*an['height']==sum(an[x] for x in ('opaque_pixels','transparent_pixels','partial_alpha_pixels'))):reject['G_png_record']+=1;continue
    scope=['recorded-PNG-decode',list(k),an['original_sha256_file'],an['rgba_sha256'],si,ri];co='G_PNG_RECORDED'
   else:reject['G_analysis_type']+=1;continue
   key=['G-existing-observation','1.21.11',scope,sub]
  else:reject['G_unhandled_branch']+=1;continue
  assert ptr(g,t)==json.loads(v);jadd(i,l,p,co,key,ev,status)
 print('G',i,len(jr),flush=True)
# B model geometry: matching duplicate row to retained full B census. Distinct source remains.
for i in [1393]:
 f,z=table(i)
 for _,l,col,field,p,v in pending(i):
  r=z[l][0];k=(r['full_source_path'],r['git_blob_sha']);x=one(B,k)
  if not pin(*k) or not x or x[2]!=r:reject['B_projection']+=1;continue
  if r['geometry_provider_path'] and not pin(r['geometry_provider_path'],r['geometry_provider_sha']):reject['B_provider']+=1;continue
  chain=json.loads(r['parent_chain_paths']);hs=json.loads(r['parent_chain_shas']);
  if len(chain)!=len(hs) or not all(pin(p,h) for p,h in zip(chain,hs)):reject['B_chain']+=1;continue
  assert v==r[field];tadd(i,l,col,'B_GEOMETRY',['B-recorded-geometry','1.21.11',list(k),[r['geometry_provider_path'],r['geometry_provider_sha']],field],{'full_B_ledger':[x[0],x[1]]},'BULK7_INSTANCE')
print('B',len(tr),flush=True)
# C face and PNG evidence, G1 crosslink. Exact leaf/provider/element/side key, compare all C values.
cids=[i for i,(p,_,_) in info.items() if '/phase_1-2-C/' in p and p.endswith('/FACE_UV_EVIDENCE.csv')]
CI=idx(cids,lambda r:(r['leaf_path'],r['leaf_sha'],r['geometry_path'],r['geometry_sha'],r['element_index'],r['direction']))
pi=[i for i,(p,_,_) in info.items() if '/phase_1-2-C/' in p and p.endswith('/PNG_RGBA_EVIDENCE.csv')];PI=idx(pi,lambda r:(r['png_path'],r['png_sha']))
i=2070;f,z=table(i)
for _,l,col,field,p,v in pending(i):
 r=z[l][0];k=tuple(r[q] for q in ('model_path','model_sha','geometry_provider_path','geometry_provider_sha','element_index','face'));cand=[x for x in CI.get(k,[]) if info[x[0]][0]==r['C_evidence_file'] and info[x[0]][1]==r['C_evidence_sha']];x=cand[0] if len(cand)==1 else None
 if not pin(*k[:2]) or not pin(*k[2:4]) or not x:reject['G1_scope']+=1;continue
 a=x[2];mp={'texture_ref_original':'face_texture','texture_ref_resolved':'resolved_texture','texture_status':'texture_status','PNG_path':'png_path','uv_type':'uv_type','uv_source_raw':'original_uv','cullface_original':'cullface_original'}
 if any(r[q]!=a[y] for q,y in mp.items()) or r['new_G_PNG_pixels_viewed']!='NO':reject['G1_crosslink']+=1;continue
 if r['PNG_path']:
  if not pin(r['PNG_path'],r['PNG_git_sha']) or not any(y[2]['rgba_sha256']==r['PNG_RGBA_sha256_prior_C'] for y in PI.get((r['PNG_path'],r['PNG_git_sha']),[])):reject['G1_png']+=1;continue
 assert v==r[field];tadd(i,l,col,'G_FACE_CROSS_LINK',['G1-prior-C-face','1.21.11',list(k),field],{'C_face':[x[0],x[1]],'recorded_png_not_new_read':True})
print('G1',len(tr),dict(reject),flush=True)
# G original faces: B recorded raw face declarations and C exact slot binding. No unsupported resolved slot promoted.
for i,(path,_,_) in info.items():
 if '/phase_1-2-G/' not in path or '_ORIGINAL_FACES_' not in path or not path.endswith('.csv'):continue
 f,z=table(i)
 for _,l,col,field,p,v in pending(i):
  r=z[l][0];k=(r['model_path'],r['model_sha'],r['provider_path'],r['provider_sha'],r['element'],r['direction']);x=one(EL,(*k[:2],k[4]));
  if not (pin(*k[:2]) and pin(*k[2:4]) and x and (x[2]['provider_path'],x[2]['provider_sha'])==k[2:4]):reject['G_face_scope']+=1;continue
  face=json.loads(x[2]['raw_faces']).get(k[5]);
  if not face or r['texture_raw']!=face.get('texture') or r['uv_key_explicit'].lower()!=tf('uv'in face) or r['cullface_key_explicit'].lower()!=tf('cullface'in face) or r['tintindex_key_explicit'].lower()!=tf('tintindex'in face):reject['G_face_declaration']+=1;continue
  ev={'B_element':[x[0],x[1]]};scope=['G-original-effective-face','1.21.11',list(k),field]
  if field=='resolved_texture':
   cs=[a for a in CI.get(k,[]) if a[2]['resolved_texture']==r[field] and a[2]['face_texture']==r['texture_raw']]
   if not cs:reject['G_face_binding']+=1;continue
   ev['C_face']=[[a[0],a[1]] for a in cs]
  elif field not in ('element','direction','uv_key_explicit','cullface_key_explicit','tintindex_key_explicit','texture_raw'):reject['G_face_field']+=1;continue
  assert v==r[field];tadd(i,l,col,'G_FACE_DECLARATION',scope,ev)
 print('G faces',i,len(tr),flush=True)
# R005 state projection: cross-link R004 exact face occurrence, pinned assets, B declaration and state option. Only fields with direct match or verified computation.
R=idx([751],lambda r:tuple(r[q] for q in ('blockstate','variant_key','model','parent_template','element_index','local_face')));i=757;f,z=table(i);raw(754)
# direction transform convention checked against recorded face mapping; not runtime
seq=['north','west','south','east']
def rot(s,y):return s if s in ('','up','down') else seq[(seq.index(s)+y//90)%4]
for _,l,col,field,p,v in pending(i):
 r=z[l][0];k=tuple(r[q] for q in ('blockstate','variant_key','model','parent_template','element_index','local_face'));x=one(R,k)
 if not x:reject['R005_occurrence']+=1;continue
 a=x[2];sp,mp,gp=state(k[0]),model(k[2]),model(k[3]);sh,mh,gh=a['blockstate_blob_sha1'],a['model_blob_sha1'],a['template_blob_sha1'];e=one(EL,(mp,mh,k[4]));
 if not all(pin(p,h) for p,h in ((sp,sh),(mp,mh),(gp,gh))) or not e or (e[2]['provider_path'],e[2]['provider_sha'])!=(gp,gh) or r['user_template_git_blob_sha1']!=gh:reject['R005_pin']+=1;continue
 el=e[2];face=json.loads(el['raw_faces']).get(k[5]);y=int(r['state_y_deg']);xx=int(r['state_x_deg']);
 if not face or y not in (0,90,180,270) or r['state_y_deg']!=a['transform_y_deg'] or r['state_x_deg']!=a['transform_x_deg'] or r['uvlock']!=a['uvlock'] or r['texture_id']!=a['texture_id'] or r['model_uv']!=a['uv_original'] or r['prior_R004_alpha0_UV_count']!=a['sampled_alpha0'] or r['local_cullface']!=face.get('cullface','') or r['visibility_certification']!='source_projection_only_not_ingame':reject['R005_data']+=1;continue
 checks={'local_face':k[5],'local_cullface':face.get('cullface',''),'projected_face_after_blockstate_y':rot(k[5],y),'projected_cullface_after_blockstate_y':rot(face.get('cullface',''),y),'state_y_deg':a['transform_y_deg'],'state_x_deg':a['transform_x_deg'],'uvlock':a['uvlock'],'model_uv':a['uv_original'],'face_uv_rotation_deg':str(face.get('rotation',0)),'prior_R004_alpha0_UV_count':a['sampled_alpha0']}
 for name,vs in [('from',json.loads(el['raw_from'])),('to',json.loads(el['raw_to']))]:
  for axis,val in zip('xyz',vs):checks[name+'_'+axis]=val
 if field not in checks:reject['R005_field_deferred']+=1;continue
 expected=checks[field]
 if (float(r[field])!=expected if isinstance(expected,(int,float)) else r[field]!=expected):reject['R005_field_mismatch']+=1;continue
 assert v==r[field];tadd(i,l,col,'R005_FACE_PROJECTION',['R005-static-face-projection','1.21.11',[sp,sh],k[1],[mp,mh],[gp,gh],int(k[4]),k[5],xx,y,field],{'R004_face':[x[0],x[1]],'B_element':[e[0],e[1]],'method_report':754})
print('R005',len(tr),flush=True)
# R001 glass pixels: existing whole pixel ledger vs independently recorded PNG ledger, not fresh decode.
i=830;f,z=table(i);L=idx([832],lambda r:(r['item_id'],r['texture_id']));raw(831);groups=C.defaultdict(list)
for l,(r,_) in z.items():groups[(r['item_id'],r['texture_id'])].append(r)
valid={}
for k,rs in groups.items():
 x=one(L,k)
 if not x:continue
 a=x[2];w,h=int(a['width']),int(a['height']);coords={(int(r['x']),int(r['y'])) for r in rs};alphas=C.Counter(int(r['a']) for r in rs)
 if not (pin(a['project_copy_path'],a['git_blob_sha']) and a['sha_matched_v4']=='true' and a['expected_v4_sha256']==a['observed_sha256'] and a['crc_checked_all_chunks']=='true' and coords=={(x,y) for x in range(w) for y in range(h)} and len(rs)==w*h and alphas[0]==int(a['alpha_zero']) and alphas[255]==int(a['alpha_255']) and sum(n for v,n in alphas.items() if 0<v<255)==int(a['alpha_partial']) and all(r['rgba_hex']=='#'+''.join(f'{int(r[q]):02X}' for q in 'rgba') and all(0<=int(r[q])<=255 for q in 'rgba') for r in rs)):reject['pixel_group']+=len(rs);continue
 valid[k]=x
for _,l,col,field,p,v in pending(i):
 r=z[l][0];x=valid.get((r['item_id'],r['texture_id']))
 if not x or field not in ('r','g','b','a','rgba_hex'):continue
 a=x[2];assert v==r[field];tadd(i,l,col,'R001_RECORDED_PIXEL',['recorded-source-pixel','1.21.11',a['project_copy_path'],a['git_blob_sha'],a['observed_sha256'],int(r['x']),int(r['y']),field],{'PNG_ledger':[x[0],x[1]],'method_report':831},'BULK7_INSTANCE')
print('PIXELS',len(tr),flush=True)
# Append-only and address uniqueness, all accepted rows originate from prior pending view.
assert len(set(x[:4] for x in jr))==len(jr) and len(set(x[:4] for x in tr))==len(tr)
contracts={'F_ORIGINAL':'Original JSON aggregate exact byte Git blob and pinned asset.', 'F_LEDGER':'Exact B/C/E/queue or effective-element ledger row match; recorded context retained.', 'G_ORIGINAL':'Pinned G source recheck batch direct fetched content, exact rollup equality; recorded original declaration.', 'G_RECORDED_CHECK':'Exact G original batch observation, original path SHA and status; no new runtime verification.', 'G_MODEL_DECLARATION':'G raw own model declaration recounted or face fields checked.', 'G_STATE_CHOICE':'G original raw state option and explicit flags matched.', 'G_PNG_RECORDED':'G prior PNG decode recorded, exact batch match and alpha counts; no new decode.', 'B_GEOMETRY':'Exact B full census row with pinned chain and provider.', 'G_FACE_CROSS_LINK':'Exact prior C face row and pinned PNG evidence; not new sampling.', 'G_FACE_DECLARATION':'Pinned B effective element and C resolved texture when needed.', 'R005_FACE_PROJECTION':'Pinned R004 occurrence and B face, field-specific source comparisons, not runtime.', 'R001_RECORDED_PIXEL':'Pinned prior PNG ledger and entire unique pixel coordinate/alpha census; not new decode.'}
db=out/'minecraft_research_master.sqlite';assert not db.exists();shutil.copyfile(base,db);c=sqlite3.connect(db);c.execute('pragma foreign_keys=on');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3bm_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bm_tabular(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,contract TEXT NOT NULL REFERENCES org3bm_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE TABLE org3bm_json(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,contract TEXT NOT NULL REFERENCES org3bm_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,pointer),FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json) WITHOUT ROWID;
CREATE VIEW org3bm_provisional AS SELECT p.*,coalesce(t.status,j.status,p.bulk6_status) bulk7_status,coalesce(t.contract,j.contract,p.bulk6_contract) bulk7_contract,coalesce(t.subject_key,j.subject_key,p.bulk6_subject_key) bulk7_subject_key FROM org3bl_provisional p LEFT JOIN org3bm_tabular t USING(source_id,section,locator,column_index) LEFT JOIN org3bm_json j ON (j.source_id,j.section,j.locator,j.pointer)=(p.source_id,p.section,p.locator,p.pointer);
CREATE VIEW org3bm_pending AS SELECT * FROM org3bm_provisional WHERE bulk7_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE','BULK4_RELATION','BULK5_RELATION','BULK5_VALUE','BULK5_INSTANCE','BULK6_RELATION','BULK6_VALUE','BULK6_INSTANCE','BULK7_RELATION','BULK7_VALUE','BULK7_INSTANCE');''')
c.executemany('insert into org3bm_contract values(?,?)',contracts.items());c.executemany('insert into org3bm_tabular values(?,?,?,?,?,?,?,?)',tr);c.executemany('insert into org3bm_json values(?,?,?,?,?,?,?,?)',jr);c.commit();c.close();b.close();n=len(jr)+len(tr)
a=dict(baseline_commit='f61689cdc23c100efc9995ce0dc56a226eff9301',baseline_sha256=BASE,database_sha256=sha(db),database_bytes=db.stat().st_size,new_positions=n,new_by_source=[(s,info[s][0],co,n) for (s,co),n in sorted(stats.items())],reviewed_pending=reviewed,rejections=dict(reject),source_body_git_blob_checks=checked,previous_positions=2941861,exact_total_positions=2941861+n,remaining_positions=873686-n,status='PARTIAL_3B_BULK7',limitations=['Identity/recorded context only; no new extraction, PNG decode, renderer or semantic merge.','Unmatched fields remain pending.','Original research and official encyclopedia untouched.']);(out/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print('DONE',n,a['database_sha256'],flush=True)
