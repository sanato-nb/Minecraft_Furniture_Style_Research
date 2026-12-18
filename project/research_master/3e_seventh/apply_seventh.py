"""Apply seventh delta to the byte-pinned sixth integrated DB; no original updates."""
import sqlite3,hashlib,shutil,json,sys
from pathlib import Path
base,delta,out=map(Path,sys.argv[1:4]);assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='02337337522ed81c9ed3f4d8b1b6486bf3528e7f0f300421f6b4ed7a58a7fe06'
assert sha(delta)=='b3a0f0a2c9749ab02f4dde28003072e11611752a79cc2c6c40e5146d9dbf86a4'
shutil.copyfile(base,out)
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on')
c.execute('attach ? as d',(delta.resolve().as_uri()+'?immutable=1',))
assert c.execute('pragma d.integrity_check').fetchall()==[('ok',)]
with c:
 for t,sql in c.execute("select name,sql from d.sqlite_master where type='table' order by rowid").fetchall():
  c.execute(sql);c.execute('insert into main.'+t+' select * from d.'+t)
  for a,b in [('main','d'),('d','main')]:assert not c.execute(f'select * from {a}.{t} except select * from {b}.{t}').fetchone()
 for t,sql in c.execute("select name,sql from d.sqlite_master where type='view' order by rowid").fetchall():c.execute(sql)
 assert not c.execute("select 1 from source_seventh t left join source_registry s using(sid) where s.sid is null or t.path!=s.path or t.blob!=s.blob").fetchone()
 assert not c.execute("select 1 from summary_review_seventh t left join document_dataset_cumulative p on p.doc_sid=t.doc_sid and p.target_sid=t.summary_sid where p.doc_sid is null").fetchone()
 assert not c.execute("select 1 from summary_review_seventh t,json_each(t.ledger_sids) j left join source_seventh s on s.sid=j.value where s.sid is null").fetchone()
 for table,cols in [('b_model_seventh',['model_sid']),('b_element_seventh',['entry_sid','cumulative_sid']),('p1_review_version_seventh',['previous_sid','current_sid'])]:
  for col in cols:assert not c.execute(f'select 1 from {table} t left join source_seventh s on s.sid=t.{col} where s.sid is null').fetchone()
 for table in ['b_model_seventh','b_element_seventh']:
  assert not c.execute(f"select 1 from verified_{table} where prior_hash!=cumulative_projection_hash or field_differences!='[]'").fetchone()
 assert not c.execute("select 1 from verified_b_model_seventh where aggregate_differences!='[]'").fetchone()
 assert not c.execute("select 1 from verified_p1_review_version_seventh where different_cells!=0 or previous_hash!=current_projection_hash").fetchone()
 assert not c.execute("select 1 from verified_summary_review_seventh where expected!=actual").fetchone()
 assert not c.execute("select 1 from verified_b_provider_seventh where expected_counts!=actual_counts or differences!='[]'").fetchone()
 assert not c.execute("select 1 from verified_b_scope_seventh where differences!='[]'").fetchone()
 assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
 assert c.execute('select count(*) from held').fetchone()==(163773,)
 stats={t:c.execute('select status,count(*) from '+t+' group by status').fetchall() for t in ['b_model_seventh','b_element_seventh','b_provider_seventh','b_scope_seventh','p1_review_version_seventh','summary_review_seventh']}
 print(stats,flush=True)
 assert c.execute('select count(*) from document_dataset_cumulative').fetchone()==(1869,)
 assert c.execute('select count(distinct doc_sid), count(distinct target_sid) from document_dataset_cumulative').fetchone()==(347,1459)
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
c.close();assert sha(base)=='02337337522ed81c9ed3f4d8b1b6486bf3528e7f0f300421f6b4ed7a58a7fe06'
v=dict(prior_sha256=sha(base),delta_sha256=sha(delta),applied_sha256=sha(out),integrity_check='ok',foreign_key_violations=0,delta_tables_exact=True,prior_tables_preserved=True,original_rows_modified=0,closure_holds_preserved=11,held_3i_preserved=163773,**stats)
(delta.parent/'applied_verification.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v,indent=2),flush=True)
