import sys
sys.path.insert(0,'stage3e_sixth')
from scan_sixth import *
from collections import defaultdict,Counter
from functools import lru_cache
R=Path('stage3e_seventh')
for f in (R/'evidence_cache').iterdir():cache[int(f.name)]=f
@lru_cache(None)
def rows(s):
 t=tbl(s);return [dict(zip(t[0],r)) for r in t[1:]]
def index(rs,key):
 d={key(r):r for r in rs};assert len(d)==len(rs);return d
def field(r,*names):
 for n in names:
  if n in r:return r[n]
 raise KeyError(names)
def seq(x):return json.loads(x) if x.startswith('[') else x.split(';') if x else []
def j(x):return json.loads(x) if x else None
def b(x):assert_bool=x in ('true','false');assert assert_bool;return x=='true'
def normstatus(x):
 if x in ('own','own_elements'):return 'own'
 if x in ('inherited','inherited_elements'):return 'inherited'
 if x in ('no_elements','no_general_elements','no_elements_in_full_source_chain'):return 'no_general_elements'
 raise ValueError(x)
def hashes(d):return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def compare(a,b):return [k for k in a if k not in b or a[k]!=b[k]]
def mnorm(r):
 f=lambda *x:field(r,*x)
 t=dict(sha=r['git_blob_sha'],priority=r['priority'],parent=f('leaf_parent_raw','leaf_parent_ref_raw'),chain=seq(f('parent_chain_source_paths','parent_chain_paths')),chain_sha=seq(f('parent_chain_git_blob_shas','parent_chain_SHA','parent_chain_git_shas','parent_chain_shas')),depth=int(f('parent_depth','parent_chain_depth')),provider=f('effective_geometry_source_path','geometry_provider_path'),provider_sha=f('effective_geometry_source_sha','geometry_provider_SHA','geometry_provider_sha'),state=normstatus(f('geometry_inheritance_state','geometry_state','source_geometry_state','source_geometry_status')),own=int(f('leaf_own_elements','leaf_direct_elements','leaf_own_element_declarations')),elements=int(f('effective_element_instances','effective_elements')),faces=int(f('effective_source_face_refs','effective_face_declaration_refs','source_face_refs')),cull=int(f('cullface_declared_face_refs','effective_cullface_declaration_refs','source_cullface_refs')),bbox_min=j(f('bbox_pre_rotation_min','raw_bbox_min')),bbox_max=j(f('bbox_pre_rotation_max','raw_bbox_max')))
 for k,cs in [('flat',('zero_thickness_elements','flat_elements','effective_flat_element_instances','source_flat_elements','flat_element_instances')),('rotated',('rotated_elements','effective_rotated_element_instances','source_rotated_elements','rotated_element_instances')),('outside',('outside_0_16_elements',)),('inverted',('inverted_elements',))]:
  if any(c in r for c in cs):t[k]=int(f(*cs))
 # In a no-general-elements row only, both [] and blank mean no bounding box.
 if t['state']=='no_general_elements' and t['elements']==0:
  for k in ['bbox_min','bbox_max']:
   if t[k] in (None,[]):t[k]=None
 if 'group_id' in r:t['group_id']=r['group_id']
 # P1 historical entries did not use same ancestry verdict semantics. Only compare P2/P3.
 if r['priority']!='P1':
  x=f('P1_parent_ancestor_within_checked_chain','P1_ancestor_dependency','P1_ancestor_verdict','P1_parent_ancestry')
  t['p1_ancestor']='no' if x=='NO_P1_ANCESTOR_SOURCE_CHECKED' else x
 return t
def enorm(r):
 f=lambda *x:field(r,*x)
 t=dict(leaf=f('leaf_full_source_path','leaf_path'),sha=f('leaf_git_blob_sha','leaf_sha'),priority=r['priority'],provider=f('effective_source_path','source_geometry_provider_path','effective_provider_path','geometry_provider_path','source_provider_path','provider_path'),provider_sha=f('effective_source_git_blob_sha','source_geometry_provider_sha','effective_provider_sha','geometry_provider_git_sha','source_provider_sha','provider_sha'),idx=int(f('element_index','original_element_index')),start=j(f('source_from','from','original_from','raw_from')),end=j(f('source_to','to','original_to','raw_to')),rotation=b(f('rotation_declared','rotation_present')),rotation_json=j(f('rotation_json','rotation_source_json','rotation_raw_json')),zero_axes=sorted(f('zero_thickness_axes','source_zero_thickness_axes')),faces=int(f('declared_faces','source_face_declarations','declared_face_count','face_count','source_face_count')),directions=sorted(f('face_directions','source_face_directions','declared_face_dirs','face_dirs').split(';')),cull=int(f('explicit_cullface_face_count','source_faces_with_cullface','cullface_refs','source_cullface_refs')))
 for k,cs,func in [('negative',('negative_dimension_axes_source','source_negative_dimension_axes','negative_dimension_axes','negative_axes'),sorted),('outside',('out_of_0_16_source_coordinates','outside_0_16'),b),('dimensions',('source_dimensions_pre_rotation','dimensions_pre_rotation','raw_dimensions'),j),('inherited',('inherited_element_instance','element_geometry_is_inherited','geometry_inherited','inherited_from_parent','inherited'),b),('raw_faces',('raw_faces',),j)]:
  if any(c in r for c in cs):t[k]=func(f(*cs))
 return t
entries=[(1,1366,1365),(2,1408,1406),(3,1421,1419),(4,1435,1432),(5,1452,1449),(6,1466,1463),(7,1480,1477),(8,1494,1491),(9,1509,1507),(10,1393,1385)]
models=index(rows(1394),lambda r:r['full_source_path'])
scope=index(rows(1383),lambda r:r['full_source_path'])
eall={}
for sid in [1386,1387,1388]:
 for i,r in enumerate(rows(sid),1):
  d=enorm(r);k=(d['leaf'],d['idx']);assert k not in eall;eall[k]=(sid,i,d)
assert len(eall)==5689
eg=defaultdict(list);pg=defaultdict(list)
for _,_,d in eall.values():eg[d['leaf']].append(d);pg[d['provider']].append(d)
mx=[];ex=[];px=[];sx=[];vx=[];qx=[];used={1394,1383,1386,1387,1388,1389}
mseen=set();eseen=set()
for n,ms,es in entries:
 used|={ms,es}
 for i,r in enumerate(rows(ms),1):
  p=r['full_source_path'];assert p not in mseen;mseen.add(p);a=mnorm(r);z=mnorm(models[p]);diff=compare(a,z);errs=[]
  group=eg[p];actual=dict(elements=len(group),faces=sum(g['faces'] for g in group),cull=sum(g['cull'] for g in group),flat=sum(bool(g['zero_axes']) for g in group),rotated=sum(g['rotation'] for g in group),outside=sum(g['outside'] for g in group),inverted=sum(bool(g['negative']) for g in group))
  for k,v in actual.items():
   if z[k]!=v:errs.append(k)
  if any((g['sha'],g['priority'],g['provider'],g['provider_sha'])!=(z['sha'],z['priority'],z['provider'],z['provider_sha']) for g in group):errs.append('element_identity')
  if sorted(g['idx'] for g in group)!=list(range(len(group))):errs.append('element_index_sequence')
  expected_state=('own' if z['provider']==p else 'inherited') if group else 'no_general_elements'
  if expected_state!=z['state']:errs.append('geometry_state')
  if group and (z['provider'] not in z['chain'] or z['chain_sha'][z['chain'].index(z['provider'])]!=z['provider_sha']):errs.append('provider_chain_sha')
  mx.append((n,ms,i,p,len(a),hashes(a),hashes({k:z[k] for k in a}),json.dumps(diff),json.dumps(actual),json.dumps(errs),'verified' if not diff and not errs else 'deferred_mismatch'))
 for i,r in enumerate(rows(es),1):
  a=enorm(r);key=(a['leaf'],a['idx']);assert key not in eseen;eseen.add(key);sid,loc,z=eall[key];diff=compare(a,z)
  ex.append((n,es,i,sid,loc,*key,len(a),hashes(a),hashes({k:z[k] for k in a}),json.dumps(diff),'verified' if not diff else 'deferred_mismatch'))
assert mseen==models.keys() and eseen==eall.keys()
for i,r in enumerate(rows(1389),1):
 p=r['provider_path'];g=pg[p]; unique=defaultdict(list)
 for e in g:unique[e['idx']].append(e)
 # ignore per-leaf application fields; the provider source element definition must be identical
 fields=['provider_sha','idx','start','end','rotation','rotation_json','zero_axes','faces','directions','cull','raw_faces']
 inconsistent=[idx for idx,rr in unique.items() if len({hashes({k:x[k] for k in fields}) for x in rr})!=1]
 actual=[len(unique),sum(rr[0]['faces'] for rr in unique.values()),len({e['leaf'] for e in g})]
 expected=[int(r[k]) for k in ['element_declarations','face_declarations','leaf_applied_instances']]
 diff=[]
 if actual!=expected:diff.append('counts')
 if inconsistent:diff.append('provider_element_definition_conflict')
 if {e['provider_sha'] for e in g}!={r['provider_sha']}:diff.append('provider_sha')
 px.append((i,p,r['provider_sha'],json.dumps(expected),json.dumps(actual),json.dumps(inconsistent),json.dumps(diff),'verified' if not diff else 'deferred_mismatch'))
assert set(pg)=={r['provider_path'] for r in rows(1389)}
for i,(p,r) in enumerate(scope.items(),1):
 dif=[];state=r['B_geometry_source_status'];owner=r['B_first_owner_scope']
 if owner=='B_FIRST_2360':
  a=mnorm(models[p]);n=next(x[0] for x in mx if x[3]==p)
  if r['B_direct_source_leaf_read_entry'].lower()!=f'entry{n}':dif.append('entry')
  if r['B_parent_chain_source_verified']!='true':dif.append('verified')
  if (r['git_blob_sha'],r['priority'],r['group_id'],r['geometry_provider_source_path'],r['geometry_provider_blob_SHA'])!=(a['sha'],a['priority'],models[p]['group_id'],a['provider'],a['provider_sha']):dif.append('identity')
  st=state.lower()
  norm='inherited' if 'inherited' in st else 'own' if 'own' in st else 'no_general_elements' if 'no_elements' in st or 'no_general_elements' in st else 'unknown'
  if norm!=a['state']:dif.append('status')
  if r['priority']!='P1':
   if r['P1_parent_dependency_source_verdict'] not in ('no','NO_P1_ANCESTOR_SOURCE_CHECKED') or a['p1_ancestor']!='no':dif.append('ancestry')
  status='verified' if not dif else 'deferred_mismatch'
 else:
  if not(owner=='E_FIRST_P1_30_DEFERRED' and p not in models and r['priority']=='P1' and r['B_parent_chain_source_verified']=='false' and state=='UNKNOWN_NOT_REVIEWED_IN_B'):dif.append('E_scope')
  status='excluded_E_preserved' if not dif else 'deferred_mismatch'
 sx.append((i,p,owner,state,json.dumps(dif),status))
# Separate source-review ledgers, not P1 evidence ledger already assessed in 6th.
sv={62:2753,63:2773,64:2791,65:2815,66:2833,67:2848,68:2862,69:2876}
trans={}
for v in range(63,70):
 a,b0=sv[v-1],sv[v];used|={a,b0};A=rows(a);B=rows(b0);old=index(A,lambda r:r['source_path']);new=index(B,lambda r:r['source_path']);assert old.keys()==new.keys() and len(old)==544
 oldcols=list(A[0]);assert set(oldcols)<=set(B[0]);eq=0
 for p,r in old.items():
  z={k:new[p][k] for k in oldcols};dif=compare(r,z);eq+=len(oldcols)-len(dif)
  vx.append((v-1,v,a,b0,p,len(oldcols),len(dif),hashes(r),hashes(z),json.dumps(dif),'verified' if not dif else 'deferred_mismatch'))
 trans[v]=(a,b0,len(B),len(oldcols),len(B[0]),eq)
# Summary metrics explicitly named source review, not P1 model evidence ledger.
keysets={'rows':'source_review_rows|review_rows','old':'old_source_review_columns|old_review_columns|old_review_cols|prior_review_columns|previous_source_review_columns|review_previous_cols|source_review_previous_cols','new':'new_source_review_columns|new_review_columns|new_review_cols|current_review_columns|review_new_cols|source_review_new_cols','cells':'old_source_review_data_cells_preserved|old_review_data_cells_preserved|prior_review_original_cells_identical|previous_source_review_cells_preserved|review_old_data_cells_preserved|source_review_prior_data_cells_preserved'}
seen=set()
for x in json.loads((Path('stage3e_sixth')/'summary_candidates.json').read_text()):
 ds,s=x['ds'],x['sid'];m=re.search(r'/v(\d+)/',reg[s][0])
 if not m or int(m[1]) not in trans or s in seen:continue
 seen.add(s);v=int(m[1]);a,b0,n,oc,nc,eq=trans[v]
 for ptr,expected in flatten(obj(s)):
  if type(expected)!=int or ptr.split('/')[1] not in ('ledger','ledgers'):continue
  k=ptr.split('/')[-1]
  for metric,ks in keysets.items():
   if k not in ks.split('|'):continue
   actual,ids,method={'rows':(n,[b0],'current source-review rows'),'old':(oc,[a],'prior source-review columns'),'new':(nc,[b0],'current source-review columns'),'cells':(eq,[a,b0],'exact old cells preserved by source_path and column')}[metric]
   qx.append((ds,s,ptr,expected,actual,json.dumps(ids),method,'verified' if expected==actual else 'deferred_mismatch'));used.add(s)
tables={
'b_model_seventh':('entry,model_sid,model_loc,source_path,compared_fields,prior_hash,cumulative_projection_hash,field_differences,element_aggregate,aggregate_differences,status',mx),
'b_element_seventh':('entry,entry_sid,entry_loc,cumulative_sid,cumulative_loc,source_path,element_index,compared_fields,prior_hash,cumulative_projection_hash,field_differences,status',ex),
'b_provider_seventh':('provider_loc,provider_path,provider_sha,expected_counts,actual_counts,inconsistent_indices,differences,status',px),
'b_scope_seventh':('scope_loc,source_path,owner,source_status,differences,status',sx),
'p1_review_version_seventh':('previous_version,current_version,previous_sid,current_sid,source_path,prior_columns,different_cells,previous_hash,current_projection_hash,changed_fields,status',vx),
'summary_review_seventh':('doc_sid,summary_sid,pointer,expected,actual,ledger_sids,method,status',qx)}
# Explicit SQLite integer fields.
ints={'entry','model_sid','model_loc','compared_fields','entry_sid','entry_loc','cumulative_sid','cumulative_loc','element_index','provider_loc','scope_loc','previous_version','current_version','previous_sid','current_sid','prior_columns','different_cells','doc_sid','summary_sid','expected','actual'}
db=R/'linked_3e_seventh.sqlite';assert not db.exists();c=sqlite3.connect(db)
stats={}
for t,(cols,rs) in tables.items():
 names=cols.split(',');c.execute('create table '+t+'('+','.join(k+(' integer' if k in ints else ' text')+' not null' for k in names)+')')
 c.executemany('insert into '+t+' values('+','.join('?' for k in names)+')',rs)
 stats[t]=dict(Counter(r[-1] for r in rs));print(t,len(rs),stats[t])
 for r in rs:
  if r[-1]=='deferred_mismatch':print('DEFER',t,str(r)[:500])
 c.execute('create view verified_'+t+" as select * from "+t+" where status='verified'")
c.execute('create table source_seventh(sid integer primary key,path text not null,blob text not null,format text not null,sha256 text not null)')
c.executemany('insert into source_seventh values(?,?,?,?,?)',[(s,*reg[s],hashlib.sha256(raw(s)).hexdigest()) for s in sorted(used)])
c.commit();assert c.execute('pragma integrity_check').fetchall()==[('ok',)]
for t in [*tables,'source_seventh']:
 q=c.execute('select * from '+t)
 with (R/(t+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow([x[0] for x in q.description]);w.writerows(q)
stats.update(source_files=len(used),model_field_comparisons=sum(r[4] for r in mx),element_field_comparisons=sum(r[7] for r in ex),review_cell_comparisons=sum(r[5] for r in vx),review_changed_cells=sum(r[6] for r in vx))
(R/'verification.json').write_text(json.dumps(stats,indent=2)+'\n');print(stats)
c.close()
