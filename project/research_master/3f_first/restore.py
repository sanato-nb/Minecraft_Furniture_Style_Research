import sqlite3,hashlib,json,shutil,pathlib,sys
p=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
sha=lambda f:hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
names='Sixteenth Seventeenth Eighteenth Nineteenth Twentieth Twentyfirst Twentysecond Twentythird Twentyfourth Twentyfifth Twentysixth Twentyseventh Twentyeighth Twentyninth Thirtieth Thirtyfirst Thirtysecond'.split()
assert sha(p/'15.sqlite')=='56e69513eb7d9d8cd4d05861789a6f0adaca8668ce500861179acd24e6c97ced'
assert not out.exists();shutil.copyfile(p/'15.sqlite',out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-180000')
key='sid,sec,loc,col,ptr';eq='sid=? and sec=? and loc=? and col=? and ptr=?'
pending="outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')"
receipts=[]
for i,name in enumerate(names,16):
 d=p/'deltas'/f'MC_3D_Residual_{name}_Checkpoint'; v=json.loads((d/'verification.json').read_text()); f=next(d.glob('*.sqlite'))
 assert sha(f)==v['delta_sha256']
 c.execute('attach ? as d',(str(f.resolve()),))
 assert c.execute('pragma d.integrity_check').fetchone()==('ok',)
 new=c.execute('select * from d.new_review').fetchall()
 assert len(new)==v['new_confirmed']
 q=set(c.execute(f'select {key} from d.queue'));r=set(c.execute(f'select {key} from d.remaining'));n={x[:5] for x in new}
 assert not r&n and r|n==q and len(r)==v['remaining']
 assert q==set(c.execute(f'select {key} from address_state where {pending}'))
 checked=c.execute(f"""select n.raw,n.field,n.contract,a.raw_hash,a.field,a.contract,a.outcome,b.raw_hash,b.outcome
 from d.new_review n join address_state a using({key}) join address_state b on (b.sid,b.sec,b.loc,b.col,b.ptr)=(n.rs,n.re,n.rl,n.rc,n.rp)""").fetchall()
 assert len(checked)==len(new)
 for raw,field,contract,h,af,ac,ao,bh,bo in checked:
  assert hashlib.sha256(raw.encode()).digest()==h==bh and field==af and contract==ac and ao in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope'),(i,field,ao)
 with c:
  if i==24: c.execute(c.execute("select sql from d.sqlite_master where name='new_review'").fetchone()[0].replace('CREATE TABLE new_review','CREATE TABLE literal_3d_review'))
  lit=[];other=[]
  for x in new:
   if i>=24 and c.execute('select rs,re,rl,rc,rp from literal where '+eq,x[:5]).fetchone():
    assert c.execute('select rs,re,rl,rc,rp from literal where '+eq,x[:5]).fetchone()==x[5:10];lit.append(x)
   else:other.append(x)
  if i>=24: c.executemany('insert into literal_3d_review values('+','.join('?'*18)+')',lit)
  c.executemany('insert into residual_3d_decision values('+','.join('?'*18)+')',other)
  assert c.executemany('update address_state set outcome=? where '+eq,[(x[10],*x[:5]) for x in new]).rowcount==len(new)
  assert r==set(c.execute(f'select {key} from address_state where {pending}'))
  rr=c.execute(f'select n.sid,n.sec,n.loc,n.col,n.ptr,n.rs,n.re,n.rl,n.rc,n.rp,n.outcome,a.rep_sid,a.rep_sec,a.rep_loc,a.rep_col,a.rep_ptr,a.outcome from d.new_review n join address_representative a using({key})').fetchall()
  assert len(rr)==len(new) and all(x[5:11]==x[11:17] for x in rr)
 c.execute('detach d')
 receipts.append(dict(round=i,new=len(new),remaining=len(r),literal=len(lit),delta_sha256=sha(f),archive_base=v['base_sha256'],archive_result=v['applied_db_sha256']))
 print(i,len(new),len(r),flush=True)
(out.parent/'replay_receipts.json').write_text(json.dumps(receipts,indent=2))
assert c.execute('pragma integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma foreign_key_check').fetchone()
print('full integrity passed',flush=True)
c.close()
