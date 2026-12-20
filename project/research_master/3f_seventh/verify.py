import sqlite3,json,sys,pathlib,csv,collections,re
from decimal import Decimal
out,base=map(pathlib.Path,sys.argv[1:])
c=sqlite3.connect(out.resolve().as_uri()+'?mode=ro',uri=True)
c.execute('attach ? as old',(base.resolve().as_uri()+'?mode=ro',))
c.execute('pragma cache_size=-64000')
m={}
for t, in c.execute("select name from old.sqlite_master where type='table'"):
 cols=c.execute(f'pragma old.table_info("{t}")').fetchall()
 keys=[x[1] for x in sorted(cols,key=lambda x:x[5]) if x[5]]
 equality=' and '.join(f'n."{x[1]}" is o."{x[1]}"' for x in cols)
 keymatch=' and '.join(f'n."{k}"=o."{k}"' for k in keys)
 if t=='semantic_scope':keymatch+=" and n.sec='table' and n.scope_ptr=''"
 if t=='semantic_value':keymatch+=" and n.scope_ptr=''"
 n=c.execute(f'select count(*) from old."{t}" o where not exists(select 1 from main."{t}" n where {keymatch} and {equality})').fetchone()[0]
 a,b=c.execute(f'select (select count(*) from old."{t}"),(select count(*) from main."{t}")').fetchone()
 assert n==0 and (a==b or t in ('semantic_value','semantic_scope','semantic_source')),(t,a,b,n)
 m[t]=dict(before=a,after=b,missing_or_changed=n);print(t,a,b,n,flush=True)
n=0
proofs={}
for sid,sec,loc,ptr,sp,f,vj,typ,nj,scopej,defsid,evj in c.execute("""select r.sid,r.sec,r.loc,r.ptr,v.scope_ptr,r.field,r.value_json,v.semantic_type,v.normalized_json,s.scope_json,v.definition_sid,s.evidence_json from semantic_value v join research_value r using(sid,sec,loc,col,ptr,origin,origin_key) join semantic_scope s using(sid,sec,loc,scope_ptr) where not exists(select 1 from old.semantic_value o where (o.sid,o.sec,o.loc,o.col,o.ptr)=(v.sid,v.sec,v.loc,v.col,v.ptr))"""):
 v=json.loads(vj);a=json.loads(nj);scope=json.loads(scopej);e=json.loads(evj)
 assert e['source_address']==[sid,sec,loc,sp] and defsid in e['definition_sids']
 if sid not in proofs:
  pr=c.execute('select git_blob,sha256 from recovery_source where sid=?',(sid,)).fetchone()
  if not pr:pr=c.execute('select git_blob,sha256 from recovery3_source where sid=?',(sid,)).fetchone()
  proofs[sid]=pr
 assert (e['source_blob'],e['source_sha256'])==proofs[sid]
 if sec=='json':
  assert sp==ptr.rsplit('/',1)[0]
  f=ptr.rsplit('/',1)[1].replace('~1','/').replace('~0','~')
  raw=c.execute('select context_json from recovery3_context where sid=? and sec=? and loc=?',(sid,sec,sp)).fetchone()[0]
  recovered=json.loads(raw)
  assert recovered['json_parent_pointer']==sp and recovered['parent']==scope
 else:
  assert sp==''
  raw=c.execute('select context_json from recovery3_context where sid=? and sec=? and loc=?',(sid,sec,loc)).fetchone()
  if raw:
   recovered=json.loads(raw[0]);assert dict(zip(recovered['columns'],recovered['values']))==scope
   assert recovered.get('primary_key',{})==e['source_primary_key']
  else:
   cols=json.loads(c.execute('select header_json from recovery_source where sid=?',(sid,)).fetchone()[0])
   rr=json.loads(c.execute('select row_json from recovery_row where sid=? and loc=?',(sid,loc)).fetchone()[0])
   assert dict(zip(cols,rr))==scope
 assert scope[f]==v and type(scope[f])==type(v)
 if typ=='integer':assert type(a)==int and int(v)==a
 elif typ=='boolean':assert type(a)==bool and a==(v in (1,'1',True))
 elif typ=='exact_decimal':assert Decimal(str(v))==Decimal(a)
 elif typ=='exact_pipe_decimal_vector':assert list(map(Decimal,v.split('|')))==list(map(Decimal,a))
 elif typ=='exact_decimal_vector':assert [Decimal(str(x)) for x in json.loads(v,parse_float=Decimal)]==[Decimal(x) for x in a]
 elif typ in ('recorded_unresolved_slot_list','historical_blockstate_source_reference_list'):assert json.loads(v)==a
 else:assert a==v
 n+=1
assert n==15440
# Each normalized value has exactly one section-qualified scope and unified view row.
assert c.execute('select count(*) from normalized_research_value').fetchone()[0]==849971
assert c.execute("select count(*) from semantic_value v where v.sec='json' and v.scope_ptr=''").fetchone()[0]==0
assert c.execute("select count(*) from semantic_scope where sec like 'table:%'").fetchone()[0]==7534
collisions=c.execute("select sid,count(*),count(distinct loc) from semantic_scope where sec like 'table:%' group by sid").fetchall()
assert collisions==[(192,1899,1599),(435,5635,4113)]
remaining=c.execute("""select src.sid,src.stage,src.path,count(*) from selected s join source src using(sid) left join semantic_value v using(sid,sec,loc,col,ptr) where s.origin like '3F_existing%' and v.sid is null group by src.sid order by count(*) desc""").fetchall()
with (out.parent/'remaining_semantic_by_source.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['sid','stage','path','remaining_recovered_values']);w.writerows(remaining)
by_stage=c.execute("""select src.stage,count(*),sum(v.sid is not null) from selected s join source src using(sid) left join semantic_value v using(sid,sec,loc,col,ptr) where s.origin like '3F_existing%' group by src.stage""").fetchall()
integrity=c.execute('pragma main.integrity_check').fetchall();fk=c.execute('pragma main.foreign_key_check').fetchall()
assert integrity==[('ok',)] and not fk
assert m['semantic_value']['after']==849971
assert not remaining
result=dict(sectioned_scope_collisions=collisions,new_independently_checked=n,prior_tables=m,by_stage=by_stage,remaining=sum(r[3] for r in remaining),integrity=integrity,foreign_key_violations=len(fk),held_3d=c.execute('select count(*) from unstructured_root').fetchone()[0])
(out.parent/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(result,flush=True)
