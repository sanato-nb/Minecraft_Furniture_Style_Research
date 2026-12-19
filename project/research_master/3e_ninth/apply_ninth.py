"""Restore only if prior integrated DB is absent; verify pinned checkpoint bytes and append ninth."""
import sqlite3,hashlib,shutil,json,sys,re
from pathlib import Path
root,delta,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
base=root/'integrated_thirtysecond.sqlite'
assert sha(base)=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
stages='first second third fourth fifth sixth seventh eighth'.split()
files=[root/f'stage3e_{n}'/('linked_3e.sqlite' if n=='first' else f'linked_3e_{n}.sqlite') for n in stages]
fifth=json.loads((root/'stage3e_fifth/applied_verification.json').read_text())
hashes=[fifth[f'{n}_delta_sha256'] for n in stages[:5]]+[json.loads((root/f'stage3e_{n}/applied_verification.json').read_text())['delta_sha256'] for n in stages[5:]]
for f,h in zip(files,hashes):assert sha(f)==h,f
shutil.copyfile(base,out)
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on')
def attach(f,alias):
 c.execute('attach ? as '+alias,(f.as_uri()+'?mode=ro&immutable=1',))
def add(alias):
 for name,sql in c.execute("select name,sql from "+alias+".sqlite_master where type='table' order by rowid").fetchall():
  c.execute(sql);c.execute('insert into main.'+name+' select * from '+alias+'.'+name)
  for a,b in [('main',alias),(alias,'main')]:assert not c.execute(f'select * from {a}.{name} except select * from {b}.{name}').fetchone()
 for name,sql in c.execute("select name,sql from "+alias+".sqlite_master where type='view' order by rowid").fetchall():c.execute(sql)
for a,f in zip('pqdfg',files[:5]):attach(f,a)
with c:
 for a in 'pqdfg':add(a)
 # Reuse prior view definitions, not the historical expensive value rechecks.
 for line in (root/'stage3e_fifth/apply_fifth.py').read_text().splitlines():
  if line.strip().startswith('c.execute(') and 'create view' in line:exec(line.strip())
for a in 'pqdfg':c.execute('detach '+a)
c.close()
print('Fifth restored',sha(out),flush=True)
assert sha(out)==fifth['applied_sha256']
for n,f in zip(stages[5:],files[5:]):
 c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on');attach(f,'d')
 with c:add('d')
 c.close();h=sha(out); print(n,'restored',h,flush=True)
 assert h==json.loads((root/f'stage3e_{n}/applied_verification.json').read_text())['applied_sha256']
prior=sha(out)
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on');attach(delta,'d')
assert c.execute('pragma d.integrity_check').fetchall()==[('ok',)]
with c:
 add('d')
 assert not c.execute('select 1 from source_ninth t left join source_registry s on t.sid=s.sid where s.sid is null or s.path!=t.path or s.blob!=t.blob').fetchone()
 for t,cols in [('d_rule_ninth',['rule_sid','original_sid']),('d_state_ninth',['state_sid','rule_sid']),('d_link_ninth',['link_sid','state_sid','model_sid']),('d_model_ninth',['model_sid']),('d_texture_ninth',['texture_sid','binding_sid','png_sid'])]:
  for col in cols:assert not c.execute(f'select 1 from {t} t left join source_ninth s on t.{col}=s.sid where t.{col}!=0 and s.sid is null').fetchone()
 assert not c.execute("select 1 from d_link_ninth l left join d_state_ninth s on s.state_sid=l.state_sid and s.state_loc=l.state_loc and s.state_id=l.state_id left join d_model_ninth m on m.model_sid=l.model_sid and m.model_loc=l.model_loc and m.model_path=l.model_path where l.status!='deferred' and (s.state_id is null or m.model_path is null or s.status='deferred' or m.status='deferred')").fetchone()
 assert not c.execute("select 1 from d_model_ninth m left join c_scope_eighth s on s.scope_loc=m.c_scope_loc and s.source_path=m.model_path left join b_scope_seventh b on b.scope_loc=m.b_scope_loc and b.source_path=m.model_path where m.status!='deferred' and (s.source_path is null or b.source_path is null)").fetchone()
 assert not c.execute("select 1 from d_texture_ninth t left join c_binding_eighth b on b.binding_sid=t.binding_sid and b.binding_loc=t.binding_loc and b.source_path=t.model_path and b.slot=t.slot where t.status!='deferred' and b.source_path is null").fetchone()
 assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
 assert c.execute('select count(*) from held').fetchone()==(163773,)
 assert c.execute('select count(*),count(distinct doc_sid),count(distinct target_sid) from document_dataset_cumulative').fetchone()==(1869,347,1459)
 for t in ['d_rule','d_state','d_link','d_model','d_texture']:
  c.execute(f"create view {t}_verified_ninth as select * from {t}_ninth where status like 'verified%'")
print('Ninth applied; checking database',flush=True)
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
c.close()
v=dict(prior_sha256=prior,delta_sha256=sha(delta),applied_sha256=sha(out),integrity_check='ok',foreign_key_violations=0,prior_delta_hashes_verified=True,exact_prior_db_restored=True,delta_tables_exact=True,original_rows_modified=0,closure_holds_preserved=11,held_3i_preserved=163773)
(delta.parent/'applied_verification.json').write_text(json.dumps(v,indent=2)+'\n');print(v,flush=True)
