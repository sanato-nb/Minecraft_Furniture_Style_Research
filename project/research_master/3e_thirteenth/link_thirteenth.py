"""Crosswalk existing F/G records, not a new asset measurement."""
import csv,json,sqlite3,hashlib,sys,re,collections
from pathlib import Path
old,cache,out=map(Path,sys.argv[1:4]); out.mkdir(exist_ok=True)
assert not (out/'linked_3e_thirteenth.sqlite').exists()
base=sqlite3.connect(old)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dumps(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
assert sha(old)=='8adcf71f2f972be9ba0c8d1fc1da56b8c61b2523ade25ea3277c8ec9e7a5f314'
db=sqlite3.connect(out/'linked_3e_thirteenth.sqlite')
db.executescript("""
create table source_thirteenth(sid integer primary key,path text not null,blob text not null,sha256 text not null,bytes integer not null);
create table fg_crosswalk_thirteenth(kind text not null, left_sid integer not null,left_locator text not null,right_sid integer not null,right_locator text not null,identity text not null,compared_fields text not null,discrepancies text not null,status text not null,primary key(kind,left_sid,left_locator,right_sid,right_locator),foreign key(left_sid) references source_thirteenth(sid),foreign key(right_sid) references source_thirteenth(sid));
""")
used=set(); cache_rows={}
def load(s):
 if s not in used:
  path,blob=base.execute('select path,blob from source_snapshot where sid=?',(s,)).fetchone()
  b=(cache/str(s)).read_bytes()
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob,(s,path)
  db.execute('insert into source_thirteenth values(?,?,?,?,?)',(s,path,blob,sha(cache/str(s)),len(b)));used.add(s)
 return cache/str(s)
def R(s,key):
 r=list(csv.DictReader(load(s).open(encoding='utf-8-sig',newline='')))
 d={x[key]:(i,x) for i,x in enumerate(r,1)}
 assert len(d)==len(r),(s,key)
 return d
def J(s):return json.loads(load(s).read_text())
def add(kind,ls,ll,rs,rl,ident,fields,hold=False):
 load(ls);load(rs)
 bad={k:v for k,v in fields.items() if v[0]!=v[1]}
 status='MISMATCH_HOLD' if bad else ('AGREE_EXPLICIT_HOLD' if hold else 'AGREE_SCOPED')
 db.execute('insert into fg_crosswalk_thirteenth values(?,?,?,?,?,?,?,?,?)',(kind,ls,str(ll),rs,str(rl),ident,dumps(fields),dumps(bad),status))
def same(a,b,keys):return {k:[a[k],b[k]] for k in keys}
def pairs(a,b,fields):
 return {x:[a[x],b[y]] for x,y in fields}
def yes(v):return v.lower() in ('true','yes','1')
def count(v):return 0 if v in ('N/A','') else int(v)
def j(v):return json.loads(v) if v else None
A=R(1324,'full_source_path');G=R(2272,'path');U=R(1835,'source_path');V=R(1837,'source_path')
assert set(A)==set(G) and len(A)==4669
assert set(U)==set(V) and len(V)==2390
assert set(V)=={p for p,(_,a) in A.items() if a['asset_type']=='block_model_json'}
for path,(i,a) in A.items():
 k,g=G[path]
 add('A_G_asset_identity',1324,i,2272,k,path,{'type':[a['asset_type'].upper(),g['type']],'recorded_git_sha':[a['git_blob_sha'],g['sha']]})
for path,(i,v) in V.items():
 k,u=U[path];l,a=A[path]
 stable=[x for x in u if x not in ('source_path','F_record_status','F_PNG_first_frame_observed','F6_visual_pending')]
 add('F_global_history_stable_projection',1837,i,1835,k,path,same(v,u,stable),yes(v['E_exception']) or v['F3_exception_status']=='NO_BOUND_PNG_EXPLICIT_NOT_DETERMINED')
 add('F_global_A_identity',1837,i,1324,l,path,{'model_sha':[v['git_blob_sha'],a['git_blob_sha']],'priority':[v['priority'],a['model_priority']]})
B=R(1858,'source_path');P=R(1859,'source_path');T=R(1876,'model_path');S=R(1878,'source_path')
assert set(B)==set(P)==set(T)==set(S)
entry_styles={}
for path,(i,s) in S.items():
 k,b=B[path];l,p=P[path];m,t=T[path]
 hold=bool(s['E_exception_source_type']) or s['F_original_PNG_visual_observed']!='YES_SOURCE_FIRST_FRAME'
 add('F_style_geometry',1878,i,1858,k,path,pairs(s,b,[('git_blob_sha','git_blob_sha'),('B_geometry_provider_path','geometry_provider'),('B_geometry_provider_sha','provider_git_sha'),('applied_element_count','applied_elements'),('applied_face_refs_from_B','B_element_face_sum'),('C_applied_face_refs_prior','C_prior_face_count'),('zero_thickness_element_count','zero_thickness_elements'),('thin_element_count_le_1','thin_le_1_elements'),('rotated_element_count','rotated_elements'),('inverted_element_count','inverted_elements'),('outside_0_16_element_count','outside_bounds_elements'),('bbox_min','bbox_min'),('bbox_max','bbox_max'),('bbox_extent','bbox_extent'),('geometry_tags','geometry_tags'),('primary_geometry_archetype','primary_archetype')]),hold)
 add('F_style_source',1878,i,1859,l,path,pairs(s,p,[('git_blob_sha','git_blob_sha'),('F_queue_index','F_queue_index'),('F_original_source_snapshot','source_snapshot')])|{'E_exception':[bool(s['E_exception_source_type']),yes(p['E_source_exception'])],'source_sha_recorded':[yes(s['original_F_json_SHA_matches']),p['original_source_sha_match']=='PASS']},hold)
 add('F_style_texture',1878,i,1876,m,path,{'sha':[s['git_blob_sha'],t['model_sha']],'direct_PNG_paths':[sorted(j(s['F_direct_source_PNG_paths']) or []),sorted(j(t['F_direct_source_PNG_paths']) or [])],'direct_PNG_count':[s['F_direct_source_PNG_count'],t['F_direct_source_PNG_count']],'visual_flag':[s['F_original_PNG_visual_observed']=='YES_SOURCE_FIRST_FRAME',yes(t['F_original_PNG_image_directly_seen'])]},hold)
 entry_styles[path]=(1878,i,s,1)
for entry,geo,src,tex,style in [(2,1896,1897,1901,1903),(3,1922,1923,1927,1929),(4,1946,1947,1951,1953),(5,1970,1971,1975,1977)]:
 B=R(geo,'model_path');P=R(src,'model_path');T=R(tex,'model_path');S=R(style,'model_path')
 assert set(B)==set(P)==set(T)==set(S)
 for path,(i,s) in S.items():
  k,b=B[path];l,p=P[path];m,t=T[path]
  hold=yes(s['E_exception']) or s['F_PNG_first_frame_observed']!='YES_SOURCE_FIRST_FRAME'
  add('F_style_geometry',style,i,geo,k,path,same(s,b,[x for x in b if x!='model_path']),hold)
  add('F_style_source',style,i,src,l,path,same(s,p,[x for x in p if x!='model_path']),hold)
  key='F_original_PNG_paths_json' if entry==2 else 'F_original_PNG_paths_sha_json'
  x=j(s['source_PNG_paths_json']) or []; y=j(t[key]) or []
  # Compare unique addresses, not per-face repetition. Entry2 has only paths.
  xt=sorted({tuple(v) if isinstance(v,list) else v for v in x});yt=sorted({tuple(v) if isinstance(v,list) else v for v in y})
  add('F_style_texture',style,i,tex,m,path,{'model_sha':[s['model_sha'],t['model_sha']],'PNG_set':[xt,yt],'face_rows':[s['C_prior_face_rows'],t['C_prior_face_rows']],'observed_flag':[s['F_PNG_first_frame_observed'],t['F_first_frame_direct_visual_observed']]},hold)
  assert path not in entry_styles;entry_styles[path]=(style,i,s,entry)
assert len(entry_styles)==2012
for path,(i,s) in R(2021,'model_path').items():
 assert path not in entry_styles;entry_styles[path]=(2021,i,s,6)
assert set(entry_styles)==set(V)
for path,(sid,i,s,e) in entry_styles.items():
 k,v=V[path]
 if e==1:
  fields={'model_sha':[s['git_blob_sha'],v['git_blob_sha']],'priority':[s['priority'],v['priority']],'queue_index':[s['F_queue_index'],v['F_queue_index']],'source_direct':[s['original_F_json_direct_read'],v['source_json_direct']],'E_exception':[bool(s['E_exception_source_type']),yes(v['E_exception'])],'D_direct':[s['D_direct_selected'],v['D_direct_selected']],'elements':[count(s['applied_element_count']),int(v['elements_prior_or_measured'])],'faces':[count(s['C_applied_face_refs_prior']),int(v['C_faces_prior_or_measured'])],'archetype':[s['primary_geometry_archetype'],v['archetype']],'provider_path':[s['B_geometry_provider_path'],v['geometry_provider_path']],'provider_sha':[s['B_geometry_provider_sha'],v['geometry_provider_sha']],'status':[s['F_record_status'],v['F_record_status']],'visual_flag':[s['F_original_PNG_visual_observed'],v['F_PNG_first_frame_observed']]}
 else:
  fields={'model_sha':[s['model_sha'],v['git_blob_sha']],'priority':[s['priority'],v['priority']],'queue_index':[s['F_queue_index'],v['F_queue_index']],'source_direct':[s['source_json_direct'],v['source_json_direct']],'E_exception':[yes(s['E_exception']),yes(v['E_exception'])],'D_direct':[s['D_direct_selected'],v['D_direct_selected']],'elements':[count(s['element_count']),int(v['elements_prior_or_measured'])],'faces':[count(s['face_count']),int(v['C_faces_prior_or_measured'])],'archetype':[s['primary_archetype'],v['archetype']],'provider_path':[s['geometry_provider_path'],v['geometry_provider_path']],'provider_sha':[s['geometry_provider_sha'],v['geometry_provider_sha']],'D_choices':[s['D_original_rule_choices'],v['D_source_option_count']]}
  if e!=6:fields.update({'status':[s['F_status'],v['F_record_status']],'visual_flag':[s['F_PNG_first_frame_observed'],v['F_PNG_first_frame_observed']]})
  else:fields.update({'status':[s['F_status'],v['F_record_status']],'observed':[s['F3_source_observed']=='YES_8_CONTACT_SHEETS_ALL_PNG',v['F_PNG_first_frame_observed']=='YES_SOURCE_PNG_FIRST_FRAME_SCREENED'],'bound_count':[s['F3_linked_PNG_count'],v['F3_verified_bound_PNG_count']],'hold_reason':[s['F3_explicit_unresolved'],v['F3_exception_status']]})
 add('F_entry_global_projection',sid,i,1837,k,path,fields,yes(v['E_exception']) or not v['F_PNG_first_frame_observed'].startswith('YES'))
# C/G sidecar overlaps only; distinct C source repetitions preserved.
side=R(2270,'mcmeta_path');covered=set()
for sid in (1544,1557,1580):
 for i,a in enumerate(csv.DictReader(load(sid).open()),1):
  path=a['mcmeta_path']
  if path not in side:continue
  k,g=side[path];covered.add(path)
  add('C_G_mcmeta_identity',sid,i,2270,k,path,{'png_path':[a['png_path'],g['png_path']],'sha':[a['mcmeta_sha'],g['git_sha']],'size':[a['source_bytes'],g['bytes']]})
# G provenance for the two explicit F gaps. Do not replace old empty SHA.
gaps=J(2262)
for idx,r in enumerate(gaps['records']):
 path=r['parent'];k,g=G[path]
 add('G_provenance_gap_source',2262,'/records/'+str(idx),2272,k,r['model']+' '+r['field'],{'new_G_sha':[r['G_recomputed_original_git_blob_sha'],g['sha']],'prior_F_sha_preserved_empty':[r['prior_F_sha'],'']},True)
# Exact aggregates from records vs prior summary. Earlier flags are not independently certified.
def agg(sid,ptr,expected,rs,actual,scope='all rows'):
 add('ledger_aggregate',sid,ptr,rs,scope,ptr,{'value':[expected,actual]})
values=[v for _,v in V.values()]
types=dict(collections.Counter(g['type'] for _,g in G.values()))
priority=dict(collections.Counter(v['priority'] for v in values))
dchoices=sum(int(s['D_original_rule_choice_count_F']) if e==1 else int(s['D_original_rule_choices']) for _,_,s,e in entry_styles.values())
totals={'raw_assets':len(G),'by_type':types,'model_elements':sum(int(v['elements_prior_or_measured']) for v in values),'faces':sum(int(v['C_faces_prior_or_measured']) for v in values),'D_rules':dchoices,'E_special':sum(yes(v['E_exception']) for v in values),'mcmeta_sidecars':len(side)}
fa=J(1834);fb=J(1836);ga=J(2268);gb=J(2274)
for key,actual in [('total',len(V)),('unique_paths',len(V)),('entry_rows',[sum(e==n for _,_,_,e in entry_styles.values()) for n in range(1,7)]),('totalElements',totals['model_elements']),('totalFaces',totals['faces']),('totalD',dchoices)]:
 agg(1834,'/'+key,fa[key],1837 if key!='totalD' else 1835,actual,'global projection and entry style rows' if key=='totalD' else 'all rows')
for key,actual in [('global',len(V)),('all_unique',len(V)),('priority',priority),('C_face_refs',totals['faces']),('applied_elements',totals['model_elements']),('E',totals['E_special']),('D_direct',sum(v['D_direct_selected']=='YES' for v in values)),('F_style_scope_accepted',sum(v['F_style_scope_accepted']=='YES' for v in values)),('F6_PNG_models_verified',sum(v['F_PNG_first_frame_observed']=='YES_SOURCE_PNG_FIRST_FRAME_SCREENED' for v in values)),('F6_no_PNG_models_held',sum(v['F_PNG_first_frame_observed']=='NO_BOUND_PNG_EXPLICIT_NOT_DETERMINED' for v in values))]:
 agg(1836,'/stats/'+key,fb['stats'][key],1837,actual)
for key,actual in totals.items():
 rs=2272 if key in ('raw_assets','by_type') else 2270 if key=='mcmeta_sidecars' else 1837
 if key!='D_rules':
  agg(2268,'/source_counts/'+key,ga['source_counts'][key],rs,actual)
  agg(2274,'/counts/'+key,gb['counts'][key],rs,actual)
for key in gb['counts']:
 if key in ga['source_counts']:
  agg(2268,'/source_counts/'+key,ga['source_counts'][key],2274,gb['counts'][key],'/counts/'+key)
# G per-entry recount sums, not newly certified source measurements.
for key,col in [('raw_assets','count'),('model_elements','elements'),('faces','faces'),('C_uv_explicit','uv'),('C_faces_PNG_bound','bound'),('C_face_template_unbound','unbound'),('E_special','E'),('D_rules','D'),('PNG_C_prior_matches','Cpng'),('PNG_outside_C','Gnew'),('mcmeta_sidecars','mcmeta')]:
 agg(2274,'/counts/'+key,gb['counts'][key],2274,sum(row[col] for row in gb['per_entry']),'/per_entry/*/'+col)
# Report lines linked to direct ledger counts (not prior report-to-summary comparisons).
for sid,needle,expected,rs,actual in [(2269,'| block model JSON |',2390,2272,types['BLOCK_MODEL_JSON']),(2269,'| blockstate JSON |',1168,2272,types['BLOCKSTATE_JSON']),(2269,'| block texture PNG |',1111,2272,types['BLOCK_TEXTURE_PNG']),(2269,'| **합계** | **4,669** |',4669,2272,len(G)),(2269,'| `.mcmeta` 원본 JSON',99,2270,len(side))]:
 lines=[i for i,l in enumerate(load(sid).read_text().splitlines(),1) if needle in l];assert len(lines)==1
 add('report_ledger_aggregate',sid,lines[0],rs,'all rows',needle,{'value':[expected,actual]})
db.commit()
for table in ['source_thirteenth','fg_crosswalk_thirteenth']:
 cur=db.execute('select * from '+table+' order by 1,2,3')
 with (out/(table+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
roll=db.execute('select kind,status,count(*) from fg_crosswalk_thirteenth group by 1,2 order by 1,2').fetchall()
with (out/'rollup_thirteenth.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['kind','status','records']);w.writerows(roll)
assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
assert not db.execute('pragma foreign_key_check').fetchall()
print(*roll,sep='\n');print('sources',len(used),'sidecar_overlap',len(covered),'D choices',dchoices)
print('fields',sum(len(json.loads(x[0])) for x in db.execute('select compared_fields from fg_crosswalk_thirteenth')))
print('mismatches',db.execute("select identity,kind,discrepancies from fg_crosswalk_thirteenth where status='MISMATCH_HOLD' limit 20").fetchall())
