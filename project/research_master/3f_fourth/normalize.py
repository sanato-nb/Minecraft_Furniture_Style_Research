import sqlite3,csv,gzip,lzma,pathlib,json,hashlib,sys,shutil,collections,re
from fractions import Fraction
from decimal import Decimal
P=pathlib.Path
base,old_ev,ev,out=map(P,sys.argv[1:])
assert not out.exists()
assert hashlib.file_digest(base.open('rb'),'sha256').hexdigest()=='6109ba0396aaef2956417830d61f655fee7a4cb0d6652c9d58e2ffb71300f99d'
shutil.copyfile(base,out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-160000')
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
c.executescript("""
create table semantic_source(sid integer primary key references source,sha256 text not null,git_blob text not null);
create table semantic_scope(sid integer references source,loc text,scope_kind text,scope_json text not null,evidence_json text not null,primary key(sid,loc)) without rowid;
create table semantic_value(sid integer,sec text,loc text,col integer,ptr text,origin text,origin_key text,semantic_type text,normalized_json text not null,unit text,definition_sid integer references semantic_source,primary key(sid,sec,loc,col,ptr),foreign key(sid,sec,loc,col,ptr,origin,origin_key) references payload,foreign key(sid,loc) references semantic_scope) without rowid;
create view normalized_research_value as select r.*,v.semantic_type,v.normalized_json,v.unit,v.definition_sid,s.scope_kind,s.scope_json,s.evidence_json as scope_evidence from research_value r join semantic_value v using(sid,sec,loc,col,ptr) join semantic_scope s using(sid,loc);
""")
ids=[145,149,153,163,164,*range(455,466),136,142,147,155,162,165,452,453,467]
records={}; receipts=[]
for sid in ids:
 path,blob=c.execute('select path,blob from source where sid=?',(sid,)).fetchone()
 p=ev/str(sid) if (ev/str(sid)).exists() else old_ev/str(sid)
 b=p.read_bytes();sha=hashlib.sha256(b).hexdigest();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob
 c.execute('insert into semantic_source values(?,?,?)',(sid,sha,blob))
 receipts.append({'sid':sid,'path':path,'blob':blob,'sha256':sha})
 if '.csv' in path:
  op=gzip.open if path.endswith('.gz') else lzma.open if path.endswith('.xz') else open
  with op(p,'rt',encoding='utf-8-sig',newline='') as h: records[sid]=list(csv.DictReader(h))
def index(sid,fields):
 d={}
 for i,r in enumerate(records[sid],1):
  k=tuple(r[x] for x in fields);assert k not in d,(sid,k);d[k]=(i,r)
 return d
state=index(153,['mod','state_id']);rule=index(163,['mod','state_id','rule_index']);option=index(164,['mod','state_id','rule_index','option_index'])
catalog=index(149,['model_key']);chain=index(145,['model_key']);textures=index(453,['texture_id'])
def get(r,*keys):return {k:r[k] for k in keys}
def ref(sid,n):return [sid,n]
def fromref(item):return item[1]
optct=collections.Counter(k[:3] for k in option);rulect=collections.Counter(k[:2] for k in rule);stateopt=collections.Counter(k[:2] for k in option)
assert set(optct)==set(rule) and all(int(r['options'])==optct[k] for k,(i,r) in rule.items())
assert all(k[:2] in state for k in rule) and all(int(r['rule_count'])==rulect[k] and int(r['option_count'])==stateopt[k] for k,(i,r) in state.items())
assert all(k in catalog and r['model_id']==catalog[k][1]['model_id'] for k,(i,r) in chain.items())
local_links=0
for k,(i,r) in option.items():
 assert int(r['x_mod_360'])==int(r['x'])%360 and int(r['y_mod_360'])==int(r['y'])%360
 if r['reference_status']=='LOCAL':
  m=catalog[(r['model_key'],)][1];assert (r['mod'],r['model_id'],r['model_path'],r['model_source_sha'])==(m['mod'],m['model_id'],m['path'],m['source_hash']);local_links+=1
scope_rows={}; summaries=collections.Counter(); hold=collections.Counter(); uv_keys=set()
def scope(sid,i,r):
 if sid in (145,149):
  ci,m=catalog[(r['model_key'],)];x=get(m,'model_key','mod','minecraft','model_id','path','source_hash','geometry_source_key')
  refs=[ref(149,ci)];ch=chain.get((r['model_key'],))
  if ch:refs.append(ref(145,ch[0]));x['parent_chain']=get(ch[1],'declared_parent','chain_keys','terminal_status','terminal_ref','depth')
  return 'model_source_identity',x,{'rows':refs,'definition_sids':[136,147]}
 if sid in (153,163,164):
  k=(r['mod'],r['state_id']);si,s=state[k];x=get(s,'mod','state_id','path','source_sha','kind');refs=[ref(153,si)]
  if sid in (163,164):
   ri,rr=rule[k+(r['rule_index'],)];x['rule']=get(rr,'rule_index','kind','source_selector','apply_form');x['rule']['condition']=json.loads(rr['condition']);refs.append(ref(163,ri))
  if sid==164:
   x['option']=get(r,'option_index','model_id','model_ref','model_key','model_path','model_source_sha','reference_status','explicit_fields','uvlock','weight','x','y','missing_parent');refs.append(ref(164,i))
   if r['reference_status']=='LOCAL':refs.append(ref(149,catalog[(r['model_key'],)][0]))
  return 'blockstate_declared_condition',x,{'rows':refs,'definition_sids':[155,165]}
 ti,t=textures[(r['texture_id'],)];box=[int(x) for x in r['pixel_box'].split('|')];uv=[Fraction(x) for x in r['uv'].split('|')]
 assert len(box)==4 and len(uv)==4 and all(0<=x<=16 for x in uv)
 assert 0<=box[0]<box[2]<=int(t['frame_width']) and 0<=box[1]<box[3]<=int(t['frame_height'])
 assert 0<=int(r['frame'])<int(t['frame_count'])
 assert sum(int(r[k]) for k in ('transparent','partial_alpha','opaque'))==(box[2]-box[0])*(box[3]-box[1])
 k=(r['texture_id'],r['uv'],r['frame']);assert k not in uv_keys;uv_keys.add(k)
 return 'texture_uv_frame_identity',get(t,'texture_id','resource_id','scope','source_sha','frame_width','frame_height','frame_count')|get(r,'uv','pixel_box','frame'),{'rows':[ref(453,ti),ref(sid,i)],'definition_sids':[452,467]}
def normalize(sid,f,v,r):
 def integer(unit):
  assert re.fullmatch(r'-?\d+',v);return 'integer',int(v),unit
 def flag():
  assert v.lower() in ('0','1','true','false');return 'boolean',v.lower() in ('1','true'),None
 if sid==145:
  if f=='chain_keys':
   keys=v.split('|');assert len(keys)-1==int(r['depth']) and keys[0]==r['model_key'];return 'ordered_model_key_list',keys,None,136
  if f=='declared_parent':return 'declared_model_reference',v,None,136
  if f=='depth':return (*integer('parent_edges'),136)
 if sid==149:
  if f in ('raw_bbox','rotated_bbox','rotated_size'):
   vals=v.split('|');assert len(vals)==(3 if f=='rotated_size' else 6);assert all(Decimal(x).is_finite() for x in vals);return 'exact_decimal_vector',vals,'model_coordinate',136
  if f in ('outside_raw','outside_rotated'):return (*flag(),147)
  if f in ('effective_elements','elements_nonvanilla_1_21_1_angle','elements_outside_vanilla_1_21_1_coord_limit'):return (*integer('elements'),147)
  if f=='effective_faces':return (*integer('faces'),147)
  if f=='geometry_status':return 'source_geometry_status',v,None,147
 if sid==153:
  if f in ('local','option_count','unresolved','vanilla_jar'):return (*integer('model_options'),165)
  if f=='rule_count':return (*integer('rules'),165)
 if sid==163:
  if f=='options':return (*integer('model_options'),165)
  if f=='apply_form':
   assert v in ('array','object');return 'declaration_form',v,None,165
 if sid==164:
  if f in ('x','y','x_mod_360','y_mod_360'):return (*integer('degree'),155)
  if f=='uvlock':return (*flag(),155)
  if f=='weight':return (*integer('relative_weight'),155)
 if 455<=sid<=465:
  if f=='uv':return 'exact_rational_vector',[str(Fraction(x)) for x in v.split('|')],'model_uv_0_to_16',467
  if f=='pixel_box':return 'integer_vector',[int(x) for x in v.split('|')],'pixel',467
  if f in ('opaque','partial_alpha','transparent'):return (*integer('pixels'),467)
  if f=='visible_rgb_colors':return (*integer('distinct_rgb_colors'),467)
  if f=='face_instances_per_uv':return (*integer('face_instances'),467)
  if f=='top4_visible_rgba_counts':
   pairs=[]
   for tok in v.split('|'):
    rgba,n=tok.split(':'); assert re.fullmatch('[0-9a-fA-F]{8}',rgba) and int(n)>0;pairs.append([rgba,int(n)])
   assert len(pairs)<=4;return 'ordered_rgba_pixel_counts',pairs,'pixels',467
 raise ValueError('no_definition')
target_sids=[145,149,153,163,164,*range(455,466)]
for sid in target_sids:
 rows=c.execute("select sec,loc,col,ptr,origin,origin_key,field,value_json from research_value where sid=? and origin like '3F_existing%' order by loc,col",(sid,)).fetchall()
 scope_batch=[];norm=[];scopes={}
 for sec,loc,col,ptr,orig,ok,f,vj in rows:
  i=int(loc);r=records[sid][i-1];v=json.loads(vj);assert v==r[f]
  if loc not in scopes:
   try:
    kind,x,e=scope(sid,i,r);scopes[loc]=True;scope_batch.append((sid,loc,kind,J(x),J(e)))
   except (AssertionError,ValueError,KeyError) as ex:scopes[loc]=False
  if not scopes[loc]:hold[sid,'scope_not_verified']+=1;continue
  try: typ,val,unit,defsid=normalize(sid,f,v,r)
  except (ValueError,AssertionError,KeyError,ArithmeticError):hold[sid,'type_or_definition_unverified',f]+=1;continue
  norm.append((sid,sec,loc,col,ptr,orig,ok,typ,J(val),unit,defsid));summaries[sid,typ]+=1
 c.executemany('insert into semantic_scope values(?,?,?,?,?)',scope_batch)
 c.executemany('insert into semantic_value values(?,?,?,?,?,?,?,?,?,?,?)',norm);c.commit()
 print(sid,'target',len(rows),'scope',len(scope_batch),'normalized',len(norm),flush=True)
metrics={'registered_sources':receipts,'rule_keys':len(rule),'option_keys':len(option),'state_keys':len(state),'matched_rule_option_counts':len(rule),'local_model_links':local_links,'catalog_keys':len(catalog),'parent_chain_keys':len(chain),'texture_keys':len(textures),'uv_region_frame_keys':len(uv_keys),'normalized':sum(summaries.values()),'by_sid_type':[[*k,v] for k,v in summaries.items()],'held':[[*k,v] for k,v in hold.items()]}
(out.parent/'semantic_receipts.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2))
print('normalized',metrics['normalized'],'held',sum(hold.values()),flush=True)
