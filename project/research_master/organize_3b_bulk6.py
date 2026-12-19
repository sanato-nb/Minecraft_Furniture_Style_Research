"""Append-only potted model applications and door source projections, no new extraction."""
import sqlite3,json,hashlib,collections,pathlib,sys,shutil,gzip,math
root=pathlib.Path(sys.argv[1]);base=root/'baseline.sqlite';out=root/'result';out.mkdir(exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
BASE='ffd03b4aa82f293802cff6c6e98bdb2198fbd57dce3529c5a96249564ac4668b';assert sha(base)==BASE
b=sqlite3.connect(base.resolve().as_uri()+'?mode=ro',uri=True);b.execute('pragma cache_size=-65536')
info={s:(p,h,g) for s,p,h,g in b.execute('select id,path,git_blob,stage from source')};checked={};cache={}
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def raw(s):
 co,body=b.execute('select codec,body from source_body where source_id=?',(s,)).fetchone();data=gzip.decompress(body) if co=='gzip' else body
 assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==info[s][1],s;checked[s]=info[s][:2];return data
def table(s):
 if s not in cache:
  raw(s);f=json.loads(b.execute("select fields from extraction_section where source_id=? and section='table'",(s,)).fetchone()[0]);assert len(f)==len(set(f));z={}
  for l,p,m in b.execute("select r.locator,r.payload,t.roles from source_record r join extraction_tabular t using(source_id,section,locator) where r.source_id=? and r.section='table'",(s,)):
   v=json.loads(p);assert len(f)==len(v)==len(m);z[l]=(dict(zip(f,v)),m)
  cache[s]=f,z
 return cache[s]
def idx(s,key):
 d=collections.defaultdict(list)
 for l,(r,_) in table(s)[1].items():d[key(r)].append((l,r))
 return d
def one(d,k):
 z=d.get(k,[]);return z[0] if len(z)==1 else (None,None)
def truth(x):return str(bool(x)).lower()
P='1.21.11/assets/minecraft/';assets={p:h for p,h in b.execute("select a.path,a.blob from org3b_vanilla_asset a join org3bf_vanilla_tree t on t.asset_id=a.id where t.status='EXACT_REPOSITORY_BLOB'")}
def mod(n):return P+'models/block/'+n+'.json'
def png(n):return P+'textures/block/'+n+'.png'
def state(n):return P+'blockstates/'+n+'.json'
def pin(p,h):return assets.get(p)==h and h is not None
rows=[];seen=set();stats=collections.Counter();reject=collections.Counter();pending={}
def add(s,l,names,co,key,ev,st='BULK6_RELATION'):
 f,z=table(s);r,m=z[l]
 for n in names.split():
  i=f.index(n);q=(s,'table',l,i)
  if m[i] not in 'VCRK':continue
  assert q not in seen;seen.add(q);rows.append((*q,co,js(key),st,js(ev)));stats[s,co]+=1
# Potted: compare full model and recorded parent JSON, not PNG sampling.
raw(2498);leafs={r['source_path']:r for r in json.loads(raw(2486))['records']};parents={r['source_path']:r for r in json.loads(raw(2487))};assert len(leafs)==37 and len(parents)==4
ls=idx(2484,lambda r:r['source_path']);keys=set()
for l,(r,_) in table(2485)[1].items():
 lp,gp=r['leaf_source_path'],r['geometry_source_path'];lh,gh=r['leaf_git_sha'],r['geometry_source_git_sha'];leaf=leafs.get(lp);sl,s=one(ls,lp)
 if not leaf or not s or not pin(lp,lh) or not pin(gp,gh) or leaf['source_sha']!=lh or s['source_sha']!=lh:reject['potted_pin']+=1;continue
 orig=leaf['full_source_JSON'];inh='elements' not in orig
 if inh:
  par=parents.get(gp)
  if not par or par['source_sha']!=gh or orig['parent'].split(':')[-1]!='block/'+par['name'] or s['parent_source_path']!=gp or s['parent_source_sha']!=gh:reject['potted_parent']+=1;continue
  elems=par['elements'];slots=dict(par['textures'],**orig.get('textures',{}))
 else:
  if lp!=gp or lh!=gh:reject['potted_self']+=1;continue
  elems=orig['elements'];slots=orig.get('textures',{})
 i=int(r['element_index']);side=r['original_face_side'];e=elems[i];f=e['faces'][side];tex=f['texture'];resolved=tex;chain=[]
 while resolved.startswith('#') and resolved not in chain:
  chain.append(resolved);resolved=slots.get(resolved[1:],resolved)
 if (r['inherited_geometry']!=truth(inh) or json.loads(r['element_from'])!=e['from'] or json.loads(r['element_to'])!=e['to'] or json.loads(r['element_rotation_source'])!=e.get('rotation') or r['uv_source_type']!=('explicit_from_original_geometry_JSON' if 'uv' in f else 'implicit_missing_uv_key') or json.loads(r['source_uv_json'])!=f.get('uv') or tex!=r['source_texture_ref'] or resolved!=r['resolved_texture_ref_from_source_slots'] or resolved.startswith('#') or r['texture_resolution_status']!='resolved_source_slot_only' or r['source_tintindex_present']!=truth('tintindex' in f) or r['source_tintindex']!=str(f.get('tintindex','')) or r['source_cullface_present']!=truth('cullface' in f) or r['source_cullface']!=f.get('cullface','') or r['source_png_RGBA_checked']!='false' or r['face_declaration_provenance']!=('parent_template_source' if inh else 'leaf_self_geometry_source')):reject['potted_record']+=1;continue
 k=(lp,i,side);assert k not in keys;keys.add(k)
 geom=['vanilla-declared-element','1.21.11',gp,gh,i];face=['vanilla-declared-face',geom,side];ap=['vanilla-applied-face','1.21.11',lp,lh,face];ev={'leaf_json':2486,'provider_json':2487 if inh else 2486,'source_slots':[2484,sl],'report':2498}
 add(2485,l,'element_from element_to element_rotation_source','POTTED_ELEMENT',geom,ev,'BULK6_VALUE')
 add(2485,l,'uv_source_type source_uv_json source_texture_ref source_tintindex_present source_tintindex source_cullface_present source_cullface','POTTED_FACE',face,ev,'BULK6_VALUE')
 add(2485,l,'inherited_geometry','POTTED_APPLICATION',ap,ev)
 add(2485,l,'resolved_texture_ref_from_source_slots','POTTED_SLOT',['vanilla-source-slot-binding',ap,chain,resolved,'source reference only; PNG not measured'],ev)
print('POTTED',len(keys),len(seen),dict(reject),flush=True)
# Door face facts from prior cleanup catalog and verified state facts. Exact conditions, no inference from matching hashes.
# Restrict reads to known model/state paths using a single catalog scan.
facts=collections.defaultdict(dict);ids=collections.defaultdict(dict)
for id,p,h,q,m,v in b.execute("select id,asset,asset_blob,conditions,metric,value from cleanup_value where asset like '%/door_%' or asset like '%_door_%' or asset like '%_door.json'"):
 k=(p,h,js(json.loads(q)));v=json.loads(v)
 if m in facts[k] and facts[k][m]!=v:raise ValueError((k,m))
 facts[k][m]=v;ids[k][m]=id
# Lookup by explicit provider or state condition.
def lookup(p,h,q):
 k=(p,h,js(q));return facts[k],ids[k]
def door_face(r):
 w,leaf,tpl,side=r['wood'],r['leaf'],r['template'],r['face'];lp,gp=mod(leaf),mod(tpl);lh,gh=r['leaf_sha'],r['template_sha'];pp=r['PNG_source'];ph=r['PNG_sha'];slot=r['slot']
 if not all(pin(p,h) for p,h in [(lp,lh),(gp,gh),(pp,ph)]):return None
 q=[gp,gh,0,side];f,fi=lookup(gp,gh,q);af,afi=lookup(lp,lh,q);m,mi=lookup(lp,lh,[]);g,gi=lookup(lp,lh,[gp,gh]);uv=list(map(int,r['UV'].split('|')))
 if m.get('parent','').split(':')[-1]!='block/'+tpl or g.get('provider_path')!=gp or g.get('provider_git_blob')!=gh or f.get('uv')!=uv or af.get('uv')!=uv or f.get('texture')!='#'+slot or m.get('declared_textures',{}).get(slot,'').split(':')[-1]!='block/'+w+'_door_'+slot or pp!=png(w+'_door_'+slot) or f.get('rotation',0)!=int(r['UV_rotation']) or f.get('cullface','')!=r['cullface'] or r['ingame_verified']!='false':return None
 width,height=abs(uv[2]-uv[0]),abs(uv[3]-uv[1]);n=int(r['source_texel_uses']);a,z,o=map(int,[r['alpha0'],r['alpha_partial'],r['alpha255']]);
 if (width,height)!=(int(r['width']),int(r['height'])) or n!=width*height or a+z+o!=n or min(a,z,o)<0 or r['reverse_U']!=truth(uv[0]>uv[2]) or r['reverse_V']!=truth(uv[1]>uv[3]):return None
 return ['door-source-face','1.21.11',[lp,lh],[gp,gh],0,side,[pp,ph],uv,int(r['UV_rotation'])],{'declared_face':fi,'applied_face':afi,'leaf':mi,'provider':gi}
raw(1233);raw(1234);faceidx={};
for l,(r,_) in table(1228)[1].items():
 a=door_face(r)
 if not a:reject['door_face']+=1;continue
 k=(r['wood'],r['kind'],r['face']);assert k not in faceidx;faceidx[k]=(l,r,*a)
 # use original per-model face measurement as an instance, not new pixels
 sk,ev=a;ev=dict(ev,source_face=[1228,l],method=1234)
 add(1228,l,'face slot UV UV_rotation reverse_U reverse_V cullface width height','DOOR_FACE',sk,ev)
 add(1228,l,'source_texel_uses alpha0 alpha_partial alpha255 mean_visible_R mean_visible_G mean_visible_B','DOOR_SAMPLE',['R011-recorded-face-sample',sk,info[1228][:2],l],ev,'BULK6_INSTANCE')
print('DOOR FACES',len(faceidx),len(seen),dict(reject),flush=True)
# State option catalog: decode variant key, preserve explicit y=0 default.
statekeys={}
for (p,h,q),v in facts.items():
 if not p.startswith(P+'blockstates/') or not p.endswith('_door.json'):continue
 q=json.loads(q)
 if len(q)==4 and q[0]=='variant' and q[-1]==0:statekeys[p,h,json.loads(q[1])]=(q,v,ids[p,h,js(q)])
def rot(side,y):
 if side in ('up','down',''):return side
 seq=['north','west','south','east'];return seq[(seq.index(side)+y//90)%4]
for l,(r,_) in table(1230)[1].items():
 w,k,side=r['wood'],r['source_model'],r['local_face'];a=faceidx.get((w,k,side));sp=state(w+'_door');sh=r['source_blockstate_sha'];s=statekeys.get((sp,sh,r['key']));y=int(r['rotation_y'])
 if not a or not s or not pin(sp,sh):reject['door_projection_scope']+=1;continue
 fl,f,sk,ev=a;q,v,si=s;condition=dict(x.split('=') for x in r['key'].split(','))
 if any(condition[z]!=r[z] for z in ('half','hinge','open','facing')) or v.get('model_ref')!='minecraft:block/'+f['leaf'] or v.get('y',0)!=y or y not in (0,90,180,270) or v.get('x',0)!=0 or r['leaf_sha']!=f['leaf_sha'] or r['template_sha']!=f['template_sha'] or r['PNG_sha']!=f['PNG_sha'] or r['world_normal']!=rot(side,y) or r['world_cullface']!=rot(f['cullface'],y) or any(r[x]!=f[z] for x,z in [('UV','UV'),('UV_rotation','UV_rotation'),('texels','source_texel_uses'),('alpha0','alpha0'),('alpha_partial','alpha_partial')]) or r['ingame_verified']!='false':reject['door_projection_record']+=1;continue
 key=['R011-static-state-face-projection',[sp,sh,q],sk,y,'right-hand source projection; not runtime'];ev=dict(ev,source_face=[1228,fl],state_option=si,method=1234)
 add(1230,l,'local_face world_normal world_cullface UV UV_rotation','DOOR_PROJECTION',key,ev)
 add(1230,l,'texels alpha0 alpha_partial','DOOR_PROJECTED_SAMPLE',['R011-reused-face-sample',key,info[1228][:2],fl],ev,'BULK6_INSTANCE')
print('PROJECTION',len(seen),dict(reject),flush=True)
# R008 seam pixel pair: independent R007 original edge records, pinned per-model UV from R011.
raw(1207);raw(1208);raw(1199);pix=idx(1197,lambda r:(r['wood'],r['x']));seams=idx(1196,lambda r:r['wood']);
for l,(r,_) in table(1205)[1].items():
 w,side=r['wood'],r['side'];suffix=r['hinge']+('_open' if r['open']=='true' else '');a=faceidx.get((w,'top_'+suffix,side));z=faceidx.get((w,'bottom_'+suffix,side));sl,s=one(seams,w)
 if not a or not z or not s:reject['door_seam_scope']+=1;continue
 al,ar,ak,ae=a;zl,zr,zk,ze=z;u,v,u2,v2=map(int,ar['UV'].split('|'));x=int(r['panel_column']);tx=math.floor(u+(u2-u)*(x+.5)/16);u,v,u2,v2=map(int,zr['UV'].split('|'));bx=math.floor(u+(u2-u)*(x+.5)/16);pl,p=one(pix,(w,str(tx)));bl,bb=one(pix,(w,str(bx)))
 if not p or not bb or not 0<=x<16 or r['upper_png_x']!=str(tx) or r['lower_png_x']!=str(bx) or r['upper_y']!=s['upper_y'] or r['lower_y']!=s['lower_y'] or ar['PNG_sha']!=s['upper_git_blob'] or zr['PNG_sha']!=s['lower_git_blob'] or r['upper_rgba']!=p['top_y15_RGBA'] or r['lower_rgba']!=bb['bottom_y0_RGBA'] or r['uv_top']!=ar['UV'] or r['uv_bottom']!=zr['UV'] or r['source_template_upper']!=ar['template'] or r['source_template_lower']!=zr['template'] or r['alpha_mismatch']!=truth(r['upper_rgba'].split('|')[-1]!=r['lower_rgba'].split('|')[-1]) or r['equal_rgba']!=truth(r['upper_rgba']==r['lower_rgba']):reject['door_seam_record']+=1;continue
 key=['R008-source-edge-pair',ak,zk,x,tx,bx,int(r['upper_y']),int(r['lower_y']),'R007 recorded source pixels, no new decoding'];ev={'upper_face':[1228,al],'lower_face':[1228,zl],'upper_pixel':[1197,pl],'lower_pixel':[1197,bl],'png_pair':[1196,sl],'method':1208}
 add(1205,l,'panel_column upper_png_x lower_png_x upper_y lower_y upper_rgba lower_rgba alpha_mismatch equal_rgba uv_top uv_bottom','DOOR_EDGE_PAIR',key,ev)
print('SEAM',len(seen),dict(reject),flush=True)
# Filter against exact prior pending addresses, preserving every old address.
by=collections.defaultdict(set)
for s,t,l,i,*_ in rows:by[s].add((t,l,i))
allowed={}
for s,z in by.items():
 old={(t,l,i) for t,l,i in b.execute('select section,locator,column_index from org3bk_pending where source_id=?',(s,))};allowed[s]=old;print('PENDING',s,len(z&old),len(z-old),flush=True)
rows=[r for r in rows if tuple(r[1:4]) in allowed[r[0]]];stats=collections.Counter((r[0],r[4]) for r in rows);assert rows
# Append only.
db=out/'minecraft_research_master.sqlite';assert not db.exists();shutil.copyfile(base,db);c=sqlite3.connect(db);c.execute('pragma foreign_keys=on');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3bl_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bl_tabular(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,contract TEXT NOT NULL REFERENCES org3bl_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE VIEW org3bl_provisional AS SELECT p.*,coalesce(t.status,p.bulk5_status) bulk6_status,coalesce(t.contract,p.bulk5_contract) bulk6_contract,coalesce(t.subject_key,p.bulk5_subject_key) bulk6_subject_key FROM org3bk_provisional p LEFT JOIN org3bl_tabular t USING(source_id,section,locator,column_index);
CREATE VIEW org3bl_pending AS SELECT * FROM org3bl_provisional WHERE bulk6_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE','BULK4_RELATION','BULK5_RELATION','BULK5_VALUE','BULK5_INSTANCE','BULK6_RELATION','BULK6_VALUE','BULK6_INSTANCE');''')
contracts={'POTTED_ELEMENT':'Pinned recorded original geometry JSON element.','POTTED_FACE':'Pinned original JSON declared face, explicit versus implicit UV.','POTTED_APPLICATION':'Leaf/provider application from recorded source JSON.','POTTED_SLOT':'Resolved original slot reference only; not PNG readback.','DOOR_FACE':'Pinned leaf/provider face, UV, slot and PNG path compared with existing cleanup facts and R011 ledger.','DOOR_SAMPLE':'R011 recorded full face sample, not freshly decoded.','DOOR_PROJECTION':'Pinned state option and source face, right-hand projection, not runtime.','DOOR_PROJECTED_SAMPLE':'Repeated R011 source face sample in a state projection.','DOOR_EDGE_PAIR':'R008 UV-mapped edge pair, exact R007 recorded RGBA and PNG identities.'}
c.executemany('insert into org3bl_contract values(?,?)',contracts.items());c.executemany('insert into org3bl_tabular values(?,?,?,?,?,?,?,?)',rows);assert not c.execute('pragma foreign_key_check(org3bl_tabular)').fetchall();c.commit();c.close();b.close()
a=dict(baseline_sha256=BASE,baseline_commit='1c530fd230302721ae57683028456568e66ac50c',database_sha256=sha(db),database_bytes=db.stat().st_size,new_positions=len(rows),new_by_source=[(s,info[s][0],co,n) for (s,co),n in sorted(stats.items())],rejections=dict(reject),source_body_git_blob_checks=checked,previous_positions=2909162,exact_total_positions=2909162+len(rows),remaining_positions=906385-len(rows),status='PARTIAL_3B_BULK6',limitations=['Recorded source and prior catalog checks only, no new JAR, PNG decoding or runtime verification.','Potted texture links identify source references, not sampled PNGs.','No new extraction, semantic merge or encyclopedia updates.']);(out/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print('DONE',len(rows),a['database_sha256'],flush=True)
