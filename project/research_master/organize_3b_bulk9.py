"""Append-only bulk9. Identify existing positions against pinned original and prior ledgers; no extraction."""
import lzma,collections as C,csv,gzip,hashlib,io,json,pathlib,sqlite3,shutil,sys
root=pathlib.Path(sys.argv[1]); base=root/'baseline.sqlite'; out=root/'result';out.mkdir(exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
BASE='47c8804346c806d46dbefc06d5fd1cf53a4841646a13398984b177ecf03dd976';assert sha(base)==BASE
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
 rows=list(b.execute('select section,locator,column_index,field,pointer,value from org3bn_pending where source_id=?',(i,)));reviewed[i]=len(rows);return rows
def jadd(i,l,p,co,key,ev,status='BULK9_RELATION'):
 jr.append((i,'json',l,p,co,js(key),status,js(ev)));stats[i,co]+=1
def tadd(i,l,col,co,key,ev,status='BULK9_RELATION'):
 tr.append((i,'table',l,col,co,js(key),status,js(ev)));stats[i,co]+=1
P='1.21.11/assets/minecraft/'
def model(n):return P+'models/block/'+n+'.json'
def state(n):return P+'blockstates/'+n+'.json'
def png(n):return P+'textures/block/'+n+'.png'
def tf(v):return str(bool(v)).lower()
# D texture links: use the exact named C ledger and full model/slot identity; no new decode.
paths={p:i for i,(p,h,s) in info.items()}
def pick(r,*names):return next((r[n] for n in names if n in r),None)
ci=idx([1522,1534,1547,1560,1583],lambda r:(r['leaf_path'],r['leaf_sha'],r['slot']))
for i in [1604,1632,1659,1675,1708,1739,1770]:
 f,z=table(i)
 for _,l,col,field,p,v in pending(i):
  r=z[l][0];k=(r['model_path'],pick(r,'model_source_git_sha','model_git_sha'),pick(r,'texture_slot','slot'));lp=pick(r,'C_binding_file','C_slot_evidence_path');lh=pick(r,'C_binding_blob_sha','C_slot_evidence_sha','C_slot_evidence_git_sha');si=paths.get(lp)
  a=[x for x in ci.get(k,[]) if x[0]==si and info[si][1]==lh];x=a[0] if len(a)==1 else None
  if not pin(*k[:2]) or not x:reject['D_texture_scope']+=1;continue
  q=x[2];m={'C_resolved_texture':'resolved_texture','resolved_texture':'resolved_texture','C_slot_chain':'slot_chain','slot_chain':'slot_chain','C_raw_value':'raw_value','raw_value':'raw_value','source_slot_value':'raw_value','C_binding_status':'status','binding_status':'status','C_defining_model_source':'defining_source_path','defining_model_path':'defining_source_path'}
  if any(r[a]!=q[y] for a,y in m.items() if a in r):reject['D_texture_record']+=1;continue
  if field in m:ok=r[field]==q[m[field]]
  elif field in ('D_new_PNG_RGBA_decoded','D_new_rgba_pixels'):ok=r[field]=='0'
  else:ok=False
  if not ok:reject['D_texture_field:'+field]+=1;continue
  assert v==r[field];tadd(i,l,col,'D_C_TEXTURE',['D-prior-C-binding','1.21.11',list(k),i,field],{'C_binding':[si,x[1]],'not_new_decode':True},'BULK9_INSTANCE')
 print('D texture',i,len(tr),flush=True)
# F state links: preserve unrecorded markers as recorded evidence, never as false/default.
i=1845;f,z=table(i);di={}
for si in {paths[r['D_link_path']] for r,_ in z.values()}:
 di[si]=idx([si],lambda r:(r['model_path'],r['model_git_sha'],r['state_id'],pick(r,'source_rule_index','rule_index'),pick(r,'alternative_index','choice_index')))
for _,l,col,field,p,v in pending(i):
 r=z[l][0];k=tuple(r[a] for a in ('model_path','model_git_sha','state_id','rule_index','alternative_index'));si=paths[r['D_link_path']];x=one(di[si],k)
 if not x or info[si][1]!=r['D_link_blob_sha'] or not pin(*k[:2]) or not pin(r['blockstate_path'],r['blockstate_source_sha']):reject['F_D_scope']+=1;continue
 a=x[2];sp=pick(a,'blockstate_source_path','blockstate_path');sh=pick(a,'blockstate_source_sha','blockstate_sha','blockstate_git_sha')
 if (sp and sp!=r['blockstate_path']) or (sh and sh!=r['blockstate_source_sha']):reject['F_D_state']+=1;continue
 # Only explicit source values or exact recorded format absence.
 alt={'x_value':'x','y_value':'y','uvlock_value':'uvlock'};val=pick(a,field,alt.get(field,field));ok=(r[field]==val if val is not None else r[field]=='UNRECORDED_BY_D_LINK_FORMAT')
 if not ok or r['F_source_claim']!='PRIOR_D_STATIC_STATE_OPTION_NOT_RUNTIME_GAME_REGISTRY':reject['F_D_field:'+field]+=1;continue
 assert v==r[field];tadd(i,l,col,'F_D_STATE',['F-prior-D-state-option','1.21.11',list(k),r['blockstate_path'],r['blockstate_source_sha'],si,field],{'D_link':[si,x[1]],'format_absence':val is None,'not_runtime':True},'BULK9_INSTANCE')
print('F D',len(tr),flush=True)
# G geometry recount: source path and chain, exact retained B and C counts; no new model extraction.
B=idx([1394],lambda r:(r['full_source_path'],r['git_blob_sha'])); CC=idx([1572],lambda r:(r['source_path'],r['git_blob_sha']));EL=idx([1386,1387,1388],lambda r:(r['leaf_path'],r['leaf_sha']))
for i in [2126,2219,2233,2246,2258]:
 f,z=table(i)
 for _,l,col,field,p,v in pending(i):
  r=z[l][0];k=(r['path'],r['sha']);x=one(B,k);y=one(CC,k)
  if not pin(*k) or not x:reject['G_geometry_scope']+=1;continue
  a=x[2];gp=(r['provider_path'],r['provider_sha']);ap=(a['geometry_provider_path'],a['geometry_provider_sha']);chain=list(zip(json.loads(a['parent_chain_paths']),json.loads(a['parent_chain_shas'])))
  if gp!=ap or (gp[0] and not pin(*gp)) or not all(pin(*u) for u in chain):reject['G_geometry_provider']+=1;continue
  es=EL.get(k,[]);faces=[fa for e in es for fa in json.loads(e[2]['raw_faces']).values()];ex=sum('uv' in fa for fa in faces)
  if len(es)!=int(a['effective_element_instances']) or len(faces)!=int(a['effective_face_declaration_refs']):reject['G_geometry_census']+=1;continue
  values={'parents':str(len(chain)),'chain_depth':str(len(chain)),'elements':str(len(es)),'faces':str(len(faces)),'explicit_uv':str(ex),'UV_explicit':str(ex),'implicit_uv':str(len(faces)-ex),'UV_implicit':str(len(faces)-ex)}
  if y:
   q=y[2];values.update({a:q[b] for a,b in [('bound','C_bound_png_face_refs'),('bound_faces','C_bound_png_face_refs'),('unbound','C_template_unbound_face_refs'),('template_unbound_faces','C_template_unbound_face_refs')]})
  if field=='parent_chain_json':
   # Parent declaration text is not established by path/hash membership alone.
   ok=False
  else:ok=field in values and r[field]==values[field]
  if not ok:reject['G_geometry_field:'+field]+=1;continue
  assert v==r[field];tadd(i,l,col,'G_GEOMETRY_RECOUNT',['G-recorded-geometry-recount','1.21.11',list(k),list(gp),i,field],{'B_geometry':[x[0],x[1]],'B_elements':[[e[0],e[1]] for e in es],'C_scope':[y[0],y[1]] if y else None},'BULK9_INSTANCE')
 print('G geometry',i,len(tr),flush=True)
# Original furniture research SQLite: exact compressed bytes and original database rows, not new extraction.
import tempfile
with tempfile.TemporaryDirectory(dir=root) as td:
 mpath=pathlib.Path(td)/'furniture.sqlite';mpath.write_bytes(decoded(192));m=sqlite3.connect(mpath.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
 tex={str(r[0]):tuple('' if x is None else str(x) for x in r) for r in m.execute('select id,resource_id,minecraft,source_id,texture_status,path,sha from texture')}
 counts={str(t):(int(n),int(z)) for t,n,z in m.execute('select texture_id,sum(face_count),sum(face_count=0) from model_slot where texture_id is not null group by texture_id')}
 H=idx([181],lambda r:r['texture_id']); chair=C.Counter(r['texture_id'] for r,_ in table(442)[1].values());pngs=idx([445],lambda r:r['texture_id']);raw(448);raw(190)
 def texok(r):
  tid=r['texture_id'];return tex.get(tid)==tuple(r[a] for a in ('texture_id','resource_id','minecraft','source_id','texture_status','path','source_sha'))
 for i in [181,444]:
  f,z=table(i)
  for _,l,col,field,p,v in pending(i):
   r=z[l][0];tid=r['texture_id'];x=one(H,tid)
   if not x or not texok(x[2]):reject['MOD_texture_scope']+=1;continue
   a=x[2];n,zero=counts.get(tid,(0,0));done=chair[tid];key=['mod-recorded-texture',list(tex[tid]),i,field];ev={'source_db':192,'handoff':[x[0],x[1]],'slot_counts':[n,zero]}
   if i==181:val={'face_instances':n,'non_face_slot_count':zero}.get(field)
   else:
    p0=one(pngs,tid)
    if not p0 or (r['resource_id'],r['minecraft'])!=(a['resource_id'],a['minecraft']) or p0[2]['resource_id']!=a['resource_id'] or p0[2]['computed_sha']!=a['source_sha'] or r['mcmeta_status']!=p0[2]['mcmeta_status'] or n<done:reject['MOD_queue_scope']+=1;continue
    val={'static_model_face_instances':n,'entry01_uv_measured':done,'entry01_uv_pending':n-done}.get(field);ev.update({'PNG':[p0[0],p0[1]],'chair_ledger':442})
   if val is None or r[field]!=str(val):reject['MOD_texture_field:'+field]+=1;continue
   assert v==r[field];tadd(i,l,col,'MOD_TEXTURE_COUNTS',key,ev,'BULK9_INSTANCE')
  print('mod counts',i,len(tr),flush=True)
 # Sample state option from exact F candidate and original state/option/model/provider IDs.
 opts={tuple(str(x) for x in r[:4]):tuple('' if x is None else str(x) for x in r[4:]) for r in m.execute("select s.source_id||'|'||s.state_id,o.rule_index,o.option_index,o.model_key,o.x,o.y,o.uvlock from option o join state s on s.id=o.state_id where o.model_key is not null")}
 mods={r[0]:tuple(r[1:]) for r in m.execute('select model_key,source_id,resource_id,sha from model')};geom=dict(m.execute('select model_key,provider_key from geometry')); st={(r[0],r[1]):r[2] for r in m.execute('select source_id,state_id,sha from state')}
 Q=idx([183],lambda r:(r['sample_id'],r['rule_index'],r['option_index'],r['model_key']));i=475;f,z=table(i)
 for _,l,col,field,p,v in pending(i):
  r=z[l][0];k=tuple(r[a] for a in ('case','rule_index','option_index','model_key'));x=one(Q,k)
  if not x:reject['MOD_sample_scope']+=1;continue
  a=x[2];mo=mods.get(r['model_key']);pr=mods.get(r['provider_key']);ss=st.get((a['mod'],a['state_id']));opt=opts.get((a['mod']+'|'+a['state_id'],a['rule_index'],a['option_index'],a['model_key']))
  if not (mo and pr and ss and opt and mo[2]==a['model_sha'] and pr[2]==a['provider_sha'] and geom.get(r['model_key'])==r['provider_key']==a['provider_key'] and ss==a['state_sha']):reject['MOD_sample_original']+=1;continue
  vals={'state_rotation_x':a['x'],'state_rotation_y':a['y'],'state_uvlock':a['uvlock']}
  if (str(opt[0]),str(opt[1]),'true' if opt[2]=='1' else 'false')!=(a['x'],a['y'],a['uvlock']) or field not in vals or r[field]!=vals[field]:reject['MOD_sample_field']+=1;continue
  assert v==r[field];tadd(i,l,col,'MOD_SAMPLE_OPTION',['mod-static-sample-option',a['mod'],a['state_id'],a['state_sha'],a['rule_index'],a['option_index'],r['model_key'],a['model_sha'],field],{'F_candidate':[x[0],x[1]],'original_db':192},'BULK9_RELATION')
 print('sample',len(tr),flush=True)
 # Prior-face mapping: independently verify historical ledger row, fixed DB face/slot/texture, and two retained SQLite projections.
 from fractions import Fraction
 def vec(s):return tuple(Fraction(q) for q in s.split('|'))
 hist=idx([186],lambda r:r['ledger_path']);hc=idx([273],lambda r:(r['leaf'],r['element_index'],r['face']));raw(487)
 modpins={r[0]:list(r[1:]) for r in m.execute('select id,version,minecraft,pin from source')}
 face_db={(r[0],str(r[1]),r[2]):r[3:] for r in m.execute('select provider_key,element_index,direction,slot,uv,uv_declared,uv_rotation from face')}
 slots={(r[0],r[1]):str(r[2]) for r in m.execute('select model_key,slot,texture_id from model_slot where texture_id is not null')}
 def sval(v):return '' if v is None else str(v)
 def oldtuple(r):return tuple(r[k] for k in ('ledger','row','finding','model_key','provider_key','element_index','direction','texture_id','uv','entry02_rgba_sha256'))
 prior_idx=idx([483],lambda r:(r['ledger'],r['row'])); prior_valid={}
 for l,(r,_) in table(483)[1].items():
  x=one(hist,r['ledger']);si=paths.get(r['ledger']);old=None
  if not x or si is None or x[2]['ledger_blob_sha']!=info[si][1] or x[2]['evidence_unit']!='FACE_RGBA':continue
  old=table(si)[1].get(str(int(r['row'])-1));md=x[2]['mod'];ns={'HC':'handcrafted','AF':'another_furniture'}.get(md);mo=mods.get(r['model_key']);pr=mods.get(r['provider_key']);fa=face_db.get((r['provider_key'],r['element_index'],r['direction']));tx=tex.get(r['texture_id'])
  if not(old and ns and mo and pr and fa and tx):continue
  a=old[0];src=a;hh=None
  if md=='HC':
   hh=one(hc,(a['leaf'],a['element_index'],a['face']));src=hh[2] if hh else {}
  leaf_sha=pick(src,'leaf_sha','original_leaf_sha');parent_sha=pick(src,'parent_sha','original_template_sha','parent_template_sha');texture_name=a['png_name'] if ':' in a['png_name'] else ns+':block/'+a['png_name'];uv=pick(src,'uv_raw','original_uv','source_uv')
  if md=='HC' and hh:uv='|'.join(src[k] for k in ('uv_u1','uv_v1','uv_u2','uv_v2'))
  if not(mo[0]==md and mo[1]==ns+':block/'+a['leaf'] and mo[2]==leaf_sha and pr[2]==parent_sha and geom.get(r['model_key'])==r['provider_key'] and a['element_index']==r['element_index'] and a['face']==r['direction'] and slots.get((r['model_key'],fa[0]))==r['texture_id'] and tx[1]==texture_name and tx[6]==a['png_sha'] and int(a['face_uv_rotation'])==fa[3]):continue
  try:ok=vec(r['uv'])==vec(fa[1]) and (not uv or vec(r['uv'])==vec(uv))
  except (ValueError,ZeroDivisionError):ok=False
  if not ok or r['finding'] not in ('BOTH_ZERO_UV_NO_PIXELS','MATCHED_PRIOR_FACE_SOURCE_AND_RECT'):continue
  # This identifies source face/UV only; it does not claim independent pixel measurement.
  prior_valid[(r['ledger'],r['row'])]=(l,r,si,str(int(r['row'])-1),hh,mo,pr,tx,modpins[md])
 copies={}
 for si in (435,488):
  pth=pathlib.Path(td)/f'prior{si}.sqlite';pth.write_bytes(decoded(si));mc=sqlite3.connect(pth.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
  copies[si]={ (r[0],sval(r[1])):tuple(sval(v) for v in r) for r in mc.execute('select ledger_path,ledger_row,finding,model_key,provider_key,element_index,direction,texture_id,uv,entry02_rgba_sha256 from prior_face')};mc.close()
 for i in (483,435,488):
  if i!=483:
   section='table:prior_face';fields=json.loads(b.execute('select fields from extraction_section where source_id=? and section=?',(i,section)).fetchone()[0]);zr={}
   for loc,payload in b.execute('select locator,payload from source_record where source_id=? and section=?',(i,section)):
    vv=tuple(sval(q[1]) for q in json.loads(payload));r=dict(zip(fields,vv));assert copies[i][(r['ledger_path'],r['ledger_row'])]==vv;zr[loc]=r
  else:section='table';zr={loc:r for loc,(r,_) in table(i)[1].items()}
  for sec,l,col,field,p,v in pending(i):
   if sec!=section:reject['MOD_prior_other_section_deferred']+=1;continue
   r=zr[l];k=(r.get('ledger',r.get('ledger_path')),r.get('row',r.get('ledger_row')));x=prior_valid.get(k)
   if not x:reject['MOD_prior_face_scope']+=1;continue
   cl,cr,si,ol,hh,mo,pr,tx,mpin=x;expected=oldtuple(cr)
   if copies[435].get(k)!=expected or copies[488].get(k)!=expected or field not in ('direction','uv') or v!=cr[field]:reject['MOD_prior_copy_field']+=1;continue
   key=['mod-prior-face-link',mpin,list(mo),list(pr),cr['element_index'],cr['direction'],list(tx),cr['ledger'],cr['row'],field]
   ev={'historic_ledger':[si,ol],'recorded_link':[483,cl],'original_mod_db':192,'matching_db_copies':[435,488],'no_new_pixel_read':True}
   if hh:ev['HC_original_face']=[hh[0],hh[1]]
   tr.append((i,sec,l,col,'MOD_PRIOR_FACE',js(key),'BULK9_INSTANCE',js(ev)));stats[i,'MOD_PRIOR_FACE']+=1
  print('prior faces',i,len(tr),'valid',len(prior_valid),flush=True)
 m.close()
assert len(set(x[:4] for x in jr))==len(jr) and len(set(x[:4] for x in tr))==len(tr)
contracts={'D_C_TEXTURE':'Pinned C model/slot ledger exact field correspondence; recorded D no-new-decode marker.', 'F_D_STATE':'Pinned D static state option and exact explicit value or recorded format absence.', 'G_GEOMETRY_RECOUNT':'Pinned B effective geometry and C scope count correspondence; no fresh extraction.', 'MOD_TEXTURE_COUNTS':'Exact original furniture SQLite texture/model_slot counts plus existing chair and PNG ledgers.', 'MOD_SAMPLE_OPTION':'Exact F sample and original furniture SQLite static state/model option.','MOD_PRIOR_FACE':'Historical ledger row, fixed model/provider/texture/face/UV and exact prior-face link SQLite copies; no new pixel measurement.'}
db=out/'minecraft_research_master.sqlite';assert not db.exists();shutil.copyfile(base,db);c=sqlite3.connect(db);c.execute('pragma foreign_keys=on');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3bo_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bo_tabular(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,contract TEXT NOT NULL REFERENCES org3bo_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE TABLE org3bo_json(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,contract TEXT NOT NULL REFERENCES org3bo_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,pointer),FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json) WITHOUT ROWID;
CREATE VIEW org3bo_provisional AS SELECT p.*,coalesce(t.status,j.status,p.bulk8_status) bulk9_status,coalesce(t.contract,j.contract,p.bulk8_contract) bulk9_contract,coalesce(t.subject_key,j.subject_key,p.bulk8_subject_key) bulk9_subject_key FROM org3bn_provisional p LEFT JOIN org3bo_tabular t USING(source_id,section,locator,column_index) LEFT JOIN org3bo_json j ON (j.source_id,j.section,j.locator,j.pointer)=(p.source_id,p.section,p.locator,p.pointer);
CREATE VIEW org3bo_pending AS SELECT * FROM org3bo_provisional WHERE bulk9_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE','BULK4_RELATION','BULK5_RELATION','BULK5_VALUE','BULK5_INSTANCE','BULK6_RELATION','BULK6_VALUE','BULK6_INSTANCE','BULK7_RELATION','BULK7_VALUE','BULK7_INSTANCE','BULK8_RELATION','BULK8_VALUE','BULK8_INSTANCE','BULK9_RELATION','BULK9_VALUE','BULK9_INSTANCE');''')
c.executemany('insert into org3bo_contract values(?,?)',contracts.items());c.executemany('insert into org3bo_tabular values(?,?,?,?,?,?,?,?)',tr);c.executemany('insert into org3bo_json values(?,?,?,?,?,?,?,?)',jr);c.commit();c.close();b.close();n=len(jr)+len(tr)
a=dict(baseline_commit='699de6a90986c00884558e47e364775e80487755',baseline_sha256=BASE,database_sha256=sha(db),database_bytes=db.stat().st_size,new_positions=n,new_by_source=[(s,info[s][0],co,n) for (s,co),n in sorted(stats.items())],reviewed_pending=reviewed,rejections=dict(reject),source_body_git_blob_checks=checked,previous_positions=3085488,exact_total_positions=3085488+n,remaining_positions=730059-n,status='PARTIAL_3B_BULK9',limitations=['Identity/recorded context only; no new extraction, PNG decode, renderer or semantic merge.','Unmatched fields remain pending.','Original research and official encyclopedia untouched.']);(out/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print('DONE',n,a['database_sha256'],flush=True)
