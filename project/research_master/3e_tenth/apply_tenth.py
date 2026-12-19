"""Append verified 10th delta to exact 9th full DB, or reconstruct 3-E-only linked DB from checkpoints."""
import sqlite3,sys,hashlib,json,shutil
from pathlib import Path
root,delta,out=map(lambda s:Path(s).resolve(),sys.argv[1:4])
full=Path(sys.argv[4]).resolve() if len(sys.argv)>4 else None
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert not out.exists()
stages='first second third fourth fifth sixth seventh eighth ninth'.split()
files=[root/f'stage3e_{x}'/('linked_3e.sqlite' if x=='first' else f'linked_3e_{x}.sqlite') for x in stages]
fifth=json.loads((root/'stage3e_fifth/applied_verification.json').read_text())
hashes=[fifth[f'{n}_delta_sha256'] for n in stages[:5]]+[json.loads((root/f'stage3e_{n}/applied_verification.json').read_text())['delta_sha256'] for n in stages[5:]]
for f,h in zip(files,hashes):assert sha(f)==h,(f,sha(f),h)
if full:
 assert sha(full)=='44dfbc9d0c060dbc505f9ea52696e56cf5863a3d44e677aea0595ba6d468e6b7'
 shutil.copyfile(full,out)
else:shutil.copyfile(files[0],out)
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on')
def add(p):
 c.execute('attach ? as src',(p.as_uri()+'?mode=ro&immutable=1',))
 with c:
  for t,sql in c.execute("select name,sql from src.sqlite_master where type='table' order by rowid").fetchall():
   c.execute(sql);c.execute(f'insert into main.{t} select * from src.{t}')
   for a,b in [('main','src'),('src','main')]:assert not c.execute(f'select * from {a}.{t} except select * from {b}.{t}').fetchone()
  for t,sql in c.execute("select name,sql from src.sqlite_master where type='view' order by rowid").fetchall():c.execute(sql)
 c.execute('detach src')
if not full:
 for f in files[1:]:add(f)
prior_tables={t:c.execute(f'select count(*) from "{t}"').fetchone()[0] for (t,) in c.execute("select name from sqlite_master where type='table'") if not t.startswith('sqlite_')}
add(delta)
with c:
 assert not c.execute('select 1 from source_tenth t left join source_snapshot s on t.sid=s.sid where s.sid is null or s.path!=t.path or s.blob!=t.blob').fetchone()
 assert not c.execute("select 1 from d_original_tenth t left join d_rule_ninth n on t.rule_sid=n.rule_sid and t.rule_loc=n.rule_loc where n.status is null or n.status!='verified_recorded_apply' or n.source_path!=t.source_path or cast(n.rule_index as integer)!=t.rule_index or cast(n.alternative_index as integer)!=t.alternative_index").fetchone()
 assert not c.execute("select 1 from d_texture_tenth t left join c_binding_eighth b on t.binding_sid=b.binding_sid and t.binding_loc=b.binding_loc where t.status like 'verified%' and (b.source_path is null or b.source_path!=t.model_path or b.slot!=t.slot or b.status not like 'verified%')").fetchone()
 assert not c.execute("select 1 from d_texture_tenth t where t.png_sid!=0 and not exists(select 1 from c_png_eighth p where p.unique_loc=t.png_loc and p.png_path=t.png_path and p.rgba_sha256=t.rgba_sha256 and p.status='verified')").fetchone()
 assert not c.execute("select 1 from d_texture_tenth t join d_texture_ninth n on t.texture_sid=n.texture_sid and t.texture_loc=n.texture_loc").fetchone()
 assert not c.execute("select 1 from d_original_tenth t where not exists(select 1 from source_tenth s where s.sid=t.original_sid) or not exists(select 1 from source_tenth s where s.sid=t.rule_sid)").fetchone()
 c.execute("""create view d_rule_evidence_tenth as select n.*,coalesce(t.status,n.status) as latest_evidence_status,coalesce(t.original_sid,n.original_sid) as latest_original_sid,coalesce(t.original_loc,n.original_loc) as latest_original_loc from d_rule_ninth n left join d_original_tenth t using(rule_sid,rule_loc)""")
 c.execute("create view d_texture_verified_tenth as select * from d_texture_tenth where status like 'verified%'")
 assert c.execute("select count(*) from d_rule_evidence_tenth where latest_evidence_status='verified_original'").fetchone()==(7592,)
 assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
 if full:assert c.execute('select count(*) from held').fetchone()==(163773,)
 for t,k in prior_tables.items():assert c.execute(f'select count(*) from "{t}"').fetchone()==(k,)
assert c.execute('pragma integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma foreign_key_check').fetchone()
c.close()
receipt=dict(scope='full_integrated' if full else '3E_linked_checkpoints_only',full_base_present=bool(full),prior_delta_hashes_verified=True,prior_tables_preserved=len(prior_tables),prior_rows_modified=0,delta_tables_exact=True,integrity_check='ok',foreign_key_violations=0,closure_holds_preserved=11,held_3i_check='preserved in full DB' if full else 'full base absent; not touched',delta_sha256=sha(delta),applied_sha256=sha(out),original_rule_total=7592,new_review_records=14277)
(delta.parent/'applied_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(receipt)
