"""Crosswalk existing F/G records, not a new asset measurement."""
import gzip,csv,json,sqlite3,hashlib,sys,re,collections
from pathlib import Path
old,cache,out=map(Path,sys.argv[1:4]); out.mkdir(exist_ok=True)
assert not (out/'linked_3e_fourteenth.sqlite').exists()
base=sqlite3.connect(old)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dumps(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
assert sha(old)=='cc4f488ff4412ac19a2f75f678996969746f9d1360d29b4677c3eb79a849481c'
db=sqlite3.connect(out/'linked_3e_fourteenth.sqlite')
db.executescript("""
create table source_fourteenth(sid integer primary key,path text not null,blob text not null,sha256 text not null,bytes integer not null);
create table mod_crosswalk_fourteenth(kind text not null, left_sid integer not null,left_locator text not null,right_sid integer not null,right_locator text not null,identity text not null,compared_fields text not null,discrepancies text not null,status text not null,primary key(kind,left_sid,left_locator,right_sid,right_locator),foreign key(left_sid) references source_fourteenth(sid),foreign key(right_sid) references source_fourteenth(sid));
""")
used=set(); cache_rows={}
def load(s):
 if s not in used:
  path,blob=base.execute('select path,blob from source_snapshot where sid=?',(s,)).fetchone()
  b=(cache/str(s)).read_bytes()
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob,(s,path)
  db.execute('insert into source_fourteenth values(?,?,?,?,?)',(s,path,blob,sha(cache/str(s)),len(b)));used.add(s)
 return cache/str(s)
def R(s,key):
 p=load(s); f=gzip.open(p,'rt',encoding='utf-8-sig',newline='') if p.read_bytes()[:2]==b'\x1f\x8b' else p.open(encoding='utf-8-sig',newline=''); r=list(csv.DictReader(f)); f.close()
 d={x[key]:(i,x) for i,x in enumerate(r,1)}
 assert len(d)==len(r),(s,key)
 return d
def J(s):return json.loads(load(s).read_text())
def add(kind,ls,ll,rs,rl,ident,fields,hold=False):
 load(ls);load(rs)
 bad={k:v for k,v in fields.items() if v[0]!=v[1]}
 status='MISMATCH_HOLD' if bad else ('AGREE_EXPLICIT_HOLD' if hold else 'AGREE_SCOPED')
 db.execute('insert into mod_crosswalk_fourteenth values(?,?,?,?,?,?,?,?,?)',(kind,ls,str(ll),rs,str(rl),ident,dumps(fields),dumps(bad),status))
def same(a,b,keys):return {k:[a[k],b[k]] for k in keys}
def pairs(a,b,fields):
 return {x:[a[x],b[y]] for x,y in fields}
def yes(v):return v.lower() in ('true','yes','1')
def count(v):return 0 if v in ('N/A','') else int(v)
def j(v):return json.loads(v) if v else None
def multi(s,keys):
 p=load(s)
 with p.open(encoding='utf-8-sig',newline='') as f:r=list(csv.DictReader(f))
 d={tuple(x[k] for k in keys):(i,x) for i,x in enumerate(r,1)}
 assert len(d)==len(r),(s,keys)
 return d
def agg(s,pointer,expected,rs,actual,loc='all rows'):
 add('ledger_aggregate',s,pointer,rs,loc,pointer,{'value':[expected,actual]})
M=R(149,'model_key');I=R(189,'model_key');assert set(M)==set(I) and len(M)==16572
for key,(i,m) in M.items():
 j,x=I[key]
 add('mod_C_F_model_identity',149,i,189,j,key,pairs(m,x,[('mod','mod'),('minecraft','minecraft'),('model_id','resource_id'),('path','source_path'),('source_hash','source_sha'),('entry','entry_id'),('geometry_status','evidence_grade')]),m['geometry_status'] not in ('LOCAL','VANILLA'))
# Scope lineage: source pin per model group, not new original verification.
scope=J(197)['source_records']
for mod in ('AF','HC','MACAW'):
 group=[x for _,x in I.values() if x['mod']==mod]
 expected=scope[mod].get('pin',scope[mod].get('sha256'))
 agg(197,'/source_records/'+mod+'/pin_or_sha256',expected,189,sorted({x['source_pin'] for x in group})[0],'group '+mod)
# Earlier Handcrafted authored direct records against the later parent join; validate all eight file bodies against source SHA.
HC=R(97,'source_path');seen=set()
for sid in range(88,96):
 for path,(i,a) in R(sid,'source_path').items():
  j,b=HC[path];assert path not in seen;seen.add(path)
  add('HC_authored_parent_join',sid,i,97,j,path,pairs(a,b,[('model_id','model_id'),('independent_blob_sha','verified_original_sha'),('declared_parent','original_parent'),('own_elements','own_elements'),('own_faces','own_faces')]),b['parent_status']=='EXTERNAL_MINECRAFT_REFERENCE')
assert set(HC)==seen
# A/B historic source inventory vs D current state index; distinguish Macaw later acquisition.
B=multi(87,['mod_id','blockstate_id']);D=multi(153,['mod','state_id'])
for key,(i,a) in B.items():
 if key not in D:continue
 j,b=D[key]
 add('mod_B_D_state_identity',87,i,153,j,'|'.join(key),pairs(a,b,[('source_path','path'),('git_blob_sha','source_sha'),('bytes','bytes')]))
# 47 fixed case and 52 option records linked across 1-3/1-4/1-5.
S=R(175,'case');Q=R(176,'case');U=R(468,'case');C=R(491,'case');W=R(499,'case')
assert set(S)==set(Q)==set(U)==set(C);assert len(S)==47
for case,(i,s) in S.items():
 j,q=Q[case];k,u=U[case];l,c=C[case];widx,w=W[case]
 add('mod_E_sample_selection',175,i,176,j,case,same(s,q,['category','mod','block','state','reason']))
 add('mod_E_UV_case_projection',175,i,468,k,case,pairs(s,u,[('category','category'),('mod','mod'),('block','block'),('state','state'),('model_applications','model_applications'),('effective_elements','elements'),('effective_faces','total_faces'),('zero_thickness_elements','zero_thickness_elements')]))
 add('mod_UV_comparison_scope',468,k,491,l,case,pairs(u,c,[('category','category'),('mod','mod'),('state','assignment'),('model_applications','applications'),('total_faces','faces')]))
 add('mod_UV_comparison_case',468,k,499,widx,case,pairs(u,w,[('category','category'),('mod','cohort'),('model_applications','applications'),('elements','elements'),('total_faces','faces'),('zero_thickness_elements','zero_thickness_elements'),('sampled_faces','faces_measured')]))
F=multi(183,['sample_id','rule_index','option_index']);H=multi(479,['case','rule_index','option_index']);P=multi(497,['case','rule_index','option_index'])
assert set(F)==set(H) and len(F)==52
for key,(i,f) in F.items():
 j,h=H[key];k,p=P[key]
 add('mod_F_UV_option_projection',183,i,479,j,'|'.join(key),same(f,h,['category','mod','state_id','state_sha','model_key','model_sha','provider_key','provider_sha','x','y'])|{'uvlock':[yes(f['uvlock']),yes(h['uvlock'])]})
 add('mod_UV_1_5_option_projection',479,j,497,k,'|'.join(key),pairs(h,p,[('category','category'),('mod','cohort'),('state_sha','state_sha'),('model_key','model'),('model_sha','model_sha'),('provider_key','provider'),('provider_sha','provider_sha'),('x','x'),('y','y'),('uvlock','uvlock'),('face_instances','faces')]))
 for role in ('model','provider'):
  key2=f[role+'_key']
  if key2 in M:
   n,m=M[key2]
   add('mod_candidate_catalog_'+role,183,i,149,n,'|'.join(key),{'source_hash':[f[role+'_sha'],m['source_hash']]},m['geometry_status'] not in ('LOCAL','VANILLA'))
# 1-5 controls: exact source path/SHA and selected options (not engine state)
V=multi(493,['control','rule_index','option_index']);A=R(494,'path')
for key,(i,v) in V.items():
 j,p=P[key]
 add('vanilla_control_application',493,i,497,j,'|'.join(key),pairs(v,p,[('categories','category'),('properties','state'),('state_path','state_path'),('state_git_blob_sha1','state_sha'),('model_path','model_path'),('model_git_blob_sha1','model_sha'),('geometry_provider','provider_path'),('provider_git_blob_sha1','provider_sha'),('elements','elements'),('faces','faces'),('x','x'),('y','y'),('uvlock','uvlock'),('weight','weight')]),p['geometry_status']!='STATIC_SOURCE')
 for role in ('state','model','provider'):
  path=v['geometry_provider' if role=='provider' else role+'_path']
  if path in A:
   k,a=A[path]
   add('vanilla_control_source_'+role,493,i,494,k,'|'.join(key),{'sha':[v[role+'_git_blob_sha1'],a['git_blob_sha1']]})
# 1-5 findings and phase 2 review conditions. Scope-limit stays explicit.
N=R(508,'finding_id');JH=R(524,'finding_id');JQ=R(529,'finding_id')
for key,(i,n) in N.items():
 j,h=JH[key];k,q=JQ[key]
 hold=h['disposition']=='SCOPE_LIMIT_ONLY'
 add('finding_handoff_projection',508,i,524,j,key,same(n,h,[x for x in n if x!='finding_id']),hold)
 add('finding_review_condition_projection',524,j,529,k,key,same(h,q,['runtime_checks','review_condition']),hold)
# Compare model, state and texture population counts and recorded dispositions.
L=R(181,'texture_id');chair=R(188,'resource_id');prior=J(415);g=J(197)
for key,actual,rs in [('models',len(M),149),('blockstates',len(D),153)]:agg(197,'/families/'+key,g['families'][key],rs,actual)
agg(415,'/texture_id_version_pairs',prior['texture_id_version_pairs'],181,len({(x['texture_id'],x['minecraft']) for _,x in L.values()}))
agg(415,'/handoff_dispositions',prior['handoff_dispositions'],181,dict(collections.Counter(x['disposition'] for _,x in L.values())))
agg(415,'/new_candidate_source_counts',prior['new_candidate_source_counts'],181,dict(collections.Counter(x['source_id'] for _,x in L.values() if x['disposition']=='PNG_UV_CANDIDATE')))
agg(415,'/new_candidate_static_face_instances',prior['new_candidate_static_face_instances'],181,sum(int(x['face_instances']) for _,x in L.values() if x['disposition']=='PNG_UV_CANDIDATE'))
agg(415,'/v24_chair_texture_dispositions',prior['v24_chair_texture_dispositions'],188,dict(collections.Counter(x['disposition'] for _,x in chair.values())))
for sid in (139,184):
 a=J(sid)
 for key,rs,val in ([('model_path_sha_and_b_row_matches',149,len(M)),('effective_element_instances',149,sum(int(x['effective_elements']) for _,x in M.values())),('effective_face_instances',149,sum(int(x['effective_faces']) for _,x in M.values()))] if sid==139 else [('mod_models',149,len(M)),('blockstates',153,len(D)),('comparison_candidates',183,len(F)),('texture_records',181,len(L))]):agg(sid,'/'+key,a[key],rs,val)
a=J(157)
for key,col in [('states',None),('rules','rule_count'),('options','option_count'),('references_LOCAL','local'),('references_VANILLA_JAR','vanilla_jar'),('references_UNRESOLVED_MODEL_REF','unresolved'),('multipart_assignments','multipart_assignments'),('variant_assignments','variant_observed_domain_assignments'),('variant_gaps','variant_observed_domain_gaps'),('variant_overlaps','variant_observed_domain_overlaps')]:
 agg(157,'/'+key,a[key],153,len(D) if col is None else sum(int(x[col]) for _,x in D.values()))
a=J(169)
for key,rs,val in [('cases',175,len(S)),('sampled_state_files',177,len(R(177,'state_id'))),('model_applications',183,len(F)),('element_instances',170,len(multi(170,['case','rule_index','model_key','element_index'])))]:agg(169,'/'+key,a[key],rs,val)
a=J(490)
for key,rs,val in [('mod_applications',479,len(H)),('mod_cases',491,len(C)),('mod_category_count',491,len({x['category'] for _,x in C.values()})),('mod_faces',491,sum(int(x['faces']) for _,x in C.values()))]:agg(490,'/'+key,a[key],rs,val)
for key in ('animated_faces','static_faces','zero_uv_faces'):agg(490,'/mod_face_disposition/'+key,a['mod_face_disposition'][key],491,sum(int(x[key]) for _,x in C.values()))
a=J(502)
for key,rs,val in [('applications',497,len(P)),('elements',500,len(multi(500,['case','rule_index','option_index','element_index']))),('faces',499,sum(int(x['faces']) for _,x in W.values())),('mod_face_rows_reconciled',491,sum(int(x['faces']) for _,x in C.values())),('vanilla_applications_reconciled',493,len(V))]:agg(502,'/'+key,a[key],rs,val)
a=J(509)
for key,rs,val in [('case_count',499,len(W)),('category_count',507,len(R(507,'category'))),('finding_count',508,len(N)),('classifications',508,dict(collections.Counter(x['classification'] for _,x in N.values())))]:agg(509,'/'+key,a[key],rs,val)
a=J(523);agg(523,'/handoff_dispositions',a['handoff_dispositions'],524,dict(collections.Counter(x['disposition'] for _,x in JH.values())))
# G six individual audit records matched to final per-entry summaries.
gg=J(2274)
for e,sid in enumerate([2085,2124,2218,2232,2245,2257],1):
 a=J(sid)
 if e==1:
  q=a['counts']; mapping=dict(count='queue_rows',elements='geometry_applied_elements',faces='source_face_refs',uv='C_explicit_UV_rederived',bound='C_png_linked_face_rows',unbound='C_unbound_face_rows',E='E_exception_models',D='D_original_model_options',Cpng='C_RGBA_prior_provenance_PNG',Gnew='C_not_prior_C_PNG',mcmeta='PNG_mcmeta_sha_json_verified');ptr='/counts/'
 elif e==2:
  q=a['population_counts']|{'mcmeta_count':a['mcmeta_count']};mapping=dict(count='source_records',elements='model_elements',faces='model_faces',uv='explicit_uv',bound='bound_faces',unbound='unbound_faces',E='models_E',D='D_source_options',Cpng='PNG_C_prior_verified',Gnew='PNG_outside_C',mcmeta='mcmeta_count');ptr='/population_counts/'
 else:
  q=a['counts'];mapping=dict(count='source_paths',elements='elements',faces='faces',uv='face_explicit_UV',bound='face_PNG_bound',unbound='face_template_unbound',E='models_E',D='D_options',Cpng='PNG_C_prior_and_RGBA_matched',Gnew='PNG_C_outside_new_G_only',mcmeta='mcmeta_json_direct_read');ptr='/counts/'
 for key,col in mapping.items():
  add('G_entry_final_recount',sid,('/mcmeta_count' if e==2 and key=='mcmeta' else ptr+col),2274,'/per_entry/'+str(e-1)+'/'+key,'entry'+str(e)+':'+key,{'value':[q[col],gg['per_entry'][e-1][key]]})
# Explicit report claim evidence: extract numbers from designated phrase and verify same historic scope; not a direct filename citation.
def report(sid,needle,pattern,rs,pointer,actual):
 lines=[(i,l) for i,l in enumerate(load(sid).read_text().splitlines(),1) if needle in l];assert len(lines)==1,(sid,needle,lines)
 i,line=lines[0];match=re.search(pattern,line);assert match,(sid,line,pattern)
 expected=int(match.group(1).replace(',',''))
 add('report_claim_audit',sid,str(i)+':'+needle+':'+pointer,rs,pointer,needle,{'reported_value':[expected,actual]})
a=J(31)
for needle,pat,key in [('JSON 22/22',r'JSON (\d+)/22','source_rehashed'),('JSON 22/22',r'총 (\d+)개','A_original_applies'),('미조사 후보',r'= (\d+)`개','prior_uninspected'),('미조사 후보',r'고유\) (\d+)','unique_referenced_model_refs'),('v24 예외',r'예외 (\d+)건','exception_reproduced')]:report(34,needle,pat,31,'/counts/'+key,a['counts'][key])
a=J(43)
for needle,pat,key in [('authored **120/120**',r'authored \*\*(\d+)/','authored_tree_matched'),('authored **120/120**',r'generated 표본 \*\*(\d+)/','generated_tree_matched'),('authored **120/120**',r'표본 (\d+)/136','original_bytes_rehashed'),('Handcrafted 선행 PNG',r'PNG \*\*(\d+)개','prior_png'),('Handcrafted 선행 PNG',r'구역 \*\*(\d+)개','prior_rgba_face_regions'),('Handcrafted 선행 PNG',r'누적 PNG \*\*(\d+)','crossmod_prior_png'),('Handcrafted 선행 PNG',r'면RGBA \*\*(\d+)','crossmod_prior_face_rgba')]:report(44,needle,pat,43,'/metrics/'+key,a['metrics'][key])
a=J(96)
for needle,pat,pointer,val in [('모델 JSON **121/121**',r'JSON \*\*(\d+)/','/byte_level_verified',a['byte_level_verified']),('자체 요소',r'요소 \*\*(\d+)개','/stats/own_elements',a['stats']['own_elements']),('자체 요소',r'faces \*\*(\d+)개','/stats/own_faces',a['stats']['own_faces']),('기존 A authored120',r'SHA (\d+)/120','/prior_A_authored_matched',a['prior_A_authored_matched']),('별도 원본 증거 CSV',r'CSV (\d+)개','/evidence_files',len(a['evidence_files']))]:report(98,needle,pat,96,pointer,val)
for key,val in gg['counts'].items():
 if isinstance(val,int):report(2273,'- '+key+':',r': (\d+)$',2274,'/counts/'+key,val)
db.commit()
for table in ['source_fourteenth','mod_crosswalk_fourteenth']:
 cur=db.execute('select * from '+table+' order by 1,2,3')
 with (out/(table+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
roll=db.execute('select kind,status,count(*) from mod_crosswalk_fourteenth group by 1,2 order by 1,2').fetchall()
with (out/'rollup_fourteenth.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['kind','status','records']);w.writerows(roll)
assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
assert not db.execute('pragma foreign_key_check').fetchall()
print(*roll,sep='\n');print('sources',len(used));print('fields',sum(len(json.loads(x[0])) for x in db.execute('select compared_fields from mod_crosswalk_fourteenth')))
print('mismatches',db.execute("select identity,kind,discrepancies from mod_crosswalk_fourteenth where status='MISMATCH_HOLD' limit 20").fetchall())
