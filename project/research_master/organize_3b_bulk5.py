"""Append scoped v23 face bindings, C part observations and UV exception support; no extraction or fact merges."""
import sqlite3,json,hashlib,collections,pathlib,sys,shutil,gzip,ast
from decimal import Decimal as D
from fractions import Fraction as F
root=pathlib.Path(sys.argv[1]);base=root/'baseline.sqlite';out=root/'result';out.mkdir(exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)=='d19e07aeef3ea9fb0f1ef56375194413f576d54000c094389c8e1758e9b81bf4'
b=sqlite3.connect(base.resolve().as_uri()+'?mode=ro',uri=True);b.execute('pragma cache_size=-65536')
info={s:(p,h,g) for s,p,h,g in b.execute('select id,path,git_blob,stage from source')};checked={};cache={}
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def raw(s):
 co,body=b.execute('select codec,body from source_body where source_id=?',(s,)).fetchone();data=gzip.decompress(body) if co=='gzip' else body
 assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==info[s][1],s
 checked[s]=info[s][:2];return data
def table(s):
 if s not in cache:
  raw(s);f=json.loads(b.execute("select fields from extraction_section where source_id=? and section='table'",(s,)).fetchone()[0]);assert len(f)==len(set(f));rows={}
  for l,p,m in b.execute("select r.locator,r.payload,t.roles from source_record r join extraction_tabular t using(source_id,section,locator) where r.source_id=? and r.section='table'",(s,)):
   v=json.loads(p);assert len(v)==len(f)==len(m);rows[l]=(dict(zip(f,v)),m)
  cache[s]=f,rows
 return cache[s]
def index(s,key):
 z=collections.defaultdict(list)
 for l,(r,_) in table(s)[1].items():z[key(r)].append((l,r))
 return z
def one(z,k):
 a=z.get(k,[]);return a[0] if len(a)==1 else (None,None)
def nums(t):return list(map(D,t.split('|')))
rows=[];seen=set();stats=collections.Counter();reject=collections.Counter();pending={}
def add(s,l,names,co,key,ev,st='BULK5_RELATION'):
 f,rr=table(s);r,mask=rr[l]
 for name in names.split():
  i=f.index(name)
  if mask[i] not in 'VCRK':continue
  q=(s,'table',l,i);assert q not in seen,q;seen.add(q);rows.append((*q,co,js(key),st,js(ev)));stats[s,co]+=1
# pinned AF v23: recorded binding and exact known raster proof, not new PNG decode.
PIN='57eb624cbb7f408d43398c7434b0d38d312cb55d';afscope=['AF',PIN,'1.21.1','4.0.3'];report=raw(382).decode();audit=json.loads(raw(411));assert audit['source_pin']==PIN and audit['source_face_instances']==1127 and audit['source_mod_png_faces']==1119 and '1,127' in report
models=index(149,lambda r:(r['model_id'],r['source_hash']));modelkeys=index(149,lambda r:r['model_key']);faces=index(144,lambda r:(r['source_key'],r['element_index'],r['direction']));chains=index(145,lambda r:r['model_key']);applies=index(383,lambda r:(r['blockstate'],r['apply_model']));states=index(384,lambda r:r['blockstate']);manifest=index(387,lambda r:(r['texture'],r['git_sha']));fpng=index(181,lambda r:(r['resource_id'],r['source_sha'],r['minecraft'],r['source_id']));assets={(p,h,rel) for k,rel,p,h,st in b.execute('select * from org3bf_assets')};afrel=js(['mod-source',js(afscope)])
leafs={}
for s in range(395,401):
 for l,(r,_) in table(s)[1].items():
  k=r['model_ref'];assert k not in leafs;leafs[k]=(s,l,r)
assert len(leafs)==51
samples=index(388,lambda r:(r['leaf'],r['element_index'],r['face']));proof=collections.defaultdict(dict)
for l,co,key,cols in b.execute('select locator,contract,subject_key,columns_json from org3bh_tabular where source_id=388'):
 proof[l][co]=(json.loads(key),json.loads(cols))
for l,(r,_) in table(408)[1].items():
 ml,m=one(models,(r['leaf_ref'],r['source_leaf_sha']));pl,p=one(models,('another_furniture:block/template/'+r['parent_template'],r['parent_template_sha']));ol=leafs.get(r['leaf_ref']);
 if not m or not p or not ol or m['geometry_source_key']!=p['model_key'] or any((z['path'],z['source_hash'],afrel) not in assets for z in (m,p)):reject['v23_model_pin']+=1;continue
 os,orr,orig=ol;cl,ch=one(chains,m['model_key']);dl,d=one(faces,(p['model_key'],r['element_index'],r['face']));
 if not ch or not d or d['uv_declared']!='1' or d['texture_slot']!=r['source_raw_slot'] or nums(d['uv'])!=nums(r['original_uv']) or d['uv_rotation']!=r['face_uv_rotation']:reject['v23_face']+=1;continue
 chain=[one(modelkeys,k)[1] for k in ch['chain_keys'].split('|')];chain=chain[:int(r['inheritance_levels'])+1]
 if any(z is None for z in chain) or [z['model_id'] for z in chain][::-1]!=r['inheritance_chain'].split(' > ') or chain[-1]['model_key']!=p['model_key'] or ch['declared_parent']!=orig['parent'] or orig['original_author_commit']!=PIN or orig['original_author_model_git_sha']!=m['source_hash'] or orig['source_path']!=m['path'] or orig['blockstate']!=r['blockstate']:reject['v23_chain']+=1;continue
 u,v,u2,v2=nums(r['original_uv']);sl,s=one(samples,(r['leaf'],r['element_index'],r['face']));al,st=one(states,r['blockstate']);ap=applies.get((r['blockstate'],r['leaf_ref']),[])
 if not st or st['source_commit']!=PIN or not ap or any(z['source_sha']!=st['source_sha'] for _,z in ap) or int(r['uv_reversed'])!=int(u>u2 or v>v2) or int(r['uv_zero_area'])!=int(u==u2 or v==v2):reject['v23_state_uv']+=1;continue
 # Require the prior source-rectangle proof for mod PNG; no dirt promotion.
 if r['namespace']!='another_furniture' or not s:reject['v23_vanilla_dependency']+=1;continue
 q=proof[sl].get('MOD_DECLARED_FACE');px=proof[sl].get('MOD_FACE_RASTER')
 if not q or not px or q[0][1][:2]!=[m['path'],m['source_hash']] or q[0][2][:2]!=[p['path'],p['source_hash']] or q[0][3:]!=[int(r['element_index']),r['face']] or px[0][1]!=q[0] or s['png_name']!=r['resolved_texture'] or s['source_uv']!=r['original_uv'] or s['raw_slot']!=r['source_raw_slot'] or s['parent_sha']!=p['source_hash'] or s['leaf_sha']!=m['source_hash']:reject['v23_prior_proof']+=1;continue
 slot_chain=r['raw_slot_chain'].split(' > ');overrides=json.loads(orig['texture_slot_overrides']);is_override=r['source_raw_slot'].lstrip('#') in overrides
 if slot_chain[0]!=r['source_raw_slot'] or slot_chain[-1]!=r['resolved_texture'] or r['texture_slot_origin']!=('leaf_override' if is_override else 'inherited_or_template') or (is_override and overrides[r['source_raw_slot'].lstrip('#')]!=slot_chain[1]):reject['v23_slot']+=1;continue
 tl,t=one(manifest,(s['png_name'],s['png_sha']));ql,qr=one(fpng,(s['png_name'],s['png_sha'],'1.21.1','AF'))
 if not t or not qr or t['original_author_commit']!=PIN or qr['texture_status']!='PINNED_MOD_PNG' or px[0][2][:2]!=[qr['path'],qr['source_sha']]:reject['v23_png']+=1;continue
 ev={'model':[149,ml],'provider':[149,pl],'face':[144,dl],'chain':[145,cl],'leaf':[os,orr],'state':[384,al],'sample':[388,sl],'png':[387,tl],'F':[181,ql]}
 add(408,l,'inheritance_chain inheritance_levels face source_raw_slot original_uv uv_reversed uv_zero_area face_uv_rotation','AF23_FACE',q[0],ev)
 add(408,l,'raw_slot_chain resolved_texture texture_slot_origin','AF23_BINDING',['AF23-recorded-slot-resolution',q[0],r['inheritance_chain'],r['raw_slot_chain'],qr['path'],qr['source_sha'],r['texture_slot_origin']],ev)
print('AF23',len(seen),dict(reject),flush=True)
# C PARTS: exact existing element key and recheck classification arithmetic + manual role table.
code=raw(147).decode();raw(136);chairs=next(ast.literal_eval(x.value) for x in ast.parse(code).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CHAIRS' for t in x.targets));elements=index(150,lambda r:(r['source_key'],r['element_index']));facegroups=index(144,lambda r:(r['source_key'],r['element_index']));eproof={l:json.loads(key) for l,key in b.execute("select locator,subject_key from org3bg_tabular where source_id=150 and contract='C_ELEMENT'")}
for l,(r,_) in table(146)[1].items():
 el,e=one(elements,(r['source_key'],r['element_index']));ml,m=one(modelkeys,r['source_key']);key=eproof.get(el)
 if not m or not e or not key or key[0]!='mod-element' or key[1][:2]!=[m['path'],m['source_hash']] or key[-1]!=int(r['element_index']):reject['parts_pin']+=1;continue
 a,z=nums(e['source_from']),nums(e['source_to']);dims=[abs(i-j) for i,j in zip(a,z)];o=sorted(dims);ty=('PLANE' if o[1] else 'DEGENERATE') if not o[0] else 'SLAB' if o[0]*4<=o[1] else 'ELONGATED' if o[1]*2<=o[2] else 'SOLID'
 ff=facegroups[(r['source_key'],r['element_index'])];slots='|'.join(sorted({t['texture_slot'] for _,t in ff}));center=[(i+j)/2 for i,j in zip(a,z)]
 # Values use the prior source writer's precision; exact decimal equality for supported rows.
 if ty!=r['geometry_type'] or dims!=nums(r['size']) or center!=nums(r['center']) or slots!=r['texture_slots'] or len(ff)!=int(e['face_count']):reject['parts_geometry']+=1;continue
 roles={i:role for role,inds in zip(('LEG_OR_LOWER_POST','SEAT_LAYER','BACKREST_ASSEMBLY','LOWER_FRAME'),chairs.get((m['mod'],m['model_id']),[])) for i in inds};part=roles.get(int(r['element_index']),'UNDETERMINED');basis='GEOMETRY_AND_FACE_SLOTS' if int(r['element_index']) in roles else 'GEOMETRY_ONLY'
 if part!=r['candidate_part'] or basis!=r['evidence']:reject['parts_candidate']+=1;continue
 ev={'element':[150,el],'model':[149,ml],'faces':[[144,k] for k,_ in ff],'method':147}
 add(146,l,'geometry_type texture_slots size center','C_PART_GEOMETRY',key,ev,'BULK5_VALUE')
 add(146,l,'candidate_part','C_PART_CANDIDATE',['C-recorded-part-candidate',key,info[147][:2],basis,'candidate only; UNDETERMINED is not a classified part'],ev,'BULK5_INSTANCE')
print('PARTS',len(seen),dict(reject),flush=True)
# UV support: cross-check earlier exception group and pinned PNG metrics + independently recompute UV support.
raw(419);raw(424);raw(425);raw(467);aud=json.loads(raw(417));summary=json.loads(raw(421));assert aud['status']=='PASS' and aud['verified_frame_rows']==1306 and summary['uv_support_frame_rows']==1306
queue=index(181,lambda r:r['texture_id']);first=index(445,lambda r:r['texture_id']);anim=index(449,lambda r:r['texture_id']);exceptions=index(454,lambda r:(r['texture_id'],r['uv'],r['reason']));frames=set()
def axis(lo,hi,n):
 lo,hi=sorted((lo,hi));a,b=max(lo,F(0)),min(hi,F(16))
 if a>b:return None
 if a==b:
  cells=[i for i in range(n) if F(i*16,n)<=a<=F((i+1)*16,n)];edge='EDGE_CONTACT' if hi!=lo else 'SPRITE_EDGE' if a in (0,16) else 'TEXEL_EDGE' if (a*n/16).denominator==1 else 'INTERIOR';return cells,F(0) if hi!=lo else F(1),edge
 return [i for i in range(n) if max(F(i*16,n),a)<min(F((i+1)*16,n),b)],(b-a)/(hi-lo),'SPAN'
for l,(r,_) in table(423)[1].items():
 ql,q=one(queue,r['texture_id']);fl,p=one(first,r['texture_id']);xl,x=one(exceptions,(r['texture_id'],r['uv'],r['original_status']));al,a=one(anim,r['texture_id'])
 if not q or not p or not x or q['resource_id']!=p['resource_id'] or q['resource_id']!=r['resource_id'] or x['resource_id']!=r['resource_id'] or x['face_instances']!=r['face_instances'] or q['path']!=p['pinned_path'] or q['source_sha']!=p['computed_sha'] or q['source_hash_kind']!=p['hash_algorithm'] or not q['texture_status'].startswith('PINNED_'):reject['uv_png_or_group_pin']+=1;continue
 w,h=map(int,(r['frame_width'],r['frame_height']));count=1
 if a:
  count=int(a['frame_count']);assert (int(a['frame_width']),int(a['frame_height']))==(w,h);assert int(p['width'])==w and int(p['height'])==h*count
 elif (int(p['width']),int(p['height']))!=(w,h) or p['mcmeta_status']!='NONE':reject['uv_frame']+=1;continue
 u,v,u2,v2=map(F,r['uv'].split('|'));xx,yy=axis(u,u2,w),axis(v,v2,h);key=(r['texture_id'],r['uv'],r['original_status'],r['frame']);assert key not in frames;frames.add(key)
 expect='ZERO_UV_AREA' if u==u2 or v==v2 else 'OUTSIDE_TEXTURE_UV';assert r['original_status']==expect
 scope=['UV-exception-recorded-source-support',q['source_id'],q['minecraft'],q['path'],q['source_sha'],q['source_hash_kind'],r['uv'],r['original_status']]
 ev={'F':[181,ql],'png':[445,fl],'prior_exception':[454,xl],'frame_ledger':[449,al] if al else None,'method':[424,425,467]}
 if xx is None or yy is None:
  if r['outcome']=='NO_PINNED_SPRITE_INTERSECTION' and not r['pixel_box'] and not r['rgba_sha256'] and not r['frame'] and F(r['within_sprite_fraction'])==0:add(423,l,'uv face_instances','UV_SUPPORT_GROUP',scope,ev)
  else:reject['uv_empty']+=1
  continue
 cx,fx,ex=xx;cy,fy,ey=yy;box=[min(cx),min(cy),max(cx)+1,max(cy)+1];label='EDGE_CONTACT_SUPPORT' if 'EDGE_CONTACT' in (ex,ey) else 'POINT_SUPPORT' if u==u2 and v==v2 else 'LINE_SUPPORT' if u==u2 or v==v2 else 'CLIPPED_RECT_SUPPORT'
 if not r['frame'] or not 0<=int(r['frame'])<count or r['outcome']!=label or list(map(int,r['pixel_box'].split('|')))!=box or F(r['within_sprite_fraction'])!=fx*fy or (r['u_axis'],r['v_axis'])!=(ex,ey) or sum(int(r[k]) for k in ('transparent','partial_alpha','opaque'))!=len(cx)*len(cy) or len(bytes.fromhex(r['rgba_sha256']))!=32:reject['uv_support']+=1;continue
 add(423,l,'uv face_instances','UV_SUPPORT_GROUP',scope,ev)
 add(423,l,'pixel_box within_sprite_fraction transparent partial_alpha opaque visible_rgb dominant_rgba','UV_SUPPORT_FRAME',[*scope,int(r['frame']),w,h,box,r['rgba_sha256'],'recorded source frame; no renderer readback'],ev)
print('UV',len(seen),dict(reject),flush=True)
# Require previous pending addresses. No promotion of unclassified fields.
by=collections.defaultdict(set)
for s,t,l,i,*_ in rows:by[s].add((t,l,i))
for s,z in by.items():
 old={(t,l,i) for t,l,i in b.execute('select section,locator,column_index from org3bj_pending where source_id=?',(s,))};assert z<=old,(s,len(z-old));print('ADDRESS',s,len(z),flush=True)
db=out/'minecraft_research_master.sqlite';assert not db.exists();shutil.copyfile(base,db);c=sqlite3.connect(db);c.execute('pragma foreign_keys=on');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3bk_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bk_tabular(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,contract TEXT NOT NULL REFERENCES org3bk_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE VIEW org3bk_provisional AS SELECT p.*,coalesce(t.status,p.bulk4_status) bulk5_status,coalesce(t.contract,p.bulk4_contract) bulk5_contract,coalesce(t.subject_key,p.bulk4_subject_key) bulk5_subject_key FROM org3bj_provisional p LEFT JOIN org3bk_tabular t USING(source_id,section,locator,column_index);
CREATE VIEW org3bk_pending AS SELECT * FROM org3bk_provisional WHERE bulk5_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE','BULK4_RELATION','BULK5_RELATION','BULK5_VALUE','BULK5_INSTANCE');''')
contracts={'AF23_FACE':'Pinned AF leaf/provider and chain, declared face/UV and prior exact raster proof; source only.','AF23_BINDING':'Recorded slot resolution, leaf override and prior exact PNG proof; source only.','C_PART_GEOMETRY':'Existing pinned declared element; recompute dimensions, center, geometric category and face slots.','C_PART_CANDIDATE':'Recorded manual candidate role or UNDETERMINED, scoped to declared element and original method, not an independently proven functional part.','UV_SUPPORT_GROUP':'Pinned PNG and prior UV exception group; count of affected face applications, not unique faces or pixels.','UV_SUPPORT_FRAME':'Recorded source frame support, independent cell intersection and count checks; no fresh PNG sampling or engine verification.'}
c.executemany('insert into org3bk_contract values(?,?)',contracts.items());c.executemany('insert into org3bk_tabular values(?,?,?,?,?,?,?,?)',rows);assert not c.execute('pragma foreign_key_check(org3bk_tabular)').fetchall();c.commit();c.close();b.close()
a=dict(baseline_sha256=sha(base),baseline_commit='e80ba7ee45578113f259b15a6978997ffe43ea26',database_sha256=sha(db),database_bytes=db.stat().st_size,new_positions=len(rows),new_by_source=[(s,info[s][0],co,n) for (s,co),n in sorted(stats.items())],rejections=dict(reject),source_body_git_blob_checks=checked,previous_positions=2876899,exact_total_positions=2876899+len(rows),remaining_positions=938648-len(rows),status='PARTIAL_3B_BULK5',limitations=['Source ledger identities only; no new pixel decoding or runtime proof.','Vanilla-dependent v23 faces and unresolved pinned PNG/part checks remain pending.','No semantic merge or new knowledge extraction.'])
(out/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print('DONE',len(rows),a['database_sha256'],flush=True)
