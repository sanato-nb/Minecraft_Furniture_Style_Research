import sqlite3,json,sys,pathlib,collections
from fractions import Fraction
from decimal import Decimal
P=pathlib.Path
db=P(sys.argv[1]);c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
cnt=collections.Counter()
for sid,field,kind,raw,norm,unit,scopekind,scope,ev,loc in c.execute("""select v.sid,r.field,v.semantic_type,r.value_json,v.normalized_json,v.unit,s.scope_kind,s.scope_json,s.evidence_json,v.loc from semantic_value v join research_value r using(sid,sec,loc,col,ptr,origin,origin_key) join semantic_scope s using(sid,loc)"""):
 x=json.loads(raw);y=json.loads(norm);z=json.loads(scope);e=json.loads(ev)
 if kind=='integer':assert isinstance(y,int) and int(x)==y and unit
 elif kind=='boolean':assert isinstance(y,bool) and (x.lower() in ('1','true'))==y and unit is None
 elif kind=='exact_decimal_vector':assert [Decimal(i) for i in x.split('|')]==[Decimal(i) for i in y] and unit=='model_coordinate'
 elif kind=='exact_rational_vector':assert [Fraction(i) for i in x.split('|')]==[Fraction(i) for i in y] and unit=='model_uv_0_to_16'
 elif kind=='integer_vector':assert [int(i) for i in x.split('|')]==y and unit=='pixel'
 elif kind=='ordered_rgba_pixel_counts':assert [[k,int(n)] for k,n in (p.split(':') for p in x.split('|'))]==y
 elif kind=='ordered_model_key_list':assert x.split('|')==y and y[0]==z['model_key']
 else:assert x==y
 assert [sid,int(loc)] in e['rows'],(sid,loc,e)
 if scopekind=='blockstate_declared_condition':
  assert len(z['source_sha']) in (40,64)
  if sid in (163,164): assert isinstance(z['rule']['condition'],dict)
  if sid==164:
   assert z['option']['model_id'] and ('x' in z['option']['explicit_fields'].split('|') or int(z['option']['x'])==0)
 elif scopekind=='model_source_identity':assert z['model_key'] and z['path'] and len(z['source_hash']) in (40,64)
 elif scopekind=='texture_uv_frame_identity':
  assert z['resource_id'] and len(z['source_sha']) in (40,64) and 0<=int(z['frame'])<int(z['frame_count'])
 else:raise AssertionError(scopekind)
 cnt[kind]+=1
print(dict(cnt),sum(cnt.values()));assert sum(cnt.values())==654423
(db.parent/'independent_semantic_audit.json').write_text(json.dumps({'checked':sum(cnt.values()),'mismatches':0,'by_type':dict(cnt)},indent=2))
