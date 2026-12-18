import sqlite3, pathlib, hashlib, json, sys, tempfile
base=pathlib.Path(sys.argv[1]); output=pathlib.Path(sys.argv[2])
sha=hashlib.file_digest(base.open('rb'),'sha256').hexdigest()
assert sha=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
with tempfile.TemporaryDirectory(dir='/tmp') as td:
 c=sqlite3.connect(td+'/audit.sqlite',uri=True)
 c.execute('attach ? as b',(base.resolve().as_uri()+'?mode=ro&immutable=1',))
 c.execute('pragma journal_mode=off');c.execute('pragma synchronous=off')
 c.execute('pragma cache_size=-100000')
 c.execute('''create table m(sid int,sec text,loc text,col int,ptr text,rs int,re text,rl text,rc int,rp text,primary key(sid,sec,loc,col,ptr)) without rowid''')
 c.execute('''insert into m select sid,sec,loc,col,ptr,rep_sid,rep_sec,rep_loc,rep_col,rep_ptr from b.address_representative''')
 c.commit()
 print('Representative mapping materialized',flush=True)
 def scalar(sql):return c.execute(sql).fetchone()[0]
 v={'base_sha256':sha,'population':scalar('select count(*) from m'),'carried_logical_relationships':2366881}
 c.execute('''create table roots(rs int,re text,rl text,rc int,rp text,n int,primary key(rs,re,rl,rc,rp)) without rowid''')
 c.execute('insert into roots select rs,re,rl,rc,rp,count(*) from m group by rs,re,rl,rc,rp')
 c.commit()
 v['distinct_direct_representatives']=scalar('select count(*) from roots')
 print('Direct representatives',v['distinct_direct_representatives'],flush=True)
 v['missing_representative_addresses']=scalar('select count(*) from roots r left join m t on (t.sid,t.sec,t.loc,t.col,t.ptr)=(r.rs,r.re,r.rl,r.rc,r.rp) where t.sid is null')
 v['nonself_representative_addresses']=scalar('select count(*) from roots r join m t on (t.sid,t.sec,t.loc,t.col,t.ptr)=(r.rs,r.re,r.rl,r.rc,r.rp) where (t.sid,t.sec,t.loc,t.col,t.ptr)!=(t.rs,t.re,t.rl,t.rc,t.rp)')
 v['nonself_representative_affected_addresses']=scalar('select coalesce(sum(r.n),0) from roots r join m t on (t.sid,t.sec,t.loc,t.col,t.ptr)=(r.rs,r.re,r.rl,r.rc,r.rp) where (t.sid,t.sec,t.loc,t.col,t.ptr)!=(t.rs,t.re,t.rl,t.rc,t.rp)')
 v['self_mapped_addresses']=scalar('select count(*) from m where (sid,sec,loc,col,ptr)=(rs,re,rl,rc,rp)')
 v['held_3i']=scalar('select count(*) from b.held')
 v['held_3i_overlap']=scalar('select count(*) from b.held join m using(sid,sec,loc,col,ptr)')
 v['pending_3d']=scalar("select count(*) from b.address_state where outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')")
 v['outcome_counts']=dict(c.execute('select outcome,count(*) from b.address_state group by outcome'))
 v['nonself_examples']=[list(x) for x in c.execute('select r.*,t.rs,t.re,t.rl,t.rc,t.rp from roots r join m t on (t.sid,t.sec,t.loc,t.col,t.ptr)=(r.rs,r.re,r.rl,r.rc,r.rp) where (t.sid,t.sec,t.loc,t.col,t.ptr)!=(t.rs,t.re,t.rl,t.rc,t.rp) limit 20')]
 # Only report a terminal root count when the mapping is closed and idempotent.
 v['terminal_root_count']=v['distinct_direct_representatives'] if v['missing_representative_addresses']==v['nonself_representative_addresses']==0 else None
 v['direct_count_delta_from_carried']=v['distinct_direct_representatives']-v['carried_logical_relationships']
 assert v['population']==3651774 and v['pending_3d']==11 and v['held_3i']==163773 and not v['held_3i_overlap']
 output.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(v,ensure_ascii=False,indent=2),flush=True)
