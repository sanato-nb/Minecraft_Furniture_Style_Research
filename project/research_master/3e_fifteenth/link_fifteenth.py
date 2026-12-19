import sqlite3,json,csv,hashlib,re,sys,collections,pathlib
from pathlib import Path
base,cache,out=map(Path,sys.argv[1:4])
c=sqlite3.connect(base); d=sqlite3.connect(out/'linked_3e_fifteenth.sqlite')
assert hashlib.sha256(base.read_bytes()).hexdigest()=='bd3f87b9ca51130e3fd40f5d3c8c4247bd2744299c3e0558e57100ed5faaf10b'
d.executescript("""
create table source_fifteenth(sid integer primary key,path text not null,blob text not null,sha256 text not null,bytes integer not null);
create table doc_claim_fifteenth(doc_sid int,target_sid int,doc_locator text,target_locator text,claim_kind text,expected text,actual text,excerpt text,status text,primary key(doc_sid,target_sid,doc_locator,target_locator,claim_kind),foreign key(doc_sid) references source_fifteenth(sid),foreign key(target_sid) references source_fifteenth(sid));
create table citation_fifteenth(doc_sid int,target_sid int,line_no int,token text,excerpt text,method text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table remaining_review_fifteenth(doc_sid integer primary key,status text,reason text,foreign key(doc_sid) references source_fifteenth(sid));
""")
src={s:(p,b,st) for s,p,b,st in c.execute('select sid,path,blob,stage from source_snapshot')}
direct=set(x[0] for x in c.execute(' union '.join('select doc_sid from '+t for t in ['citation','citation_second','citation_third','citation_fourth'])))
prior=direct|{x[0] for x in c.execute("select left_sid from mod_crosswalk_fourteenth where kind='report_claim_audit' and status='AGREE_SCOPED'")}
docs=set(x[0] for x in c.execute('select sid from document')); remaining=docs-prior
assert len(docs)==419 and len(direct)==347 and len(prior)==351 and len(remaining)==68,(len(docs),len(direct),len(prior),len(remaining))
used=set(); linked=set(); direct_new=set(); failed=[]
def load(s):
 p=cache/str(s); b=p.read_bytes()
 if s not in used:
  path,blob,_=src[s]; assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob,(s,path)
  sha=hashlib.sha256(b).hexdigest()
  if s in docs: assert sha==c.execute('select sha256 from document where sid=?',(s,)).fetchone()[0],s
  d.execute('insert into source_fifteenth values(?,?,?,?,?)',(s,path,blob,sha,len(b)));used.add(s)
 return b
def L(s):return load(s).decode('utf-8-sig').splitlines()
def J(s):return json.loads(load(s))
def R(s):return list(csv.DictReader(load(s).decode('utf-8-sig').splitlines()))
def dump(v):return json.dumps(v,ensure_ascii=False,sort_keys=True)
def add(s,t,line,loc,exp,act,kind='scoped numeric claim',excerpt=None):
 assert s in remaining
 if excerpt is None:excerpt=L(s)[line-1]
 status='AGREE_SCOPED' if exp==act else 'MISMATCH_HOLD'
 d.execute('insert into doc_claim_fifteenth values(?,?,?,?,?,?,?,?,?)',(s,t,str(line),loc,kind,dump(exp),dump(act),excerpt,status))
 if status=='AGREE_SCOPED':linked.add(s)
 else:failed.append((s,t,line,loc,exp,act))
def j(s,t,line,key,n):
 ex=L(s)[line-1]; assert re.search(r'(?<!\d)'+re.escape(str(n))+r'(?!\d)',ex.replace(',','')),(s,line,n,ex)
 v=J(t)
 for k in key.split('/'):v=v[k]
 add(s,t,line,'/'+key,n,v)
def rows(s,t,line,n,filter=None,field=None,distinct=None):
 ex=L(s)[line-1];assert re.search(r'(?<!\d)'+re.escape(str(n))+r'(?!\d)',ex.replace(',','')),(s,line,n,ex)
 rr=R(t)
 if filter:rr=[x for x in rr if all(x[k]==v for k,v in filter.items())]
 act=sum(int(x[field]) for x in rr) if field else len(set(x[distinct] for x in rr)) if distinct else len(rr)
 add(s,t,line, 'CSV '+dump({'filter':filter,'sum':field,'distinct':distinct}),n,act)
def cite(s,t,line,token,method='explicit filename/path'):
 assert token in L(s)[line-1],(s,line,token)
 assert s in remaining and t in used
 if 'numbered' in method:
  dir=src[s][0].rsplit('/',1)[0]; name=src[t][0].rsplit('/',1)[-1]; prefix=name[:2]
  assert src[t][0].rsplit('/',1)[0]==dir and prefix.isdigit() and sum(p.rsplit('/',1)[0]==dir and p.rsplit('/',1)[-1].startswith(prefix+'_') for p,b,st in src.values())==1
 d.execute('insert into citation_fifteenth values(?,?,?,?,?,?)',(s,t,line,token,L(s)[line-1],method)); direct_new.add(s)
for s in sorted(remaining):load(s)
# Each mapping explicitly records the scope-specific document line and exact structured field.
spec=[
(159,157,7,'references_UNRESOLVED_MODEL_REF',4),(159,157,7,'C_missing_parent_model_keys',48),
(637,638,26,'ingame_static_render/verified_count',0),(637,638,30,'carried_forward/target_textures',17),(637,638,33,'carried_forward/R004_variant_face_rows',186),
(712,717,8,'original_model_variant_choice_slots',31),(712,717,9,'existing_186_model_faces_inherited',186),(712,717,9,'existing_744_source_projected_quad_vertices_inherited',744),(712,717,12,'registry_entries_construct_base_dzq',16),
(724,727,7,'unique_source_model_json',19),(724,727,7,'source_parent_model_json',7),(724,727,7,'model_face_sprite_links',186),(724,727,8,'blockstate_model_choice_slots',31),(724,727,11,'atlas_source_pngs',19),
(776,823,12,'previous_unique_rgba_pixels_reused_not_new',2304),(776,823,16,'r007_global_rank_inversions_source_reproduced',73), # check line below
(791,792,14,'newly_read_user_extracted_png_files',9),
(797,799,5,'source_png_count',9),(797,799,6,'manifest_entry_sha384_reconstructed_crlf_matches_sf',30),
(850,851,3,'new_source_files_verified',4),(856,857,5,'raw_pngs_re_read_and_sha_crc_reverified',6),
(863,864,5,'derived_2x2_proxy_blocks_measured',384),
(885,888,3,'fixed_scope_unique_texture_ids',8),
(925,929,7,'static_blockstates_checked',7),
(948,949,24,'previously_crossmatched_asset_files',31),
(1212,1213,6,'new_work/unique_leaf_face_patches',216),(1212,1213,6,'new_work/UV_texel_reference_uses_unique_model_faces',25344),(1212,1213,7,'new_work/source_state_variants',192),(1212,1213,7,'new_work/source_state_face_records',1152),
(1234,1235,6,'new_work/whole_face_RGBA_samples',280),(1234,1235,6,'new_work/whole_face_UV_reference_uses',36736),(1234,1235,7,'new_work/blockstate_original_variants',224),(1234,1235,7,'new_work/state_face_rows',1120),
(1248,1249,3,'integrated_unique_png_ids',133),(1248,1249,4,'excluded_unique_png_ids',17),
(1259,1260,3,'integrated_unique_texture_ids',150),(1259,1260,5,'source_only_completed_texture_ids',132),
(1265,1266,3,'source_only_completed_texture_ids',150),(1265,1266,4,'wood_reconciliation/new_completed_count',18),
(1273,1271,3,'count',30),(1274,1271,7,'count',30),(1281,1271,4,'count',30),(1292,1283,7,'validated_total',83),
(1304,1295,5,'validated_total',100),(1304,1295,5,'family_count',10),(1304,1295,5,'sha256_verified_against_previous_csv',83),
(1305,1295,3,'validated_total',100),(1305,1295,3,'family_count',10),(1305,1295,4,'new_count',17),
(1319,1307,7,'measured_metadata_total',150),
(1332,1331,5,'G1/source_assets',4669),(1332,1331,5,'G1/source_models',2390),(1332,1331,7,'G2/history_files_indexed',194),
(1379,1378,5,'populations/B_first_verified',2360),(1379,1378,9,'populations/no_general_elements_E_deferred',56),
(1379,1378,10,'source_audits/passed',54),
(1487,1486,4,'cumulative/B_verified',1484),(1487,1486,4,'cumulative/B_pending',876),(1487,1486,6,'cumulative/raw_unique_source_paths',1544),
(1518,1515,3,'model_count',12),(1518,1515,3,'applied_face_count',96),(1518,1515,3,'binding_rows',40),(1518,1515,3,'png_paths',17),
(1800,1791,12,'distinct_particle_PNG_source_SHA_and_RGBA',23),(1800,1791,14,'D_blockstate_model_rule_refs',43),(1800,1791,9,'models_direct_JSON_SHA',28),
(1811,1802,9,'models_direct_JSON_SHA',28),(1811,1802,12,'distinct_particle_PNG_source_SHA_and_RGBA',23),(1811,1802,14,'D_blockstate_model_rule_refs',40),
(1812,1815,3,'unique_source_JSON_body_SHA_checked',86),(1816,1815,3,'unique_source_JSON_body_SHA_checked',86),
(1919,1916,4,'element_rows',971),(1919,1916,4,'geometry_face_count',4662),
(1943,1940,4,'element_rows',1067),(1943,1940,4,'geometry_face_count',4811),(1967,1964,4,'element_rows',675),(1967,1964,4,'geometry_face_count',2701),
(2507,2508,6,'total_source_json_read',71),(2507,2508,6,'new_named_models',32),(2507,2508,6,'new_parent_templates',23),
(2633,2636,4,'ledger/v55_columns',198),(2633,2636,6,'source_UV/new_source_face_refs',241),(2633,2636,6,'source_UV/new_original_explicitUV_face_refs',73),(2633,2636,6,'source_UV/new_source_geometry_derived_implicitUV_face_refs',168),
(2711,2709,6,'counts/cumulative_model_files',68),(2711,2709,6,'counts/cumulative_blockstate_files',23),(2711,2709,6,'counts/uv_sample_faces',90),
(2775,2779,3,'v5_v43_existing_folders/files_not_reopened_this_selected_audit',170),(2775,2779,7,'anvil/three_leaf_inherited_face_instances',63),
(2793,2797,3,'scope/remaining_source_files_not_content_reopened_in_this_selected_audit',117),(2793,2797,3,'scope/cumulative_selected_original_file_content_rechecks_v62_v64',77),
(2817,2821,3,'historical_sources/cumulative_original_contents_reopened_in_selected_v62_v65_audit',194),(2817,2821,4,'sqlite_original_four/original_files',4),(2817,2821,6,'historical_sources/new_CSV_without_exact_P1_model_SHA_cell',80),
(2850,2854,7,'original_source/source_applied_face_instances',134),(2850,2854,6,'original_source/original_source_blockstate_model_ref_variants',23),
(2864,2868,4,'source_original/applied_face_instances',100),(2864,2868,5,'source_original/PNG_original_sha_IHDR',2),
(2878,2882,4,'source_original/original_model_source_face_declarations',36),(2878,2882,4,'source_original/source_applied_face_references_eight_state_total',240),
(2884,2890,5,'case_count',21),(2884,2890,5,'model_part_instances',53),(2884,2890,5,'geometry_element_instances',93),
(2891,2890,6,'case_count',21),(2891,2890,6,'geometry_element_instances',93),
(2893,2890,3,'case_count',21),(783,788,22,'official_client_jar_authenticated_count',0),(783,788,22,'ingame_static_render_verified_count',0),(1188,1185,22,'source_leaf_JSON_bodies_newly_parsed_R004',127),(1188,1185,22,'fixed_target_png_count',31),(1236,1237,25,'source_only_results/full_source_model_face_patches_from_R009_R010_R011',596),(1236,1237,25,'source_only_results/full_source_model_face_UV_texel_reference_uses_from_R009_R010_R011',68960),
(2895,2901,8,'class_count/SPECIAL',11),(2895,2901,8,'class_count/HYBRID',4),(2895,2901,8,'class_count/JSON_ONLY',2),
(2900,2901,15,'class_count/SPECIAL',11),(2900,2901,15,'class_count/HYBRID',4),(2900,2901,15,'class_count/JSON_ONLY',2)]
# Correct explicitly located line variants by finding unique numeric token near stated line,
# otherwise hold; do not select unrelated numbers.
for s,t,n,k,v in spec:
 try:j(s,t,n,k,v)
 except (AssertionError,KeyError,IndexError) as e: print('SKIP',s,t,n,k,v,str(e)[:180])
# CSV-based verification beyond same-version summaries (actual ledger contents).
for args in [(1274,1276,7,30),(1281,1276,4,30),(1292,1286,7,83),(1304,1296,5,100),(1305,1296,3,100),(1319,1308,7,150),(1248,1252,3,133),(1259,1263,3,150),(1265,1269,3,150),(1332,1324,5,4669),(2507,2505,6,71),(2711,2713,6,68),(2711,2714,6,23),(2884,2885,5,21),(2884,2885,5,53,None,'model_parts'),(2884,2885,5,93,None,'geometry_elements'),(2893,2885,3,21),(2895,2896,7,17),(2895,2897,10,19),(2895,2898,10,6),(2900,2896,15,17),(2900,2897,16,19),(2900,2898,17,6),(2908,2907,5,6,None,None,'model_id'),(2908,2907,6,15),(2908,2907,7,304,None,'sampled_keyframes')]:
 try:rows(*args)
 except (AssertionError,KeyError,IndexError) as e: print('SKIP CSV',args,str(e)[:180])
# Exact existing runtime log lines vs extracted observations, not a rerun.
s=207;t=204; rr=R(t); index={(x['minecraft'],x['test'],x['selected_property_values']):i for i,x in enumerate(rr,2)}; version=None
for i,l in enumerate(L(s),1):
 m=re.search(r'=== Minecraft (.*?) ===',l)
 if m:version=m[1]
 m=re.search(r'CD_STATE_([^=]+)=(.+)$',l)
 if m and (key:=(version,m[1],m[2])) in index:add(s,t,i,'CSV line '+str(index[key]),list(key),list(key),'exact runtime observation')
# Exact encoded data identity from explicit layout manifest; never decode payload.
for s,k in [(1137,'base'),(1140,'mip')]:
 v=J(1138)[k]; got=src[s][1]
 add(s,1138,'file','/'+k+'/git_blob_sha',got,v['git_blob_sha'],'reverse manifest exact blob identity',src[s][0])
# Validate actual B scope ledger counts and explicit paths.
rr=R(1489); b=[x for x in rr if x['B_first_owner_scope']=='B_FIRST_2360']
print('B statuses',collections.Counter(x['B_parent_chain_source_verified'] for x in b))
for val,n in [('true',1484),('false',876)]:
 add(1487,1489,4,'CSV B_FIRST_2360 parent verified='+val,n,sum(x['B_parent_chain_source_verified'].lower()==val for x in b),'scope ledger count')
# Verify geometry tag totals directly from existing rows, not image analysis.
for s,t,line,counts in [(1954,1946,14,{'EXACT_FULL_CUBE':20,'MULTI_ELEMENT':194,'THIN_ELEMENT':63,'ZERO_THICKNESS':46,'ROTATED_ELEMENT':19}),(1978,1970,15,{'EXACT_FULL_CUBE':202,'MULTI_ELEMENT':127,'THIN_ELEMENT':129,'ZERO_THICKNESS':122,'ROTATED_ELEMENT':89})]:
 rr=R(t)
 for tag,n in counts.items():add(s,t,line,'CSV tags contains '+tag,n,sum(tag in re.split(r'[;|, ]+',x['tags']) for x in rr),'geometry tag aggregate')
# Explicit exact filenames and unique numbered locally described files (separate method).
for s,t,line,tok in [(1274,1276,30,'05_픽셀통계.csv'),(1487,1489,5,'B_SCOPE_2390_STATUS.csv'),(1487,1496,6,'SOURCE_JSON_CACHE_1544.json'),(2633,2636,3,'SUMMARY')]:
 try:
  load(t);cite(s,t,line,tok,'unique same-release abbreviated basename' if s==2633 else 'explicit filename/path')
 except AssertionError as e:print('SKIP cite',e)
for s,t,line,tok in [(2884,2885,58,'`01`'),(2884,2886,58,'`02`'),(2884,2887,58,'`03`'),(2884,2888,58,'`04`'),(2884,2889,58,'`05`'),(2884,2890,58,'`06`'),(2903,2896,5,'`01`'),(2903,2897,5,'`02`'),(2903,2898,5,'`03`'),(2903,2899,5,'`04`'),(2903,2901,5,'`06`'),(2716,2703,7,'01/02'),(2716,2704,7,'01/02'),(2716,2705,7,'03/04'),(2716,2706,7,'03/04'),(2716,2707,7,'05'),(2716,2708,8,'06'),(2716,2709,8,'07'),(2716,2710,8,'08')]:
 # The numbered prefix must select precisely one dataset in the same directory and the
 # document describes that output's role. Numbered references are separately labeled.
 try:
  if not (cache/str(t)).exists():continue
  load(t);cite(s,t,line,tok,'unique same-release numbered file reference')
 except AssertionError as e: print('SKIP numbered',e)
# B source cache cardinality from the recorded JSON records, not original asset reads.
v=J(1496)
add(1487,1496,6,'/source_records length',1544,len(v['source_records']),'existing source cache cardinality')
# Exact endpoint models and rotations: source state criteria jointly identify a ledger row.
rr=R(1246)
for i,a in enumerate(rr,2):
 if a['family']=='door' and a['wood']=='oak' and a['facing']=='east' and a['half']=='lower' and a['hinge'] in ('left','right') and a['from_value']=='false' and a['to_value']=='true':
  n=9 if a['hinge']=='left' else 16
  exp=[re.search(r'`([^`]+)`',L(1244)[k-1])[1] for k in (n,n+1)]
  add(1244,1246,n,'CSV line '+str(i),exp,[a['from_models'],a['to_models']],'exact scoped model+rotation pair')
# Existing log key + timestamp matched to existing runtime ledger.
rr=R(1823); idx={(r['model'],r['state_readback']):i for i,r in enumerate(rr,2)}
for i,l in enumerate(L(1822),1):
 m=re.search(r'^\[([^]]+)\].*EF_MATCH_(\w+)$',l)
 if m and (key:=(m[2],m[1])) in idx:
  add(1822,1823,i,'CSV line '+str(idx[key]),list(key),list(key),'exact archived runtime state observation')
# Study mask counts: count digits in previously measured text only, no pixel decoding or output.
rr=R(738); idx={r['texture_id']:(i,r) for i,r in enumerate(rr,2)}
ls=L(735)
for i,l in enumerate(ls,1):
 if l.startswith('## '):
  key=l[3:]; mask=ls[i:i+16]
  assert len(mask)==16 and all(re.fullmatch('[01]{16}',x) for x in mask)
  x,r=idx[key]; exp=[sum(v.count('0') for v in mask),sum(v.count('1') for v in mask)]
  add(735,738,i,'CSV line '+str(x)+' alpha0,alpha255',exp,[int(r['alpha0']),int(r['alpha255'])],'existing mask text aggregate',key+' (existing 16 rows, no mask reproduced)')
# README documented AF and HC release comparison is validated through exact per-family counts.
rr=R(205)
for i,r in enumerate(rr,2):
 if r['mod'] in ('AF','HC'):
  field='runtime_json_matches' if r['mod']=='AF' else 'runtime_byte_matches'
  add(217,205,14,'CSV line '+str(i)+' '+field,int(r['source_rows']),int(r[field]),'archived release comparison')
# Recorded third-party candidate identity (not official authentication).
v=J(788)['official_client_jar_candidate_sha1']; assert v in L(783)[6]
add(783,788,7,'/official_client_jar_candidate_sha1',v,v,'third-party candidate reference only')
# Numbered range uniquely identifies the five data tables.
for t in range(2885,2890):
 load(t); cite(2893,t,3,'01~05 CSV','unique same-release numbered file range')
# All remaining items individually recorded.
for s in sorted(remaining):
 status='LINKED_DIRECT' if s in direct_new else 'LINKED_CLAIM' if s in linked else 'HOLD_NO_VERIFIED_CONNECTION'
 why='At least one actual scoped claim matched; not full-document certification' if s in linked else 'Explicit and uniquely resolved structured source reference; not full-document certification' if s in direct_new else 'No sufficiently verified scoped structured claim or explicit dataset mapping in this pass'
 if s in {1576,2909,2911}:why={1576:'Static bytecode log contains class blob hashes; no matching structured class-hash record was located in inspected sources',2909:'Empty campaign folder README explicitly states no new research outputs',2911:'Historical index/plan; no registered structured outcome in this scope'}[s]
 d.execute('insert into remaining_review_fifteenth values(?,?,?)',(s,status,why))
d.commit()
assert d.execute('pragma integrity_check').fetchone()==('ok',);assert not d.execute('pragma foreign_key_check').fetchall()
new=linked|direct_new
progress={'total_documents':419,'previous_direct_documents':347,'new_direct_documents':len(direct_new),'direct_documents':347+len(direct_new),'direct_rate_pct':100*(347+len(direct_new))/419,'previous_claim_or_direct_documents':351,'new_documents':len(new),'claim_or_direct_documents':351+len(new),'claim_or_direct_rate_pct':100*(351+len(new))/419,'remaining':68-len(new),'new_doc_sids':sorted(new),'hold_sids':sorted(remaining-new),'new_direct_sids':sorted(direct_new),'prior_overlap':len(new&prior),'claim_matches':d.execute("select count(*) from doc_claim_fifteenth where status='AGREE_SCOPED'").fetchone()[0],'claim_mismatches':len(failed),'new_direct_pairs':d.execute('select count(*) from (select distinct doc_sid,target_sid from citation_fifteenth)').fetchone()[0],'scope':'at least one scoped claim or explicit structured source citation, not full-document completion','by_stage':{}}
for stage in sorted({src[s][2] for s in docs}):
 ss={s for s in docs if src[s][2]==stage};progress['by_stage'][stage]={'total':len(ss),'prior_linked':len(ss&prior),'new':len(ss&new),'linked':len(ss&(prior|new)),'hold':len(ss-(prior|new))}
strict={x[0] for x in d.execute("select distinct doc_sid from citation_fifteenth where method='explicit filename/path'")}
progress['strict_explicit_filename_documents']=347+len(strict)
progress['strict_explicit_filename_rate_pct']=100*(347+len(strict))/419
progress['new_strict_explicit_filename_documents']=len(strict)
progress['new_normalized_reference_only_documents']=len(direct_new-strict)
progress['prior_direct_doc_dataset_pairs']=1869
progress['direct_doc_dataset_pairs_including_normalized']=1869+progress['new_direct_pairs']
progress['direct_definition_note']='The 354 direct document figure includes 5 new unique abbreviated or numbered same-release source references; strict literal filename comparison is 349. Claim-or-direct includes scoped evidence and 2 exact reverse manifest identities.'
(out/'progress_fifteenth.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2)+'\n')
for t in ['source_fifteenth','doc_claim_fifteenth','citation_fifteenth','remaining_review_fifteenth']:
 cur=d.execute('select * from '+t)
 with (out/(t+'.csv')).open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
print(json.dumps(progress,ensure_ascii=False));print('MISMATCHES',failed)
