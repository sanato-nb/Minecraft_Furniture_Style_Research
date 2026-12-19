"""D historical source-rule, assembly, B/C crosswalk review; no new asset measurements."""
import sys
from pathlib import Path
import os
ROOT=Path(sys.argv[1]).resolve(); OUT=Path(sys.argv[2]).resolve();os.chdir(ROOT)
sys.path.insert(0,'stage3e_sixth')
from scan_sixth import *
from collections import Counter,defaultdict
for stage in ['seventh','eighth']:
 for f in Path(f'stage3e_{stage}/evidence_cache').iterdir():cache[int(f.name)]=f
for f in (OUT/'evidence_cache').glob('*'):cache[int(f.name)]=f
used=set()
def rows(s):
 used.add(s);t=tbl(s);return [dict(zip(t[0],r)) for r in t[1:]]
def js(s):
 used.add(s);return obj(s)
def jsonl(s):
 used.add(s);return [json.loads(l) for l in raw(s).splitlines() if l.strip()]
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def pick(r,*keys):
 return next((r[k] for k in keys if k in r),'')
def boolean(x):return x is True or str(x).lower()=='true'
def value(x,k):
 if x in ('',None):return None
 return boolean(x) if k=='uvlock' else int(x)
def modelpath(ref):
 ns,p=ref.split(':',1) if ':' in ref else ('minecraft',ref)
 return f'1.21.11/assets/{ns}/models/{p}.json'
def props(s):
 return dict(x.split('=',1) for x in s.split(',')) if s not in ('','<empty>') else {}
def matches(cond,p):
 if cond is None:return True
 if not isinstance(cond,dict):raise ValueError('unsupported condition')
 for k,v in cond.items():
  if k=='OR':
   if not any(matches(x,p) for x in v):return False
  elif k=='AND':
   if not all(matches(x,p) for x in v):return False
  elif not isinstance(v,str) or p.get(k) not in v.split('|'):return False
 return True
scope={r['source_path']:(i,r) for i,r in enumerate(rows(1572),1)}
bs={r['full_source_path']:(i,r) for i,r in enumerate(rows(1383),1)}
fixed={r['full_source_path']:(i,r) for i,r in enumerate(rows(1512),1)}
C=sqlite3.connect('stage3e_eighth/linked_3e_eighth.sqlite')
B=sqlite3.connect('stage3e_seventh/linked_3e_seventh.sqlite')
cproof=dict(C.execute('select source_path,status from c_model_eighth'))
bproof=dict(B.execute('select source_path,status from b_model_seventh'))
sp=dict(C.execute('select source_path,status from c_scope_eighth'))
slots={}
for s in [1522,1534,1547,1560,1583]:
 for i,r in enumerate(rows(s),1):slots[r['leaf_path'],r['slot']]=(s,i,r)
slotproof={(p,k):st for p,k,st in C.execute('select source_path,slot,status from c_binding_eighth')}
png={r['png_path']:(i,r) for i,r in enumerate(rows(1571),1)}
original={}
for s in [1595,*range(1616,1622),*range(1640,1654),*range(1676,1682),*range(1686,1703),*range(1717,1734),*range(1748,1765)]:
 if s not in cache:continue
 d=js(s)
 for i,r in enumerate(d.get('samples',d.get('entries',[])),1):
  p=r['source_path'];h=pick(r,'source_git_sha','git_blob_sha')
  if 'raw_json' in r and sha_blob(r['raw_json'].encode())==h:original[p]=(s,i,h,json.loads(r['raw_json']))
groups=[(1596,1597,1598,1593,1604),(1622,1623,1631,1614,1632),(1669,1672,1673,1665,1675),(1654,1656,1657,1639,1659),(1703,1705,1706,1685,1708),(1734,1736,1737,1716,1739),(1765,1767,1768,1747,1770)]
db=sqlite3.connect(OUT/'linked_3e_ninth.sqlite')
tables={}
def emit(t,cols,data):
 tables[t]=len(data)
 db.execute('create table '+t+' ('+','.join(c+' '+('integer' if c.endswith(('_sid','_loc')) else 'text')+' not null' for c in cols)+', primary key ('+','.join(cols[:2])+'))')
 db.executemany('insert into '+t+' values ('+','.join('?' for _ in cols)+')',data)
 with open(OUT/(t+'.csv'),'w',newline='') as f:w=csv.writer(f);w.writerow(cols);w.writerows(data)
def modelcheck(r):
 p=r['model_path'];d=[]
 if p not in scope or p not in bs:return 0,0,['no_scope'],False
 ci,c=scope[p];bi,b=bs[p];e=c['C_assignment']=='E_EXCEPTION'
 if r['model_git_sha']!=c['git_blob_sha'] or r['model_git_sha']!=b['git_blob_sha']:d.append('model_sha')
 if sp.get(p)!=('excluded_E_preserved' if e else 'verified'): # actual status checked below
  if e or not sp.get(p,'').startswith('verified'):d.append('scope_proof')
 if not e and (cproof.get(p)!='verified' or bproof.get(p)!='verified'):d.append('BC_proof')
 for keys,target in [
  (('C_entry','C_assignment'),'C_assignment'),(('priority',),'priority'),(('C_source_checked','C_model_source_checked'),'C_model_source_checked'),
  (('C_applied_faces','C_applied_faces_preexisting','C_applied_faces_existing_per_model'),'C_applied_faces'),
  (('C_explicit_UV_faces','C_explicit_uv_faces'),'C_explicit_uv_faces'),(('C_no_UV_key_faces','C_implicit_uv_key_absent_faces'),'C_implicit_uv_key_absent_faces'),
  (('C_png_bound_faces','C_bound_png_face_refs','C_bound_face_count_existing_per_model','C_png_bound_preexisting'),'C_bound_png_face_refs'),
  (('C_template_unbound_faces','C_template_unbound_face_refs','C_unbound_face_count_existing_per_model','C_template_unbound_preexisting'),'C_template_unbound_face_refs'),
  (('C_corrected_heavy_core_faces','C_heavy_core_corrected_faces'),'C_corrected_bare_slot_refs'),
  (('C_texture_slot_rows','C_existing_slot_rows'),'C_binding_rows'),
  (('C_model_source_evidence_path','C_evidence_path','C_source_evidence_path','model_source_evidence_path'),'C_evidence_path')]:
  for k in keys:
   if k in r and r[k].lower()!=c[target].lower():d.append(k)
 for k in ['E_owned','E_owner']:
  if k in r and (boolean(r[k]) if k=='E_owned' else bool(r[k]))!=e:d.append(k)
 return ci,bi,d,e
R=[];S=[];L=[];M=[];T=[];counts=Counter()
for rs,ss,ls,ms,ts in groups:
 rules=defaultdict(dict); mr={}; orig_seen=defaultdict(set)
 for i,r in enumerate(rows(rs),1):
  p=r['blockstate_path'];ri=int(r['rule_index']);ai=int(pick(r,'choice_index','alternative_index','option_index'));n=int(pick(r,'choice_count','alternative_count','options_in_rule'));typ=pick(r,'rule_type','structure')
  cond=json.loads(pick(r,'multipart_when','multipart_when_json') or '{}') if typ=='multipart' else props(r['variant_key'])
  a=json.loads(pick(r,'original_apply','raw_apply'));d=[]
  opt={'rule_index':ri,'alternative_index':ai,'alternative_count':n,'model_ref':r['model_ref'],'model_path':r['model_path']}
  if a.get('model')!=r['model_ref'] or modelpath(r['model_ref'])!=r['model_path']:d.append('model_ref')
  for k in ['x','y','uvlock','weight']:
   opt[k+'_explicit']=boolean(r[k+'_explicit']);opt[k+'_value']=value(pick(r,k,k+'_value'),k)
   if (k in a,a.get(k))!=(opt[k+'_explicit'],opt[k+'_value']):d.append(k)
  osid=oloc=0
  if p in original:
   osid,oloc,h,j=original[p]
   try:
    orig= list(j['variants'].items())[ri] if typ=='variants' else (j['multipart'][ri].get('when',{}),j['multipart'][ri]['apply'])
    oc,oa=orig;oa=oa if isinstance(oa,list) else [oa]
    if typ=='variants':oc=props(oc)
    if h!=r['blockstate_sha'] or oc!=cond or len(oa)!=n or oa[ai]!=a:d.append('original_rule')
    orig_seen[p].add((ri,ai))
   except Exception:d.append('original_rule_lookup')
  k=(ri,ai);assert k not in rules[p];rules[p][k]=(i,typ,cond,opt,r['blockstate_sha'],d)
  R.append((rs,i,p,ri,ai,osid,oloc,enc(opt),enc(d),'deferred' if d else 'verified_original' if osid else 'verified_recorded_apply'))
 for p,data in rules.items():
  if p in original:
   j=original[p][3];ar=list(j['variants'].values()) if 'variants' in j else [x['apply'] for x in j['multipart']]
   assert orig_seen[p]=={(i,k) for i,a in enumerate(ar) for k in range(len(a) if isinstance(a,list) else 1)}
 for i,r in enumerate(rows(ms),1):
  ci,bi,d,e=modelcheck(r);p=r['model_path'];mr[p]=(i,r,d,e)
  M.append((ms,i,p,ci,bi,enc(d),'deferred' if d else 'E_preserved' if e else 'verified'))
 stateopts={}
 for i,r in enumerate(rows(ss) if ss==1597 else jsonl(ss),1):
  p=r['blockstate_path'];st=r['state_id'];d=[];pr=props(pick(r,'property_combination','property_key'))
  if ss==1597:opts=json.loads(r['model_options_json']);ids=[int(x) for x in r['matched_rules'].split('|') if x]
  elif ss==1623:opts=[a for g in r['simultaneous_model_groups'] for a in g['alternatives']];ids=r['matched_rules']
  else:opts=r['model_options'];ids=r['matched_rules']
  actual={};expected={}
  for (ri,ai),(loc,typ,cond,opt,h,rd) in rules[p].items():
   if matches(cond,pr):expected[ri,ai]=opt
  for o in opts:
   ri=o['rule_index'];ai=pick(o,'choice_index','alternative_index');k=(ri,ai);ref=rules[p].get(k)
   if not ref:d.append('unknown_rule');continue
   v={k:o[k] for k in ['rule_index','model_ref','model_path']};v['alternative_index']=ai;v['alternative_count']=pick(o,'choice_count','alternative_count') or ref[3]['alternative_count']
   for fld in ['x','y','uvlock','weight']:
    v[fld+'_explicit']=o[fld+'_explicit'];v[fld+'_value']=pick(o,fld,fld+'_value');v[fld+'_value']=None if v[fld+'_value']=='' else v[fld+'_value']
   if k in actual:d.append('duplicate_option')
   actual[k]=v
   if ref[4]!=r['blockstate_sha'] or ref[5]:d.append('rule_identity')
  if actual!=expected:d.append('assembly_options')
  if set(ids)!={k[0] for k in expected}:d.append('matched_rules')
  if 'model_option_count' in r and int(r['model_option_count'])!=len(actual):d.append('option_count')
  if str(pick(r,'game_property_validity','game_state_registered')).lower()!='unverified':d.append('runtime_status')
  assert st not in stateopts;stateopts[st]=(i,p,r['blockstate_sha'],actual,d)
  S.append((ss,i,st,p,rs,len(actual),enc(sorted(expected)),enc(d),'deferred' if d else 'verified_source_condition_only'))
 seen=set()
 for i,r in enumerate(rows(ls),1):
  st=r['state_id'];si,p,h,opts,sd=stateopts[st];ri=int(pick(r,'source_rule_index','rule_index'));ai=int(pick(r,'choice_index','alternative_index'));o=opts.get((ri,ai));d=[]
  if not o or o['model_path']!=r['model_path'] or pick(r,'blockstate_source_sha','blockstate_sha','blockstate_git_sha') not in ('',h) or pick(r,'blockstate_source_path','blockstate_path') not in ('',p):d.append('state_option')
  if o:
   if 'model_ref' in r and r['model_ref']!=o['model_ref']:d.append('link_model_ref')
   if 'choice_count' in r and int(r['choice_count'])!=o['alternative_count']:d.append('link_choice_count')
   if 'alternative_count' in r and int(r['alternative_count'])!=o['alternative_count']:d.append('link_choice_count')
   for k in ['x','y','uvlock','weight']:
    if k+'_explicit' in r and (boolean(r[k+'_explicit']),value(pick(r,k,k+'_value'),k))!=(o[k+'_explicit'],o[k+'_value']):d.append('link_'+k)
   if 'alternative_not_simultaneous' in r and boolean(r['alternative_not_simultaneous'])!=(o['alternative_count']>1):d.append('link_alternative')
  if sd:d.append('state_deferred')
  ci,bi,md,e=modelcheck(r);d+=md
  m=mr.get(r['model_path'])
  if not m or m[2] or m[1]['model_git_sha']!=r['model_git_sha']:d.append('crosswalk')
  if (st,ri,ai) in seen:d.append('duplicate_link')
  seen.add((st,ri,ai))
  L.append((ls,i,st,ss,si,ms,m[0] if m else 0,r['model_path'],ci,bi,enc(d),'deferred' if d else 'E_preserved' if e else 'verified_via_state_identity' if ls==1631 else 'verified'))
 counts['missing_state_links']+=len({(st,*k) for st,(_,_,_,opts,_) in stateopts.items() for k in opts}-seen)
 if ts not in cache:counts['texture_ledgers_unavailable']+=1;continue
 for i,r in enumerate(rows(ts),1):
  p=r['model_path'];k=pick(r,'texture_slot','slot');b=slots.get((p,k));d=[];ps=pl=0
  if not b:d.append('slot_missing');bsid=bl=0
  else:
   bsid,bl,q=b
   for keys,target in [(('model_source_git_sha','model_git_sha'),'leaf_sha'),(('source_slot_value','C_raw_value','raw_value'),'raw_value'),(('C_resolved_texture','resolved_texture'),'resolved_texture'),(('C_slot_chain','slot_chain'),'slot_chain'),(('C_binding_status','binding_status'),'status'),(('C_defining_model_source','defining_model_path'),'defining_source_path')]:
    if pick(r,*keys)!=q[target]:d.append(target)
   if pick(r,'C_slot_evidence_path','C_binding_file')!=reg[bsid][0] or pick(r,'C_slot_evidence_sha','C_slot_evidence_git_sha','C_binding_blob_sha')!=reg[bsid][1]:d.append('slot_evidence')
   if not slotproof.get((p,k),'').startswith('verified'):d.append('prior_slot')
  pn=r['png_path'];hold=False
  if pn:
   if pn in png:
    pl,q=png[pn];ps=1571
    if pick(r,'png_git_sha','png_blob_sha')!=q['png_sha'] or pick(r,'C_png_RGBA_sha256','C_png_rgba_sha256','rgba_sha256_prior')!=q['rgba_sha256']:d.append('png_identity')
   else:hold=True
  else:hold=True
  T.append((ts,i,p,k,bsid,bl,ps,pl,pn,enc(d),'deferred' if d else 'unresolved_preserved' if hold else 'verified'))
for name,cols,data in [
 ('d_rule_ninth','rule_sid rule_loc source_path rule_index alternative_index original_sid original_loc option differences status',R),
 ('d_state_ninth','state_sid state_loc state_id source_path rule_sid options matched_options differences status',S),
 ('d_link_ninth','link_sid link_loc state_id state_sid state_loc model_sid model_loc model_path c_scope_loc b_scope_loc differences status',L),
 ('d_model_ninth','model_sid model_loc model_path c_scope_loc b_scope_loc differences status',M),
 ('d_texture_ninth','texture_sid texture_loc model_path slot binding_sid binding_loc png_sid png_loc png_path differences status',T),
 ('source_ninth','sid path blob format sha256',[(s,*reg[s],hashlib.sha256(raw(s)).hexdigest()) for s in sorted(used)])]:
 # source table uses sid unique ; composite (sid,path) also safe
 emit(name,cols.split(),data)
db.commit()
stats={t:dict(db.execute('select status,count(*) from '+t+' group by status')) for t in tables if t!='source_ninth'}
print(json.dumps(stats,indent=2));print(counts)
for t in stats:print(t,db.execute("select differences,count(*) from "+t+" where status='deferred' group by differences order by count(*) desc limit 15").fetchall())
assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
(OUT/'verification.json').write_text(json.dumps(dict(records=stats,coverage=dict(counts),sources=len(used),integrity='ok'),indent=2)+'\n')
