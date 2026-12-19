import sqlite3,sys,json,pathlib,hashlib
base,evidence,out=map(pathlib.Path,sys.argv[1:])
assert not out.exists()
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-200000');c.execute('pragma temp_store=FILE')
c.execute('attach ? as b',(base.resolve().as_uri()+'?mode=ro',));c.execute('attach ? as e',(evidence.resolve().as_uri()+'?mode=ro',))
key='sid,sec,loc,col,ptr'
c.executescript("""
create table source(sid integer primary key,path text not null,blob text not null,stage text,format text);
insert into source select * from b.source_registry;
create table root(sid integer references source,sec text,loc text,col integer,ptr text,contract text,outcome text,field text,role text,typ text,raw_hash blob,primary key(sid,sec,loc,col,ptr)) without rowid;
insert into root select a.sid,a.sec,a.loc,a.col,a.ptr,a.contract,a.outcome,a.field,a.role,a.typ,a.raw_hash
 from b.address_state a join b.address_representative r using(sid,sec,loc,col,ptr)
 where (a.sid,a.sec,a.loc,a.col,a.ptr)=(r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr);
""")
print('root index',c.execute('select count(*) from root').fetchone(),flush=True)
c.executescript("""
create table payload(sid integer,sec text,loc text,col integer,ptr text,origin text,origin_key text,priority integer,condition_json text not null,value_json text not null,evidence_json text,primary key(sid,sec,loc,col,ptr,origin,origin_key),foreign key(sid,sec,loc,col,ptr) references root) without rowid;
insert into payload select p.rs,p.re,p.rl,p.rc,p.rp,'3C_prior_group',cast(p.gid as text),1,p.scope,p.value,null from b.prior_group p join root r on (r.sid,r.sec,r.loc,r.col,r.ptr)=(p.rs,p.re,p.rl,p.rc,p.rp);
insert into payload select p.rs,p.re,p.rl,p.rc,p.rp,'3D_component',p.id,2,p.scope,p.value,null from b.component p join root r on (r.sid,r.sec,r.loc,r.col,r.ptr)=(p.rs,p.re,p.rl,p.rc,p.rp);
insert into payload select p.sid,p.sec,p.loc,p.col,p.ptr,'3D_residual','self',3,p.scope,p.value,p.evidence from b.residual_3d_decision p join root r using(sid,sec,loc,col,ptr) where (p.sid,p.sec,p.loc,p.col,p.ptr)=(p.rs,p.re,p.rl,p.rc,p.rp);
insert into payload select p.sid,p.sec,p.loc,p.col,p.ptr,'3D_literal_review','self',4,p.scope,p.value,p.evidence from b.literal_3d_review p join root r using(sid,sec,loc,col,ptr) where (p.sid,p.sec,p.loc,p.col,p.ptr)=(p.rs,p.re,p.rl,p.rc,p.rp);
create table selected(sid integer,sec text,loc text,col integer,ptr text,origin text,origin_key text,value_type text,condition_type text,primary key(sid,sec,loc,col,ptr),foreign key(sid,sec,loc,col,ptr,origin,origin_key) references payload) without rowid;
insert into selected select sid,sec,loc,col,ptr,origin,origin_key,json_type(value_json),json_type(condition_json) from
 (select p.*,row_number() over(partition by sid,sec,loc,col,ptr order by priority desc,origin_key) rn,count(*) over(partition by sid,sec,loc,col,ptr,priority) same_priority from payload p join root r using(sid,sec,loc,col,ptr) where r.outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope') and json_valid(p.value_json) and json_valid(p.condition_json))
 where rn=1 and same_priority=1;
create view research_value as select r.*,p.origin,p.origin_key,p.condition_json,p.value_json,p.evidence_json,s.value_type,s.condition_type,src.path,src.blob,src.stage from selected s join payload p using(sid,sec,loc,col,ptr,origin,origin_key) join root r using(sid,sec,loc,col,ptr) join source src using(sid);
create view unstructured_root as select r.*,case when outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope') then '3D_pending' when exists(select 1 from payload p where (p.sid,p.sec,p.loc,p.col,p.ptr)=(r.sid,r.sec,r.loc,r.col,r.ptr)) then 'payload_ambiguity_or_invalid' else 'no_retained_value_payload' end reason from root r left join selected s using(sid,sec,loc,col,ptr) where s.sid is null;
create table source_citation(doc_sid integer references source,target_sid integer references source,line_no integer,token text,origin_table text,method text,primary key(doc_sid,target_sid,line_no,token,origin_table)) without rowid;
""")
print('payload',c.execute('select origin,count(*) from payload group by origin').fetchall(),flush=True)
for t, in c.execute("select name from e.sqlite_master where type='table' and (name='citation' or name glob 'citation_*')").fetchall():
 cols={r[1] for r in c.execute(f'pragma e.table_info({t})')}
 if {'doc_sid','target_sid','line_no','token','method'}<=cols:
  c.execute(f"insert into source_citation select distinct x.doc_sid,x.target_sid,x.line_no,x.token,?,x.method from e.{t} x join source d on d.sid=x.doc_sid join source s on s.sid=x.target_sid where x.line_no is not null and x.token is not null",(t,))
c.commit()
metrics={}
for n,q in {
 'address_population':'select count(*) from b.address_state',
 'root_population':'select count(*) from root',
 'structured_roots':'select count(*) from selected',
 'payload_rows':'select count(*) from payload',
 'missing_reason':'select reason,count(*) from unstructured_root group by reason',
 'selected_origin':'select origin,count(*) from selected group by origin',
 'by_stage':'''select src.stage,count(*),sum(s.sid is not null) from root r join source src using(sid) left join selected s using(sid,sec,loc,col,ptr) group by src.stage''',
 'value_types':'select value_type,count(*) from selected group by value_type',
 'source_citation_rows':'select count(*) from source_citation',
 'source_citation_pairs':'select count(*) from (select distinct doc_sid,target_sid from source_citation)',
 'held_3i':'select count(*) from b.held',
 'pending_3d':'select count(*) from b.address_state where outcome in ("domain_definition_unverified","incomplete_prior_component_or_unresolved_prior_scope")',
 'addresses_with_structured_root':'''select count(*) from b.address_representative r join selected s on (r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr)=(s.sid,s.sec,s.loc,s.col,s.ptr)''',
 }.items():
  rows=c.execute(q).fetchall();metrics[n]=rows[0][0] if len(rows)==1 and len(rows[0])==1 else rows; print(n,metrics[n],flush=True)
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)] and not c.execute('pragma main.foreign_key_check').fetchone()
metrics['integrity']='ok';metrics['foreign_key_violations']=0
(out.parent/'verification.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2))
c.close()
