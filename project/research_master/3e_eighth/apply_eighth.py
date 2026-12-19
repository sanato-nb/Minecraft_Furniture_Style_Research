"""Apply exact eighth delta to the pinned seventh integrated DB; append only."""
import sqlite3,hashlib,shutil,json,sys
from pathlib import Path
base,delta,out=map(Path,sys.argv[1:4]);assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='0d3d8fed7ce0a4f01ccd7f404499911d985d4418766aa2c63f9a3fe21df3ed6a'
assert sha(delta)=='ede359d5ec54c04ab607dbcafe334936331cac7bcfb315af10e22c507bc08e5b'
shutil.copyfile(base,out);c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on')
c.execute('attach ? as d',(delta.resolve().as_uri()+'?immutable=1',))
assert c.execute('pragma d.integrity_check').fetchall()==[('ok',)]
with c:
 for t,sql in c.execute("select name,sql from d.sqlite_master where type='table' order by rowid").fetchall():
  c.execute(sql);c.execute('insert into main.'+t+' select * from d.'+t)
  for a,b in [('main','d'),('d','main')]:assert not c.execute(f'select * from {a}.{t} except select * from {b}.{t}').fetchone()
 for t,sql in c.execute("select name,sql from d.sqlite_master where type='view' order by rowid").fetchall():c.execute(sql)
 assert not c.execute("select 1 from source_eighth t left join source_registry s using(sid) where s.sid is null or s.path!=t.path or s.blob!=t.blob").fetchone()
 for t,cols in [('c_face_eighth',['face_sid','b_element_sid','slot_sid','png_sid']),('c_binding_eighth',['binding_sid','model_sid']),('c_model_eighth',['model_sid']),('c_png_eighth',['png_sid']),('c_mcmeta_eighth',['mcmeta_sid']),('c_unbound_eighth',['model_sid'])]:
  for col in cols:assert not c.execute(f'select 1 from {t} t left join source_eighth s on s.sid=t.{col} where t.{col}!=0 and s.sid is null').fetchone()
 assert not c.execute("select 1 from verified_c_face_eighth where b_raw_hash!=c_projection_hash or differences!='[]'").fetchone()
 assert not c.execute("select 1 from verified_c_binding_eighth where expected!=actual or differences!='[]'").fetchone()
 assert not c.execute("select 1 from verified_c_model_eighth where expected_counts!=actual_counts or differences!='[]'").fetchone()
 assert not c.execute("select 1 from verified_c_p1_provenance_eighth where prior_hash!=current_hash or differences!='[]'").fetchone()
 assert not c.execute("select 1 from verified_c_unbound_eighth where expected_faces!=actual_faces or differences!='[]'").fetchone()
 # Exact linkage to previously verified B evidence row; no new B claims.
 assert not c.execute("select 1 from c_face_eighth f left join b_element_seventh e on e.cumulative_sid=f.b_element_sid and e.cumulative_loc=f.b_element_loc and e.source_path=f.source_path and e.element_index=f.element_index where e.source_path is null or e.status!='verified'").fetchone()
 assert not c.execute("select 1 from c_model_eighth m left join b_model_seventh b using(source_path) where b.source_path is null or b.status!='verified'").fetchone()
 assert c.execute("select count(*) from c_face_eighth where status='verified_unbound_preserved'").fetchone()==(1500,)
 assert c.execute("select count(*) from c_scope_eighth where status='excluded_E_preserved'").fetchone()==(86,)
 assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
 assert c.execute('select count(*) from held').fetchone()==(163773,)
 assert c.execute('select count(*) from document_dataset_cumulative').fetchone()==(1869,)
 assert c.execute('select count(distinct doc_sid),count(distinct target_sid) from document_dataset_cumulative').fetchone()==(347,1459)
 stats={t:c.execute('select status,count(*) from '+t+' group by status').fetchall() for t in ['c_face_eighth','c_binding_eighth','c_model_eighth','c_scope_eighth','c_png_eighth','c_mcmeta_eighth','c_unbound_eighth','c_p1_provenance_eighth']}
 print(stats,flush=True)
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
c.close();assert sha(base)=='0d3d8fed7ce0a4f01ccd7f404499911d985d4418766aa2c63f9a3fe21df3ed6a'
v=dict(prior_sha256=sha(base),delta_sha256=sha(delta),applied_sha256=sha(out),integrity_check='ok',foreign_key_violations=0,delta_tables_exact=True,prior_tables_preserved=True,original_rows_modified=0,closure_holds_preserved=11,held_3i_preserved=163773,**stats)
(delta.parent/'applied_verification.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v,indent=2),flush=True)
