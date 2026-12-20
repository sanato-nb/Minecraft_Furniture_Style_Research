import sqlite3,json,sys,pathlib,csv
out,base=map(pathlib.Path,sys.argv[1:])
c=sqlite3.connect(out.resolve().as_uri()+'?mode=ro',uri=True)
c.execute('attach ? as old',(base.resolve().as_uri()+'?mode=ro',))
c.execute('pragma cache_size=-100000')
D=out.parent
def one(q):return c.execute(q).fetchone()[0]
def writecsv(name,header,rows):
 with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
m={}
# Full physical table set and old schema definitions, not only counts.
old_tables=c.execute("select name,sql from old.sqlite_master where type='table' order by name").fetchall()
assert old_tables==c.execute("select name,sql from main.sqlite_master where type='table' order by name").fetchall()
for t,_ in old_tables:
 cols=c.execute(f'pragma old.table_info("{t}")').fetchall()
 keys=[x[1] for x in sorted(cols,key=lambda x:x[5]) if x[5]]
 equality=' and '.join(f'n."{x[1]}" is o."{x[1]}"' for x in cols)
 keymatch=' and '.join(f'n."{k}"=o."{k}"' for k in keys)
 n=one(f'select count(*) from old."{t}" o where not exists(select 1 from main."{t}" n where {keymatch} and {equality})')
 a,b=c.execute(f'select (select count(*) from old."{t}"),(select count(*) from main."{t}")').fetchone()
 assert n==0 and a==b
 m[t]=dict(before=a,after=b,missing_or_changed=n);print(t,a,b,n,flush=True)
assert one("select count(*) from old.sqlite_master where type='view' and not exists(select 1 from main.sqlite_master n where n.type='view' and n.name=old.sqlite_master.name and n.sql=old.sqlite_master.sql)")==0
# Validate all selected payloads and their explicit original data types.
origins=c.execute("""select s.origin,count(*),sum(p.evidence_json is null),
 sum(not json_valid(p.condition_json)),sum(not json_valid(p.value_json)),
 sum(json_type(p.value_json)!=s.value_type),sum(json_type(p.condition_json)!=s.condition_type),
 sum(case when p.evidence_json is not null and not json_valid(p.evidence_json) then 1 else 0 end)
 from selected s join payload p using(sid,sec,loc,col,ptr,origin,origin_key) group by s.origin""").fetchall()
assert sum(x[1] for x in origins)==2366870 and all(not any(x[3:]) for x in origins)
assert one("select count(*) from semantic_value v join selected s using(sid,sec,loc,col,ptr) where v.origin!=s.origin or v.origin_key!=s.origin_key or s.origin not like '3F_existing%' or not json_valid(v.normalized_json)")==0
assert one("select count(*) from selected s left join semantic_value v using(sid,sec,loc,col,ptr) where (s.origin like '3F_existing%')!=(v.sid is not null)")==0
assert one("select count(*) from semantic_scope where not json_valid(scope_json) or not json_valid(evidence_json)")==0
assert one("select count(*) from semantic_source ss join source s using(sid) where ss.git_blob!=s.blob or length(ss.sha256)!=64")==0
for t in ('recovery_source','recovery3_source'):
 assert one(f"select count(*) from {t} s join source src using(sid) where s.git_blob!=src.blob or length(s.sha256)!=64")==0
# Verify effective view against existing original and normalized representations for all 2,366,870 rows.
q="""select representation,count(*),
 sum(case when effective_json_type!=json_type(effective_value_json) then 1 else 0 end),
 sum(case when representation='legacy_3C_3D_selected' and
   (effective_value_json is not value_json or effective_condition_json is not condition_json or semantic_type is not null or unit is not null or definition_sid is not null or effective_condition_format!='original_contract_tuple') then 1
   when representation='3F_recovered_semantic' and
   (scope_json is null or scope_evidence is null or definition_git_blob is null or definition_sha256 is null or semantic_type is null or effective_condition_json is not scope_json or effective_condition_format!='named_semantic_scope') then 1 else 0 end)
 from research_master_value group by representation"""
combined=c.execute(q).fetchall()
assert combined==[('3F_recovered_semantic',849971,0,0),('legacy_3C_3D_selected',1516899,0,0)],combined
assert one("""select count(*) from research_master_value m join semantic_value v using(sid,sec,loc,col,ptr) where m.effective_value_json is not v.normalized_json or m.scope_ptr is not v.scope_ptr or m.unit is not v.unit or m.definition_sid is not v.definition_sid""")==0
# One-to-one root coverage, no fanout due to complete PK joins and equality counts; held is explicitly separate.
held=c.execute("select sid,sec,loc,col,ptr,field,path,reason from research_master_held order by sid,sec,loc,col,ptr").fetchall()
assert len(held)==11 and all(x[-1]=='3D_pending' for x in held)
status=c.execute("select representation,count(*) from research_master_address_status group by representation").fetchall()
assert status==[('3D_pending',11),('3F_recovered_semantic',849971),('legacy_3C_3D_selected',1516899)],status
print('representations',combined,'coverage',status,flush=True)
sources=c.execute("select sid,path,blob,stage,format,representative_addresses,legacy_selected,recovered_semantic,held from research_master_source_summary order by sid").fetchall()
assert len(sources)==2911 and all(r[5]==sum(r[6:]) for r in sources)
assert tuple(sum(r[i] for r in sources) for i in range(5,9))==(2366881,1516899,849971,11)
writecsv('source_coverage.csv',['sid','path','git_blob','stage','format','representative_addresses','legacy_selected','recovered_semantic','held'],sources)
# Compute independent stage totals from saved per-source rows and compare stage view.
stages=c.execute("select stage,source_count,representative_addresses,legacy_selected,recovered_semantic,held from research_master_stage_summary order by stage").fetchall()
calc={}
for _,_,_,stage,_,total,legacy,recovered,h in sources:
 row=calc.setdefault(stage,[0,0,0,0,0])
 for i,val in enumerate((1,total,legacy,recovered,h)):row[i]+=val
assert stages==[(k,*v) for k,v in sorted(calc.items())],(stages,calc)
writecsv('stage_coverage.csv',['stage','source_count','representative_addresses','legacy_selected','recovered_semantic','held'],stages)
writecsv('held_representative_addresses.csv',['sid','section','location','column','json_pointer','field','path','reason'],held)
writecsv('origin_coverage.csv',['origin','selected','null_separate_evidence_json','invalid_condition','invalid_value','value_type_mismatch','condition_type_mismatch','invalid_evidence'],origins)
citations=c.execute("select count(*),count(distinct doc_sid),count(distinct target_sid),sum(citation_scope!='source_level_reference_not_value_level') from research_master_citations").fetchone()
assert citations==(2282,355,1547,0)
# Query tests: retained earlier CSV tuple, recovered CSV / SQLite / JSON, held and document citation.
tests={}
for label,sid,sec,loc,col,ptr in [
 ('legacy_csv',144,'table','1',2,''),('semantic_csv',144,'table','9755',2,''),
 ('sqlite_comparison',435,'table:comparison_face','1',4,''),('sqlite_prior',435,'table:prior_face','1',6,''),
 ('semantic_json',1999,'json','',-1,'/assembly/0/D_original_rule_choices')]:
 rows=c.execute("select sid,sec,loc,col,ptr,field,representation,effective_value_json,effective_condition_format,scope_ptr from research_master_value where sid=? and sec=? and loc=? and col=? and ptr=?",(sid,sec,loc,col,ptr)).fetchall()
 assert len(rows)==1,(label,rows)
 tests[label]=rows[0]
# The table-specific records have same row number but distinct context types.
assert tests['sqlite_comparison'][1]!=tests['sqlite_prior'][1] and tests['semantic_json'][-1]=='/assembly/0'
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchall()
result=dict(new_views=6,unchanged_tables=m,representations=combined,root_status=status,stage_coverage=stages,source_count=len(sources),source_level_citations=citations,held_3d=len(held),external_3i_held=163773,external_3i_status='prior_handoff_only_not_in_current_DB_not_reprocessed',query_tests=tests,integrity='ok',foreign_key_violations=0)
(D/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps(result,ensure_ascii=False),flush=True)
