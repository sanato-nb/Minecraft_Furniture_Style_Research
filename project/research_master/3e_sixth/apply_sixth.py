"""Apply the sixth additive delta to the exact verified fifth DB, leaving previous DB unchanged."""
import sqlite3,hashlib,shutil,json,sys
from pathlib import Path
base,delta,out=map(Path,sys.argv[1:4]);assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='87436f4505c5d4df8e8c8dfb99cb7e36536c50e3543cb5198657b2498e90def1'
assert sha(delta)=='02ff743314bbe5e8bdd08925ec7780900cba936a3a3f52a6cf1e4c85094057f3'
shutil.copyfile(base,out)
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on')
c.execute('attach ? as delta',(delta.resolve().as_uri()+'?immutable=1',))
assert c.execute('pragma delta.integrity_check').fetchall()==[('ok',)]
with c:
 for name,sql in c.execute("select name,sql from delta.sqlite_master where type='table' order by rowid").fetchall():
  c.execute(sql);c.execute('insert into main.'+name+' select * from delta.'+name)
  for a,b in [('main','delta'),('delta','main')]:
   assert not c.execute(f'select * from {a}.{name} except select * from {b}.{name}').fetchone()
 for name,sql in c.execute("select name,sql from delta.sqlite_master where type='view' order by rowid").fetchall():c.execute(sql)
 assert not c.execute("select 1 from source_sixth t left join source_registry s using(sid) where s.sid is null or t.path!=s.path or t.blob!=s.blob").fetchone()
 assert not c.execute("select 1 from summary_ledger_sixth t left join document_dataset_cumulative p on p.doc_sid=t.doc_sid and p.target_sid=t.summary_sid where p.doc_sid is null").fetchone()
 assert not c.execute("select 1 from summary_ledger_sixth t,json_each(t.ledger_sids) j left join source_sixth s on s.sid=j.value where s.sid is null").fetchone()
 assert not c.execute("select 1 from p1_version_row_sixth t left join source_sixth a on a.sid=t.previous_sid left join source_sixth b on b.sid=t.current_sid where a.sid is null or b.sid is null").fetchone()
 assert not c.execute("select 1 from claim_summary_sixth where expected!=actual").fetchone()
 assert not c.execute("select 1 from preserved_p1_row_sixth where different_cells!=0 or previous_hash!=current_projected_hash").fetchone()
 assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
 assert c.execute('select count(*) from held').fetchone()==(163773,)
 def count(q):return c.execute(q).fetchone()[0]
 stats=dict(summary_verified=count('select count(*) from claim_summary_sixth'),row_version_verified=count('select count(*) from preserved_p1_row_sixth'),prior_cell_comparisons=count('select sum(prior_columns) from p1_version_row_sixth'),different_cells=count('select sum(different_cells) from p1_version_row_sixth'),cumulative_pairs=count('select count(*) from document_dataset_cumulative'),cumulative_docs=count('select count(distinct doc_sid) from document_dataset_cumulative'),cumulative_targets=count('select count(distinct target_sid) from document_dataset_cumulative'))
print('Delta identity and exact rows; prior holds confirmed',stats,flush=True)
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
c.close()
assert sha(base)=='87436f4505c5d4df8e8c8dfb99cb7e36536c50e3543cb5198657b2498e90def1'
v=dict(prior_sha256=sha(base),delta_sha256=sha(delta),applied_sha256=sha(out),integrity_check='ok',foreign_key_violations=0,delta_tables_exact=True,prior_tables_preserved=True,original_rows_modified=0,closure_holds_preserved=11,held_3i_preserved=163773,**stats)
(delta.parent/'applied_verification.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v,indent=2),flush=True)
