import sqlite3,sys,pathlib,hashlib,json,csv,re,collections,shutil
from decimal import Decimal
P=pathlib.Path
base,ev,out=map(P,sys.argv[1:4])
assert hashlib.file_digest(base.open('rb'),'sha256').hexdigest()=='bc02d764c005e4adeab0e710a3991b0d754b3b1f1803c563dc0a87685fd95426'
assert not out.exists()
shutil.copyfile(base,out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-80000')
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
defs={1519:1517,1529:1526,1542:1539,1555:1552,1575:1568,1583:1568,1598:1592,1673:1668,1657:1633,1706:1711,1737:1742,1768:1774,2536:2544,2555:2567,2591:2599,1895:1894,1921:1919,1922:1919,1945:1943,1946:1943,1969:1967,1970:1967,2012:2007,1835:2008,1837:2008,1874:1856,2070:2081,2126:2133,2136:2133,2219:2227,2233:2240,2246:2252,2258:2264}
B=set()
for sid,path in c.execute("select sid,path from source where stage='1-2' and path like '%phase_1-2-B/%'"):
 if path.rsplit('/',1)[-1] in ('MODEL_GEOMETRY.csv','MODEL_GEOMETRY_ALL_2360.csv','ELEMENTS.csv','ELEMENTS_P1_ALL.csv','ELEMENTS_P2_ALL.csv','ELEMENTS_P3_ALL.csv'):
  defs[sid]=1368;B.add(sid)
receipts=[]
for sid in sorted(set(defs.values())):
 b=(ev/str(sid)).read_bytes();path,blob=c.execute('select path,blob from source where sid=?',(sid,)).fetchone()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob
 sha=hashlib.sha256(b).hexdigest()
 c.execute('insert or ignore into semantic_source values(?,?,?)',(sid,sha,blob))
 receipts.append(dict(sid=sid,path=path,blob=blob,sha256=sha))
def vec(v,n):
 a=json.loads(v,parse_float=Decimal,parse_int=Decimal);assert isinstance(a,list) and len(a)==n and all(isinstance(x,Decimal) and x.is_finite() for x in a)
 return [str(x) for x in a]
def integer(v,unit):
 assert re.fullmatch(r'-?\d+',v);return 'integer',int(v),unit
def flag(v):
 assert v.lower() in ('true','false','0','1');return 'boolean',v.lower() in ('true','1'),None
def face_unit(f):
 if 'cullface' in f:return 'source_cullface_declaration_refs'
 if f in ('effective_face_declaration_refs','source_face_refs'):return 'source_face_declaration_refs'
 if f in ('UV_explicit','explicit_uv','face_UV_explicit'):return 'applied_faces_with_explicit_uv_key'
 if f in ('UV_key_absent','implicit_uv','UV_implicit','face_UV_implicit'):return 'applied_faces_without_uv_key'
 if f in ('C_bound_face_count_existing_per_model','C_png_bound_preexisting'):return 'prior_png_bound_face_instances'
 if f in ('C_unbound_face_count_existing_per_model','C_template_unbound_preexisting'):return 'prior_unbound_face_instances'
 return 'applied_source_face_instances'
def norm(sid,f,v,r):
 if f in ('direction','cullface_original'):
  assert v in ('north','south','east','west','up','down');return 'source_face_direction',v,None
 if f=='uv_type':
  assert v in ('explicit_source','implicit_source_absent');return 'source_uv_declaration_status',v,None
 if f=='slot_chain':
  a=v.split('>');assert all(a);return 'ordered_texture_slot_chain',a,None
 if f=='resolved_texture':
  assert r.get('texture_status',r.get('status'))=='resolved' and v;return 'recorded_resolved_texture_reference',v,None
 if f in ('raw_value','original_texture_ref','original_face_texture_slot','texture_ref_original','leaf_parent_ref_raw','leaf_parent_raw'):
  assert v;return 'source_model_reference' if 'parent' in f else 'source_texture_reference',v,None
 if f in ('element_from','element_to','axis_thickness_json','raw_dimensions','dimensions_pre_rotation','source_dimensions_pre_rotation'):
  return 'exact_decimal_vector',vec(v,3),'model_coordinate'
 if f in ('original_explicitUV','original_uv_json','original_explicit_uv_json','uv_source_raw'):
  if v=='null':return 'source_uv_key_absent',None,None
  return 'exact_decimal_vector',vec(v,4),'model_uv_0_to_16'
 if f in ('x_explicit','y_explicit','uvlock_explicit','weight_explicit','uvlock_value','zero_thickness','outside_0_16'):
  if f=='uvlock_value':assert r['uvlock_explicit'].lower()=='true'
  return flag(v)
 if f in ('x_value','y_value'):
  assert r[f[0]+'_explicit'].lower()=='true';return integer(v,'degree')
 if f in ('parent_chain_paths','parent_chain_source_paths'):
  a=json.loads(v.replace(r'\"','"')) if v.startswith('[') else v.split(';')
  assert isinstance(a,list) and all(isinstance(x,str) and x for x in a)
  h=next((r[k] for k in ('parent_chain_shas','parent_chain_SHA','parent_chain_source_shas','parent_chain_source_SHA') if k in r),None)
  if h is not None:
   hh=json.loads(h.replace(r'\"','"')) if h.startswith('[') else h.split(';');assert len(hh)==len(a) and all(re.fullmatch('[0-9a-f]{40}',x) for x in hh)
  assert a[0]==r.get('full_source_path',r.get('leaf_path',r.get('source_path',a[0])))
  return 'ordered_source_parent_paths',a,None
 if f=='rotation_json':
  if v=='null':return 'source_rotation_absent',None,None
  raise ValueError('rotation_object_not_reviewed')
 if f=='archetype':
  assert v;return 'recorded_geometry_archetype',v,None
 if f in ('C_applied_faces_existing_per_model','C_bound_face_count_existing_per_model','C_unbound_face_count_existing_per_model','C_applied_faces_preexisting','C_png_bound_preexisting','C_template_unbound_preexisting','effective_cullface_declaration_refs','effective_face_declaration_refs','source_face_refs','source_cullface_refs','face_count','faces','applied_faces','C_faces_prior_or_measured','UV_explicit','UV_key_absent','explicit_uv','implicit_uv','UV_implicit','face_UV_explicit','face_UV_implicit'):
  assert int(v)>=0;return integer(v,face_unit(f))
 if f in ('effective_element_instances','leaf_own_element_declarations','inverted_elements','outside_0_16_elements','rotated_elements','zero_thickness_elements','effective_elements','source_rotated_elements','rotated_element_instances','effective_rotated_element_instances','element_count','elements','applied_elements','elements_prior_or_measured'):
  assert int(v)>=0;return integer(v,'source_element_instances' if f!='leaf_own_element_declarations' else 'own_element_declarations')
 raise ValueError('unreviewed_field')
stats=collections.Counter();held=collections.Counter();scopes=0
for sid,ds in sorted(defs.items()):
 rows=c.execute("""select r.sec,r.loc,r.col,r.ptr,r.origin,r.origin_key,r.field,r.value_json from research_value r where r.sid=? and r.origin like '3F_existing%' and not exists(select 1 from semantic_value v where (v.sid,v.sec,v.loc,v.col,v.ptr)=(r.sid,r.sec,r.loc,r.col,r.ptr)) order by r.loc,r.col""",(sid,)).fetchall()
 if not rows:continue
 old=c.execute('select header_json,git_blob,sha256 from recovery_source where sid=?',(sid,)).fetchone()
 if old:
  cols=json.loads(old[0]);ctx={loc:dict(zip(cols,json.loads(r))) for loc,r in c.execute('select loc,row_json from recovery_row where sid=?',(sid,))}
  source_proof=old[1:]
 else:
  ctx={}
  for loc,raw in c.execute("select loc,context_json from recovery3_context where sid=? and sec='table'",(sid,)):
   a=json.loads(raw);ctx[loc]=dict(zip(a['columns'],a['values']))
  source_proof=c.execute('select git_blob,sha256 from recovery3_source where sid=?',(sid,)).fetchone()
 assert source_proof[0]==c.execute('select blob from source where sid=?',(sid,)).fetchone()[0]
 scope_kind='vanilla_static_source_ledger_row'
 sb={};nb=[]
 for sec,loc,col,ptr,orig,ok,f,vj in rows:
  v=json.loads(vj);r=ctx[loc];assert v==r[f],(sid,loc,f,v,r[f])
  try:
   typ,a,unit=norm(sid,f,v,r)
  except (ValueError,AssertionError,KeyError,ArithmeticError,TypeError):held[sid,f]+=1;continue
  if loc not in sb:
   # Keep original named conditions, identity hashes, and source flags as recorded; no runtime inference.
   sb[loc]=(sid,loc,scope_kind,J(r),J({'source_row':[sid,loc],'source_blob':source_proof[0],'source_sha256':source_proof[1],'definition_sids':[ds],'scope_limit':'recorded_source_declaration_not_runtime'}))
  nb.append((sid,sec,loc,col,ptr,orig,ok,typ,J(a),unit,ds));stats[sid,typ]+=1
 c.executemany('insert into semantic_scope values(?,?,?,?,?)',sb.values());c.executemany('insert into semantic_value values(?,?,?,?,?,?,?,?,?,?,?)',nb);c.commit();scopes+=len(sb)
 print(sid,len(rows),len(nb),flush=True)
result={'base_sha256':'bc02d764c005e4adeab0e710a3991b0d754b3b1f1803c563dc0a87685fd95426','new':sum(stats.values()),'new_scopes':scopes,'definition_sources':receipts,'by_sid_type':[[*k,v] for k,v in stats.items()],'held':[[*k,v] for k,v in held.items()]}
(out.parent/'semantic_receipts.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(result['new'],scopes,flush=True)
