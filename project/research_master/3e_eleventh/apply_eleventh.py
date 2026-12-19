"""Apply additive 3-E eleventh linked tables. Never modify the input database."""
import hashlib, json, shutil, sqlite3, sys
from pathlib import Path
old,delta,new=map(lambda p:Path(p).resolve(),sys.argv[1:4])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
oldsha=sha(old)
assert oldsha=='9f4bf8798aecd0cdc965cb2ebfdf7337d36069dcc3b718c824465348f8b38f00'
assert not new.exists()
shutil.copyfile(old,new)
db=sqlite3.connect(new)
db.execute('pragma foreign_keys=on')
def schemas(prefix='main'):
 return dict(db.execute(f"select name,sql from {prefix}.sqlite_master where name not like 'sqlite_%' order by name"))
before=schemas()
db.execute('attach database ? as addition',(str(delta),))
newtables=dict(db.execute("select name,sql from addition.sqlite_master where type='table' and name not like 'sqlite_%' order by name"))
assert newtables and not set(newtables)&set(before)
counts={}
with db:
 for t,s in newtables.items():
  assert t.endswith('_eleventh')
  db.execute(s)
  db.execute(f'insert into main.{t} select * from addition.{t}')
  counts[t]=db.execute(f'select count(*) from main.{t}').fetchone()[0]
  assert counts[t]==db.execute(f'select count(*) from addition.{t}').fetchone()[0]
  for x,y in [('main','addition'),('addition','main')]:
   assert db.execute(f'select * from {x}.{t} except select * from {y}.{t} limit 1').fetchone() is None
db.execute('detach database addition')
after=schemas()
assert len(after)==len(before)+len(newtables) and all(after[k]==v for k,v in before.items())
integrity=db.execute('pragma integrity_check').fetchall()
foreign=db.execute('pragma foreign_key_check').fetchall()
assert integrity==[('ok',)] and not foreign
closure=db.execute('select count(*) from closure_hold').fetchone()[0]
assert closure==11
assert not db.execute('select 1 from source_eleventh t left join source_snapshot s on t.sid=s.sid where s.sid is null or s.path!=t.path or s.blob!=t.blob').fetchone()
db.close()
assert sha(old)==oldsha
receipt={'scope':'cumulative linked SQLite only','full_base_present':False,'prior_sha256':oldsha,'delta_sha256':sha(delta),'output_sha256':sha(new),'preexisting_schema_objects_preserved':len(before),'new_tables':counts,'new_tables_equal_delta':True,'existing_tables_mutated':0,'integrity_check':'ok','foreign_key_check_violations':0,'prior_input_unchanged':True,'closure_holds_preserved':closure,'source_registry_mismatches':0}
(new.parent/'applied_verification.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
