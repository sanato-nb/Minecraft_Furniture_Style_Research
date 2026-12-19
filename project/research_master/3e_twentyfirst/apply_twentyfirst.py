import sqlite3,sys,hashlib,json,csv,shutil
from pathlib import Path
base,out,e=map(Path,sys.argv[1:]);root=e.parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def js(p):return json.loads(p.read_text())
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def index(a,k):
 d={x[k]:x for x in a};assert len(d)==len(a);return d
assert sha(base)=='ad27044dcd000bd030dad92d77f35a6f36f15a52fdac64450a50a8eaf7eceba3'
r=js(root/'remote_readback.json'); files={x['id']:x for x in r['files']};hist={x['sid']:x for x in r['report_history']}
for k,v in files.items():assert blob(e/k)==v['sha']
v4=index(rows(e/'1308'),'texture_id');numbered=index(rows(e/'569'),'item_id');assert len(v4)==len(numbered)==150
r1=index(rows(e/'1168'),'item_id');r2=index(rows(e/'1171'),'item_id');soil=index([x for x in rows(e/'1030') if x['counted_in_nine']=='true'],'stage_item_id')
tree=[json.loads(x) for x in (e/'tree_9a717.jsonl').read_text().splitlines()];assert len(tree)==1210 and not r['tree']['truncated']
raw=b''.join((x['mode'].lstrip('0')+' '+x['path']).encode()+b'\0'+bytes.fromhex(x['sha']) for x in sorted(tree,key=lambda x:(x['path']+('/' if x['type']=='tree' else '')).encode()))
assert hashlib.sha1(b'tree '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['tree']['sha']=='9a7172896d4a28b405b990733d51b77dcb50930c'
tree=index(tree,'path');png13=index(rows(e/'1241'),'path')
assert not out.exists();shutil.copyfile(base,out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('attach ? as old',(str(base.resolve()),))
oldtables=[x[0] for x in c.execute("select name from old.sqlite_master where type='table' and name not like 'sqlite_%'")]
frows=c.execute("""select f.doc_sid,f.line_no,f.token,f.status,s.blob,r.excerpt from old.final_reference_status_twentieth f join source_snapshot s on s.sid=f.doc_sid join reference_review_seventeenth r using(doc_sid,line_no,token) where f.status like 'ADMIN_%' order by f.doc_sid,f.line_no,f.token""").fetchall();assert len(frows)==72
for d,h in {(x[0],x[4]) for x in frows}:assert blob(e/'docs'/str(d))==h
for h, in c.execute("select distinct a.git_blob from admin_target_nineteenth a join old.final_reference_status_twentieth f using(doc_sid,line_no,token) where f.status like 'ADMIN_%'"):assert blob(e/'previous_states'/h)==h
c.executescript("""
create table reference_review_twentyfirst(doc_sid integer references document(sid),line_no integer,token text,prior_status text,status text,classification text,reason text,primary key(doc_sid,line_no,token)) without rowid;
create table state_target_twentyfirst(doc_sid integer,line_no integer,token text,history_parent text,report_commit text,state_path text,state_blob text,state_sha256 text,state_revision text,item_count integer,scope text,primary key(doc_sid,line_no,token),foreign key(doc_sid,line_no,token) references reference_review_twentyfirst) without rowid;
create table state_item_crosswalk_twentyfirst(doc_sid integer,line_no integer,token text,item_id text,texture_id text,path text,sha256 text,v4_sid integer references source_snapshot(sid),numbered_sid integer references source_snapshot(sid),extra_source_sid integer references source_snapshot(sid),extra_check text,primary key(doc_sid,line_no,token,item_id),foreign key(doc_sid,line_no,token) references state_target_twentyfirst) without rowid;
create table citation_twentyfirst(doc_sid integer references document(sid),target_sid integer references source_snapshot(sid),line_no integer,token text,excerpt text,method text,target_blob text,target_sha256 text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table final_reference_status_twentyfirst(doc_sid integer references document(sid),line_no integer,token text,status text,reason text,review_round integer,primary key(doc_sid,line_no,token)) without rowid;
insert into final_reference_status_twentyfirst select * from old.final_reference_status_twentieth;
""")
# Rebuild existing registered citation corpus using same table family as 19.
keys=set()
for n in oldtables:
 if n=='citation' or n.startswith('citation_'):
  cols={x[1] for x in c.execute(f'pragma old.table_info("{n}")')}
  if {'doc_sid','target_sid','line_no','token'}<=cols:keys.update(c.execute(f'select doc_sid,target_sid,line_no,token from old."{n}"'))
old_keys=len(keys);old_pairs=len({x[:2] for x in keys});assert (old_keys,old_pairs)==(2250,2002)
direct={778:15,831:14,879:6,1017:6,1029:13,1066:5,1172:6,1243:3}
version={(52,7),(61,34),(625,7),(712,18),(754,9),(844,9),(1179,16),(1188,32),(2135,5)}
policy={(570,45),(776,52),(958,40),(1188,36),(1236,34),(1253,10),(1330,4),(1332,13),(1349,3),(1351,10)}
counts={}
for d,l,t,st,h,excerpt in frows:
 # Exact source line, not just quoted excerpt.
 line=(e/'docs'/str(d)).read_text().splitlines()[l-1];assert t in line,(d,l,t)
 if direct.get(d)==l:
  status='LINKED_HISTORICAL_STATE_ITEM_SCOPE';cl='direct_item_scope_evidence'
  reason='Pre-report parent STATE snapshot matched every item ID, texture ID, path and v4 SHA256 to the two fixed registered ledgers; scope/source identity only, not a new measurement.'
 elif st=='ADMIN_HISTORIC_SNAPSHOT':
  status=st;cl='historical_integrated_state';reason='Previously verified historical workflow/integration status and manifest; no separate item-level claim added.'
 elif (d,l) in version:
  status=st;cl='version_or_progress_status';reason='The referenced state establishes revision or completion status, not an independent source-item measurement.'
 elif (d,l) in policy:
  status=st;cl='policy_or_acceptance_contract';reason='Policy, gate or scope-of-work instruction rather than a direct source-item evidence assertion.'
 else:
  status=st;cl='handoff_or_write_navigation';reason='Procedure, update boundary, next-step or live-head navigation; no direct research-value assertion tied to this reference.'
 c.execute('insert into reference_review_twentyfirst values(?,?,?,?,?,?,?)',(d,l,t,st,status,cl,reason))
 c.execute('update final_reference_status_twentyfirst set status=?,reason=?,review_round=21 where (doc_sid,line_no,token)=(?,?,?)',(status,reason,d,l,t))
 counts[cl]=counts.get(cl,0)+1
 if direct.get(d)!=l:continue
 sf=files['pre_'+str(d)];hp=hist[d]['history'];assert len(hp)==1 and hp[0]['parent']==sf['ref'];x=js(e/sf['id']);items=index(x['items'],'item_id')
 assert len(items)==x['target_texture_paths'] and {q['texture_id'] for q in items.values()}=={q['texture_id'] for q in numbered.values() if q['work_id']==x['stage_id']}
 c.execute('insert into state_target_twentyfirst values(?,?,?,?,?,?,?,?,?,?,?)',(d,l,t,sf['ref'],hp[0]['sha'],sf['path'],sf['sha'],sha(e/sf['id']),x['current_revision'],len(items),'historical scope and exact identity; not original run session capture'))
 cites={569,1308}
 for item,q in items.items():
  a=v4[q['texture_id']];b=numbered[item];assert (q['source_path'],q['v4_sha256'])==(a['source_path'],a['sha256'])
  assert (q['texture_id'],q['source_path'],q['v4_sha256'])==(b['texture_id'],b['source_path'],b['v4_source_sha256'])
  extra=None;check='scope_path_sha256_match'
  if d==1029:
   z=soil[item];assert (q['source_path'],q['v4_sha256'])==(z['path'],z['legacy_v4_png_sha256']) and z['user_extracted_png_sha256_this_run']==q['v4_sha256'];extra=1030;check+=';R003 registered user-extracted digest match';cites.add(1030)
  if d==1172:
   a1=r1[item];a2=r2[item];assert a1['texture_id']==a2['texture_id']==q['texture_id'] and a1['source_path']==q['source_path'] and a1['verified_mirror_sha256']==q['v4_sha256'] and a1['github_mirror_blob_sha']==a2['source_git_blob_sha'];extra=1171;check+=';R001/R002 existing mirror blob match';cites.update([1168,1171])
  if d==1243:
   n=q['source_path'].split('/')[-1];z=png13[n];assert n+'.mcmeta' not in tree and tree[n]['sha']==z['blob_sha'] and z['vanilla_block_animation_mcmeta_found']=='false';extra=1241;check+=';exact Git tree PNG blob present, .mcmeta absent';cites.add(1241)
  c.execute('insert into state_item_crosswalk_twentyfirst values(?,?,?,?,?,?,?,?,?,?,?)',(d,l,t,item,q['texture_id'],q['source_path'],q['v4_sha256'],1308,569,extra,check))
 for i in sorted(cites):
  k=(d,i,l,t);p=e/str(i);assert blob(p)==c.execute('select blob from source_snapshot where sid=?',(i,)).fetchone()[0]
  if k not in keys:c.execute('insert into citation_twentyfirst values(?,?,?,?,?,?,?,?)',(d,i,l,t,excerpt,'historical_state_scope_identity_crosswalk',blob(p),sha(p)));keys.add(k)
c.commit()
assert counts['direct_item_scope_evidence']==8
assert c.execute('select count(*),count(distinct item_id) from state_item_crosswalk_twentyfirst').fetchone()==(111,71)
assert c.execute("select count(*) from final_reference_status_twentyfirst where status like 'LINKED_%' and status!='LINKED_MIRROR_EXAMPLE'").fetchone()==(445,)
assert c.execute('select count(*) from final_reference_status_twentyfirst').fetchone()==(532,)
assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
for t in oldtables:
 for a,b in [('main','old'),('old','main')]:assert not c.execute(f'select * from {a}."{t}" except select * from {b}."{t}" limit 1').fetchone(),t
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)] and not c.execute('pragma main.foreign_key_check').fetchall()
for t in ('reference_review_twentyfirst','state_target_twentyfirst','state_item_crosswalk_twentyfirst','citation_twentyfirst','final_reference_status_twentyfirst'):
 with (root/(t+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  it=c.execute('select * from '+t);w=csv.writer(f);w.writerow([x[0] for x in it.description]);w.writerows(it)
result=dict(previous_sha256=sha(base),output_sha256=sha(out),reviewed=72,classification=counts,positive_previous=437,positive_current=445,positive_denominator=532,positive_pct=445/532*100,positive_new=8,remaining=87,scope_item_comparisons=111,distinct_items=71,previous_citation_pairs=old_pairs,current_citation_pairs=len({x[:2] for x in keys}),previous_citation_occurrences=old_keys,current_citation_occurrences=len(keys),prior_tables_equal=len(oldtables),new_tables=5,old_doc_coverage='417/419',old_research_doc_coverage='417/417',closure_holds_preserved=11,integrity_check='ok',foreign_key_violations=0,status_counts=dict(c.execute('select status,count(*) from final_reference_status_twentyfirst group by status')))
c.close();(root/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2))
