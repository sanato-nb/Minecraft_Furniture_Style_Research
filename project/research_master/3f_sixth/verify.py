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
 n=c.execute(f'select count(*) from old."{t}" o where not exists(select 1 from main."{t}" n where {keymatch} and {equality})').fetchone()[0]
 a,b=c.execute(f'select (select count(*) from old."{t}"),(select count(*) from main."{t}")').fetchone()
 assert n==0 and (a==b or t in ('semantic_value','semantic_scope','semantic_source')),(t,a,b,n)
 m[t]=dict(before=a,after=b,missing_or_changed=n);print(t,a,b,n,flush=True)
n=0
for sid,loc,f,vj,typ,nj,scopej,defsid,evj in c.execute("""select r.sid,r.loc,r.field,r.value_json,v.semantic_type,v.normalized_json,s.scope_json,v.definition_sid,s.evidence_json from semantic_value v join research_value r using(sid,sec,loc,col,ptr,origin,origin_key) join semantic_scope s using(sid,loc) where not exists(select 1 from old.semantic_value o where (o.sid,o.sec,o.loc,o.col,o.ptr)=(v.sid,v.sec,v.loc,v.col,v.ptr))"""):
 v=json.loads(vj);a=json.loads(nj);scope=json.loads(scopej);e=json.loads(evj)
 assert scope[f]==v and e['source_row']==[sid,loc] and defsid in e['definition_sids']
 if typ=='integer':assert int(v)==a
 elif typ=='boolean':assert a==(v.lower() in ('true','1'))
 elif typ=='exact_decimal':assert Decimal(v)==Decimal(a)
 elif typ=='exact_pipe_decimal_vector':assert list(map(Decimal,v.split('|')))==list(map(Decimal,a))
 elif typ=='integer_pipe_vector':assert list(map(int,v.split('|')))==a
 elif typ=='ordered_color_frequency_pairs':assert [[x.split(':')[0],int(x.split(':')[1])] for x in v.split('|')]==a
 elif typ=='exact_decimal_vector':assert [Decimal(str(x)) for x in json.loads(v,parse_float=Decimal)]==[Decimal(x) for x in a]
 elif typ=='ordered_texture_slot_chain':assert '>'.join(a)==v
 elif typ=='ordered_source_parent_paths':assert a==(json.loads(v.replace(r'\"','"')) if v.startswith('[') else v.split(';'))
 elif typ in ('source_uv_key_absent','source_rotation_absent'):assert v=='null' and a is None
 else:assert a==v
 n+=1
assert n==59404
remaining=c.execute("""select src.sid,src.stage,src.path,count(*) from selected s join source src using(sid) left join semantic_value v using(sid,sec,loc,col,ptr) where s.origin like '3F_existing%' and v.sid is null group by src.sid order by count(*) desc""").fetchall()
with (out.parent/'remaining_semantic_by_source.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['sid','stage','path','remaining_recovered_values']);w.writerows(remaining)
by_stage=c.execute("""select src.stage,count(*),sum(v.sid is not null) from selected s join source src using(sid) left join semantic_value v using(sid,sec,loc,col,ptr) where s.origin like '3F_existing%' group by src.stage""").fetchall()
integrity=c.execute('pragma main.integrity_check').fetchall();fk=c.execute('pragma main.foreign_key_check').fetchall()
assert integrity==[('ok',)] and not fk
assert m['semantic_value']['after']==834531
result=dict(new_independently_checked=n,prior_tables=m,by_stage=by_stage,remaining=sum(r[3] for r in remaining),integrity=integrity,foreign_key_violations=len(fk),held_3d=c.execute('select count(*) from unstructured_root').fetchone()[0])
(out.parent/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(result,flush=True)
