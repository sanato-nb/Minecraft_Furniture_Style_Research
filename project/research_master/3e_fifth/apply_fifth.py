"""Apply all five proven deltas to pinned integrated base once, without edits to original rows."""
import sqlite3,hashlib,shutil,json,sys
from pathlib import Path
base,first,second,third,fourth,fifth,out=map(Path,sys.argv[1:8]);assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
assert sha(first)=='3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8'
assert sha(second)=='2107673286cb662d2730ffcdef2e9f2221f7469fdaf0148d7c3cf6daba9bc7e8'
assert sha(third)=='69e2585783d25b6e04b5069f68ea6aa56b8535bfcdf479f542604a573034a7de'
assert sha(fourth)=='c18ceee3b30e334ee2a8ec232f8db07a9e3dc4cc9db420b35969a23ec6e57b72'
assert sha(fifth)=='5d63bbce5f5c45fe68b778d6ed7db569a1c97d5651a8b42fdf57048a2452b397'
shutil.copyfile(base,out);c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on')
for alias,p in [('p',first),('q',second),('d',third),('f',fourth),('g',fifth)]:
 c.execute('attach ? as '+alias,(p.resolve().as_uri()+'?immutable=1',));assert c.execute('pragma '+alias+'.integrity_check').fetchall()==[('ok',)]
with c:
 for alias in ('p','q','d','f','g'):
  for name,sql in c.execute("select name,sql from "+alias+".sqlite_master where type='table' order by rowid").fetchall():
   c.execute(sql);c.execute('insert into main.'+name+' select * from '+alias+'.'+name)
   assert not c.execute('select * from main.'+name+' except select * from '+alias+'.'+name).fetchone()
   assert not c.execute('select * from '+alias+'.'+name+' except select * from main.'+name).fetchone()
  for name,sql in c.execute("select name,sql from "+alias+".sqlite_master where type='view' order by rowid").fetchall():c.execute(sql)
 c.execute("""create view linked_document_address as select d.doc_sid,d.target_sid,a.sid,a.sec,a.loc,a.col,a.ptr,a.rep_sid,a.rep_sec,a.rep_loc,a.rep_col,a.rep_ptr,a.outcome from document_dataset d join address_representative a on a.sid=d.target_sid where a.outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')""")
 c.execute("""create view document_dataset_cumulative as select doc_sid,target_sid from citation union select doc_sid,target_sid from citation_second union select doc_sid,target_sid from citation_third union select doc_sid,target_sid from citation_fourth""")
 c.execute("""create view linked_document_address_cumulative as select d.doc_sid,d.target_sid,a.sid,a.sec,a.loc,a.col,a.ptr,a.rep_sid,a.rep_sec,a.rep_loc,a.rep_col,a.rep_ptr,a.outcome from document_dataset_cumulative d join address_representative a on a.sid=d.target_sid where a.outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')""")
 c.execute("""create view row_cell_navigation_second as select n.*,s.path target_path,ds.path document_path from row_cell_second n join source_registry s on s.sid=n.target_sid join source_registry ds on ds.sid=n.doc_sid""")
 c.execute("""create view row_group_cell_navigation_third as select g.gid,g.doc_sid,g.line_no,g.token,g.key_field,g.method,p.* from row_group_third g join row_member_third m using(gid) join cell_proof_third p on p.target_sid=g.target_sid and p.loc=m.loc""")
 # Prior deltas copied and compared; only new fifth-stage evidence readback.
 c.execute("create view claim_integrated_fourth as select * from claim_review_fourth where status='integrated_verified'")
 c.execute("create view claim_integrated_fifth as select * from cell_review_fifth where status='integrated_verified'")
 c.execute("create view claim_aggregate_fifth as select * from aggregate_review_fifth where status='source_count_verified'")
 c.execute("create view claim_scalar_fifth as select * from scalar_review_fifth where status='source_scalar_verified'")
 assert not c.execute("select 1 from source_fifth t left join source_registry s using(sid) where s.sid is null or s.path!=t.path or t.blob!=s.blob").fetchone()
 for t in ['aggregate_review_fifth','scalar_review_fifth','cell_review_fifth']:
  assert not c.execute("select 1 from "+t+" t left join document_dataset_cumulative p using(doc_sid,target_sid) where p.doc_sid is null").fetchone()
  assert not c.execute("select 1 from "+t+" t left join document d on d.sid=t.doc_sid where d.sid is null").fetchone()
 assert not c.execute("select 1 from claim_aggregate_fifth where actual_value!=report_value").fetchone()
 assert not c.execute("select 1 from claim_scalar_fifth where source_value!=report_value").fetchone()
 assert not c.execute("select 1 from summary_ledger_review_fifth where status='source_count_verified' and summary_rows!=actual_rows").fetchone()
 for sid,ir,vr,ic in c.execute("select distinct target_sid,indexed_rows,verified_indexed_rows,indexed_cells from claim_aggregate_fifth"):
  a=c.execute("""select count(distinct loc),count(distinct case when outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope') then loc end),count(*) from address_state where sid=? and sec='table'""",(sid,)).fetchone()
  assert a==(ir,vr,ic)
 for sid,loc,col,field,sh,dh,oc,*rep,status in c.execute("select target_sid,loc,col,source_field,value_sha256,db_hash,outcome,rep_sid,rep_sec,rep_loc,rep_col,rep_ptr,status from cell_review_fifth"):
  a=c.execute("""select a.field,hex(a.raw_hash),a.outcome,r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr from address_state a join address_representative r using(sid,sec,loc,col,ptr) where a.sid=? and a.sec='table' and a.loc=? and a.col=? and a.ptr=''""",(sid,loc,col)).fetchone()
  if status=='integrated_verified':assert a==(field,dh,oc,*rep) and sh==dh
  if status=='source_verified_no_address':assert a is None
 assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
 assert c.execute('select count(*) from held').fetchone()==(163773,)
 def count(query):return c.execute(query).fetchone()[0]
 stats=dict(cumulative_pairs=count('select count(*) from document_dataset_cumulative'),cumulative_docs=count('select count(distinct doc_sid) from document_dataset_cumulative'),cumulative_targets=count('select count(distinct target_sid) from document_dataset_cumulative'),aggregate_verified=count('select count(*) from claim_aggregate_fifth'),aggregate_deferred=count("select count(*) from aggregate_review_fifth where status!='source_count_verified'"),scalar_verified=count('select count(*) from claim_scalar_fifth'),cell_verified=count('select count(*) from claim_integrated_fifth'),cell_source_only=count("select count(*) from cell_review_fifth where status='source_verified_no_address'"),cross_ledger_verified=count("select count(*) from summary_ledger_review_fifth where status='source_count_verified'"))
print('New fifth-stage source identity, aggregates, DB field hashes and original hold counts verified',stats,flush=True)
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
c.close()
v=dict(base_sha256=sha(base),first_delta_sha256=sha(first),second_delta_sha256=sha(second),third_delta_sha256=sha(third),fourth_delta_sha256=sha(fourth),fifth_delta_sha256=sha(fifth),applied_sha256=sha(out),integrity_check='ok',foreign_key_violations=0,delta_tables_exact=True,prior_tables_preserved=True,original_rows_modified=0,closure_holds_preserved=11,held_3i_preserved=163773,**stats)
(fifth.parent/'applied_verification.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v,indent=2),flush=True)
