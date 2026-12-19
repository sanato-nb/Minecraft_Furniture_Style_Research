"""Rebuild prior 3-E tables from checkpoint and apply new delta only; full DB verified once."""
import sqlite3,sys,pathlib,hashlib,shutil,json
from pathlib import Path
base,first,second,out=map(Path,sys.argv[1:5]);assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
assert sha(first)=='3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8'
shutil.copyfile(base,out)
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on')
for alias,p in [('p',first),('d',second)]:
 c.execute('attach ? as '+alias,(p.resolve().as_uri()+'?immutable=1',));assert c.execute('pragma '+alias+'.integrity_check').fetchall()==[('ok',)]
with c:
 for alias in ('p','d'):
  tables=c.execute("select name,sql from "+alias+".sqlite_master where type='table' order by rowid").fetchall()
  for t,sql in tables:
   c.execute(sql);c.execute('insert into main.'+t+' select * from '+alias+'.'+t)
   assert not c.execute('select * from main.'+t+' except select * from '+alias+'.'+t).fetchone()
   assert not c.execute('select * from '+alias+'.'+t+' except select * from main.'+t).fetchone()
  for name,sql in c.execute("select name,sql from "+alias+".sqlite_master where type='view' order by rowid").fetchall():c.execute(sql)
 c.execute("""create view linked_document_address as select d.doc_sid,d.target_sid,a.sid,a.sec,a.loc,a.col,a.ptr,a.rep_sid,a.rep_sec,a.rep_loc,a.rep_col,a.rep_ptr,a.outcome from document_dataset d join address_representative a on a.sid=d.target_sid where a.outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')""")
 c.execute("""create view document_dataset_cumulative as select doc_sid,target_sid from citation union select doc_sid,target_sid from citation_second""")
 c.execute("""create view linked_document_address_cumulative as select d.doc_sid,d.target_sid,a.sid,a.sec,a.loc,a.col,a.ptr,a.rep_sid,a.rep_sec,a.rep_loc,a.rep_col,a.rep_ptr,a.outcome from document_dataset_cumulative d join address_representative a on a.sid=d.target_sid where a.outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')""")
 c.execute("""create view row_cell_navigation_second as select n.*,s.path target_path,ds.path document_path from row_cell_second n join source_registry s on s.sid=n.target_sid join source_registry ds on ds.sid=n.doc_sid""")
 # Check additive tables point to exact valid snapshot identities and prior unresolved references.
 for t in ('reference_review','citation_second','doc_reference_second','anchor_second','anchor_ambiguity','row_anchor_second','row_cell_second','row_anchor_deferred'):
  assert not c.execute('select 1 from '+t+' x left join document d on d.sid=x.doc_sid where d.sid is null').fetchone()
 for t in ('citation_second','doc_reference_second','anchor_second','anchor_ambiguity','row_anchor_second','row_cell_second','row_anchor_deferred'):
  assert not c.execute('select 1 from '+t+' x left join source_registry s on s.sid=x.target_sid where s.sid is null').fetchone()
 assert not c.execute('select 1 from reference_review r left join unresolved_reference u using(doc_sid,line_no,token) where u.doc_sid is null').fetchone()
 assert not c.execute('select 1 from row_source_second x join source_registry s using(sid) where x.blob!=s.blob or x.path!=s.path').fetchone()
 # Verify each row cell against the exact base address, outcome, and representative.
 for cell in c.execute('select target_sid,sec,loc,col,ptr,field,raw_hash,outcome,rep_sid,rep_sec,rep_loc,rep_col,rep_ptr from row_cell_second').fetchall():
  sid,sec,loc,col,ptr,field,h,oc,*rep=cell
  actual=c.execute('''select a.field,hex(a.raw_hash),a.outcome,r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr from address_state a join address_representative r using(sid,sec,loc,col,ptr) where a.sid=? and a.sec=? and a.loc=? and a.col=? and a.ptr=?''',(sid,sec,loc,col,ptr)).fetchone()
  assert actual==(field,h,oc,*rep),(cell,actual)
 assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
 assert c.execute('select count(*) from held').fetchone()==(163773,)
 assert c.execute('select count(*) from document_dataset_cumulative').fetchone()==(1801,)
 assert c.execute('select count(*) from row_cell_navigation_second').fetchone()==(590,)
 assert c.execute('select sum(address_count-pending_3d) from second_target_scope').fetchone()==(2956708,)
print('applied exact delta, prior table equality and all row cell proofs passed',flush=True)
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
c.close()
v=dict(base_sha256=sha(base),first_delta_sha256=sha(first),second_delta_sha256=sha(second),applied_sha256=sha(out),integrity_check='ok',foreign_key_violations=0,delta_tables_exact=True,original_rows_modified=0,prior_tables_preserved=True,row_cell_proofs_verified=590,closure_holds_preserved=11,held_3i_preserved=163773)
(second.parent/'applied_verification.json').write_text(json.dumps(v,indent=2)+'\n')
print(json.dumps(v,indent=2),flush=True)
