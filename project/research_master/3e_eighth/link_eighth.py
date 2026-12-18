import sys
sys.path.insert(0,'stage3e_sixth')
from scan_sixth import *
from collections import defaultdict,Counter
from functools import lru_cache
R=Path('stage3e_eighth')
for f in (R/'evidence_cache').iterdir():cache[int(f.name)]=f
@lru_cache(None)
def rows(s):
 t=tbl(s);return [dict(zip(t[0],r)) for r in t[1:]]
def ix(rs,key):
 d={key(r):(i,r) for i,r in enumerate(rs,1)};assert len(d)==len(rs);return d
def js(x):return json.loads(x) if x else None
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(x):return hashlib.sha256(enc(x).encode()).hexdigest()
def dif(a,b):return [k for k in a if k not in b or a[k]!=b[k]]
def pathtex(x):return x if ':' in x else 'minecraft:'+x
def pngpath(x):
 ns,p=pathtex(x).split(':',1);return f'1.21.11/assets/{ns}/textures/{p}.png'
E=[(1,1519,1520,1521,1522),(2,1529,1531,1532,1534),(3,1542,1543,1545,1547),(4,1555,1556,1558,1560),(5,1575,1579,1581,1583)]
scope=ix(rows(1572),lambda r:r['source_path']);fixed=ix(rows(1512),lambda r:r['full_source_path'])
bs=ix(rows(1383),lambda r:r['full_source_path']);bm=ix(rows(1394),lambda r:r['full_source_path'])
be={}
for s in [1386,1387,1388]:
 for i,r in enumerate(rows(s),1):
  k=(r['leaf_path'],int(r['element_index']));assert k not in be;be[k]=(s,i,r)
pngs=ix(rows(1571),lambda r:r['png_path'])
erratta=ix(rows(1577),lambda r:(r['model_path'],int(r['element_index']),r['direction']))
hp=obj(1578);text=raw(1576).decode()
used={1572,1512,1383,1394,1386,1387,1388,1571,1577,1578,1576,1574,1569,2877,1544,1557,1580}
# Every cumulative C model and applied face path must be unique.
models={};faces={};bind={};png_occ=defaultdict(list)
for n,fs,ms,ps,ts in E:
 used|={fs,ms,ps,ts}
 for i,r in enumerate(rows(ms),1):
  p=r['leaf_path'];assert p not in models;models[p]=(n,ms,i,r)
 for i,r in enumerate(rows(ts),1):
  k=(r['leaf_path'],r['slot']);assert k not in bind;bind[k]=(ts,i,r)
 for i,r in enumerate(rows(fs),1):
  k=(r['leaf_path'],int(r['element_index']),r['direction']);assert k not in faces;faces[k]=(n,fs,i,r)
 for i,r in enumerate(rows(ps),1):png_occ[r['png_path']].append((n,ps,i,r))
def resolve(p,slot):
 chain=[];cur=slot
 while True:
  chain.append(cur)
  if cur in chain[:-1]:return 'cycle','', '>'.join(chain)
  if (p,cur) not in bind:return 'missing_slot','','>'.join(chain)
  val=bind[p,cur][2]['raw_value']
  if val.startswith('#'):cur=val[1:]
  else:return 'resolved',pathtex(val),'>'.join(chain)
fx=[];tx=[];px=[];ux=[];mx=[];sx=[];hx=[];ax=[]
for (p,slot),(s,i,r) in bind.items():
 n,ms,mi,m=models[p];d=[]
 chain=[x['path'] for x in js(m['parent_chain'])]
 expected=(r['status'],r['resolved_texture'],r['slot_chain']);actual=resolve(p,slot)
 if actual!=expected:d.append('slot_resolution')
 if r['defining_source_path'] not in chain:d.append('defining_source_not_in_parent_chain')
 if r['leaf_sha']!=m['leaf_sha'] or r['model']!=m['model']:d.append('model_identity')
 status='deferred_mismatch' if d else 'verified_slot' if actual[0]=='resolved' else 'verified_unresolved_preserved'
 tx.append((s,i,ms,mi,p,slot,enc(expected),enc(actual),r['defining_source_path'],enc(d),status))
# Cross-check every C applied face with the existing B cumulative raw_faces object,
# preserving original UV absence and original texture text.
for (p,idx,direction),(n,s,i,r) in faces.items():
 bs0,bi,b=be[p,idx];m=models[p][3];f=js(b['raw_faces'])[direction];uv=f.get('uv')
 expected=dict(sha=b['leaf_sha'],priority=b['priority'],provider=b['provider_path'],provider_sha=b['provider_sha'],texture=f['texture'],uv=uv,uv_type='explicit_source' if 'uv' in f else 'implicit_source_absent',rotation=f.get('rotation'),cull=f.get('cullface',''),start=js(b['raw_from']),end=js(b['raw_to']),reverse_x=bool(uv and uv[0]>uv[2]),reverse_y=bool(uv and uv[1]>uv[3]))
 actual=dict(sha=r['leaf_sha'],priority=r['priority'],provider=r['geometry_path'],provider_sha=r['geometry_sha'],texture=r['face_texture'],uv=js(r['original_uv']),uv_type=r['uv_type'],rotation=int(r['face_rotation_original']) if r['face_rotation_original'] else None,cull=r['cullface_original'],start=js(r['element_from']),end=js(r['element_to']),reverse_x=r['uv_x_reversed']=='True',reverse_y=r['uv_y_reversed']=='True')
 d=dif(expected,actual);texture=r['face_texture'];old_status=r['texture_status'];new_status=old_status;new_png=r['png_path'];resolution='';target_sid=0;target_loc=0;slot_sid=0;slot_loc=0
 if texture.startswith('#'):
  st,rv,chain=resolve(p,texture[1:]);resolution=rv
  if (st,rv,chain)!=(old_status,r['resolved_texture'],r['slot_chain']):d.append('texture_slot_resolution')
  if (p,texture[1:]) in bind:slot_sid,slot_loc,_=bind[p,texture[1:]]
 elif (p,idx,direction) in erratta:
  el,e=erratta[p,idx,direction];st,rv,chain=resolve(p,e['slot_key']);resolution=rv
  slot_sid,slot_loc,sr=bind[p,e['slot_key']]
  if not(old_status=='missing_png' and e['model_sha']==r['leaf_sha'] and e['original_face_texture']==texture and js(e['original_uv'])==actual['uv'] and st=='resolved' and rv==e['resolved_texture'] and sr['raw_value']==e['slot_value'] and e['client_slot_lookup_class_sha'] in text and e['client_dispatch_class_sha'] in text and e['png_path']==hp['png_path'] and e['png_sha']==hp['png_sha'] and hp['width']*hp['height']==sum(hp[k] for k in ['opaque_pixels','transparent_pixels','partial_alpha_pixels'])):d.append('erratum_evidence')
  new_status='corrected_existing_erratum';new_png=e['png_path'];target_sid=1578;target_loc=1
 else:
  resolution=pathtex(texture)
  if old_status!='resolved' or resolution!=r['resolved_texture'] or r['slot_chain']:d.append('direct_texture_resolution')
 if new_status=='resolved':
  if not(new_png==pngpath(resolution) and new_png in pngs and any(x[0]==n for x in png_occ[new_png])):d.append('png_evidence_missing_or_wrong')
  else:target_sid=1571;target_loc=pngs[new_png][0]
 elif new_status=='missing_slot':
  if new_png or r['resolved_texture']:d.append('unbound_has_texture')
 elif new_status!='corrected_existing_erratum':d.append('unhandled_status')
 status='deferred_mismatch' if d else ('verified_unbound_preserved' if new_status=='missing_slot' else 'verified_corrected' if new_status=='corrected_existing_erratum' else 'verified_bound')
 fx.append((n,s,i,bs0,bi,p,idx,direction,sha(expected),sha(actual),slot_sid,slot_loc,target_sid,target_loc,old_status,new_status,new_png,enc(d),status))
# Per-model B/C identity, raw face set equality, per-model final C audit counts.
fg=defaultdict(list);tg=defaultdict(list)
for f in fx:fg[f[5]].append(f)
for t in tx:tg[t[4]].append(t)
for p,(n,s,i,r) in models.items():
 bi,b=bm[p];si,sc=scope[p];d=[]
 chain=js(r['parent_chain']);bp=js(b['parent_chain_paths']);bh=js(b['parent_chain_shas'])
 if [(x['path'],x['sha']) for x in chain]!=list(zip(bp,bh)):d.append('parent_chain')
 if (r['leaf_sha'],r['priority'],r['geometry_path'],r['geometry_sha'])!=(b['git_blob_sha'],b['priority'],b['geometry_provider_path'],b['geometry_provider_sha']):d.append('B_model_identity')
 g=fg[p];t=tg[p]
 allfaces={(idx,d) for (q,idx),(_,_,br) in be.items() if q==p for d in js(br['raw_faces'])}
 if {(f[6],f[7]) for f in g}!=allfaces:d.append('face_key_set')
 counts=[len(g),sum(faces[p,f[6],f[7]][3]['uv_type']=='explicit_source' for f in g),sum(faces[p,f[6],f[7]][3]['uv_type']=='implicit_source_absent' for f in g),sum(f[15] in ('resolved','corrected_existing_erratum') for f in g),sum(f[15]=='missing_slot' for f in g),sum(f[15]=='corrected_existing_erratum' for f in g),len(t)]
 expected=[int(sc[k]) for k in ['C_applied_faces','C_explicit_uv_faces','C_implicit_uv_key_absent_faces','C_bound_png_face_refs','C_template_unbound_face_refs','C_corrected_bare_slot_refs','C_binding_rows']]
 if counts!=expected or counts[0]!=int(r['face_count']) or counts[0]!=int(b['effective_face_declaration_refs']):d.append('scope_counts')
 if sc['C_assignment']!=f'ENTRY{n}' or sc['C_model_source_checked']!='true' or sc['C_evidence_path']!=reg[s][0] or sc['git_blob_sha']!=r['leaf_sha'] or sc['priority']!=r['priority']:d.append('scope_identity')
 if any(f[-1]=='deferred_mismatch' for f in g) or any(x[-1]=='deferred_mismatch' for x in t):d.append('dependent_row_mismatch')
 mx.append((n,s,i,bi,si,p,enc(expected),enc(counts),enc(d),'verified' if not d else 'deferred_mismatch'))
# C contract and final coverage compared against B status; E-first and no general geometry kept separate.
for p,(i,c) in scope.items():
 fi,f=fixed[p];bi,b=bs[p];d=[]
 for k in ['git_blob_sha','priority']:
  if f[k]!=c[k] or b[k]!=c[k]:d.append(k)
 for k in ['B_first_owner_scope','B_geometry_source_status','geometry_provider_source_path','geometry_provider_blob_SHA']:
  if f[k]!=b[k]:d.append(k)
 if c['C_assignment']!=f['C_assignment']:d.append('assignment')
 if c['C_assignment']=='E_EXCEPTION':
  if p in models or c['C_model_source_checked']!='false_E_owned' or c['E_owner']!='1-2-E' or any(int(c[k]) for k in ['C_applied_faces','C_bound_png_face_refs','C_binding_rows']):d.append('E_scope')
  status='excluded_E_preserved' if not d else 'deferred_mismatch'
 else:
  if p not in models or c['C_model_source_checked']!='true':d.append('missing_C_model')
  status='verified' if not d else 'deferred_mismatch'
 sx.append((i,fi,bi,p,c['C_assignment'],enc(d),status))
assert set(scope)==set(fixed)==set(bs)
# Compare every PNG measurement occurrence with final unique ledger, explicit alpha arithmetic and first-entry.
for p,occ in png_occ.items():
 pi,z=pngs[p]
 for n,s,i,r in occ:
  d=dif(r,z)
  if int(r['width'])*int(r['height'])!=sum(int(r[k]) for k in ['opaque_pixels','transparent_pixels','partial_alpha_pixels']):d.append('alpha_partition')
  if int(z['first_C_entry'])!=min(x[0] for x in occ):d.append('first_entry')
  px.append((n,s,i,pi,p,r['png_sha'],r['rgba_sha256'],enc(d),'verified' if not d else 'deferred_mismatch'))
assert set(pngs)-set(png_occ)=={hp['png_path']} and not(set(png_occ)-set(pngs))
pi,z=pngs[hp['png_path']]; d=[k for k,v in hp.items() if str(v)!=z[k]]
if z['first_C_entry']!='5':d.append('first_entry')
px.append((5,1578,1,pi,hp['png_path'],hp['png_sha'],hp['rgba_sha256'],enc(d),'verified' if not d else 'deferred_mismatch'))
# Sidecar source file references only (no runtime timing assertion).
for s in [1544,1557,1580]:
 for i,r in enumerate(rows(s),1):
  p=r['png_path'];pi,z=pngs[p];d=[]
  if (r['mcmeta_path'],r['mcmeta_sha'])!=(z['mcmeta_path'],z['mcmeta_sha']):d.append('mcmeta_identity')
  if r['mcmeta_path']!=p+'.mcmeta' or not re.fullmatch(r'[0-9a-f]{40}',r['mcmeta_sha']) or int(r['source_bytes'])<=0:d.append('source_metadata')
  ax.append((s,i,pi,p,r['mcmeta_path'],r['mcmeta_sha'],enc(d),'verified' if not d else 'deferred_mismatch'))
# Unbound template final ledger vs preserved C face records, no forced resolution.
for i,r in enumerate(rows(1574),1):
 p=r['source_path'];g=fg[p];n,ms,mi,m=models[p];d=[]
 count=sum(f[15]=='missing_slot' for f in g)
 if count!=int(r['face_refs']) or m['leaf_sha']!=r['source_sha'] or r['entry']!=f'ENTRY{n}':d.append('unbound_count_or_identity')
 ux.append((i,ms,mi,p,int(r['face_refs']),count,enc(d),'verified_unbound_preserved' if not d else 'deferred_mismatch'))
# P1 provenance JSON field values against actual v69 evidence ledger (not semantic adoption).
p1=ix(rows(2877),lambda r:r['source_path'])
for i,r in enumerate(rows(1569),1):
 p=r['source_path'];pi,z=p1[p];v=js(r['prior_C_field_values_json']);d=dif(v,z)
 if r['source_sha']!=z['source_git_blob_sha']:d.append('source_sha')
 if r['adopted_prior_C_semantics']!='no_current_C_remeasures_source':d.append('adopted_semantics')
 hx.append((i,pi,p,len(v),sha(v),sha({k:z.get(k) for k in v}),enc(d),'verified' if not d else 'deferred_mismatch'))
tables={
'c_face_eighth':('entry,face_sid,face_loc,b_element_sid,b_element_loc,source_path,element_index,direction,b_raw_hash,c_projection_hash,slot_sid,slot_loc,png_sid,png_loc,original_texture_status,effective_texture_status,png_path,differences,status',fx),
'c_binding_eighth':('binding_sid,binding_loc,model_sid,model_loc,source_path,slot,expected,actual,defining_source_path,differences,status',tx),
'c_model_eighth':('entry,model_sid,model_loc,b_model_loc,scope_loc,source_path,expected_counts,actual_counts,differences,status',mx),
'c_scope_eighth':('scope_loc,contract_loc,b_scope_loc,source_path,assignment,differences,status',sx),
'c_png_eighth':('entry,png_sid,png_loc,unique_loc,png_path,png_sha,rgba_sha256,differences,status',px),
'c_mcmeta_eighth':('mcmeta_sid,mcmeta_loc,unique_loc,png_path,mcmeta_path,mcmeta_sha,differences,status',ax),
'c_unbound_eighth':('template_loc,model_sid,model_loc,source_path,expected_faces,actual_faces,differences,status',ux),
'c_p1_provenance_eighth':('provenance_loc,p1_loc,source_path,compared_fields,prior_hash,current_hash,differences,status',hx)}
ints={'entry','face_sid','face_loc','b_element_sid','b_element_loc','element_index','slot_sid','slot_loc','png_sid','png_loc','binding_sid','binding_loc','model_sid','model_loc','b_model_loc','scope_loc','contract_loc','b_scope_loc','unique_loc','mcmeta_sid','mcmeta_loc','template_loc','expected_faces','actual_faces','provenance_loc','p1_loc','compared_fields','png_loc','p1_loc'}
db=R/'linked_3e_eighth.sqlite';assert not db.exists();c=sqlite3.connect(db);stats={}
for t,(cols,rs) in tables.items():
 ns=cols.split(',');c.execute('create table '+t+'('+','.join(k+(' integer' if k in ints else ' text')+' not null' for k in ns)+')')
 c.executemany('insert into '+t+' values('+','.join('?' for k in ns)+')',rs)
 stats[t]=dict(Counter(r[-1] for r in rs));print(t,len(rs),stats[t])
 for r in rs:
  if r[-1]=='deferred_mismatch':print('DEFER',t,str(r)[:700])
 c.execute('create view verified_'+t+" as select * from "+t+" where status like 'verified%'")
c.execute('create table source_eighth(sid integer primary key,path text not null,blob text not null,format text not null,sha256 text not null)')
c.executemany('insert into source_eighth values(?,?,?,?,?)',[(s,*reg[s],hashlib.sha256(raw(s)).hexdigest()) for s in sorted(used)])
c.commit();assert c.execute('pragma integrity_check').fetchall()==[('ok',)]
for t in [*tables,'source_eighth']:
 q=c.execute('select * from '+t)
 with (R/(t+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow([x[0] for x in q.description]);w.writerows(q)
stats.update(source_files=len(used),unique_pngs=len(pngs),face_fields_per_row=13,p1_prior_field_comparisons=sum(r[3] for r in hx))
(R/'verification.json').write_text(json.dumps(stats,indent=2)+'\n');print(stats)
