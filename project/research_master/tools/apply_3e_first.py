"""Apply 3-E linkage delta to a fresh copy of the audited 32nd integrated DB."""
import sqlite3, hashlib, pathlib, shutil, sys, json
base,delta,out=map(pathlib.Path,sys.argv[1:4])
assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
shutil.copyfile(base,out)
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on')
c.execute('attach ? as d',(delta.resolve().as_uri()+'?mode=ro&immutable=1',))
assert c.execute('pragma d.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma d.foreign_key_check').fetchone()
tables=['metadata','source_snapshot','document','closure_hold','citation','target_scope','unresolved_reference']
with c:
 for t in tables:
  assert not c.execute('select 1 from main.sqlite_master where name=?',(t,)).fetchone()
  c.execute(c.execute('select sql from d.sqlite_master where type="table" and name=?',(t,)).fetchone()[0])
  c.execute('insert into main.'+t+' select * from d.'+t)
  assert not c.execute('select * from main.'+t+' except select * from d.'+t).fetchone()
  assert not c.execute('select * from d.'+t+' except select * from main.'+t).fetchone()
 for t in ('document_dataset','document_dataset_scope'):
  c.execute(c.execute('select sql from d.sqlite_master where type="view" and name=?',(t,)).fetchone()[0])
 c.execute("""create view linked_document_address as select d.doc_sid,d.target_sid,a.sid,a.sec,a.loc,a.col,a.ptr,a.rep_sid,a.rep_sec,a.rep_loc,a.rep_col,a.rep_ptr,a.outcome from document_dataset d join address_representative a on a.sid=d.target_sid where a.outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')""")
 # No update/delete of original data: exclusive additions only.
 assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
 assert not c.execute('''select 1 from closure_hold h left join address_state a using(sid,sec,loc,col,ptr) where a.sid is null or a.outcome!=h.original_outcome or hex(a.raw_hash)!=h.raw_hash''').fetchone()
 assert c.execute('select count(*) from document').fetchone()==(419,)
 assert c.execute('select count(*) from document_dataset').fetchone()==(1708,)
 assert c.execute('select sum(address_count-pending_3d) from document_dataset_scope').fetchone()==(5863636,)
 for stage, in c.execute("select distinct s.stage from document_dataset_scope d join source_snapshot s on s.sid=d.doc_sid where address_count>pending_3d"):
  doc,target,n=c.execute("select doc_sid,target_sid,address_count-pending_3d from document_dataset_scope d join source_snapshot s on s.sid=d.doc_sid where s.stage=? and address_count>pending_3d order by address_count,doc_sid,target_sid limit 1",(stage,)).fetchone()
  assert c.execute('select count(*) from linked_document_address where doc_sid=? and target_sid=?',(doc,target)).fetchone()==(n,)
print('Exact delta application and navigation readback passed',flush=True)
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
c.close()
v=dict(base_sha256=sha(base),delta_sha256=sha(delta),applied_sha256=sha(out),integrity_check='ok',foreign_key_violations=0,delta_tables_exact=True,base_rows_updated_or_deleted=0,closure_holds_unchanged=11,linked_view_readback='ok')
assert v['base_sha256']=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
(delta.parent/'applied_verification.json').write_text(json.dumps(v,indent=2)+'\n')
print(json.dumps(v,indent=2),flush=True)
