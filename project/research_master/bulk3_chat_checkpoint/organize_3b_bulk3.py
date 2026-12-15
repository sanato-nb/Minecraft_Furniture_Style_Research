"""Append-only pass 3 checkpoint: v19 face samples and P1 study observations."""
import sqlite3,json,hashlib,collections,pathlib,shutil,sys,re,decimal
BASE='8aa18190930e75112a8489b39e57856d6b7e02c37cd22f23bcf42c1cca3ef91b'
COMMIT='fe2bf63b3c85e3039f9fbd0b8d68afc8021833b2'
OLD=('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE')
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
# Selected numeric study metrics only; each is checked against its originating revision.
P1={47:'source_JSON_original_own_elements original_explicit_UV_faces original_implicit_UV_faces own_rotated_elements own_zero_thickness_elements',48:'original_own_elements',49:'own_element_declarations',50:'own_original_elements own_original_faces original_own_explicitUV original_own_implicitUV inherited_face_applications effective_implicitUV_face_applications source_texture_slots_unresolved',51:'own_source_elements own_source_faces own_explicit_uv own_implicit_uv effective_face_applications effective_explicitUV_applications effective_implicitUV_applications standalone_template_unresolved_texture_slots',52:'own_elements own_faces own_explicit_uv own_implicit_uv effective_face_applications effective_explicit_uv_faces effective_implicit_uv_faces effective_rotated_elements effective_zero_thickness_elements blockstate_source_references',53:'own_source_elements own_source_faces own_explicit_uv own_implicit_uv own_rotated_elements own_zero_thickness_elements',54:'original_blockstate_apply_ref_count source_png_original_UV_rectangle_RGBA_pixel_observations',55:'new_source_PNG_explicit_UV_face_refs new_source_PNG_derived_implicit_UV_face_refs new_source_PNG_face_refs_total new_source_PNG_weighted_pixel_observations cumulative_v54_v55_source_PNG_face_refs cumulative_v54_v55_source_PNG_weighted_pixels',56:'new37_source_uv_pixel_observations original_face_refs_unresolved_template',57:'own_elements own_faces effective_elements effective_faces effective_original_explicitUV_faces effective_geometry_derived_implicitUV_candidate_faces zero_thickness_elements rotated_elements original_explicitUV_PNG_sample_face_refs original_explicitUV_source_pixel_observations',58:'original_own_elements original_own_faces inheritance_applied_elements inheritance_applied_faces original_explicitUV_applied_faces computed_implicitUV_candidate_applied_faces zero_thickness_applied_elements original_explicitUV_Pillow_pixel_face_refs original_explicitUV_Pillow_pixel_uses computed_candidateUV_Pillow_pixel_face_refs computed_candidateUV_Pillow_pixel_uses',59:'original_own_elements original_own_faces effective_elements effective_faces effective_original_explicitUV_faces effective_computed_implicitUV_candidates zero_thickness_effective_elements unresolved_template_texture_face_refs Pillow_front_originalUV_face_refs Pillow_front_source_RGBA_pixel_uses original_blockstate_direct_apply_refs',60:'original_own_elements original_own_faces applied_elements applied_faces applied_original_explicitUV_faces applied_computed_implicitUV_candidates zero_thickness_elements rotated_elements explicitUV_reversed_U_faces cullface_down_count Pillow_original_explicitUV_face_refs Pillow_original_explicitUV_frame_face_checks Pillow_source_pixel_uses template_unresolved_face_references',61:'own_elements own_faces applied_elements applied_faces original_explicitUV_faces missingUV_engine_unverified_faces content_tintindex_0_faces abstract_template_unresolved_faces content_surface_y_source',63:'anvil_own_elements anvil_own_source_faces anvil_applied_elements anvil_applied_explicitUV_faces anvil_original_blockstate_variants',66:'v33_original_faces_without_explicitUV v33_derived_geometricUV_candidate_formula_match_faces v38_original_explicitUV_parent_template_faces v38_original_explicitUV_inherited_leaf_faces',67:'source_effective_elements source_original_explicitUV_faces source_computed_implicitUV_candidate_faces source_zero_thickness_elements source_rotated_elements source_original_blockstate_direct_variant_refs',68:'source_lit_candle_applied_elements source_lit_candle_applied_face_refs source_lit_candle_original_explicitUV_face_refs new_original_full_RGBA_pixel_measurements',69:'original_brewing_model_own_elements original_brewing_model_explicitUV_face_refs original_brewing_model_zero_thickness_elements original_brewing_model_rotated_elements'}
SQL='''CREATE TABLE org3bi_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bi_tabular(source_id INTEGER,section TEXT,locator TEXT,contract TEXT NOT NULL REFERENCES org3bi_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),status TEXT NOT NULL,columns_json TEXT NOT NULL CHECK(json_valid(columns_json)),PRIMARY KEY(source_id,section,locator,contract,subject_key),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE VIEW org3bi_provisional AS SELECT p.*,coalesce(t.status,p.bulk2_status) bulk3_status,coalesce(t.contract,p.bulk2_contract) bulk3_contract,coalesce(t.subject_key,p.bulk2_subject_key) bulk3_subject_key FROM org3bh_provisional p LEFT JOIN org3bi_tabular t ON (t.source_id,t.section,t.locator)=(p.source_id,p.section,p.locator) AND EXISTS(SELECT 1 FROM json_each(t.columns_json) WHERE value=p.column_index);
CREATE VIEW org3bi_pending AS SELECT * FROM org3bi_provisional WHERE bulk3_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE','BULK3_RELATION','BULK3_INSTANCE');'''
CONTRACTS={'AF19_SAMPLE':'v19 report: recorded PNG rectangle sample; unique leaf/template/element/face, previous applied face and rectangle keys, manifest SHA and original row match. Not engine output.', 'AF19_RECT_COPY':'Exact full-row copy of v19 UV rectangle ledger 300, retaining previous field-specific identity.', 'P1_RECORDED_STUDY':'Explicit numeric P1 study metric; pinned model path/blob, exact originating revision ledger row and value, metric identity and cohort. Recorded study instance, not certified model property or runtime result.'}
def main(base,out):
 assert sha(base)==BASE;out.mkdir(exist_ok=True,parents=True)
 b=sqlite3.connect(base.resolve().as_uri()+'?mode=ro',uri=True);b.execute('pragma cache_size=-65536')
 info={i:(p,h,s) for i,p,h,s in b.execute('select id,path,git_blob,stage from source')}
 def table(sid):
  f=json.loads(b.execute("select fields from extraction_section where source_id=? and section='table'",(sid,)).fetchone()[0]);assert len(set(f))==len(f)
  rr=[]
  for l,p,m in b.execute("select r.locator,r.payload,t.roles from source_record r join extraction_tabular t using(source_id,section,locator) where r.source_id=? and r.section='table' order by r.locator",(sid,)):
   v=json.loads(p);assert len(v)==len(f)==len(m);rr.append((l,dict(zip(f,v)),m))
  return f,rr
 def index(rr,key):
  z={}
  for l,r,_ in rr:
   k=key(r);assert k not in z,(k,l);z[k]=(l,r)
  return z
 def prior(sid):
  old=collections.defaultdict(set)
  for t in ('org3bg_tabular','org3bh_tabular'):
   for l,cs,st in b.execute(f"select locator,columns_json,status from {t} where source_id=? and section='table'",(sid,)):
    if st in OLD:old[l].update(json.loads(cs))
  for l,i in b.execute('select locator,column_index from org3bf_mod_cell_targets where source_id=? and targets=1',(sid,)):old[l].add(i)
  return old
 rows=[];stats=collections.Counter();reasons=collections.Counter();touched=set();seen=set()
 def add(sid,l,idx,mask,old,contract,key,names,status):
  inds=[]
  for n in names:
   i=idx.get(n)
   if i is None or mask[i] not in 'CVKR' or i in old.get(l,set()):continue
   a=(sid,l,i);assert a not in seen,a;seen.add(a);inds.append(i)
  if inds:rows.append((sid,'table',l,contract,js(key),status,js(inds)));stats[sid,contract,status]+=len(inds)
 assert '804면' in '\n'.join(t for t, in b.execute('select text from document_line where source_id=298'))
 fr,rr=table(300);_,ss=table(303);_,pp=table(316)
 k=lambda r:(r['leaf'],r['element_index'],r['face']);rect=index(rr,k);samples=index(ss,k);png=index(pp,lambda r:r['texture'])
 proof=collections.defaultdict(dict)
 for l,c,key,cols,st in b.execute('select locator,contract,subject_key,columns_json,status from org3bh_tabular where source_id=300'):
  proof[l][c]=(json.loads(key),json.loads(cols),st)
 def sample_key(r):
  if k(r) not in rect:return None
  l,x=rect[k(r)];p=proof[l].get('MOD_FACE_RASTER');q=proof[l].get('MOD_DECLARED_FACE');m=png.get(r['png_name'])
  if not(p and q and m):return None
  m=m[1];pk,qk=p[0],q[0];box=['pixel_x0','pixel_y0','pixel_x1','pixel_y1']
  if not all([r['template']==x['template'],r['parent']==x['template'],r['original_leaf_sha']==x['leaf_sha'],r['original_template_sha']==x['template_sha'],r['png_name']==x['texture_ref'],r['png_sha']==x['original_png_sha']==m['sha'],r['png_checkpoint']==m['source_collection'],r['face_uv_rotation']==x['face_uv_rotation']==r['source_face_uv_rotation'],r['uv_reversed']==x['uv_reversed'],r['uv_zero_area']==x['zero_area'],r['rect_texels']==x['rect_area'],all(r[c]==x[c] for c in box),m['width']==x['original_png_w'],m['height']==x['original_png_h'],pk[1]==qk,pk[3]==r['png_sha'],pk[4]==[r[c] for c in box],qk[1][1]==r['original_leaf_sha'],qk[2][1]==r['original_template_sha'],qk[3:]==[int(r['element_index']),r['face']],qk[1][3]=='57eb624cbb7f408d43398c7434b0d38d312cb55d']):return None
  x0,y0,x1,y1=(int(r[c]) for c in box);n,v,z,a,cl=(int(r[c]) for c in ('rect_texels','visible_texels','transparent_texels','partial_alpha_texels','visible_rgba_colors'))
  if not(0<=x0<=x1<=int(m['width']) and 0<=y0<=y1<=int(m['height']) and n==(x1-x0)*(y1-y0) and v+z==n and 0<=a<=v and 0<=cl<=v):return None
  if v and not all(0<=decimal.Decimal(r[c])<=255 for c in ('mean_visible_r','mean_visible_g','mean_visible_b')):return None
  return ['AF-v19-recorded-rectangle-sample',pk,info[303][:2],samples[k(r)][0],info[316][:2],m['source_collection'],'recorded source PNG pixels; repeated uses; not engine output']
 names='parent face pixel_x0 pixel_y0 pixel_x1 pixel_y1 uv_reversed uv_zero_area face_uv_rotation rect_texels visible_texels transparent_texels partial_alpha_texels visible_rgba_colors mean_visible_r mean_visible_g mean_visible_b source_face_uv_rotation'.split()
 for sid in range(303,309):
  f,rr=table(sid);idx={n:i for i,n in enumerate(f)};old=prior(sid);touched.add(sid)
  for l,r,m in rr:
   if k(r) not in samples or samples[k(r)][1]!=r:reasons['sample_copy_mismatch']+=1;continue
   key=sample_key(r)
   if key is None:reasons['sample_scope_mismatch']+=1;continue
   add(sid,l,idx,m,old,'AF19_SAMPLE',key,names,'BULK3_RELATION')
 for sid in range(309,312):
  f,rr=table(sid);idx={n:i for i,n in enumerate(f)};old=prior(sid);touched.add(sid)
  for l,r,m in rr:
   x=rect.get(k(r))
   if not x or x[1]!=r:reasons['rect_copy_mismatch']+=1;continue
   for c,(key,inds,st) in proof[x[0]].items():
    if c in ('MOD_FACE_RASTER','MOD_DECLARED_FACE'):add(sid,l,idx,m,old,'AF19_RECT_COPY',key,[fr[i] for i in inds],'BULK3_RELATION')
 print('AF links',len(seen),dict(reasons),flush=True)
 assets={(p,h) for p,h in b.execute('select a.path,a.blob from org3b_vanilla_asset a join org3bf_vanilla_tree t on t.asset_id=a.id where a.resource_type="models" and t.status="EXACT_REPOSITORY_BLOB"')}
 sources={}
 for sid,(p,h,s) in info.items():
  if re.fullmatch(r'research/vanilla_models/v\d+/\d+_P1_544_EVIDENCE_LEDGER\.csv',p):
   v=int(p.split('/')[2][1:]);
   if 47<=v<=69:assert v not in sources;sources[v]=sid
 assert set(sources)==set(range(47,70))
 ref={};kr=lambda r:(r['source_path'],r['source_git_blob_sha']);metrics={v:['v'+str(v)+'_'+x for x in ss.split()] for v,ss in P1.items()}
 for v,nn in metrics.items():
  sid=sources[v];f,rr=table(sid);z=index(rr,kr);assert len(z)==544
  reasons['missing_origin_columns']+=len(set(nn)-set(f));ref[v]={k:{n:r[n] for n in nn if n in r} for k,(_,r) in z.items()}
  report=b.execute('select id from source where path=?',(f'research/vanilla_models/v{v}/REPORT.md',)).fetchone();assert report
  assert b.execute('select count(*) from document_line where source_id=?',(report[0],)).fetchone()[0]>0
 for v,sid in sorted(sources.items()):
  f,rr=table(sid);idx={n:i for i,n in enumerate(f)};old=prior(sid);touched.add(sid);assert len(index(rr,kr))==544
  candidates=[(rev,n,idx[n]) for rev,nn in metrics.items() if rev<=v for n in nn if n in idx]
  for l,r,m in rr:
   k2=kr(r)
   if k2 not in assets:reasons['p1_unpinned']+=1;continue
   for rev,n,i in candidates:
    if m[i] not in 'CVKR' or i in old.get(l,set()):continue
    val=r[n];origin=ref[rev].get(k2,{})
    if n not in origin or origin[n]!=val:reasons['p1_origin_literal_mismatch']+=1;continue
    if not re.fullmatch(r'-?\d+(?:\.\d+)?',val):reasons['p1_nonnumeric']+=1;continue
    key=['P1-recorded-study-observation','1.21.11',*k2,rev,*info[sources[rev]][:2],n,'recorded study metric, not current model or runtime property']
    add(sid,l,idx,m,old,'P1_RECORDED_STUDY',key,[n],'BULK3_INSTANCE')
  print('P1',v,len(seen),flush=True)
 db=out/'minecraft_research_master.sqlite';assert not db.exists();shutil.copyfile(base,db)
 c=sqlite3.connect(db);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-65536');c.executescript('BEGIN IMMEDIATE;\n'+SQL);c.executemany('insert into org3bi_contract values(?,?)',CONTRACTS.items());c.executemany('insert into org3bi_tabular values(?,?,?,?,?,?,?)',rows)
 assert not c.execute('pragma foreign_key_check(org3bi_tabular)').fetchall();c.commit();c.close();b.close()
 a=dict(baseline_sha256=BASE,baseline_commit=COMMIT,database_sha256=sha(db),database_bytes=db.stat().st_size,contract_counts=[(sid,*info[sid],co,st,n) for (sid,co,st),n in sorted(stats.items())],new_positions=len(seen),new_relation=sum(n for (_,_,st),n in stats.items() if st=='BULK3_RELATION'),new_instance=sum(n for (_,_,st),n in stats.items() if st=='BULK3_INSTANCE'),reviewed_sources=len(touched),reasons=dict(reasons),scope_status='PARTIAL_3B_BULK3_CHECKPOINT',global_verification='PENDING')
 (out/'audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print('DONE',a['new_positions'],a['reasons'],flush=True)
if __name__=='__main__':main(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]))
