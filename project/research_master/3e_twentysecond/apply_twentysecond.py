import csv,hashlib,json,sqlite3,sys,shutil,collections
from pathlib import Path
base,out,previous,e=map(Path,sys.argv[1:]);root=e.parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def js(p):return json.loads(p.read_text())
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def indexed(a,k):
 d={x[k]:x for x in a};assert len(d)==len(a);return d
assert sha(base)=='b766d5cef876c2f46b055fc369c28bc92f5a1acdefb02713e2a62af530832c1c'
for x in js(root/'remote_readback.json'):assert blob(e/str(x['sid']))==x['blob']
v4=indexed(rows(previous/'1308'),'texture_id'); numbered=indexed(rows(previous/'569'),'item_id');assert len(v4)==len(numbered)==150
assert not out.exists();shutil.copyfile(base,out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('attach ? as old',(str(base.resolve()),))
old_tables=[x[0] for x in c.execute("select name from old.sqlite_master where type='table' and name not like 'sqlite_%'")]
oldkeys=set()
for t in old_tables:
 if t=='citation' or t.startswith('citation_'):
  oldkeys.update(c.execute(f'select doc_sid,target_sid,line_no,token from old."{t}"'))
assert (len(oldkeys),len({x[:2] for x in oldkeys}))==(2270,2014)
c.executescript("""
create table integrated_item_crosswalk_twentysecond(ledger_sid integer references source_snapshot(sid),item_id text,stage text,texture_id text,path text,sha256 text,reference_state_blob text,reference_revision text,live_state_blob text,ref_complete text,live_complete text,evidence_status text,primary key(ledger_sid,item_id)) without rowid;
create table reference_review_twentysecond(doc_sid integer references document(sid),line_no integer,token text,prior_status text,status text,disposition text,reason text,primary key(doc_sid,line_no,token)) without rowid;
create table integrated_scope_link_twentysecond(doc_sid integer,line_no integer,token text,ledger_sid integer references source_snapshot(sid),stage_filter text,matched_items integer,claim_scope text,primary key(doc_sid,line_no,token),foreign key(doc_sid,line_no,token) references reference_review_twentysecond) without rowid;
create table citation_twentysecond(doc_sid integer references document(sid),target_sid integer references source_snapshot(sid),line_no integer,token text,excerpt text,method text,target_blob text,target_sha256 text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table final_reference_status_twentysecond(doc_sid integer references document(sid),line_no integer,token text,status text,reason text,review_round integer,primary key(doc_sid,line_no,token)) without rowid;
insert into final_reference_status_twentysecond select * from old.final_reference_status_twentyfirst;
""")
snapshots={};counts={}
def state(h):
 if h not in snapshots:
  p=previous/'previous_states'/h;assert blob(p)==h;snapshots[h]=js(p)
 return snapshots[h]
for sid,stage_sid,total in [(1252,1251,133),(1257,1256,150),(1263,1262,150),(1269,1268,150)]:
 a=indexed(rows(e/str(sid)),'item_id');assert len(a)==total
 m={x[2]:x for x in c.execute('select * from historical_stage_nineteenth where ledger_sid=?',(stage_sid,))}
 stage_counts=collections.Counter();refcnt=collections.Counter();livecnt=collections.Counter()
 for item,q in a.items():
  st=m[q['stage_id']];assert st[9]=='INCLUDED'
  h=q.get('stage_state_blob_sha') or q['integration_ref_state_blob_sha'];lh=q.get('latest_live_state_blob_sha',h);assert (h,lh)==(st[4],st[5])
  ss=state(h);s=indexed(ss['items'],'item_id')[item];live=indexed(state(lh)['items'],'item_id')[item]
  vv=v4[q['texture_id']];nn=numbered[item];expected=(q['texture_id'],vv['source_path'],vv['sha256'])
  for z in (s,live):assert (z['texture_id'],z['source_path'],z['v4_sha256'])==expected
  assert (nn['texture_id'],nn['source_path'],nn['v4_source_sha256'])==expected and q['v4_historical_sha256']==vv['sha256'] and q['user_supplied_asset_path']=='1.21.11/'+vv['source_path']
  assert q['stage_revision_at_integration']==st[3]==ss['current_revision']
  ev=q.get('stage_item_evidence_status',q.get('stage_item_evidence_status_at_integration_pin'));assert s['evidence_status']==ev
  rc=q.get('source_scope_complete_at_pinned_reference','not_recorded');lc=q.get('source_scope_complete_latest_live','not_recorded')
  if rc!='not_recorded':
   assert q['original_v4_measurement_blob_sha']==blob(previous/'1308') and q['original_v4_task_ledger_blob_sha']==blob(previous/'569')
   assert q['stage_item_last_verified_revision_at_integration_pin']==s['last_verified_revision']
   refcnt[q['stage_id']]+=rc=='true';livecnt[q['stage_id']]+=lc=='true'
  assert q['new_png_binary_measured_in_integration']=='no' and q['actual_ingame_verified']=='no'
  stage_counts[q['stage_id']]+=1
  c.execute('insert into integrated_item_crosswalk_twentysecond values(?,?,?,?,?,?,?,?,?,?,?,?)',(sid,item,q['stage_id'],q['texture_id'],vv['source_path'],vv['sha256'],h,st[3],lh,rc,lc,ev))
 for st,x in m.items():
  assert stage_counts[st]==(x[6] if x[9]=='INCLUDED' else 0)
  if sid!=1252:assert (refcnt[st],livecnt[st])==(x[7],x[8])
  if sid==1269:assert state(x[4])['stage_current_analysis_completed_count']==x[6]
 counts[sid]={'items':len(a),'ref_complete':sum(refcnt.values()) if sid!=1252 else None,'live_complete':sum(livecnt.values()) if sid!=1252 else None}
assert counts[1257]['ref_complete']==115 and counts[1257]['live_complete']==132 and counts[1263]['ref_complete']==132 and counts[1269]['ref_complete']==150
assert c.execute('select count(*),count(distinct item_id) from integrated_item_crosswalk_twentysecond').fetchone()==(583,150)
# Explicitly separate source-scope identity from state/version navigation or runtime claims.
direct={(1250,10):(1252,'ALL',133,'v39 fixed ten-stage 133-item scope and source snapshot identity, not claim-by-claim SHA/CRC/runtime verification'),(1255,32):(1257,'ALL',150,'v40 fixed 150-item scope; pinned 115 versus live 132 source completion recorded separately'),(1255,36):(1257,'1-1-02',17,'R015 pinned reference scope exactly 17 items; live R017 later completion not retroactively promoted'),(570,20):(1269,'ALL',150,'v42 fixed source-only 150/150 item scope; wood completion correction is historical state policy, not a new measurement')}
res=c.execute("select doc_sid,line_no,token,status,reason from old.final_reference_status_twentyfirst where status not like 'LINKED_%' order by doc_sid,line_no,token").fetchall();assert len(res)==87
keys=set(oldkeys)
for d,l,t,st,why in res:
 k=(d,l);new=st;disp='';note=''
 if k in direct:
  sid,stage,n,scope=direct[k];assert st=='ADMIN_HISTORIC_SNAPSHOT'
  new='LINKED_INTEGRATED_HISTORICAL_ITEM_SCOPE';disp='direct_integrated_scope'
  note=scope+'; exact item ID, path, digest and prior evidence status independently joined to historical state, v4 and numbered ledgers.'
 elif st.startswith('ADMIN_'):
  disp='administrative_nonmeasurement';note='Retain 21st-round reviewed administrative classification. No independent item-level source assertion for this reference.'
 elif st=='NEGATIVE_EVIDENCE':
  disp='documented_absence';note='Retain 20th-round exact pinned path absence; do not replace it with an unrelated file.'
 elif st=='HOLD_METADATA_EXACT':
  disp='unresolved_exact_source';note='Retain 20th-round unresolved original local metadata bytes, historical candidates have distinct file bytes.'
 else:
  assert st in ('NON_EVIDENCE_REFERENCE','PLAN_TO_ACTUAL_NAVIGATION');disp='planned_or_output_navigation';note='Retain prior reviewed plan/output designation; no unverified generated artifact asserted as evidence.'
 c.execute('insert into reference_review_twentysecond values(?,?,?,?,?,?,?)',(d,l,t,st,new,disp,note))
 c.execute('update final_reference_status_twentysecond set status=?,reason=?,review_round=22 where (doc_sid,line_no,token)=(?,?,?)',(new,note,d,l,t))
 if k not in direct:continue
 sid,stage,n,scope=direct[k]
 assert c.execute('select count(*) from integrated_item_crosswalk_twentysecond where ledger_sid=? and (?="ALL" or stage=?)',(sid,stage,stage)).fetchone()==(n,)
 excerpt=c.execute('select excerpt from reference_review_seventeenth where (doc_sid,line_no,token)=(?,?,?)',(d,l,t)).fetchone()[0]
 doc=previous/'docs'/str(d);assert blob(doc)==c.execute('select blob from source_snapshot where sid=?',(d,)).fetchone()[0] and t in doc.read_text().splitlines()[l-1]
 c.execute('insert into integrated_scope_link_twentysecond values(?,?,?,?,?,?,?)',(d,l,t,sid,stage,n,scope))
 for target,p in [(sid,e/str(sid)),(569,previous/'569'),(1308,previous/'1308')]:
  kk=(d,target,l,t);h=blob(p);assert h==c.execute('select blob from source_snapshot where sid=?',(target,)).fetchone()[0]
  if kk not in keys:c.execute('insert into citation_twentysecond values(?,?,?,?,?,?,?,?)',(d,target,l,t,excerpt,'historical_integrated_scope_identity_crosswalk',h,sha(p)));keys.add(kk)
c.commit()
final='final_reference_status_twentysecond'
assert c.execute('select count(*) from '+final).fetchone()==(532,)
for a,b in [(final,'reference_review_seventeenth'),('reference_review_seventeenth',final)]:
 assert not c.execute(f'select doc_sid,line_no,token from {a} except select doc_sid,line_no,token from {b} limit 1').fetchone()
pos=c.execute(f"select count(*) from {final} where status like 'LINKED_%' and status!='LINKED_MIRROR_EXAMPLE'").fetchone()[0];assert pos==449
docs={d:lines for d,lines in c.execute('select sid,line_count from document')};src={i:h for i,h in c.execute('select sid,blob from source_snapshot')}
assert len(docs)==419 and len(src)==2911
assert all(d in docs and i in src and 1<=l<=docs[d] and t for d,i,l,t in keys)
assert c.execute("select count(*) from document_review_sixteenth where final_status like 'LINKED_%'").fetchone()==(417,)
assert c.execute("select count(*) from document_review_sixteenth where final_status='NON_RESEARCH_ADMINISTRATIVE'").fetchone()==(2,)
assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
for t in old_tables:
 for a,b in [('main','old'),('old','main')]:assert not c.execute(f'select * from {a}."{t}" except select * from {b}."{t}" limit 1').fetchone(),t
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)] and not c.execute('pragma main.foreign_key_check').fetchall()
for t in ('integrated_item_crosswalk_twentysecond','reference_review_twentysecond','integrated_scope_link_twentysecond','citation_twentysecond',final):
 with (root/(t+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  it=c.execute('select * from '+t);w=csv.writer(f);w.writerow([x[0] for x in it.description]);w.writerows(it)
# Source-level delta for future 3-F sync; do not apply to 3-F or canonical DB.
with (root/'3F_resume_citation_delta.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['origin_table','doc_sid','target_sid','line_no','token','method','target_blob','target_sha256'])
 for t in ('citation_twentyfirst','citation_twentysecond'):
  for row in c.execute(f'select doc_sid,target_sid,line_no,token,method,target_blob,target_sha256 from {t}'):w.writerow([t,*row])
result=dict(previous_sha256=sha(base),output_sha256=sha(out),fixed_reference_denominator=532,previous_positive=445,current_positive=pos,new_positive=pos-445,positive_pct=pos/532*100,remaining=532-pos,reference_reviewed=87,all_reference_ids_preserved=True,integrated_counts=counts,item_comparisons=583,unique_items=150,historical_state_blobs_verified=len(snapshots),prior_citation_pairs=2014,current_citation_pairs=len({x[:2] for x in keys}),prior_citation_occurrences=2270,current_citation_occurrences=len(keys),citation_key_endpoints_and_lines_valid=len(keys),documents=419,linked_docs=417,research_docs=417,direct_citing_documents=len({x[0] for x in keys}),prior_tables_equal=len(old_tables),new_tables=5,closure_holds=11,integrity='ok',foreign_key_violations=0,status_counts=dict(c.execute('select status,count(*) from '+final+' group by status')))
c.close();(root/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,indent=2))
