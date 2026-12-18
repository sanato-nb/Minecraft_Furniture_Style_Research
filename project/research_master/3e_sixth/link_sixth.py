from scan_sixth import *
from functools import lru_cache
@lru_cache(None)
def rows(s):
 r=tbl(s);return [dict(zip(r[0],x)) for x in r[1:]]
out=[]
def add(ds,s,p,expected,actual,ledgers,method):
 assert type(expected)==int and type(actual)==int
 out.append((ds,s,p,expected,actual,json.dumps(ledgers),method,'verified' if expected==actual else 'deferred_mismatch'))
def alias(d,metric,names):
 for a in names.split('|'):d[a.lower()]=metric
B=[(2,1400,1402,1408,1406,1405,1409),(3,1412,1414,1421,1419,1417,1422),(4,1425,1427,1435,1432,1430,1436),(5,1441,1444,1452,1449,1447,1453),(6,1456,1458,1466,1463,1461,1467),(7,1470,1472,1480,1477,1475,1481),(8,1484,1486,1494,1491,1489,1495),(9,1499,1501,1509,1507,1504,1510),(10,1375,1377,1393,1385,1383,1396)]
pop={};entry={};cum={}
for k,v in {
'all':'all_models|total|block_models','b':'B_first|B_first_owner|B_first_total','e':'P1_E_first_excluded|E_first_30|E_first_P1|E_first_owner_P1|E_first_P1_separate','P1':'P1_B|P1_B_first','P2':'P2','P3':'P3'}.items():alias(pop,k,v)
for k,v in {
'leaf':'leaf_models|new_direct_leaf|leaf|new_B_first_direct_leaf|leaf_original_SHA_direct_verified|new_model_source_verified|new_leaf|leafs|new_B_first_leaf|direct_source_leaf_blobs|count',
'P1':'P1|new_P1','P2':'P2|new_P2','P3':'P3|new_P3',
'own':'geometry_own_leaf|own_elements_leaf|source_declared_geometry_own|own_elements|source_geometry_own|geometry_own|own',
'inherited':'geometry_inherited_leaf|inherited_elements_leaf|source_geometry_inherited|inherited_elements|geometry_inherited|inherited',
'no':'no_elements_source_only|no_elements_leaf|no_general_elements_source|no_elements|source_no_general_elements|no_general_elements',
'elements':'effective_element_instances|element_instances|elements','faces':'effective_face_refs|effective_face_declaration_refs|face_declaration_refs|original_face_declaration_refs|face_refs|faces',
'flat':'zero_thickness_instances|flat_element_instances|zero_thickness_elements|flat','rotated':'rotated_element_instances|rotated_instances|element_rotation_instances|rotation_declared|rotated_elements|rotated',
'cull':'cullface_declaration_refs|cullface_refs|cullfaces','providers':'effective_provider_paths_unique|unique_geometry_providers_within_entry3|geometry_provider_paths|geometry_provider_paths_unique|geometry_provider_unique_paths|geometry_providers|distinct_geometry_providers',
'inverted':'inverted_coordinate_instances|inverted_coordinate_elements|inverted_elements|inverted','outside':'out_of_0_16_source_element_instances|outside_0_16_source_instances|out_of_bounds_instances|outside_0_16_source_elements|outside_0_16_elements|outside',
'parent':'parent_source_files_newly_read|new_parent_template_paths_33|new_parent_original_JSON|new_parent_source|new_parent_original_SHA_direct_verified|new_parent_originals_direct|new_parent',
'ancestry_no':'P2P3_P1ancestor_no|P2P3_P1_ancestor_no|P1_ancestor_no','max_depth':'max_depth','direct_parents':'direct_parents|distinct_parent_sources'}.items():alias(entry,k,v)
for k,v in {
'verified':'B_first_direct_leaf|source_leaf_checked|verified|B_first_checked|leaf_ancestry_verified|B_verified',
'pending':'B_first_not_source_checked|source_leaf_remaining|pending|B_first_pending|leaf_ancestry_unverified|B_pending',
'ancestry_checked':'P2P3_ancestry_checked|P2P3_checked|P2P3_parent_ancestry_checked|P2P3_P1parent_ancestry_checked|P2P3_ancestry_verified|P2P3_P1_ancestor_direct_verified',
'ancestry_no':'P2P3_ancestry_no_P1_ancestor|P2P3_P1ancestor_no|P2P3_ancestry_P1_no|P2P3_ancestry_no|P2P3_P1_ancestor_no|P2P3_P1_ancestry_no',
'ancestry_unknown':'P2P3_ancestry_unknown|P2P3_unknown|P2P3_P1_ancestor_unknown',
'geo':'source_geometry_present|geometry_source_present|geometry_present|source_general_geometry_present|general_geometry_present',
'no':'no_elements_3|no_elements_source_only|no_general_elements_source|source_general_elements_absent|no_general_elements|no_general_elements_E_deferred',
'cumelements':'source_geometry_element_instances','cumfaces':'face_declaration_refs','cumparents':'source_parent_templates','cumproviders':'source_geometry_providers','rawpaths':'raw_unique_source_paths'}.items():alias(cum,k,v)
for p in ['P1','P2','P3']:
 alias(cum,p+'v','|'.join(p+x for x in ['_direct_leaf','_checked','_verified','_B_direct_leaf','_B_checked','_B_verified']))
 alias(cum,p+'p','|'.join(p+x for x in ['_remaining','_pending','_unverified','_B_remaining','_B_pending']))
def column(r,*opts):return next(k for k in opts if k in r[0])
def boolcount(r,k):assert set(x[k] for x in r)<={'true','false'};return sum(x[k]=='true' for x in r)
for n,ds,s,m,e,sc,pa in B:
 M,E,S,P=map(rows,[m,e,sc,pa]);assert len({r['full_source_path'] for r in M})==len(M);assert len({r['full_source_path'] for r in S})==len(S)
 Sb=[r for r in S if r['B_first_owner_scope']=='B_FIRST_2360']; V=[r for r in Sb if r['B_parent_chain_source_verified']=='true']; U=[r for r in Sb if r['B_parent_chain_source_verified']=='false']; assert len(V)+len(U)==len(Sb)
 G=column(M,'geometry_state','source_geometry_state','source_geometry_status')
 vals={}; pvals={}; cvals={}
 def put(d,k,x,l,method):d[k]=(x,l,method)
 put(pvals,'all',len(S),[sc],'unique full_source_path count all scope');put(pvals,'b',len(Sb),[sc],'count B_first_owner_scope=B_FIRST_2360');put(pvals,'e',len(S)-len(Sb),[sc],'count E_FIRST_P1_30_DEFERRED')
 for k in ['P1','P2','P3']:
  put(pvals,k,sum(r['priority']==k for r in Sb),[sc],f'B-first priority={k}')
  put(vals,k,sum(r['priority']==k for r in M),[m],f'entry model priority={k}')
  for a,rs in [('v',V),('p',U)]:put(cvals,k+a,sum(r['priority']==k for r in rs),[sc],f'B-first priority={k} and verified={a=="v"}')
 put(vals,'leaf',len(M),[m],'unique entry model paths'); 
 for k,allowed in [('own',{'own','own_elements'}),('inherited',{'inherited','inherited_elements'}),('no',{'no_elements','no_general_elements','no_elements_in_full_source_chain'})]:
  put(vals,k,sum(r[G] in allowed for r in M),[m],f'{G} in {sorted(allowed)}')
 assert sum(vals[k][0] for k in ['own','inherited','no'])==len(M)
 put(vals,'elements',len(E),[e],'element ledger rows')
 for k,opts in [('faces',['source_face_declarations','declared_faces','declared_face_count','face_count','source_face_count']),('cull',['source_faces_with_cullface','explicit_cullface_face_count','cullface_refs','source_cullface_refs'])]:
  col=column(E,*opts);put(vals,k,sum(int(r[col]) for r in E),[e],f'sum({col})')
 for k,opts in [('rotated',['rotation_present','rotation_declared']),('outside',['out_of_0_16_source_coordinates','outside_0_16'])]:
  if any(o in E[0] for o in opts):
   col=column(E,*opts);put(vals,k,boolcount(E,col),[e],f'count {col}=true')
 for k,opts in [('flat',['zero_thickness_axes','source_zero_thickness_axes']),('inverted',['negative_dimension_axes_source','source_negative_dimension_axes','negative_dimension_axes','negative_axes'])]:
  if any(o in E[0] for o in opts):
   col=column(E,*opts);put(vals,k,sum(r[col] not in ('','[]') for r in E),[e],f'count nonempty {col}')
 put(vals,'providers',len({r['geometry_provider_path'] for r in M if r['geometry_provider_path']}),[m],'distinct nonempty geometry_provider_path')
 if n<=8:put(vals,'parent',len(P),[pa],'new parent source ledger row count')
 if n==9:put(vals,'direct_parents',len(P),[pa],'direct parent source rows; not net new paths')
 anc=column(M,'P1_ancestor_dependency','P1_ancestor_verdict','P1_parent_ancestry')
 put(vals,'ancestry_no',sum(r['priority'] in ('P2','P3') and r[anc] in ('no','NO_P1_ANCESTOR_SOURCE_CHECKED') for r in M),[m],f'P2/P3 {anc}=no')
 depth=column(M,'parent_depth','parent_chain_depth');put(vals,'max_depth',max(int(r[depth]) for r in M),[m],f'max({depth})')
 put(cvals,'verified',len(V),[sc],'B-first and verified=true');put(cvals,'pending',len(U),[sc],'B-first and verified=false')
 for k,allowed in [('ancestry_no',{'no','NO_P1_ANCESTOR_SOURCE_CHECKED'}),('ancestry_unknown',{'unknown'}),('ances ancestry',set())]:
  if not allowed:continue
  put(cvals,k,sum(r['priority'] in ('P2','P3') and r['P1_parent_dependency_source_verdict'] in allowed for r in Sb),[sc],f'B-first P2/P3 ancestor verdict in {sorted(allowed)}')
 put(cvals,'ancestry_checked',sum(r['priority'] in ('P2','P3') and r['P1_parent_dependency_source_verdict']!='unknown' for r in Sb),[sc],'B-first P2/P3 ancestor verdict not unknown')
 no=sum('NO_ELEMENTS' in r['B_geometry_source_status'].upper() or 'NO_GENERAL_ELEMENTS' in r['B_geometry_source_status'].upper() for r in V)
 put(cvals,'no',no,[sc],'verified B-first and source status NO_ELEMENTS or NO_GENERAL_ELEMENTS');put(cvals,'geo',len(V)-no,[sc],'verified B-first excluding no-general-element status')
 if n==10:
  ids=[1386,1387,1388];rr=[r for i in ids for r in rows(i)]
  put(cvals,'cumelements',len(rr),ids,'sum of three cumulative priority element row counts')
  put(cvals,'cumfaces',sum(int(r['face_count']) for r in rr),ids,'sum face_count across cumulative P1/P2/P3 elements')
  put(cvals,'cumparents',len(P),[pa],'cumulative parent source path rows')
  put(cvals,'cumproviders',len(rows(1389)),[1389],'cumulative geometry provider reuse ledger rows')
 for ptr,expected in flatten(obj(s)):
  seg=ptr.lower().split('/');section=seg[1];key=seg[-1]
  if type(expected)!=int:continue
  if section in ('b_scope','scope','population','populations'):mapping,data=pop,pvals
  elif section==f'entry{n}':mapping,data=entry,vals
  elif section in ('cumulative','cumulative_b'):
   if key in pop and pop[key] in ('b','e'):mapping,data=pop,pvals
   else:mapping,data=cum,cvals
  else:continue
  if key in mapping and mapping[key] in data:
   actual,src,method=data[mapping[key]];add(ds,s,ptr,expected,actual,src,method)
print('B',len(out),collections.Counter(x[-1] for x in out))
for x in out:
 if x[-1]!='verified':print('MISMATCH',x)
# Compare all 16 successive cached P1 ledger versions: preserve existing cells only.
versions=dict(zip([53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69],[2571,2603,2630,2648,2664,2679,2695,2726,2741,2755,2774,2792,2816,2834,2849,2863,2877]))
p1rows=[];transition={}
def digest(r):return hashlib.sha256(json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
for v in range(54,70):
 a,b=versions[v-1],versions[v];A=tbl(a);B0=tbl(b);h1,h2=A[0],B0[0]
 assert len(set(h1))==len(h1) and len(set(h2))==len(h2)
 assert all(k in h2 for k in h1)
 key1=h1.index('source_path');key2=h2.index('source_path')
 old={r[key1]:r for r in A[1:]};new={r[key2]:r for r in B0[1:]};assert len(old)==len(A)-1 and len(new)==len(B0)-1 and old.keys()==new.keys()
 indices=[h2.index(k) for k in h1];equalcells=0
 for path,r in old.items():
  z=[new[path][i] for i in indices];changed=[h1[i] for i,(x,y) in enumerate(zip(r,z)) if x!=y];equalcells+=len(h1)-len(changed)
  p1rows.append((v-1,v,a,b,path,len(h1),len(changed),digest(r),digest(z),json.dumps(changed,ensure_ascii=False),'verified' if not changed else 'deferred_mismatch'))
 transition[v]=(a,b,len(new),len(h1),len(h2),equalcells)
# Explicit P1-ledger metric fields; do not treat current total columns as added columns.
keys={
'rows':'rows|P1_rows','oldrows':'old_P1_rows','oldcols':'v53_original_columns_preserved|columns_v55_preserved|old_cols_preserved|old_P1_columns|prior_P1_columns|previous_columns|P1_previous_cols',
'newcols':'v54_total_columns|total_columns|columns|cols|new_P1_columns|current_P1_columns|new_columns|P1_new_cols',
'added':'v54_new_columns|added_v56_columns|added_columns|new_columns|new_cols|new_P1_columns_added|added_P1_columns',
'cells':'old_544_data_rows_cells_preserved|all_old_data_cells_identical|old_P1_data_cells_preserved|prior_P1_data_cells_preserved|prior_P1_original_data_cells_all_identical|previous_cells_preserved|old_data_cells_preserved|P1_prior_data_cells_preserved'}
# Ambiguous 'new_columns' explicitly per version: 58/59/60 added; 67 total.
seen=set()
for x in json.loads((R/'summary_candidates.json').read_text()):
 ds,s=x['ds'],x['sid'];match=re.search(r'/v(\d+)/',reg[s][0])
 if not match or int(match[1]) not in transition or s in seen:continue
 v=int(match[1]); seen.add(s);a,b,nn,oc,nc,eq=transition[v]
 for ptr,expected in flatten(obj(s)):
  if type(expected)!=int or ptr.split('/')[1] not in ('ledger','ledgers'):continue
  k=ptr.split('/')[-1];m=None
  for name,opts in keys.items():
   if k in opts.split('|'):m=name
  if k=='new_columns':m='newcols' if v==67 else 'added'
  if m is None:continue
  value,src,desc={'rows':(nn,[b],'P1 ledger data rows'),'oldrows':(nn,[a],'prior P1 ledger data rows'),'oldcols':(oc,[a],'prior P1 ledger header columns'),'newcols':(nc,[b],'current P1 ledger header columns'),'added':(nc-oc,[a,b],'current minus prior header columns'),'cells':(eq,[a,b],'exact equal old cells joined by source_path and field name')}[m]
  add(ds,s,ptr,expected,value,src,desc)
print('all summary',len(out),collections.Counter(x[-1] for x in out))
print('P1 row transitions',len(p1rows),collections.Counter(x[-1] for x in p1rows),'cell comparisons',sum(x[5] for x in p1rows),'different cells',sum(x[6] for x in p1rows))
for x in out:
 if x[-1]!='verified':print('MISMATCH',x)
for x in p1rows:
 if x[-1]!='verified':print('P1 MISMATCH',x[:7],x[9])
db=R/'linked_3e_sixth.sqlite'
assert not db.exists()
c=sqlite3.connect(db)
c.executescript("""
create table summary_ledger_sixth(doc_sid integer not null,summary_sid integer not null,pointer text not null,expected integer not null,actual integer not null,ledger_sids text not null,method text not null,status text not null,primary key(doc_sid,summary_sid,pointer));
create table p1_version_row_sixth(previous_version integer not null,current_version integer not null,previous_sid integer not null,current_sid integer not null,source_path text not null,prior_columns integer not null,different_cells integer not null,previous_hash text not null,current_projected_hash text not null,changed_fields text not null,status text not null,primary key(previous_version,current_version,source_path));
create table source_sixth(sid integer primary key,path text not null,blob text not null,format text not null,sha256 text not null);
""")
c.executemany('insert into summary_ledger_sixth values(?,?,?,?,?,?,?,?)',out)
c.executemany('insert into p1_version_row_sixth values(?,?,?,?,?,?,?,?,?,?,?)',p1rows)
sources=set(s for _,s,*_ in out)|{i for x in out for i in json.loads(x[5])}|{x[i] for x in p1rows for i in [2,3]}
sr=[(s,*reg[s],hashlib.sha256(raw(s)).hexdigest()) for s in sorted(sources)]
c.executemany('insert into source_sixth values(?,?,?,?,?)',sr)
c.executescript("""create view claim_summary_sixth as select * from summary_ledger_sixth where status='verified';
create view preserved_p1_row_sixth as select * from p1_version_row_sixth where status='verified';""")
c.commit()
for t in ['summary_ledger_sixth','p1_version_row_sixth','source_sixth']:
 q=c.execute('select * from '+t)
 with open(R/(t+'.csv'),'w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow([d[0] for d in q.description]);w.writerows(q)
assert c.execute('pragma integrity_check').fetchall()==[('ok',)]
c.close()
stats=dict(summary_reviews=len(out),summary_verified=sum(x[-1]=='verified' for x in out),summary_deferred=sum(x[-1]!='verified' for x in out),row_version_reviews=len(p1rows),row_version_verified=sum(x[-1]=='verified' for x in p1rows),row_version_deferred=sum(x[-1]!='verified' for x in p1rows),prior_cell_comparisons=sum(x[5] for x in p1rows),different_cells=sum(x[6] for x in p1rows),sources=len(sr),summary_docs=len({x[0] for x in out}),source_only=True)
(R/'verification.json').write_text(json.dumps(stats,indent=2)+'\n')
print(stats)
