"""3-E document coverage closure audit. No new game asset extraction, runtime or image analysis."""
from pathlib import Path
import csv,sqlite3,hashlib,json,collections,sys,shutil,re
base,root,out=map(Path,sys.argv[1:4])
out.mkdir(exist_ok=True)
ref='176f7f34de2336eb7984c4734e97b6eb156c19f4'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def dump(x):return json.dumps(x,ensure_ascii=False,sort_keys=True)
prior_hash=sha(base)
assert prior_hash=='410ae37ce75619070daf46ac028ad997c36dfc9e8df32b909508f7bfb9f98526'
c=sqlite3.connect(base)
reg={s:(p,b,st,f) for s,p,b,st,f in c.execute('select sid,path,blob,stage,format from source_snapshot')}
tree_meta=json.loads((root/'research_tree_metadata.json').read_text());assert tree_meta['root_sha']==ref and not tree_meta['truncated']
tree={'research/'+p:(b,z) for p,b,z in map(json.loads,(root/'research_tree.jsonl').read_text().splitlines())}
assert len(tree)==len(reg)==2911 and {p:b for p,b,_,_ in reg.values()}=={p:b for p,(b,_) in tree.items()}
docs={s:(h,n) for s,h,n in c.execute('select sid,sha256,line_count from document')}; assert len(docs)==419
lines={};size={}
for s,(h,n) in docs.items():
 b=(root/'document_cache'/str(s)).read_bytes()
 assert hashlib.sha256(b).hexdigest()==h and blob(b)==reg[s][1] and len(b)==tree[reg[s][0]][1],s
 lines[s]=b.decode('utf-8-sig',errors='strict').splitlines();size[s]=len(b)
 assert len(lines[s])==n,s
src_audit={};hashes=collections.defaultdict(set)
for (t,) in c.execute("select name from sqlite_master where type='table'"):
 cols={x[1] for x in c.execute(f'pragma table_info("{t}")')}
 if not {'sid','path','blob','sha256'}.issubset(cols):continue
 rr=c.execute(f'select sid,path,blob,sha256 from "{t}"').fetchall()
 for s,p,b,h in rr:
  assert reg[int(s)][:2]==(p,b), (t,s,p)
  assert re.fullmatch(r'[0-9a-f]{64}',h)
  hashes[int(s)].add(h)
  if int(s) in docs:assert docs[int(s)][0]==h
 src_audit[t]=len(rr)
assert all(len(v)==1 for v in hashes.values())
tables=['citation','citation_second','citation_third','citation_fourth','citation_fifteenth']
refs=['doc_reference_second','doc_reference_third','doc_reference_fourth']
rows_by_doc=collections.Counter();refstats={};direct=set();pairs=set();occurrences=set()
for t in tables+refs:
 rows=c.execute(f'select doc_sid,target_sid,line_no,token,excerpt from {t}').fetchall()
 for s,z,n,tok,ex in rows:
  assert s in docs and z in reg and 1<=n<=len(lines[s]),(t,s,z,n)
  l=lines[s][n-1];assert tok in l and ex.strip() in l.strip(),(t,s,n,tok)
  rows_by_doc[s]+=1
  if t in tables:
   assert (s,z,n,tok) not in occurrences
   occurrences.add((s,z,n,tok));direct.add(s);pairs.add((s,z))
 refstats[t]=len(rows)
assert len(direct)==354 and len(pairs)==1897
# Independently replay 15th outputs from existing prior source inputs, comparing each row against the actual cumulative copy.
c.execute('attach database ? as replay',(str(root/'replay/linked_3e_fifteenth.sqlite'),))
replay_tables=['source_fifteenth','doc_claim_fifteenth','citation_fifteenth','remaining_review_fifteenth']
for t in replay_tables:
 for a,b in [('main','replay'),('replay','main')]:assert not c.execute(f'select * from {a}.{t} except select * from {b}.{t} limit 1').fetchone(),t
c.execute('detach database replay')
claims14={s for s, in c.execute("select distinct left_sid from mod_crosswalk_fourteenth where kind='report_claim_audit' and status='AGREE_SCOPED'")}
claims15={s for s, in c.execute("select distinct doc_sid from doc_claim_fifteenth where status='AGREE_SCOPED'")}
old_linked=direct|claims14|claims15
assert len(old_linked)==416
remaining=set(docs)-old_linked;assert remaining=={1576,2909,2911}
# New exact class metadata only: pinned Git tree, no class bytes downloaded, no javap rerun.
cm=json.loads((root/'class_tree_metadata.json').read_text())
assert cm['sha']=='951e501a2586cd4c81111cfb617bef22fcfef67c' and not cm['truncated']
registered={x['path']:x for x in cm['matches']}
class_rows=[]
for n in [2,3]:
 m=re.fullmatch(r'(\w+\.class) Git blob: ([0-9a-f]{40})',lines[1576][n-1]);assert m
 p,h=m.groups();x=registered[p];assert x['sha']==h and x['type']=='blob'
 class_rows.append((1576,n,'1.21.11/'+p,h,x['size'],ref,cm['sha'],'MATCH_PATH_AND_GIT_BLOB_SHA_ONLY'))
assert len(class_rows)==2 and 1576 not in old_linked
# README-only administrative scopes retain original document denominator; do not claim structured evidence.
assert '아직 실제 신규 연구 결과가 없다' in '\n'.join(lines[2909])
assert '향후 역사 연구 ID' in '\n'.join(lines[2911])
assert not any(p.startswith('research/campaigns/') and p!='research/campaigns/README.md' for p in tree)
assert not any(p.startswith('research/historical/') and p!='research/historical/README.md' for p in tree)
# Recover one explicit prior-phase reference, not guessed from basename.
s,z,n,tok=136,131,21,'source_verification/B_SOURCE_REMOTE_READBACK.json'
l=lines[s][n-1];assert "B의 `"+tok+"`" in l
assert reg[z][0]=='research/furniture_mods/phase_1-3/B/'+tok
b=(root/'B_SOURCE_REMOTE_READBACK.json').read_bytes(); assert blob(b)==reg[z][1] and len(b)==tree[reg[z][0]][1]
v=json.loads(b);target_sha256=hashlib.sha256(b).hexdigest();assert len(v['records'])==15 and all(x.get('path') and re.fullmatch('[0-9a-f]{40}',x['git_blob_sha']) for x in v['records'])
assert (s,z,n,tok) not in occurrences and (s,z) not in pairs and s in old_linked
# Reconcile the historical unresolved-reference queue without inventing links.
pending={(a,b,t):reason for a,b,t,reason in c.execute('select doc_sid,line_no,token,reason from unresolved_reference')}
for t in ['reference_review','reference_review_third','reference_review_fourth']:
 for a,b,tok0,status in c.execute(f'select doc_sid,line_no,token,status from {t}'):
  if status=='resolved_structured':pending.pop((a,b,tok0),None)
assert len(pending)==533 and (s,n,tok) in pending
d=sqlite3.connect(out/'linked_3e_sixteenth.sqlite');d.executescript("""
create table citation_sixteenth(doc_sid integer not null,target_sid integer not null,line_no integer not null,token text not null,excerpt text not null,method text not null,target_sha256 text not null,target_records integer not null,primary key(doc_sid,target_sid,line_no,token));
create table class_source_identity_sixteenth(doc_sid integer not null,line_no integer not null,source_path text not null,git_blob_sha text not null,bytes integer not null,pinned_revision text not null,parent_tree_sha text not null,status text not null,primary key(doc_sid,line_no,source_path));
create table document_review_sixteenth(doc_sid integer primary key,stage text not null,document_sha256 text not null,bytes integer not null,line_count integer not null,prior_in_scope_link integer not null,reference_occurrences integer not null,final_status text not null,reason text not null);
create table reference_review_sixteenth(doc_sid integer not null,line_no integer not null,token text not null,candidate_count integer not null,candidate_sids text not null,status text not null,reason text not null,primary key(doc_sid,line_no,token));
create table closure_audit_sixteenth(key text primary key,value text not null);
""")
d.execute('insert into citation_sixteenth values(?,?,?,?,?,?,?,?)',(s,z,n,tok,l,'explicit named prior-phase directory; records path and SHA verified',target_sha256,len(v['records'])))
d.executemany('insert into class_source_identity_sixteenth values(?,?,?,?,?,?,?,?)',class_rows)
for a,b,t in sorted(pending):
 assert a in docs and 1<=b<=len(lines[a]) and t in lines[a][b-1],(a,b,t)
 candidates=[i for i,(p,_,_,_) in reg.items() if p==t or p.endswith('/'+t)]
 if (a,b,t)==(s,n,tok):status,why='RESOLVED_EXPLICIT_PRIOR_PHASE','Explicitly named B input JSON and records path/SHA columns confirmed'
 elif not candidates:status,why='HOLD_NO_PINNED_RESEARCH_SUFFIX','No exact research registry path suffix; may be original asset, external, state, planned or other non-ledger reference; no inference'
 elif len(candidates)>1:status,why='HOLD_AMBIGUOUS_RELEASE_SCOPE','Multiple pinned candidates; no uniquely established exact source run'
 else:status,why='HOLD_PLANNED_OUTPUT','Preparation-only document describes future outputs; existing earlier run file does not establish provenance'
 d.execute('insert into reference_review_sixteenth values(?,?,?,?,?,?,?)',(a,b,t,len(candidates),dump(candidates),status,why))
for a in sorted(docs):
 if a in old_linked:status,why='LINKED_IN_SCOPE','Existing at-least-one direct citation or scoped claim; all document bytes verified, not whole-document claims'
 elif a==1576:status,why='LINKED_ORIGINAL_TREE_IDENTITY','Both stated class paths and Git blob hashes matched pinned original tree metadata; not decompilation/runtime certification'
 else:status,why='NON_RESEARCH_ADMINISTRATIVE','README-only new campaign or historical registration plan; no actual research result to link'
 d.execute('insert into document_review_sixteenth values(?,?,?,?,?,?,?,?,?)',(a,reg[a][2],docs[a][0],size[a],docs[a][1],int(a in old_linked),rows_by_doc[a]+int(a==s),status,why))
final=old_linked|{1576}
stcounts={}
for st in sorted({reg[x][2] for x in docs}):
 ss={x for x in docs if reg[x][2]==st};stcounts[st]={'total':len(ss),'linked':len(ss&final),'administrative':len(ss-final)}
stats={'pinned_revision':ref,'research_registry_files':len(reg),'research_tree_path_blob_mismatches':0,'documents_bytes_sha256_blob_and_line_count_verified':len(docs),'prior_reference_occurrences_document_text_verified':sum(refstats.values()),'reference_occurrences_verified_including_new':sum(refstats.values())+1,'prior_citation_occurrences':len(occurrences),'new_citation_occurrences':1,'cumulative_citation_occurrences':len(occurrences)+1,'duplicate_prior_citation_keys':0,'direct_documents_including_normalized':len(direct),'direct_pairs_including_normalized':len(pairs)+1,'prior_in_scope_linked_documents':len(old_linked),'current_in_scope_linked_documents':len(old_linked),'new_original_tree_linked_documents':1,'new_class_path_blob_matches':2,'total_linked_documents_including_original_tree':len(final),'total_documents':len(docs),'original_denominator_rate_pct':100*len(final)/len(docs),'final_reviewed_documents':len(docs),'administrative_no_research_documents':2,'research_bearing_documents_with_link':417,'research_bearing_documents_total':417,'research_bearing_coverage_pct':100,'unreviewed_document_count':0,'prior_reference_queue':533,'reference_queue_newly_resolved':1,'reference_queue_unresolved':532,'reference_queue_statuses':dict(d.execute('select status,count(*) from reference_review_sixteenth group by status')),'prior_source_manifest_rows_verified':sum(src_audit.values()),'manifest_tables':src_audit,'prior_reference_tables':refstats,'replayed_15th_tables':replay_tables,'prior_closure_hold_count':c.execute('select count(*) from closure_hold').fetchone()[0],'by_stage':stcounts,'scope':'Document-level coverage review closed with 2 administrative exceptions. Individual unresolved references, 3-D addresses, full semantic equivalence and complete 3-E are not certified.'}
assert stats['prior_closure_hold_count']==11
d.executemany('insert into closure_audit_sixteenth values(?,?)',[(k,dump(v)) for k,v in stats.items()])
d.commit();assert d.execute('pragma integrity_check').fetchone()==('ok',)
for t in ['citation_sixteenth','class_source_identity_sixteenth','document_review_sixteenth','reference_review_sixteenth']:
 cur=d.execute('select * from '+t)
 with (out/(t+'.csv')).open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
(out/'progress_sixteenth.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
assert sha(base)==prior_hash;print(json.dumps(stats,ensure_ascii=False))
