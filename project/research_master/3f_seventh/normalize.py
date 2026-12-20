import sqlite3,sys,pathlib,hashlib,json,collections,shutil,re
from decimal import Decimal
P=pathlib.Path
base,ev,out=map(P,sys.argv[1:])
assert hashlib.file_digest(base.open('rb'),'sha256').hexdigest()=='ec6a7092160d191910cb6b48abc00bee9118914ecefa99ebf796feeb1dda091d'
assert not out.exists()
shutil.copyfile(base,out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-100000')
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
# All previously normalized values are CSV table rows. Keep their original columns/contents.
assert c.execute("select distinct sec from semantic_value").fetchall()==[('table',)]
c.executescript("""
BEGIN;
DROP VIEW normalized_research_value;
CREATE TABLE semantic_scope_new(sid integer references source,loc text,scope_kind text,scope_json text not null,evidence_json text not null,sec text,scope_ptr text,primary key(sid,sec,loc,scope_ptr)) without rowid;
INSERT INTO semantic_scope_new SELECT sid,loc,scope_kind,scope_json,evidence_json,'table','' FROM semantic_scope;
CREATE TABLE semantic_value_new(sid integer,sec text,loc text,col integer,ptr text,origin text,origin_key text,semantic_type text,normalized_json text not null,unit text,definition_sid integer references semantic_source,scope_ptr text not null,primary key(sid,sec,loc,col,ptr),foreign key(sid,sec,loc,col,ptr,origin,origin_key) references payload,foreign key(sid,sec,loc,scope_ptr) references semantic_scope_new) without rowid;
INSERT INTO semantic_value_new SELECT sid,sec,loc,col,ptr,origin,origin_key,semantic_type,normalized_json,unit,definition_sid,'' FROM semantic_value;
DROP TABLE semantic_value;
DROP TABLE semantic_scope;
ALTER TABLE semantic_scope_new RENAME TO semantic_scope;
ALTER TABLE semantic_value_new RENAME TO semantic_value;
CREATE VIEW normalized_research_value AS SELECT r.*,v.semantic_type,v.normalized_json,v.unit,v.definition_sid,s.scope_kind,s.scope_json,s.evidence_json AS scope_evidence,v.scope_ptr FROM research_value r JOIN semantic_value v USING(sid,sec,loc,col,ptr) JOIN semantic_scope s USING(sid,sec,loc,scope_ptr);
COMMIT;
""")
print('migrated',flush=True)
defs={136,147,155,187,193,432,434,473,2007,1368,2480,2529,2567,2880}
receipts=[]
for sid in sorted(defs):
 b=(ev/str(sid)).read_bytes();path,blob=c.execute('select path,blob from source where sid=?',(sid,)).fetchone()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob
 sha=hashlib.sha256(b).hexdigest()
 c.execute('insert or ignore into semantic_source values(?,?,?)',(sid,sha,blob))
 receipts.append(dict(sid=sid,path=path,blob=blob,sha256=sha))
c.commit()
comment=json.loads((ev.parent/'comment_source_receipt.json').read_text())
def uint(v,unit,ds):
 assert not isinstance(v,bool) and re.fullmatch(r'\d+',str(v));return 'integer',int(v),unit,ds
def flag(v,ds):
 assert v in (0,1,'0','1',True,False);return 'boolean',v in (1,'1',True),None,ds
def dec(x):
 d=Decimal(str(x));assert d.is_finite();return d
def vector(v,n,ds,fmt='pipe',unit='source_model_coordinate'):
 a=v.split('|') if fmt=='pipe' else json.loads(v,parse_float=Decimal)
 assert isinstance(a,list) and len(a)==n
 return ('exact_pipe_decimal_vector' if fmt=='pipe' else 'exact_decimal_vector'),[str(dec(x)) for x in a],unit,ds
def direction(v,ds,typ='recorded_source_face_direction'):
 assert v in ('north','south','east','west','up','down')
 return typ,v,None,ds
def norm(s,sec,f,v,r,ptr):
 if s in (192,144,150):
  ds=193 if s==192 else 136
  if f in ('direction','cullface'):return direction(v,ds,'recorded_source_cullface' if f=='cullface' else 'recorded_source_face_direction')
  if f in ('slot','texture_slot'):assert v;return 'recorded_texture_slot',v,None,ds
  if f in ('rescale','uv_declared'):return flag(v,ds)
  if f in ('uv_rotation','x','y'):
   assert int(v)%90==0;return uint(v,'degree',155 if f in ('x','y') else ds)
  if f=='angle':return 'exact_decimal',str(dec(v)),'degree',ds
  if f in ('source_from','source_to'):return vector(v,3,ds)
  if f=='rotated_bbox':return vector(v,6,ds,unit='rotated_aabb_model_coordinate')
  if f=='uv':
   assert r['uv_declared']==1;return vector(v,4,ds,unit='source_model_uv_0_to_16')
  if f=='element_instances':return uint(v,'source_element_instances',187)
  if f=='face_instances':return uint(v,'source_face_instances',187)
  if f=='uvlock':return flag(v,155)
  if f=='weight':assert int(v)>0;return uint(v,'selection_weight',155)
 if s==435 and f=='direction':
  assert r['direction']==v
  ds=473 if sec=='table:comparison_face' else 434
  return direction(v,ds,'recorded_comparison_face_direction' if sec=='table:comparison_face' else 'recorded_prior_face_direction')
 if s in (1999,2000):
  ds=2007
  assert re.fullmatch('[a-f0-9]{40}',r['model_sha']) and r['model_path'].endswith('.json')
  if f=='D_original_rule_choices':
   a=json.loads(r['D_x_y_uvlock_original_keys_json']);assert len(a)==v
   assert (r['D_direct_selected']=='YES')==(v>0)
   return uint(v,'original_blockstate_model_choices',ds)
  if f in ('from_json','to_json','axis_thickness_json','zero_thickness','face_count'):
   assert re.fullmatch('[a-f0-9]{40}',r['provider_sha'])
   a,b,t=[json.loads(r[k],parse_float=Decimal) for k in ('from_json','to_json','axis_thickness_json')]
   assert len(a)==len(b)==len(t)==3 and all(abs(abs(dec(y)-dec(x))-dec(z))<=Decimal('1e-12') for x,y,z in zip(a,b,t))
   assert r['zero_thickness']==any(dec(x)==0 for x in t)
   assert 0<=r['face_UV_explicit']<=r['face_count']<=6
   if f=='zero_thickness':return flag(v,ds)
   if f=='face_count':return uint(v,'source_face_instances',ds)
   return vector(v,3,ds,'json','recorded_axis_thickness_model_coordinate' if f=='axis_thickness_json' else 'source_model_coordinate')
  if f=='unresolved_slots_json':
   a=json.loads(v);assert isinstance(a,list) and all(set(x)=={'element_index','face','reference','error'} and isinstance(x['element_index'],int) and x['element_index']>=0 and x['face'] in ('north','south','east','west','up','down') and isinstance(x['reference'],str) and x['error'] for x in a)
   return 'recorded_unresolved_slot_list',a,None,ds
  if f=='F_PNG_unique_count':
   a=json.loads(r['F_original_PNG_paths_sha_json']);assert v==len({(x['path'],x['sha']) for x in a if x.get('sha')})
   return uint(v,'distinct_prior_png_path_sha_pairs',ds)
  if f=='C_prior_face_rows':return uint(v,'prior_C_face_rows',ds)
 if s==1392:
  assert f=='__comment' and comment['comments'][ptr]==v and isinstance(v,str) and v
  return 'source_element_comment_text',v,None,1368
 if s in (2512,2547,2483,2467,2630,2532,2603,2571,2877):
  assert re.fullmatch('[0-9a-f]{40}',r['source_git_blob_sha']) and r['source_path'].endswith('.json')
  if f=='v48_parent_source_faces_referenced':return uint(v,'parent_source_face_references',2480)
  if f=='v48_source_declared_own_explicitUV':return uint(v,'own_source_explicit_uv_face_declarations',2480)
  if f=='v50_geometry_status':
   assert v in ('inherited_parent_source_elements','particle_only_no_parent_no_elements','own_original_elements')
   return 'historical_source_geometry_status',v,None,2529
  if f=='v52_special_renderer_geometry_status':
   assert v in ('renderer_not_checked','particle_only_model_renderer_unverified')
   return 'historical_renderer_unverified_status',v,None,2567
  if f=='v52_source_parent':assert v;return 'historical_source_parent_reference',v,None,2567
  if f=='v52_blockstate_source_references':
   a=json.loads(v);assert isinstance(a,list) and all(isinstance(x,str) and x for x in a)
   return 'historical_blockstate_source_reference_list',a,None,2567
  if f.startswith('v69_original_brewing_model_'):
   units={'own_elements':'own_source_element_declarations','explicitUV_face_refs':'own_source_explicit_uv_face_declarations','rotated_elements':'own_source_rotated_elements','zero_thickness_elements':'own_source_zero_thickness_elements'}
   return uint(v,units[f.removeprefix('v69_original_brewing_model_')],2880)
 raise ValueError((s,sec,f))
stats=collections.Counter();held=collections.Counter();scopes=0
sids=[192,435,1999,2000,1392,2512,2547,2483,2467,2630,2532,2603,2571,2877,144,150]
for sid in sids:
 rows=c.execute("""select r.sec,r.loc,r.col,r.ptr,r.origin,r.origin_key,r.field,r.value_json from research_value r where r.sid=? and r.origin like '3F_existing%' and not exists(select 1 from semantic_value v where (v.sid,v.sec,v.loc,v.col,v.ptr)=(r.sid,r.sec,r.loc,r.col,r.ptr)) order by r.sec,r.loc,r.ptr,r.col""",(sid,)).fetchall()
 old=c.execute('select header_json,git_blob,sha256 from recovery_source where sid=?',(sid,)).fetchone()
 if old:
  cols=json.loads(old[0]);ctx={('table',loc):{'columns':cols,'values':json.loads(r),'ordering':'1_based_csv_data_row'} for loc,r in c.execute('select loc,row_json from recovery_row where sid=?',(sid,))}
  source_proof=old[1:]
 else:
  ctx={(sec,loc):json.loads(raw) for sec,loc,raw in c.execute('select sec,loc,context_json from recovery3_context where sid=?',(sid,))}
  source_proof=c.execute('select git_blob,sha256 from recovery3_source where sid=?',(sid,)).fetchone()
 assert source_proof[0]==c.execute('select blob from source where sid=?',(sid,)).fetchone()[0]
 sb={};nb=[]
 for sec,loc,col,ptr,orig,ok,f,vj in rows:
  v=json.loads(vj)
  sp=ptr.rsplit('/',1)[0] if sec=='json' else ''
  a=ctx[(sec,sp if sec=='json' else loc)]
  if sec=='json':
   assert a['json_parent_pointer']==sp
   r=a['parent'];f=ptr.rsplit('/',1)[1].replace('~1','/').replace('~0','~')
  else:r=dict(zip(a['columns'],a['values']))
  assert type(r[f])==type(v) and r[f]==v,(sid,sec,loc,ptr,f)
  try:typ,n,unit,ds=norm(sid,sec,f,v,r,ptr)
  except (ValueError,AssertionError,KeyError,ArithmeticError,TypeError) as e:held[sid,sec,f,str(e)]+=1;continue
  key=(sid,sec,loc,sp)
  if key not in sb:
   evidence={'source_address':[sid,sec,loc,sp],'source_blob':source_proof[0],'source_sha256':source_proof[1],'definition_sids':[],'scope_limit':'recorded_original_research_not_new_runtime_or_asset_analysis'}
   if sec!='json':evidence.update(source_primary_key=a.get('primary_key',{}),source_row_ordering=a['ordering'])
   if sid==1392:
    assert comment['snapshot_blob']==source_proof[0] and comment['snapshot_sha256']==source_proof[1]
    evidence.update(source_model_path=comment['source_path'],source_model_sha=comment['source_sha'])
   sb[key]=[r,evidence]
  if ds not in sb[key][1]['definition_sids']:sb[key][1]['definition_sids'].append(ds)
  nb.append((sid,sec,loc,col,ptr,orig,ok,typ,J(n),unit,ds,sp));stats[sid,sec,typ]+=1
 c.executemany('insert into semantic_scope values(?,?,?,?,?,?,?)',[(sid,loc,'recorded_json_parent' if sec=='json' else 'recorded_sectioned_ledger_row',J(r),J(evidence),sec,sp) for (sid,sec,loc,sp),(r,evidence) in sb.items()])
 c.executemany('insert into semantic_value values(?,?,?,?,?,?,?,?,?,?,?,?)',nb);c.commit();scopes+=len(sb)
 print(sid,len(rows),len(nb),flush=True)
result={'base_sha256':'ec6a7092160d191910cb6b48abc00bee9118914ecefa99ebf796feeb1dda091d','new':sum(stats.values()),'new_scopes':scopes,'definition_sources':receipts,'by_sid_section_type':[[*k,v] for k,v in stats.items()],'held':[[*k,v] for k,v in held.items()]}
(out.parent/'semantic_receipts.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(result['new'],scopes,result['held'],flush=True)
