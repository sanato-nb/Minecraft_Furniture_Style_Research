import sqlite3,sys,pathlib,hashlib,json,collections,shutil,re
from decimal import Decimal
P=pathlib.Path
base,ev,out=map(P,sys.argv[1:])
assert hashlib.file_digest(base.open('rb'),'sha256').hexdigest()=='4748afccbd4262fd9839c3091b880f91c4a5ad4096bc76feca3af4a595617df8'
assert not out.exists()
shutil.copyfile(base,out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-80000')
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
defs={1191:1192,1193:1192,1217:1211,1224:1218,269:268,321:319,350:336,442:447,445:448,475:478,474:478,300:298,181:187}
proof=[]
for sid in sorted(set(defs.values())):
 b=(ev/str(sid)).read_bytes();path,blob=c.execute('select path,blob from source where sid=?',(sid,)).fetchone()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob
 sha=hashlib.sha256(b).hexdigest()
 c.execute('insert or ignore into semantic_source values(?,?,?)',(sid,sha,blob))
 proof.append(dict(sid=sid,path=path,blob=blob,sha256=sha))
def dec(v):
 d=Decimal(v);assert d.is_finite();return d
def integer(v,unit):
 assert re.fullmatch(r'\d+',v);return 'integer',int(v),unit
def vec(v,n,unit):
 a=[dec(x) for x in v.split('|')];assert len(a)==n;return 'exact_pipe_decimal_vector',[str(x) for x in a],unit
def flag(v):
 assert v in ('0','1');return 'boolean',v=='1',None
def direction(v,world=False):
 assert v in ('north','south','east','west','up','down')
 return ('static_projected_direction' if world else 'recorded_source_face_direction'),v,None
def palette(v,n,limit):
 a=[x.split(':') for x in v.split('|')];assert 1<=len(a)<=4
 assert all(len(x)==2 and re.fullmatch('[0-9a-f]{'+str(n)+'}',x[0]) and x[1].isdigit() and int(x[1])>0 for x in a)
 assert len({x[0] for x in a})==len(a) and sum(int(x[1]) for x in a)<=limit
 return 'ordered_color_frequency_pairs',[[x[0],int(x[1])] for x in a], 'source_texels'
def box(v):
 a=list(map(int,v.split('|')));assert len(a)==4 and 0<=a[0]<=a[2] and 0<=a[1]<=a[3];return (a[2]-a[0])*(a[3]-a[1])
def norm(s,f,v,r):
 if s in (1191,1193,1217,1224):
  if f in ('world_cullface','world_normal','world_face_normal'):return direction(v,True)
  if f.startswith('world_'):
   for a in 'xyz':assert 0<=dec(r['world_'+a+'_min'])<=dec(r['world_'+a+'_max'])<=16
   return 'exact_decimal',str(dec(v)),'static_model_coordinate_0_to_16'
 if s in (269,300):
  if f=='face':return direction(v)
  if s==269:
   n=int(r['rect_texels']);visible=int(r['visible_texels']);transparent=int(r['transparent_texels']);partial=int(r['partial_alpha_texels'])
   assert n==box('|'.join(r[k] for k in ('pixel_x0','pixel_y0','pixel_x1','pixel_y1'))) and visible+transparent==n and 0<=partial<=visible and 0<=int(r['visible_rgba_colors'])<=visible
   if f=='parent':assert v;return 'recorded_parent_model_reference',v,None
   if f=='face_uv_rotation':assert int(v) in (0,90,180,270);return integer(v,'degree')
   if f.startswith('pixel_'):return integer(v,'source_png_pixel_boundary')
   if f in ('uv_reversed','uv_zero_area'):
    if f=='uv_zero_area':assert (v=='1')==(n==0)
    return flag(v)
   if f in ('rect_texels','visible_texels','transparent_texels','partial_alpha_texels'):return integer(v,'source_texel_uses')
   if f=='visible_rgba_colors':return integer(v,'distinct_visible_rgba_colors')
   if f.startswith('mean_visible_'):assert visible>0 and 0<=dec(v)<=255;return 'exact_decimal',str(dec(v)),'visible_rgb_channel_code_mean'
 if s in (321,350,442):
  if f in ('from','to'):return vec(v,3,'source_model_coordinate')
  if f=='uv':return vec(v,4,'source_model_uv_0_to_16')
  if f in ('raw_slot','texture_slot'):assert v.startswith('#');return 'recorded_texture_slot',v,None
  if f in ('face_uv_rotation','uv_rotation'):assert int(v) in (0,90,180,270);return integer(v,'degree')
  if f in ('element_flat','uv_missing','uv_reversed','uv_zero_area','u_reversed','v_reversed'):
   if f=='element_flat':assert (v=='1')==any(a==b for a,b in zip(map(dec,r['from'].split('|')),map(dec,r['to'].split('|'))))
   elif f=='uv_missing':assert (v=='1')==(not r['uv'])
   else:
    u0,v0,u1,v1=map(dec,r['uv'].split('|'))
    expected={'uv_reversed':u0>u1 or v0>v1,'uv_zero_area':u0==u1 or v0==v1,'u_reversed':u0>u1,'v_reversed':v0>v1}[f]
    assert (v=='1')==expected
   return flag(v)
 if s==445:
  total=int(r['width'])*int(r['height']);visible=int(r['partial_alpha'])+int(r['opaque'])
  assert total==visible+int(r['transparent']) and 0<=int(r['visible_rgb_colors'])<=visible
  if f in ('opaque','partial_alpha','transparent'):return integer(v,'whole_source_png_texels')
  if f=='visible_rgb_colors':return integer(v,'distinct_visible_rgb_colors')
  if f=='top4_visible_rgba_counts':return palette(v,8,visible)
 if s in (474,475):
  n=int(r['pixels']);vis=n-int(r['alpha_zero']);assert n==box(r['pixel_box']) and 0<=int(r['alpha_partial'])<=vis and int(r['visible_rgb'])<=vis
  if f=='pixel_box':return 'integer_pipe_vector',list(map(int,v.split('|'))),'source_png_pixel_boundary'
  if f in ('pixels','alpha_zero','alpha_partial'):return integer(v,'source_frame_texel_uses')
  if f=='visible_rgb':return integer(v,'distinct_visible_rgb_colors')
  if f=='top_rgb':return palette(v,6,vis)
  if f.startswith('visible_luma_'):assert vis>0 and 0<=dec(v)<=255;return 'exact_decimal',str(dec(v)),'weighted_visible_rgb_code_value'
 if s==181 and f=='face_instances':return integer(v,'recorded_face_instances')
 raise ValueError(f)
stats=collections.Counter();held=collections.Counter();scopes=0
for sid,ds in sorted(defs.items()):
 rows=c.execute("""select r.sec,r.loc,r.col,r.ptr,r.origin,r.origin_key,r.field,r.value_json from research_value r where r.sid=? and r.origin like '3F_existing%' and not exists(select 1 from semantic_value v where (v.sid,v.sec,v.loc,v.col,v.ptr)=(r.sid,r.sec,r.loc,r.col,r.ptr)) order by r.loc,r.col""",(sid,)).fetchall()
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
 sb={};nb=[]
 for sec,loc,col,ptr,orig,ok,f,vj in rows:
  v=json.loads(vj);r=ctx[loc];assert v==r[f],(sid,loc,f,v,r[f])
  try:typ,a,unit=norm(sid,f,v,r)
  except (ValueError,AssertionError,KeyError,ArithmeticError,TypeError):held[sid,f]+=1;continue
  sb[loc]=(sid,loc,'recorded_static_research_ledger_row',J(r),J({'source_row':[sid,loc],'source_blob':source_proof[0],'source_sha256':source_proof[1],'definition_sids':[ds],'scope_limit':'recorded_original_research_not_new_runtime_or_asset_analysis'}))
  nb.append((sid,sec,loc,col,ptr,orig,ok,typ,J(a),unit,ds));stats[sid,typ]+=1
 c.executemany('insert into semantic_scope values(?,?,?,?,?)',sb.values());c.executemany('insert into semantic_value values(?,?,?,?,?,?,?,?,?,?,?)',nb);c.commit();scopes+=len(sb)
 print(sid,len(rows),len(nb),flush=True)
result={'base_sha256':'4748afccbd4262fd9839c3091b880f91c4a5ad4096bc76feca3af4a595617df8','new':sum(stats.values()),'new_scopes':scopes,'definition_sources':proof,'by_sid_type':[[*k,v] for k,v in stats.items()],'held':[[*k,v] for k,v in held.items()]}
(out.parent/'semantic_receipts.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(result['new'],scopes,result['held'],flush=True)
