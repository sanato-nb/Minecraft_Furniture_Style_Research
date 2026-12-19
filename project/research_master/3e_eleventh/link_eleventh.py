"""3-E 11: new summary/ledger crosswalks, no source pixel/geometry extraction.
Usage: python link_eleventh.py TENTH_DB EVIDENCE_DIR NEW_OUTPUT_DIR
Evidence directory contains Git-blob-pinned files named by source SID.
"""
import csv, hashlib, json, sqlite3, sys, collections, re
from pathlib import Path
from decimal import Decimal
prior, cache, out = map(lambda s: Path(s).resolve(),sys.argv[1:4])
assert hashlib.file_digest(prior.open('rb'),'sha256').hexdigest() == '9f4bf8798aecd0cdc965cb2ebfdf7337d36069dcc3b718c824465348f8b38f00'
out.mkdir(exist_ok=True)
delta=out/'linked_3e_eleventh.sqlite'
assert not delta.exists()
c=sqlite3.connect(prior.as_uri()+'?mode=ro&immutable=1',uri=True);c.row_factory=sqlite3.Row
reg={r['sid']:(r['path'],r['blob'],r['format']) for r in c.execute('select sid,path,blob,format from source_snapshot')}
used={}
def raw(s):
 b=(cache/str(s)).read_bytes();p,h,f=reg[s]
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h,(s,p)
 used[s]=(s,p,h,f,hashlib.sha256(b).hexdigest())
 return b
def rows(s):return list(csv.DictReader(raw(s).decode('utf-8-sig').splitlines()))
def js(s):return json.loads(raw(s))
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def locs(s,key):
 d={}
 for i,r in enumerate(rows(s),1):
  k=key(r);assert k not in d,(s,k);d[k]=(i,r)
 return d
def comparisons(pairs):
 return len(pairs),{k:[a,b] for k,(a,b) in pairs.items() if a!=b}
def norm(s):return tuple(Decimal(str(x)) for x in s.split('|'))
def arr(s):return tuple(Decimal(str(x)) for x in json.loads(s))
def prop(s):return dict(x.split('=',1) for x in s.split(',') if x and x!='<empty>')
def modelpath(m):return '1.21.11/assets/minecraft/models/block/'+m+'.json'
def blockpath(m):return '1.21.11/assets/minecraft/blockstates/'+m+'.json'
def rd(v):return dict(v)
# D: new summary rows, grouped prior verified evidence; do not re-evaluate original rules.
fixed=locs(1589,lambda r:r['source_path'])
rulegroups=collections.defaultdict(list); rulekey={}; rmeta={}
for r in c.execute('select * from d_rule_evidence_tenth'):
 assert r['latest_evidence_status']=='verified_original'
 rulegroups[r['source_path']].append(r)
 rulekey[(r['source_path'],int(r['rule_index']),int(r['alternative_index']))]=r
for sid in (1596,1622,1669,1654,1703,1734,1765):
 rr=rows(sid)
 for i,r in enumerate(rr,1):
  p=r['blockstate_path']
  # scope metadata only; earlier rule comparisons are reused, not rerun
  key=(r['blockstate_sha'],r.get('rule_type',r.get('structure')),sid)
  if p in rmeta:assert rmeta[p]==key
  rmeta[p]=key
states=collections.defaultdict(list); statekey={}; slinks=collections.defaultdict(list)
for r in c.execute('select * from d_state_ninth'):
 states[r['source_path']].append(r);statekey[r['state_id']]=r
for r in c.execute('select * from d_link_ninth'):
 slinks[(r['state_sid'],r['state_loc'])].append(r)
def ds(p):
 rr=rulegroups[p];ss=states[p];ll=[q for r in ss for q in slinks[(r['state_sid'],r['state_loc'])]]
 return dict(rule_positions=len({r['rule_index'] for r in rr}),rule_option_rows=len(rr),state_rows=len(ss),matched=sum(int(r['options'])>0 for r in ss),option_instances=len(ll),recorded_options=sum(int(r['options']) for r in ss),sha=rmeta[p][0],type=rmeta[p][1],evidence=({'rule_sid':rr[0]['rule_sid'],'rule_locs':[r['rule_loc'] for r in rr],'state_sid':ss[0]['state_sid'],'state_locs':[r['state_loc'] for r in ss],'link_sids':sorted({r['link_sid'] for r in ll}),'fixed_sid':1589,'fixed_loc':fixed[p][0]}))
D=[];dby=collections.defaultdict(list);allpaths=set()
for sid in (1605,1674,1658,1707,1738,1769):
 for i,r in enumerate(rows(sid),1):
  p=r.get('path',r.get('blockstate_path'));assert p not in allpaths;allpaths.add(p)
  a=ds(p);sh=r.get('git_blob_sha',r.get('blockstate_sha'));tt=r.get('source_type',r.get('structure'))
  pairs={'source_sha':(sh,a['sha']),'fixed_scope_sha':(sh,fixed[p][1]['git_blob_sha']),'type':(tt,a['type']),'rule_positions':(int(r.get('rules',r.get('rule_positions'))),a['rule_positions']),'rule_options':(int(r.get('rule_choice_rows',r.get('model_alternative_rows'))),a['rule_option_rows']),'states':(int(r.get('syntactic_candidates',r.get('syntactic_state_cases'))),a['state_rows']),'model_options':(int(r.get('model_option_applications',r.get('model_application_options'))),a['option_instances']),'state_link_count':(a['recorded_options'],a['option_instances'])}
  if 'syntactic_cases_matched' in r:pairs['matched_states']=(int(r['syntactic_cases_matched']),a['matched'])
  if 'unmatched_syntactic_states' in r:pairs['unmatched_states']=(int(r['unmatched_syntactic_states']),a['state_rows']-a['matched'])
  n,d=comparisons(pairs);D.append((sid,i,p,enc(a['evidence']),enc(pairs),n,enc(d),'verified_summary_fields' if not d else 'deferred'));dby[sid].append(p)
assert len(allpaths)==1156 and set(fixed)==set(rulegroups)==set(states)
# D independent audit claims, exactly scoped to entry/subbatch; only fields supported by prior evidence.
G=[]
def addg(sid,pointer,expected,actual,refs,kind='ledger_aggregate',doc_sid=0,line=0):
 G.append((sid,pointer,doc_sid,line,enc(expected),enc(actual),enc(refs),kind,'verified_aggregate' if expected==actual else 'deferred'))
groups={1590:[p for p in fixed if fixed[p][1]['entry']=='ENTRY1'],1607:dby[1605],1661:dby[1674],1662:dby[1674],1636:dby[1658],1682:dby[1707],1713:dby[1738],1744:dby[1769],1771:list(fixed),1775:list(fixed)}
mapping={
1590:dict(E1_direct_original_blockstate_json='paths',source_rules='rules',source_syntactic_states='states',model_application_rows='links',unique_C_models_found='models'),
1607:dict(snapshot_files='paths',rule_positions_recalculated='positions',choice_options_recalculated='rules',syntactic_states_recalculated='states',independently_matched_state_rows='matched',independently_recalculated_model_options='links',unique_C_models_checked='models',E_exception_models='e_models'),
1661:dict(original_JSON_direct_read='paths',source_rules_choice_rows='rules',syntax_states='states',state_model_options='links'),
1662:dict(original_JSON_checked='paths',rule_option_rows='rules',syntactic_states='states',state_model_options='links',unique_model_paths='models',unique_E_owned_models='e_models',C_preexisting_direct_models='c_models',E_owned_option_instances='e_links'),
}
for s in (1636,1682,1713,1744):
 mapping[s]=dict(source_SHA_and_JSON_pass='paths',rule_choice_rows='rules',syntactic_state_candidates='states',state_model_options='links',unique_models='models',C_direct_models='c_models',E_owned_models='e_models')
for s in (1771,1775):mapping[s]=dict(fixed_scope_paths='paths',source_snapshots_body_SHA_reverified='paths',source_rule_option_rows='rules',syntactic_state_rows='states',state_option_instances='links',distinct_model_paths_C_or_E_sha_verified='models',distinct_E_exception_model_paths='e_models')
def totals(paths):
 aa=[ds(p) for p in paths];ls=[q for p in paths for r in states[p] for q in slinks[(r['state_sid'],r['state_loc'])]]
 models={r['model_path'] for r in ls};es={r['model_path'] for r in ls if r['status']=='E_preserved'}
 return dict(paths=len(paths),rules=sum(a['rule_option_rows'] for a in aa),positions=sum(a['rule_positions'] for a in aa),states=sum(a['state_rows'] for a in aa),matched=sum(a['matched'] for a in aa),links=len(ls),models=len(models),e_models=len(es),c_models=len(models-es),e_links=sum(r['status']=='E_preserved' for r in ls),variants=sum(a['type']=='variants' for a in aa),multipart=sum(a['type']=='multipart' for a in aa))
for s,pp in groups.items():
 j=js(s);a=totals(pp);refs={'fixed_sid':1589,'rule_sids':sorted({rmeta[p][2] for p in pp}),'state_sids':sorted({r['state_sid'] for p in pp for r in states[p]}),'scope_source_sid':s,'paths':len(pp),'model_evidence':'d_link_ninth status; E preserved not certified'}
 for k,v in mapping[s].items():addg(s,'/'+k,j[k],a[v],refs)
 for k in ('variants','multipart'):
  if 'source_types' in j:addg(s,'/source_types/'+k,j['source_types'][k],a[k],refs)
# Explicit markdown aggregate table claims, selected concrete rows, not prior row-count claims for same target.
for s,pp in [(1711,dby[1707]),(1742,dby[1738]),(1774,dby[1769])]:
 a=totals(pp)
 for ln,line in enumerate(raw(s).decode().splitlines(),1):
  if not line.startswith('|'):continue
  cells=[x.strip() for x in line.strip('|').split('|')]
  if len(cells)!=2:continue
  name,val=cells;nums=[int(x.replace(',','')) for x in re.findall(r'\d[\d,]*',val)]
  wanted=None
  if name.startswith('variants / multipart'):wanted=[a['variants'],a['multipart']]
  elif name.startswith('선언된 모델 선택 옵션'):wanted=[a['rules']]
  elif name.startswith('원본 variants 또는 multipart'):wanted=[a['states']]
  elif name.startswith('상태·모델 대안 적용'):wanted=[a['links']]
  elif name.startswith('정적 상태 후보 / 상태·모델 옵션'):wanted=[a['states'],a['links']]
  elif name.startswith('고유 모델 참조'):wanted=[a['models'],a['c_models'],a['e_models']]
  if wanted is not None:addg(s,'line:'+str(ln),nums,wanted,{'fixed_sid':1589,'rule_sids':sorted({rmeta[p][2] for p in pp}),'source_table':'d_rule_evidence_tenth,d_state_ninth,d_link_ninth'},'report_claim',s,ln)
# A: historical measurement transitions, source identity and exact measurement fields.
A=[]
idx={s:locs(s,lambda r:r['texture_id']) for s in (1276,1286,1296,1308,1275,1285,1297,1309,1252,1257,1263,1269)}
for a,b in [(1276,1286),(1286,1296),(1296,1308)]:
 for key,(i,r) in idx[a].items():
  j,q=idx[b][key];metadata={k:[r[k],q[k]] for k in ('family','evidence_type','verification') if r[k]!=q[k]}
  pairs={k:(r[k],q[k]) for k in r if k not in ('family','evidence_type','verification')};n,d=comparisons(pairs)
  A.append((a,i,b,j,key,n,enc(d),enc(metadata),'verified_measurement_projection' if not d else 'deferred'))
# companion hash source lists, deliberately compare only co-defined identity/measurement fields
for a,b in [(1275,1276),(1285,1286),(1297,1296),(1309,1308)]:
 for key,(i,r) in idx[a].items():
  j,q=idx[b][key];pairs={k:(r[k],q[k]) for k in ('texture_id','edition','game_version','source_branch','source_path','source_url','sha256','png_bytes','width','height') if k in r and k in q}
  if 'bytes' in r:pairs['png_bytes']=(r['bytes'],q['png_bytes'])
  n,d=comparisons(pairs);A.append((a,i,b,j,key,n,enc(d),'{}','verified_source_identity_projection' if not d else 'deferred'))
S=[];task=locs(569,lambda r:r['texture_id']);stage=locs(1268,lambda r:r['stage_id']);manifest=js(1266)
for key,(i,r) in idx[1269].items():
 j,q=idx[1308][key];k,t=task[key];l,u=stage[r['stage_id']]
 pairs={'texture_id':(r['texture_id'],q['texture_id']),'task_id':(r['item_id'],t['item_id']),'stage':(r['stage_id'],t['work_id']),'material_family':(r['material_family'],q['family']),'task_family':(r['material_family'],t['material_family']),'path':(r['user_supplied_asset_path'],q['source_branch']+'/'+q['source_path']),'task_path':(r['user_supplied_asset_path'],q['source_branch']+'/'+t['source_path']),'historical_sha256':(r['v4_historical_sha256'],q['sha256']),'task_sha256':(r['v4_historical_sha256'],t['v4_source_sha256']),'measurement_blob':(r['original_v4_measurement_blob_sha'],reg[1308][1]),'task_blob':(r['original_v4_task_ledger_blob_sha'],reg[569][1]),'stage_revision':(r['stage_revision_at_integration'],u['integration_reference_revision']),'state_pin_metadata':(r['integration_ref_state_blob_sha'],u['integration_reference_state_blob_sha']),'stage_completion_metadata':(r['source_scope_complete_at_pinned_reference'],u['source_scope_complete_at_integration_pin'])}
 n,d=comparisons(pairs);S.append((1269,i,key,j,k,l,n,enc(d),'verified_ledger_projection' if not d else 'deferred'))
# full transition rows, preserve administrative changes and do not certify missing STATE content.
for a,b in [(1252,1257),(1257,1263),(1263,1269)]:
 for key,(i,r) in idx[a].items():
  j,q=idx[b][key];common=set(r)&set(q);changes={k:[r[k],q[k]] for k in sorted(common) if r[k]!=q[k]}
  if a==1263:allowed={'integration_ref_state_blob_sha','latest_live_state_blob_sha','source_scope_complete_at_pinned_reference','source_scope_complete_latest_live'} if r['stage_id']=='1-1-01' else set()
  elif a==1257:allowed={'stage_revision_at_integration','integration_ref_state_blob_sha','stage_item_last_verified_revision_at_integration_pin','source_scope_complete_at_pinned_reference'} if r['stage_id']=='1-1-02' else set()
  else:allowed=set()
  d={k:v for k,v in changes.items() if k not in allowed}
  A.append((a,i,b,j,key,len(common),enc(d),enc(changes),'verified_historical_metadata_projection' if not d else 'deferred'))
# v42 report/manifest aggregate and per-stage pinned report/summary evidence.
stageproof=[]
by_stage=collections.defaultdict(list)
for _,r in idx[1269].values():by_stage[r['stage_id']].append(r)
sha_to_sid=collections.defaultdict(list)
for sid,(p,h,f) in reg.items():sha_to_sid[h].append(sid)
for i,m in enumerate(manifest['pinned_stages'],1):
 k=m['stage'];l,r=stage[k];tt=by_stage[k];rep=[s for s in sha_to_sid[m['source_report_sha']] if reg[s][0]==r['latest_report_path']];summ=[s for s in sha_to_sid[m['source_summary_sha']] if reg[s][0]==r['latest_summary_path']]
 assert len(rep)==len(summ)==1;raw(rep[0]);js(summ[0])
 pairs={'revision':(m['revision'],r['integration_reference_revision']),'target':(m['target'],len(tt)),'source_completed_metadata':(m['source_completed'],sum(x['source_scope_complete_at_pinned_reference']=='true' for x in tt)),'stage_target_count':(int(r['target_png_count']),len(tt)),'stage_complete_count':(int(r['pinned_source_scope_completed_count']),sum(x['source_scope_complete_at_pinned_reference']=='true' for x in tt)),'report_blob':(m['source_report_sha'],reg[rep[0]][1]),'summary_blob':(m['source_summary_sha'],reg[summ[0]][1]),'state_sha_metadata':(m['source_state_sha'],r['integration_reference_state_blob_sha'])}
 n,d=comparisons(pairs);stageproof.append((1266,i,k,l,rep[0],summ[0],m['source_state_sha'],n,enc(d),'verified_manifest_metadata_state_body_unavailable' if not d else 'deferred'))
for k,actual in [('integrated_stages',len(by_stage)),('integrated_texture_ids',len(idx[1269])),('source_only_completed_stages',sum(all(x['source_scope_complete_at_pinned_reference']=='true' for x in rr) for rr in by_stage.values())),('source_only_completed_texture_ids',sum(r['source_scope_complete_at_pinned_reference']=='true' for _,r in idx[1269].values())),('remaining_source_only',sum(r['source_scope_complete_at_pinned_reference']!='true' for _,r in idx[1269].values())),('ingame_observed_count',sum(r['actual_ingame_verified']=='yes' for _,r in idx[1269].values()))]:
 addg(1266,'/'+k,manifest[k],actual,{'scope_sid':1269,'stage_sid':1268},'historical_metadata_aggregate')
for ln,line in enumerate(raw(1267).decode().splitlines(),1):
 if not line.startswith('| 1-1-'):continue
 cells=[v.strip() for v in line.strip('|').split('|')];k=cells[0];rr=by_stage[k];n=sum(r['source_scope_complete_at_pinned_reference']=='true' for r in rr)
 addg(1267,'line:'+str(ln),[int(cells[2]),cells[3],cells[4]],[len(rr),stage[k][1]['integration_reference_revision'],f'{n}/{len(rr)}'],{'scope_sid':1269,'stage_sid':1268},'historical_report_metadata',1267,ln)
# A→C raw model-face crosswalk. Read existing ledgers; no PNG decode.
cf={};cprior={(r['face_sid'],r['face_loc']):r for r in c.execute('select * from c_face_eighth')}
png={r['png_path']:(i,r) for i,r in enumerate(rows(1571),1)}
pngproof={(r['png_path'],r['png_sha'],r['unique_loc']) for r in c.execute("select * from c_png_eighth where status='verified'")}
for sid in (1519,1529,1542,1555,1575):
 for i,r in enumerate(rows(sid),1):
  p=r['leaf_path']
  if not any(k in p for k in ('_door_','_trapdoor_','_shelf')):continue
  k=(p,int(r['element_index']),r['direction']);assert k not in cf,k;cf[k]=(sid,i,r)
F=[];face_lookup={}
for sid in (1215,1221,1228):
 for i,r in enumerate(rows(sid),1):
  m=r.get('leaf',r.get('wood')+'_trapdoor_'+r.get('kind',''));p=modelpath(m);e=int(r.get('element',0));d=r.get('side',r.get('face'));k=(p,e,d);assert k not in face_lookup,k
  ps=r.get('PNG_sha',r.get('png_sha'));uv=r.get('UV',r.get('uv'))
  z=cf.get(k);dif={};n=0;cs=cl=pl=0
  if not z:dif['C_face_identity']=['present','absent']
  else:
   cs,cl,q=z;prev=cprior.get((cs,cl));pngrow=png.get(q['png_path'])
   pairs={'leaf_sha':(r['leaf_sha'],q['leaf_sha']),'template_sha':(r['template_sha'],q['geometry_sha']),'template_path':(modelpath(r.get('template',r.get('model_template'))),q['geometry_path']),'uv':(norm(uv),arr(q['original_uv']) if q['original_uv'] else None),'uv_rotation_effective':(int(r['UV_rotation']),int(q['face_rotation_original'] or 0)),'cullface_declaration':(r['cullface'],q['cullface_original']),'C_face_prior':(True,bool(prev and prev['status']=='verified_bound' and prev['source_path']==p and prev['element_index']==e and prev['direction']==d and prev['png_path']==q['png_path']))}
   # Store normalized arrays as JSON-compatible strings.
   pairs['uv']=(enc([str(x.normalize()) for x in pairs['uv'][0]]),enc([str(x.normalize()) for x in pairs['uv'][1]]) if pairs['uv'][1] is not None else None)
   if pngrow:
    pl,pr=pngrow;pairs['PNG_sha']=(ps,pr['png_sha']);pairs['prior_PNG_proof']=(True,(q['png_path'],pr['png_sha'],pl) in pngproof)
   else:pairs['PNG_sha']=(ps,None)
   if 'PNG_source' in r:pairs['PNG_path']=(r['PNG_source'],q['png_path'])
   if 'from' in r:
    for a,b in [('from','element_from'),('to','element_to')]:pairs[a]=(str(norm(r[a])),str(arr(q[b])))
   n,dif=comparisons(pairs)
  stat='verified_C_face_projection' if not dif else 'deferred'
  F.append((sid,i,p,e,d,cs,cl,1571 if pl else 0,pl,n,enc(dif),stat))
  face_lookup[k]=(sid,i,r,stat,cs,cl)
# Shelf assembly prior D condition → models/rotation, exact key.
def state_options(st):
 if not st or st['status']!='verified_source_condition_only':return None
 opts=[]
 for ri,ai in json.loads(st['matched_options']):
  z=rulekey[(st['source_path'],ri,ai)];o=json.loads(z['option'])
  opts.append((z,o))
 return opts
def state_identity(m,properties):return m+'|'+','.join(f'{k}={v}' for k,v in sorted(properties.items()))
assembly={};H=[]
for i,r in enumerate(rows(1225),1):
 m=r['wood']+'_shelf';pr={k:r[k] for k in ('facing','powered','side_chain')}; key=state_identity(m,pr);st=statekey.get(key);oo=state_options(st);pairs={};ev=[]
 if oo:
  models=sorted([o['model_path'] for _,o in oo])
  pairs={'blockstate_sha':(r['blockstate_sha'],fixed[blockpath(m)][1]['git_blob_sha']),'models':(sorted(map(modelpath,[r['body_model'],r['front_model']])),models),'model_count':(int(r['models']),len(oo)),'yaw':([int(r['yaw'])]*len(oo),[o['y_value'] or 0 for _,o in oo])}
  for k in ('body','front'):
   fname=r[k+'_model'];p=modelpath(fname);shas={x[2]['leaf_sha'] for kk,x in face_lookup.items() if kk[0]==p}
   pairs[k+'_sha']=(r[k+'_sha'],next(iter(shas)) if len(shas)==1 else None)
  ev=[[z['rule_sid'],z['rule_loc']] for z,o in oo]
 else:pairs={'state':('present','missing')}
 n,d=comparisons(pairs);stat='verified_static_assembly_projection' if not d else 'deferred'
 H.append((1225,i,key,st['state_sid'] if st else 0,st['state_loc'] if st else 0,enc(ev),n,enc(d),stat));assembly[key]=(i,r,stat)
# Projection rows: A source face local UV/alpha fields + previously verified C face + D exact selected model/rotation.
P=[]
for sid in (1217,1224,1230):
 for i,r in enumerate(rows(sid),1):
  wood=r['wood']
  if sid==1217:
   fam='trapdoor';m=r['variant_model'].split('/')[-1];pr=prop(r['key']);e=0;pg=r['source_png_sha'];v=r['UV']
  elif sid==1230:
   fam='door';m=wood+'_door_'+r['source_model'];pr=prop(r['key']);e=0;pg=r['PNG_sha'];v=r['UV']
  else:
   fam='shelf';m=r['model'];pr={k:r[k] for k in ('facing','powered','side_chain')};e=int(r['element']);pg=r['PNG_sha'];v=r['UV']
  path=modelpath(m);key=state_identity(wood+'_'+fam,pr);k=(path,e,r['local_face']);prev=face_lookup.get(k);st=statekey.get(key);oo=state_options(st);pairs={};ev=[];fs=fl=cs=cl=asloc=0
  if not prev:pairs['A_face']=('present','missing')
  else:
   fs,fl,q,stat,cs,cl=prev
   pairs.update(leaf_sha=(r['leaf_sha'],q['leaf_sha']),template_sha=(r['template_sha'],q['template_sha']),PNG_sha=(pg,q.get('PNG_sha',q.get('png_sha'))),local_uv=(v,q.get('UV',q.get('uv'))),local_C_proof=('verified_C_face_projection',stat))
   if sid==1217:
    pairs.update(uv_rotation=(r['UV_rotation'],q['UV_rotation']),texels=(r['texels'],q['texel_references']),alpha_zero=(r['alpha_zero'],q['alpha_zero']),alpha_partial=(r['alpha_partial'],q['alpha_partial']),alpha_opaque=(r['alpha_opaque'],q['alpha_opaque']))
   elif sid==1230:
    pairs.update(uv_rotation=(r['UV_rotation'],q['UV_rotation']),texels=(r['texels'],q['source_texel_uses']),alpha_zero=(r['alpha0'],q['alpha0']),alpha_partial=(r['alpha_partial'],q['alpha_partial']))
   else:
    pairs.update(texels=(r['source_texel_uses'],q['source_RGBA_texel_uses']),alpha_zero=(r['alpha_zero'],q['alpha_zero']),alpha_partial=(r['alpha_partial'],q['alpha_partial']))
  if oo:
   sel=[(z,o) for z,o in oo if o['model_path']==path]
   pairs['D_selected_model']=(1,len(sel))
   if len(sel)==1:
    z,o=sel[0];ev=[z['rule_sid'],z['rule_loc']]
    if 'rotation_x' in r:pairs['rotation_x_effective']=(int(r['rotation_x']),o['x_value'] or 0)
    if 'rotation_y' in r:pairs['rotation_y_effective']=(int(r['rotation_y']),o['y_value'] or 0)
    if sid==1224:
     a=assembly.get(key)
     if a:asloc=a[0];pairs['shelf_assembly_prior']=('verified_static_assembly_projection',a[2])
     else:pairs['shelf_assembly_prior']=('present','missing')
   if 'source_blockstate_sha' in r:pairs['blockstate_sha']=(r['source_blockstate_sha'],fixed[st['source_path']][1]['git_blob_sha'])
   pairs['D_link_reference']=(True,any(q['model_path']==path and q['status'] in ('verified','verified_via_state_identity') for q in slinks[(st['state_sid'],st['state_loc'])]))
  else:pairs['D_state']=('present','missing')
  n,d=comparisons(pairs);P.append((sid,i,key,path,e,r['local_face'],fs,fl,cs,cl,st['state_sid'] if st else 0,st['state_loc'] if st else 0,enc(ev),asloc,n,enc(d),'verified_local_face_and_static_selection' if not d else 'deferred'))
# A report records on endpoint geometry: compare selected model paths, x/y and
# uvlock effective values plus declared template and existing bounding coordinates.
# No independent interpolation, z rotation, runtime or pixel assertion.
N=[]; endpoint_group=collections.defaultdict(list)
for i,r in enumerate(rows(1239),1):
 fam=r['family'];m=r['wood']+'_'+fam;common={k:r[k] for k in ('facing','half','hinge','side_chain') if r[k]};pairs={};ev={}
 for label,choice in [('from',r['from_value']),('to',r['to_value'])]:
  props=dict(common);props[r['changed_property']]=choice;key=state_identity(m,props)
  st=statekey.get(key);oo=state_options(st)
  claim=[q.split('|') for q in r[label+'_models'].split('+')]
  if not oo:pairs[label+'_state']=('present','missing');continue
  actual=[(o['model_path'],o['x_value'] or 0,o['y_value'] or 0,o['uvlock_value'] or False) for _,o in oo]
  declared=[(modelpath(q[0]),int(q[1]),int(q[2]),q[4]=='true') for q in claim]
  pairs[label+'_selected_model_transform']=(declared,actual)
  pairs[label+'_count']=(int(r['source_model_count']),len(oo))
  ev[label]={'state_sid':st['state_sid'],'state_loc':st['state_loc'],'rules':[[z['rule_sid'],z['rule_loc']] for z,o in oo]}
  templates=[];bounds=[]
  for p,_,_,_ in actual:
   f=[q for (mp,e,d),q in cf.items() if mp==p]
   tpl={q[2]['geometry_path'].split('/')[-1] for q in f};templates.append(next(iter(tpl)) if len(tpl)==1 else None)
   byel=collections.defaultdict(set)
   for _,_,q in f:byel[int(q['element_index'])].add((tuple(json.loads(q['element_from'])),tuple(json.loads(q['element_to']))))
   bounds.append([(list(next(iter(v))[0]),list(next(iter(v))[1])) for _,v in sorted(byel.items()) if len(v)==1])
  declared_bounds=[[(a['from'],a['to']) for a in json.loads(part)] for part in r[label+'_model_element_bounds'].split('+')]
  pairs[label+'_template_paths']=(r[label+'_template_paths'].split('+'),templates)
  pairs[label+'_element_bounds']=(declared_bounds,bounds)
 n,d=comparisons(pairs);N.append((1239,i,m,r['changed_property'],enc(ev),n,enc(d),'verified_static_endpoint_projection' if not d else 'deferred'))
 endpoint_group[(fam,r['changed_property'])].append(r)
# Existing explicit endpoint summary flags: aggregate recorded rows, not new geometry extraction.
j=js(1247)
for i,g in enumerate(j['static_endpoint_geometry']):
 rr=endpoint_group[(g['family'],g['variable'])]
 def flag(r,k):return r[k]=='true'
 tests={'endpoint_pairs':len(rr),'geometry_bounds_change':sum(flag(r,'source_geometry_element_bounds_changed') for r in rr),'static_rotation_change':sum(any(flag(r,k) for k in ('source_static_x_rotation_changed','source_static_y_rotation_changed','source_static_z_rotation_changed')) for r in rr),'UV_layout_change':sum(flag(r,'source_face_UV_layout_changed') for r in rr),'texture_slot_change':sum(flag(r,'source_model_texture_slot_changed') for r in rr),'both_geometry_and_rotation_change':sum(flag(r,'source_geometry_element_bounds_changed') and any(flag(r,k) for k in ('source_static_x_rotation_changed','source_static_y_rotation_changed','source_static_z_rotation_changed')) for r in rr),'only_face_atlas_change':sum(flag(r,'source_face_UV_layout_changed') and not any(flag(r,k) for k in ('source_geometry_element_bounds_changed','source_static_x_rotation_changed','source_static_y_rotation_changed','source_static_z_rotation_changed','source_model_texture_slot_changed')) for r in rr)}
 for k,v in tests.items():addg(1247,f'/static_endpoint_geometry/{i}/{k}',g[k],v,{'endpoint_sid':1239,'group':[g['family'],g['variable']]},'recorded_endpoint_flag_aggregate')
# 42 door wood/face aggregates vs exact selected A source-face rows.
for i,r in enumerate(rows(1227),1):
 ff=[q for k,(_,_,q,_,_,_) in face_lookup.items() if q.get('wood')==r['wood'] and q.get('face')==r['face'] and 'PNG_source' in q]
 actual={'model_patch_count':len(ff),'texel_references':sum(int(q['source_texel_uses']) for q in ff),'patches_with_alpha0':sum(int(q['alpha0'])>0 for q in ff),'alpha0_ref_uses':sum(int(q['alpha0']) for q in ff),'patches_with_partial_alpha':sum(int(q['alpha_partial'])>0 for q in ff),'source_cullface_missing':sum(not q['cullface'] for q in ff)}
 for k,v in actual.items():addg(1227,f'row:{i}/{k}',int(r[k]),v,{'face_sid':1228,'wood':r['wood'],'face':r['face']},'recorded_face_aggregate')
# v4 family totals and rounded means of the original stored measurements.
for i,r in enumerate(rows(1312),1):
 ff=[q for _,q in idx[1308].values() if q['family']==r['family']];old=sum(q['texture_id'] in idx[1296] for q in ff)
 actual={'total':len(ff),'old_100':old,'new_50':len(ff)-old,'has_nonopaque_alpha':sum(Decimal(q['fully_opaque_pct'])<100 for q in ff),'textures_32x32':sum(q['width']==q['height']=='32' for q in ff)}
 for k,v in actual.items():addg(1312,f'row:{i}/{k}',int(r[k]),v,{'measurement_sid':1308,'previous_measurement_sid':1296,'family':r['family']},'stored_measurement_aggregate')
 for k,f in [('mean_unique_RGB','unique_rgb_visible'),('mean_luma_std','luma_std')]:
  reported=Decimal(r[k]);calc=(sum(Decimal(q[f]) for q in ff)/len(ff)).quantize(Decimal('0.01'))
  addg(1312,f'row:{i}/{k}',str(reported.quantize(Decimal('0.01'))),str(calc),{'measurement_sid':1308,'family':r['family'],'rounding':'nearest two decimal places'},'stored_measurement_aggregate')
# v4 manifest explicitly separates sampling from source/JAR/runtime validation.
v4=js(1307);v4refs={'measurement_sid':1308,'previous_sid':1296,'new_source_sid':1309}
for k,v in [('prior_count',len(idx[1296])),('new_count',len(set(idx[1308])-set(idx[1296]))),('measured_metadata_total',len(idx[1308])),('families',len({q['family'] for _,q in idx[1308].values()})),('new_png_verified',sum(q['verified_png']=='1' for _,q in idx[1309].values())),('old_100_csv_sha256',used[1296][4])]:addg(1307,'/'+k,v4[k],v,v4refs,'stored_measurement_aggregate')
for k,v in v4['image_resolutions'].items():addg(1307,'/image_resolutions/'+k,v,sum(q['width']+'x'+q['height']==k for _,q in idx[1308].values()),v4refs,'stored_measurement_aggregate')


# New A static transition rows, not runtime animation evidence. Compare both
# endpoints to the already verified D rule/state selection, then its claim flags.
T=[];tg=collections.defaultdict(list)
for i,r in enumerate(rows(1246),1):
 m=r['wood']+'_'+r['family'];p=blockpath(m)
 common={k:r[k] for k in ('facing','half','hinge','open','powered','side_chain') if r[k]}
 pairs={'source_sha':(r['source_blockstate_sha'],fixed[p][1]['git_blob_sha'])};ev={};ends=[]
 for label in ('from','to'):
  props=dict(common);props[r['changed_property']]=r[label+'_value']
  st=statekey.get(state_identity(m,props));oo=state_options(st)
  if not oo:pairs[label+'_state']=('present','missing');continue
  actual=[(o['model_path'],o['x_value'] or 0,o['y_value'] or 0,o['uvlock_value'] or False) for _,o in oo]
  declared=[(modelpath(q[0]),int(q[1]),int(q[2]),q[4]=='true') for q in (x.split('|') for x in r[label+'_models'].split('+'))]
  pairs[label+'_options']=(declared,actual);ends.append(actual)
  ev[label]={'state_sid':st['state_sid'],'state_loc':st['state_loc'],'rules':[[z['rule_sid'],z['rule_loc']] for z,o in oo]}
 if len(ends)==2:
  a,b=ends
  for k,v in [('model_changed',[x[0] for x in a]!=[x[0] for x in b]),('x_rotation_changed',[x[1] for x in a]!=[x[1] for x in b]),('y_rotation_changed',[x[2] for x in a]!=[x[2] for x in b]),('model_count_changed',len(a)!=len(b))]:
   pairs[k]=(r[k]=='true',v)
 n,d=comparisons(pairs);T.append((1246,i,m,r['changed_property'],enc(ev),n,enc(d),'verified_static_transition_projection' if not d else 'deferred'))
 tg[(r['family'],r['changed_property'])].append(r)
for i,r in enumerate(rows(1245),1):
 rr=tg[(r['family'],r['changed_property'])]
 tests={'candidate_edges':len(rr),'no_change':sum(q['source_model_selection_different']=='false' for q in rr)}
 for key,source in [('model_changed','model_changed'),('model_selection_different','source_model_selection_different'),('angle_Y_changed','y_rotation_changed'),('angle_X_changed','x_rotation_changed'),('angle_Z_changed','z_rotation_changed'),('model_count_changed','model_count_changed')]:tests[key]=sum(q[source]=='true' for q in rr)
 for k,v in tests.items():addg(1245,f'row:{i}/{k}',int(r[k]),v,{'transition_sid':1246,'group':[r['family'],r['changed_property']]},'recorded_transition_flag_aggregate')
# Independently compare exact A source path/SHA claims to pinned earlier C/D.
hashes=collections.defaultdict(set)
for p,(i,r) in fixed.items():hashes[p].add(r['git_blob_sha'])
for _,_,q in cf.values():
 hashes[q['leaf_path']].add(q['leaf_sha']);hashes[q['geometry_path']].add(q['geometry_sha'])
for p,(i,r) in png.items():
 if (p,r['png_sha'],i) in pngproof:hashes[p].add(r['png_sha'])
I=[]
for i,r in enumerate(rows(1240),1):
 p=r['path'];hs=hashes.get(p,set());pairs={'source_sha':(r['Git_blob_SHA'],next(iter(hs)) if len(hs)==1 else None)}
 n,d=comparisons(pairs);I.append((1240,i,p,n,enc(d),'verified_prior_source_identity' if not d else 'deferred'))
for i,r in enumerate(rows(1241),1):
 p='1.21.11/assets/minecraft/textures/block/'+r['path'];pp=png.get(p);pairs={}
 if pp:
  pl,q=pp;pairs={'sha':(r['blob_sha'],q['png_sha']),'width':(r['original_image_width_px'],q['width']),'height':(r['original_image_height_px'],q['height']),'prior_png_identity':(True,(p,q['png_sha'],pl) in pngproof)}
 else:pairs={'prior_png_identity':(True,False)}
 n,d=comparisons(pairs);I.append((1241,i,p,n,enc(d),'verified_prior_png_metadata' if not d else 'deferred'))

# New comparisons are row-addressed; prior aggregates of projection files (row counts) are not repeated.
db=sqlite3.connect(delta)
def emit(t,cols,data,pk):
 cols=cols.split();intcols=set('sid loc doc_sid line source_sid source_loc target_sid target_loc stage_loc report_sid summary_sid fields face_sid face_loc c_sid c_loc png_sid png_loc element state_sid state_loc assembly_loc measurement_loc task_loc'.split())
 db.execute('create table '+t+' ('+','.join(k+' '+('integer' if k in intcols else 'text')+' not null' for k in cols)+',primary key('+pk+'))')
 db.executemany('insert into '+t+' values ('+','.join('?' for k in cols)+')',data)
 with (out/(t+'.csv')).open('w',newline='',encoding='utf-8') as f:w=csv.writer(f);w.writerow(cols);w.writerows(data)
emit('d_summary_eleventh','sid loc path evidence compared fields differences status',D,'sid,loc')
emit('aggregate_eleventh','sid pointer doc_sid line expected actual evidence kind status',G,'sid,pointer')
emit('a_history_eleventh','source_sid source_loc target_sid target_loc texture_id fields differences metadata_changes status',A,'source_sid,source_loc,target_sid')
emit('a_scope_eleventh','sid loc texture_id measurement_loc task_loc stage_loc fields differences status',S,'sid,loc')
emit('a_stage_eleventh','sid loc stage_id stage_loc report_sid summary_sid state_blob fields differences status',stageproof,'sid,loc')
emit('a_face_eleventh','sid loc model_path element direction c_sid c_loc png_sid png_loc fields differences status',F,'sid,loc')
emit('a_assembly_eleventh','sid loc state_id state_sid state_loc rule_evidence fields differences status',H,'sid,loc')
emit('a_projection_eleventh','sid loc state_id model_path element direction face_sid face_loc c_sid c_loc state_sid state_loc rule_evidence assembly_loc fields differences status',P,'sid,loc')
emit('a_endpoint_eleventh','sid loc block changed_property evidence fields differences status',N,'sid,loc')
emit('a_transition_eleventh','sid loc block changed_property evidence fields differences status',T,'sid,loc')
emit('a_source_identity_eleventh','sid loc path fields differences status',I,'sid,loc')
emit('source_eleventh','sid path blob format sha256',sorted(used.values()),'sid')
db.commit();assert db.execute('pragma integrity_check').fetchone()==('ok',)
tables=[t for (t,) in db.execute("select name from sqlite_master where type='table' and name!='source_eleventh' order by name")]
stats={t:dict(db.execute('select status,count(*) from '+t+' group by status')) for t in tables}
fields={t:db.execute('select sum(fields) from '+t).fetchone()[0] for t in tables if 'fields' in [r[1] for r in db.execute('pragma table_info('+t+')')]}
receipt=dict(scope='3E_linked_checkpoints_only',full_base_present=False,pinned_ref='176f7f34de2336eb7984c4734e97b6eb156c19f4',records=stats,compared_field_occurrences=fields,evidence_sources=len(used),new_extraction=0,prior_rule_revalidation=0,prior_D_texture_revalidation=0,prior_aggregate_counts_not_repeated='A projection and source-face row counts from fifth; new field crosswalk only',D_summary_paths=len(allpaths),D_scope_paths=len(fixed),limits=['A stage STATE bodies not in pinned source registry; metadata consistency only','A PNG SHA and local UV/alpha projection, not independent pixel decoding','A projection world_normal/world_cullface not certified in this round; transition z/animation/timing not certified; manifest identity checks do not certify animation keys or PNG chunks','D syntax domain not runtime registry; E ownership preserved','full 3-D base absent; no 3-I changes or new representative relations'])
(out/'verification.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
with (out/'rollup_eleventh.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['table','status','count']);w.writerows((t,s,n) for t,x in stats.items() for s,n in x.items())
print(json.dumps(receipt,ensure_ascii=False,indent=2))
for t in tables:
 if 'deferred' in stats[t]:
  col='differences' if t!='aggregate_eleventh' else 'pointer'
  print(t,[tuple(r) for r in db.execute('select '+col+',count(*) from '+t+" where status='deferred' group by "+col+' order by count(*) desc limit 8')])
