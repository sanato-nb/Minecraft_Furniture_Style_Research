"""Add 14th crosswalk tables to a copy; retain all prior rows, schema and holds."""
import hashlib,json,shutil,sqlite3,sys
from pathlib import Path
old,delta,new=map(Path,sys.argv[1:4])
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
prior=sha(old)
assert prior=='cc4f488ff4412ac19a2f75f678996969746f9d1360d29b4677c3eb79a849481c'
assert not new.exists()
shutil.copyfile(old,new)
c=sqlite3.connect(new);c.execute('pragma foreign_keys=on')
def schema(alias):return dict(c.execute(f"select name,sql from {alias}.sqlite_master where name not like 'sqlite_%' order by name"))
before=schema('main')
c.execute('attach database ? as prev',(str(old),));c.execute('attach database ? as delta',(str(delta),))
counts={}
with c:
 for t in ['source_fourteenth','mod_crosswalk_fourteenth']:
  assert t not in before
  c.execute(schema('delta')[t])
  c.execute(f'insert into main.{t} select * from delta.{t}')
  counts[t]=c.execute(f'select count(*) from main.{t}').fetchone()[0]
  assert counts[t]==c.execute(f'select count(*) from delta.{t}').fetchone()[0]
  for a,b in [('main','delta'),('delta','main')]:assert not c.execute(f'select * from {a}.{t} except select * from {b}.{t} limit 1').fetchone()
after=schema('main')
assert len(after)==len(before)+2 and all(after[k]==v for k,v in before.items())
existing=c.execute("select name from prev.sqlite_master where type='table' and name not like 'sqlite_%'").fetchall()
for (t,) in existing:
 assert c.execute(f'select count(*) from main."{t}"').fetchone()==c.execute(f'select count(*) from prev."{t}"').fetchone()
 for a,b in [('main','prev'),('prev','main')]:assert not c.execute(f'select * from {a}."{t}" except select * from {b}."{t}" limit 1').fetchone()
assert c.execute('select count(*) from closure_hold').fetchone()[0]==11
assert not c.execute('select 1 from source_fourteenth t left join source_snapshot s on t.sid=s.sid where s.sid is null or s.path!=t.path or s.blob!=t.blob').fetchone()
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchall()
status=dict(c.execute('select status,count(*) from mod_crosswalk_fourteenth group by status'))
fields=sum(len(json.loads(x[0])) for x in c.execute('select compared_fields from mod_crosswalk_fourteenth'))
c.close();assert sha(old)==prior
receipt=dict(scope='cumulative linked SQLite only',full_base_present=False,prior_sha256=prior,delta_sha256=sha(delta),output_sha256=sha(new),prior_schema_objects_preserved=len(before),prior_tables_equal_both_ways=len(existing),new_tables=counts,new_tables_equal_delta=True,integrity_check='ok',foreign_key_violations=0,closure_holds_preserved=11,source_registry_mismatches=0,prior_input_unchanged=True,status=status,compared_field_occurrences=fields)
(new.parent/'applied_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
