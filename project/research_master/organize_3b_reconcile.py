"""Reconcile same-baseline bulk3 checkpoints and add scoped HC v17 recorded face identities. No extraction or fact merges."""
import sqlite3,json,hashlib,collections,pathlib,sys,shutil,gzip,decimal
ROOT=pathlib.Path(sys.argv[1]); BASE=pathlib.Path(sys.argv[2]); DELTA=pathlib.Path(sys.argv[3]); OUT=ROOT/'result';OUT.mkdir(parents=True,exist_ok=True)
BASE_SHA='25d91090bd542418538de3e419fd9dd439e0e2efab247867ce62a0222a507141'; DELTA_SHA='e280441c52e74a2c47ef8c4f386de1e200b83d48412f727b4c93db5686a4e812'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def ro(p):return sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)
assert sha(BASE)==BASE_SHA and sha(DELTA)==DELTA_SHA
b=ro(BASE);a=ro(DELTA);b.execute('pragma cache_size=-65536')
info={i:(p,h,s) for i,p,h,s in b.execute('select id,path,git_blob,stage from source')}
checked={};tables={}
def rawcheck(s):
 if s in checked:return
 codec,body=b.execute('select codec,body from source_body where source_id=?',(s,)).fetchone();raw=gzip.decompress(body) if codec=='gzip' else body
 assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==info[s][1],s
 checked[s]=info[s][:2]
def table(s):
 if s not in tables:
  rawcheck(s);f=json.loads(b.execute("select fields from extraction_section where source_id=? and section='table'",(s,)).fetchone()[0]);assert len(f)==len(set(f));z={}
  for l,p,m in b.execute("select r.locator,r.payload,t.roles from source_record r join extraction_tabular t using(source_id,section,locator) where r.source_id=? and r.section='table'",(s,)):
   v=json.loads(p);assert len(v)==len(f)==len(m);z[l]=(dict(zip(f,v)),m)
  tables[s]=(f,z)
 return tables[s]
def index(s,key):
 d=collections.defaultdict(list)
 for l,(r,m) in table(s)[1].items():d[key(r)].append((l,r))
 return d
def one(d,k):
 z=d.get(k,[]);return z[0] if len(z)==1 else (None,None)
# Exact address and independently recorded operand crosswalk. Retain both original keys, not semantic aliases.
x={}
for s,t,l,c,k,st,cols in b.execute('select * from org3bi_tabular'):
 for i in json.loads(cols):
  q=(s,t,l,i);assert q not in x;x[q]=(c,json.loads(k),st)
y={};pairs=collections.Counter();refs=set();alt=[]
for s,t,l,i,c,k,st,e in a.execute('select * from org3bi_tabular'):
 q=(s,t,l,i);assert q in x and q not in y;y[q]=1;ck,j,ss=x[q];o=json.loads(k);ev=json.loads(e);assert st==ss
 f,rr=table(s);r,m=rr[l];assert m[i] in 'VCRK';field=f[i]
 if c=='V_P1_RASTER_HISTORY':
  assert ck=='P1_RECORDED_STUDY' and j[0]=='P1-recorded-study-observation' and o[0]=='vanilla-P1-recorded-raster-study'
  assert j[2:4]==o[2]==[r['source_path'],r['source_git_blob_sha']] and j[7]==o[-1]==field
  assert (j[4]==54 and o[3]=='v54') or (j[4]==55 and o[3] in ('v55','v54+v55'))
  os,ol=ev['origin'];assert info[os][:2]==tuple(j[5:7]);assert table(os)[1][ol][0][field]==r[field];refs.add((os,ol))
  for name,src in [('v54_face_locators',2616),('v55_face_locators',2627)]:
   for loc in ev[name]:assert loc in table(src)[1];refs.add((src,loc))
 elif c in ('AF19_GEOM','AF19_RASTER'):
  assert ck=='AF19_SAMPLE' and j[0]=='AF-v19-recorded-rectangle-sample';pk=j[1];g=o if c=='AF19_GEOM' else o[1]
  assert g[0]=='AF-v19-applied-face' and pk[1][0]=='mod-applied-face'
  assert g[3:7]==[pk[1][1][0],pk[1][1][1],pk[1][2][0],pk[1][2][1]] and g[7:9]==pk[1][3:5]
  assert g[4]==r['original_leaf_sha'] and g[6]==r['original_template_sha'] and g[7]==int(r['element_index']) and g[8]==r['face']
  assert all(p[3]=='57eb624cbb7f408d43398c7434b0d38d312cb55d' for p in pk[1][1:3])
  if c=='AF19_RASTER':assert o[2]==pk[2][0] and o[3]==pk[3]==r['png_sha'] and o[4]==r['png_checkpoint'] and o[6]==list(map(int,pk[4]))
  for name,pair in ev.items():
   src,loc=pair;assert loc in table(src)[1];refs.add((src,loc))
  assert table(ev['full'][0])[1][ev['full'][1]][0]==r
 else:raise ValueError(c)
 alt.append((*q,c,k,st,e,ck,'SAME_ADDRESS_OPERANDS_AGREE_KEYS_RETAINED'));pairs[ck,c]+=1
assert len(x)==147516 and len(y)==86584
print('RECONCILE',len(x),len(y),dict(pairs),'refs',len(refs),flush=True)
# HC v17 evidence: model and provider pinned in catalog; slot binding in v16, declared UV and rotation in C; pinned PNG in F + v13/v16 metrics.
PIN='8d21d1665916850c3fa3bdaf1370c50ec2ca7035';scope=js(['HC',PIN,'1.21.1','4.0.3'])
assets={(p,h) for p,h in b.execute('select asset,blob from mod_asset where release_scope=? union select path,blob from org3bf_mod_asset_supplement where release_scope=?',(scope,scope))}
models=index(149,lambda r:(r['model_id'],r['source_hash']));faces=index(144,lambda r:(r['source_key'],r['element_index'],r['direction']));bindings=index(263,lambda r:(r['leaf'],r['leaf_git_sha'],r['parent_git_sha'],r['raw_face_slot']))
fpng=index(181,lambda r:(r['resource_id'],r['source_sha'],r['minecraft'],r['source_id']));p13=index(249,lambda r:(r['name'],r['sha']));p16=index(262,lambda r:(r['name'],r['upstream_blob_sha']))
rawcheck(268);rawcheck(276);rawcheck(267)
report='\n'.join(t for t, in b.execute('select text from document_line where source_id=268 order by line_number'));assert PIN in report and '784' in report and '786' in report
summary=json.loads(b.execute("select payload from source_record where source_id=276 and section='json'").fetchone()[0]);assert summary['totals']['source_pinned_ref']==PIN
for p,h in summary['source_git_blobs'].items():assert (p,h) in {v[:2] for v in info.values()}
key=lambda r:(r['leaf'],r['element_index'],r['face']);rect=index(273,key);sample=index(269,key)
assert len(rect)==786 and len(sample)==784
stats=collections.Counter();reject=collections.Counter();new=[];seen=set();proof={};D=decimal.Decimal
old_exact={'MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE'}
def add(s,l,r,fields,co,sk,ev):
 f,rr=table(s);mask=rr[l][1]
 for n in fields.split():
  i=f.index(n)
  if mask[i] not in 'VCRK':continue
  q=(s,'table',l,i);assert q not in x and q not in seen;seen.add(q);new.append((*q,co,js(sk),'BULK4_RELATION',js(ev)));stats[s,co]+=1
for l,(r,_) in table(273)[1].items():
 ml,m=one(models,('handcrafted:block/'+r['leaf'],r['leaf_sha']));pl,p=one(models,('handcrafted:block/'+r['parent'],r['parent_sha']))
 if not m or not p or m['geometry_source_key']!=p['model_key'] or not all((z['path'],z['source_hash']) in assets and z['mod']=='HC' for z in (m,p)):reject['model_provider']+=1;continue
 dl,d=one(faces,(p['model_key'],r['element_index'],r['face']));uv=[r['uv_'+q] for q in ('u1','v1','u2','v2')]
 if not d or d['texture_slot']!=r['texture_slot'] or d['uv_declared']!='1' or list(map(D,d['uv'].split('|')))!=list(map(D,uv)) or d['uv_rotation']!=r['source_face_uv_rotation']:reject['face']+=1;continue
 bl,bind=one(bindings,(r['leaf'],r['leaf_sha'],r['parent_sha'],r['texture_slot']))
 if not bind or bind['parent']!=r['parent'] or bind['namespace']!=r['namespace'] or bind['texture_name']!=r['png_name'] or bind['resolution_chain'].split('>')[-1]!=r['texture_reference']:reject['binding']+=1;continue
 g=['HC-v17-applied-face',scope,[m['path'],m['source_hash']],[p['path'],p['source_hash']],int(r['element_index']),r['face'],r['texture_slot'],uv,r['source_face_uv_rotation']]
 ev={'rect':[273,l],'model':[149,ml],'provider':[149,pl],'face':[144,dl],'binding':[263,bl]}
 add(273,l,r,'parent face texture_slot uv_u1 uv_v1 uv_u2 uv_v2 uv_reversed source_face_uv_rotation','HC17_FACE',g,ev)
 add(273,l,r,'texture_reference namespace','HC17_BINDING',['HC-v17-material-binding',g,bind['resolution_chain'],r['texture_reference']],ev)
 if r['namespace']!='handcrafted':reject['vanilla_png_not_sampled']+=1;continue
 ql,q=one(fpng,(r['texture_reference'],r['png_sha'],'1.21.1','HC'));sid=249 if r['png_checkpoint']=='v13' else 262 if r['png_checkpoint']=='v16' else None
 tl,t=one(p13 if sid==249 else p16,(r['png_name'],r['png_sha'])) if sid else (None,None)
 if not q or not t or q['texture_status']!='PINNED_MOD_PNG' or q['source_hash_kind']!='GIT_BLOB_SHA1' or q['path']!=t['path'] or (q['previous_ledger'],q['previous_ledger_blob_sha'])!=info[sid][:2] or int(q['previous_ledger_line'])!=int(tl)+1 or q['path']!='common/src/main/resources/assets/handcrafted/textures/block/'+r['png_name']+'.png' or bind['png_sha']!=r['png_sha'] or (sid==262 and t['pin']!=PIN):reject['png']+=1;continue
 w,h=int(r['png_width']),int(r['png_height']);box=[int(r[z]) for z in ('pixel_x0','pixel_y0','pixel_x1','pixel_y1')];u1,v1,u2,v2=map(D,uv);calc=[min(u1,u2)*w/16,min(v1,v2)*h/16,max(u1,u2)*w/16,max(v1,v2)*h/16];x0,y0,x1,y1=box;area=(x1-x0)*(y1-y0)
 if (w,h)!=(int(t['width']),int(t['height'])) or bind['png_size']!=f'{w}x{h}' or calc!=box or not(0<=x0<=x1<=w and 0<=y0<=y1<=h) or int(r['pixel_rect_area'])!=area or int(r['zero_area'])!=int(area==0) or int(r['uv_reversed'])!=int(u1>u2 or v1>v2):reject['rect']+=1;continue
 sk=['HC-v17-source-raster',g,q['path'],r['png_sha'],r['png_checkpoint'],[w,h],box,'recorded half-open source PNG rectangle; not runtime']
 ev=dict(ev,png=[181,ql],png_metric=[sid,tl]);proof[key(r)]=(r,sk,ev)
 add(273,l,r,'png_width png_height pixel_x0 pixel_y0 pixel_x1 pixel_y1 pixel_rect_area zero_area','HC17_RECT',sk,ev)
for sid in range(269,273):
 for l,(r,_) in table(sid)[1].items():
  sl,s=one(sample,key(r));p=proof.get(key(r))
  if s!=r or not p:reject['sample_scope_or_copy']+=1;continue
  z,sk,ev=p
  pairs2=[('parent','parent'),('png_name','png_name'),('png_sha','png_sha'),('png_checkpoint','png_checkpoint'),('pixel_x0','pixel_x0'),('pixel_y0','pixel_y0'),('pixel_x1','pixel_x1'),('pixel_y1','pixel_y1'),('uv_reversed','uv_reversed'),('uv_zero_area','zero_area'),('face_uv_rotation','source_face_uv_rotation'),('rect_texels','pixel_rect_area')]
  if not all(r[k]==z[v] for k,v in pairs2):reject['sample_rect']+=1;continue
  area,v,zero,partial,col=map(int,[r[k] for k in ('rect_texels','visible_texels','transparent_texels','partial_alpha_texels','visible_rgba_colors')]);status='zero_uv_area' if area==0 else 'sampled_all_opaque' if zero==0 and partial==0 else 'sampled_fully_transparent' if v==0 else 'sampled_mixed_opaque_transparent'
  if v+zero!=area or partial!=0 or not 0<=col<=v or r['status']!=status or (v>0 and not all(0<=D(r[k])<=255 for k in ('mean_visible_r','mean_visible_g','mean_visible_b'))) or (v==0 and any(r[k]!='' for k in ('mean_visible_r','mean_visible_g','mean_visible_b'))):reject['sample_arithmetic']+=1;continue
  add(sid,l,r,'parent face pixel_x0 pixel_y0 pixel_x1 pixel_y1 uv_reversed uv_zero_area face_uv_rotation rect_texels visible_texels transparent_texels partial_alpha_texels visible_rgba_colors mean_visible_r mean_visible_g mean_visible_b','HC17_SAMPLE',['HC-v17-recorded-source-sample',sk,info[269][:2],sl],dict(ev,sample=[269,sl]))
print('NEW',len(new),dict(stats),'rejected',dict(reject),'rect proof',len(proof),flush=True)
# Use actual prior pending view for each touched source; no overlap with old exact positions.
by=collections.defaultdict(set)
for s,t,l,i,*_ in new:by[s].add((t,l,i))
for s,z in by.items():
 pending={(t,l,i) for t,l,i in b.execute('select section,locator,column_index from org3bi_pending where source_id=?',(s,))};assert z<=pending,(s,len(z-pending))
 print('ADDRESS',s,len(z),flush=True)
out=OUT/'minecraft_research_master.sqlite';assert not out.exists();shutil.copyfile(BASE,out);c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3bj_alternate_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bj_checkpoint_crosswalk(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,alternate_contract TEXT NOT NULL REFERENCES org3bj_alternate_contract,alternate_key TEXT NOT NULL CHECK(json_valid(alternate_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),chat_contract TEXT NOT NULL REFERENCES org3bi_contract,review_status TEXT NOT NULL,PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE TABLE org3bj_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bj_tabular(source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,contract TEXT NOT NULL REFERENCES org3bj_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),PRIMARY KEY(source_id,section,locator,column_index),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE VIEW org3bj_provisional AS SELECT p.*,coalesce(t.status,p.bulk3_status) bulk4_status,coalesce(t.contract,p.bulk3_contract) bulk4_contract,coalesce(t.subject_key,p.bulk3_subject_key) bulk4_subject_key FROM org3bi_provisional p LEFT JOIN org3bj_tabular t USING(source_id,section,locator,column_index);
CREATE VIEW org3bj_pending AS SELECT * FROM org3bj_provisional WHERE bulk4_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE','BULK4_RELATION');
''')
c.executemany('insert into org3bj_alternate_contract values(?,?)',a.execute('select * from org3bi_contract'));c.executemany('insert into org3bj_checkpoint_crosswalk values(?,?,?,?,?,?,?,?,?,?)',alt)
c.executemany('insert into org3bj_contract values(?,?)',{'HC17_FACE':'Pinned HC leaf/provider and declared face slot, UV and rotation; v16/v17 study scope.', 'HC17_BINDING':'v16 slot resolution chain and pinned leaf/provider crosswalk.', 'HC17_RECT':'Pinned source PNG in F and prior PNG metrics; dimensions and exact decimal UV rectangle; source-only.', 'HC17_SAMPLE':'v17 full sample and exact batch copy; matching pinned rectangle, status and alpha arithmetic; no new pixel measurement.'}.items());c.executemany('insert into org3bj_tabular values(?,?,?,?,?,?,?,?)',new)
for t in ['org3bj_checkpoint_crosswalk','org3bj_tabular']:assert not c.execute('pragma foreign_key_check('+t+')').fetchall()
c.commit();c.close();b.close();a.close()
audit=dict(baseline_sha256=BASE_SHA,baseline_commit='c02d5208344a0d6559bdb643123c9336ccb4d5c9',alternate_delta_sha256=DELTA_SHA,alternate_commit='a62fb89a28b5b4c125defa8cdb238631451d8e66',chat_addresses=len(x),alternate_addresses=len(y),intersection=len(y),alternate_only=0,chat_only=len(x)-len(y),alternate_contract_pairs=[[*k,v] for k,v in sorted(pairs.items())],alternate_referenced_rows=len(refs),alternate_status='same address and recorded operands; alternative keys retained without semantic alias',new_positions=len(new),new_by_source=[[*k,info[k[0]][0],v] for k,v in sorted(stats.items())],rejections=dict(reject),v17_rect_proof=len(proof),source_body_git_blob_checks=checked,previous_positions=2837445,exact_total_positions=2837445+len(new),remaining_positions=3815547-2837445-len(new),database_sha256=sha(out),database_bytes=out.stat().st_size,status='PARTIAL_3B_RECONCILE_V17',limitations=['Alternate checkpoint adds no unique address; both keys and additional evidence preserved. No equivalence of facts asserted.','HC v17 only; source PNG pixels not freshly decoded, runtime not tested; batch copies are original addresses not new observations.','Two vanilla PNG dependencies remain without new PNG scope. Other large ledger families, JSON and cleanup representatives not processed.'])
(OUT/'audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n');print('DONE',audit['new_positions'],audit['database_sha256'],flush=True)
