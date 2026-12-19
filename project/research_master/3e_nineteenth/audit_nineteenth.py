from pathlib import Path
import sqlite3,hashlib,csv,collections,json
r=Path(__file__).resolve().parent;old=r.parent/'round18/MC_3E_Linked_Cumulative_Eighteenth.sqlite';pin='176f7f34de2336eb7984c4734e97b6eb156c19f4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
assert sha(old)=='242a8538613f03cc9006fb952e998aeeff06e16bdfd8ad771819e91353de1f03'
db=sqlite3.connect(f'file:{old}?mode=ro',uri=True);src={s:(p,b) for s,p,b in db.execute('select sid,path,blob from source_snapshot')};by_path={p:s for s,(p,b) in src.items()}
cache=r/'cache';verify={}
for p in cache.iterdir():
 if p.name.isdigit():
  s=int(p.name);assert blob(p.read_bytes())==src[s][1];verify[s]=(s,src[s][0],src[s][1],sha(p),p.stat().st_size)
def rows(s):return list(csv.DictReader((cache/str(s)).open(encoding='utf-8-sig')))
def js(s):return json.loads((cache/str(s)).read_bytes())
tree={}
for f in (r.parent/'round17').glob('tree_*.jsonl'):
 for x in map(json.loads,f.open()):
  if x['type']=='blob':tree[x['path']]=x['sha']
states={}
for p in (r/'state').iterdir():
 if len(p.name)==40:
  b=p.read_bytes();assert blob(b)==p.name;states[p.name]=json.loads(b)
# Cross-check each historical integration ledger and corresponding manifest.
hist=[];groups={}
for sid,mid in [(1251,1249),(1256,1254),(1262,1260),(1268,1266)]:
 m=js(mid);rr=rows(sid);assert len(rr)==11;g=[]
 mrows=m[{1249:'integrated_stage_sources',1254:'integrated_stage_sources',1260:'sources',1266:'pinned_stages'}[mid]]
 index={x.get('id',x.get('stage')):x for x in mrows}
 for x in rr:
  st=x['stage_id'];h=x.get('integration_reference_state_blob_sha',x.get('stage_state_blob_sha'));live=x.get('latest_live_state_blob_sha',h)
  rev=x.get('integration_reference_revision',x['latest_independent_revision_at_snapshot']);d=states[h];dl=states[live]
  assert d['stage_id']==dl['stage_id']==st and d['current_revision']==rev and dl['current_revision']==x['latest_independent_revision_at_snapshot'];assert int(x['target_png_count'])==d['target_texture_paths']==dl['target_texture_paths']
  if st in index:
   a=index[st];assert h==a.get('state_sha',a.get('reference_state_sha',a.get('source_state_sha')));assert x['latest_report_blob_sha']==a.get('report_sha',a.get('source_report_sha'));assert x['latest_summary_blob_sha']==a.get('summary_sha',a.get('source_summary_sha'))
  else:assert sid==1251 and st==m['excluded_stage'] and h==m['excluded_stage_state_blob_sha']
  hist.append((sid,mid,st,rev,h,live,int(x['target_png_count']),int(d['stage_current_analysis_completed_count']),int(dl['stage_current_analysis_completed_count']),x['integration_scope']))
  g.append((st,h,live,rev))
 groups[sid]=g
assert len(hist)==44
v42=rows(1268);v42links=[];total=0;completed=0
for x in v42:
 h=x['integration_reference_state_blob_sha'];d=states[h];total+=d['target_texture_paths'];completed+=d['stage_current_analysis_completed_count']
 for kind in ['report','summary']:
  p=x['latest_'+kind+'_path'];s=by_path[p];assert s in verify and src[s][1]==x['latest_'+kind+'_blob_sha']
  v42links.append((x['stage_id'],kind,s,p,src[s][1],verify[s][3]))
assert total==completed==150 and len(v42links)==22 and js(571)['stage_state_report_summary_git_blob_sha_matches']==33
# 90 prior residual non-positive refs and the 2 explicit metadata holds.
q=list(db.execute("select doc_sid,line_no,token,status,excerpt from reference_review_seventeenth where status in ('ADMIN_REFERENCE','NON_EVIDENCE_REFERENCE','MIRROR_COUNTERPART','HISTORICAL_MISSING_PATH') order by 1,2,3"));assert len(q)==90
q+=list(db.execute("select a.doc_sid,a.line_no,a.token,a.status,b.excerpt from reference_review_eighteenth a join reference_review_seventeenth b using(doc_sid,line_no,token) where a.status='HOLD'"))
assert len(q)==92
for d,l,t,p,e in q:
 f=cache/str(d)
 if not f.exists():f=r.parent/'round18/cache'/str(d)
 b=f.read_bytes();h,n=db.execute('select sha256,line_count from document where sid=?',(d,)).fetchone();assert sha(f)==h and blob(b)==src[d][1];lines=b.decode('utf-8-sig').splitlines();assert len(lines)==n and lines[l-1]==e and t in e
prior=set()
for t, in db.execute("select name from sqlite_master where type='table' and name like 'citation%'"):prior.update(db.execute(f'select doc_sid,target_sid,line_no,token from {t}'))
pairs={(d,s) for d,s,*_ in prior}
rev=[];target=[];cite=[];navigation=[]
def link(d,l,t,p,h,scope,evidence):
 target.append((d,l,t,p,h,scope,evidence))
def nav(d,l,t,s,scope):
 navigation.append((d,l,t,s,src[s][1],scope))
for d,l,t,prev,e in q:
 status=prev;reason='';cit=[];ids=[]
 if prev=='ADMIN_REFERENCE':
  if (d,l) in [(570,14),(570,20),(1250,10),(1250,41),(1255,32),(1255,51)]:
   sid={570:1268,1250:1251,1255:1256}[d];status='ADMIN_HISTORIC_SNAPSHOT';reason='Collective historical stage references resolved through specified integration ledger; exact state blobs rehashed, not current file substitution'
   for stage,h,live,ver in groups[sid]:
    if d==1250 and stage=='1-1-02':continue # excluded from v39 integrated group
    p=f'docs/vanilla_texture_1-1/stages/{stage}/STATE.json';link(d,l,t,p,h,'historical_reference',f'ledger SID {sid}, {ver}')
    if live!=h and d==1255:link(d,l,t,p,live,'historical_live',f'ledger SID {sid} live')
   ids=[sid,{1268:1266,1251:1249,1256:1254}[sid]]
   if d==570 and l==14:cit=[x[2] for x in v42links]  # exact explicit 11 report + 11 summary group
  elif (d,l) in [(1255,36),(1255,37),(1261,18)]:
   h='a1f03bac7524a97176e6b0f23dbcf4f3847bdf68' if l==36 else '1626a2041bc599fa9b79a0c5c63c4686e6c4a372'
   assert h in states and h in e;status='ADMIN_HISTORIC_SNAPSHOT';reason='Document explicit historical state Git blob independently rehashed';link(d,l,t,'docs/vanilla_texture_1-1/stages/1-1-02/STATE.json',h,'explicit_historic',states[h]['current_revision']);ids=[1256 if d==1255 else 1262]
  elif d==1253:
   status='ADMIN_POLICY_REFERENCE';reason='Generic policy to update own stage, no specific historical snapshot asserted'
  else:
   rr=db.execute("select target_path,target_blob from reference_target_seventeenth where doc_sid=? and line_no=? and token=? and kind='ADMIN_REFERENCE'",(d,l,t)).fetchall();assert len(rr)==1
   p,h=rr[0];assert tree[p]==h and h in states;link(d,l,t,p,h,'pinned_path_only','actual pinned file bytes verified, historical snapshot not certified');status='ADMIN_PINNED_PATH';reason='Pinned administrative path/body rehashed. Document historical state value not automatically inherited.'
 elif prev=='MIRROR_COUNTERPART':
  h='7fea63ff530cad3b51435e662daa2c4d6324bd8a';assert h in (cache/'789').read_text() and blob((r/'external/black_wool.json').read_bytes())==h and tree['1.21.11/assets/minecraft/models/block/black_wool.json']==h
  status='LINKED_MIRROR_EXACT_BLOB';reason='Named mirror source path on version branch re-read, exact documented Git blob equal to pinned source';link(d,l,t,'InventivetalentDev/minecraft-assets@1.21.11/assets/minecraft/models/block/black_wool.json',h,'exact_mirror_blob','SHA256 '+sha(r/'external/black_wool.json'))
 elif prev=='HISTORICAL_MISSING_PATH':
  p='1.21.11/assets/minecraft/blockstates/'+t.split('/')[-1];a=next(x for x in rows(2443) if x['blockstate_path']==p);assert a['basename_source_path_exists']=='false' and p not in tree
  status='NEGATIVE_EVIDENCE';reason='Same-release blockstate ledger records absence of exact path and fixed tree excludes path; not a positive asset relationship';cit=[2443]
 elif prev=='NON_EVIDENCE_REFERENCE':
  status='NON_EVIDENCE_REFERENCE';reason='Historical output/plan/extension: no exact original output as evidence'
  if d==217:ids=[219];reason='Generator script names outputs; job artifact bytes not retrieved and no runtime run performed'
  elif d==473:ids=[452];assert '--faces MODEL_FACES.csv.xz' in (cache/'452').read_text();reason='Generated local output explicitly documented, not registered result file'
  elif d==1274:ids=[1276];reason='Original package CSV is comparison target; rechecked output not present, no reproduction executed'
  elif d==1608 and t=='D_STATE_ASSEMBLY.csv':
   assert js(1630)['canonical_rows']==884 and js(1630)['source_canonical_git_blob_sha']==src[1623][1]
   assert 'D_STATE_ASSEMBLY.jsonl' in (cache/'1611').read_text();status='PLAN_TO_ACTUAL_NAVIGATION';ids=[1623,1630,1611];reason='Proposed CSV evolved into actual canonical JSONL named in completed report/manifest; no claim planned file exists'
  elif d==1608 and t=='D_ENTRY2_INDEPENDENT_AUDIT.json':
   assert js(1607)['independently_matched_state_rows']==884;status='PLAN_TO_ACTUAL_NAVIGATION';ids=[1607,1611];reason='Actual independently recalculated entry2 audit has expanded name; planned filename not asserted'
  elif d==1608 and t=='D_UNRESOLVED.csv':ids=[1613,1611];reason='Final exception register is related output not proven exact alias of proposed unresolved CSV'
  elif d==2078:ids=[2080,2081];reason='Final report/readback documents different output files; no one-to-one identity of planned name asserted'
 elif prev=='HOLD':
  status='HOLD_METADATA_EXACT';reason='C_DATA reproduction input filenames only; C_AUDIT records JAR SHA/size, not exact historical version metadata JSON bytes; no new official JAR/metadata download'
 else:raise AssertionError(prev)
 for s in ids:nav(d,l,t,s,'administrative_or_procedure_navigation')
 for s in cit:
  assert s in verify
  if (d,s,l,t) not in prior:cite.append((d,s,l,t,e,reason,src[s][1],verify[s][3]))
 rev.append((d,l,t,prev,status,reason,json.dumps(ids),len(cit)))
assert len(rev)==92
# Full final status of 532 queue, without rewriting 17/18 ledgers.
overlay={(d,l,t):(st,reason) for d,l,t,prev,st,reason,*_ in rev}
r18={(d,l,t):(st,reason) for d,l,t,st,reason in db.execute('select doc_sid,line_no,token,status,reason from reference_review_eighteenth')}
final=[]
for d,l,t,st,reason in db.execute('select doc_sid,line_no,token,status,reason from reference_review_seventeenth'):
 state,why=overlay.get((d,l,t),r18.get((d,l,t),(st,reason)))
 final.append((d,l,t,state,why,19 if (d,l,t) in overlay else 18 if (d,l,t) in r18 else 17))
assert len(final)==532 and len({x[:3] for x in final})==532
# Separate evidence-bearing and administrative/negative/plan refs.
count=collections.Counter(x[3] for x in final)
pos=sum(v for k,v in count.items() if k.startswith('LINKED_') and k!='LINKED_MIRROR_EXAMPLE')
assert pos==436
schemas={
'reference_review_nineteenth':('doc_sid integer,line_no integer,token text,prior_status text,status text,reason text,navigation_sids text,registered_citation_targets integer,primary key(doc_sid,line_no,token)',rev),
'citation_nineteenth':('doc_sid integer,target_sid integer,line_no integer,token text,excerpt text,method text,target_blob text,target_sha256 text,primary key(doc_sid,target_sid,line_no,token)',cite),
'admin_target_nineteenth':('doc_sid integer,line_no integer,token text,path text,git_blob text,scope text,evidence text,primary key(doc_sid,line_no,token,path,git_blob,scope)',target),
'procedural_navigation_nineteenth':('doc_sid integer,line_no integer,token text,target_sid integer,blob text,scope text,primary key(doc_sid,line_no,token,target_sid)',navigation),
'historical_stage_nineteenth':('ledger_sid integer,manifest_sid integer,stage text,revision text,reference_blob text,live_blob text,target_count integer,ref_completed integer,live_completed integer,integration_scope text,primary key(ledger_sid,stage)',hist),
'v42_source_readback_nineteenth':('stage text,kind text,target_sid integer,path text,git_blob text,sha256 text,primary key(stage,kind)',v42links),
'readback_nineteenth':('sid integer primary key,path text,git_blob text,sha256 text,bytes integer',list(verify.values())),
'final_reference_status_nineteenth':('doc_sid integer,line_no integer,token text,status text,reason text,review_round integer,primary key(doc_sid,line_no,token)',final)}
o=sqlite3.connect(r/'linked_3e_nineteenth.sqlite')
for t,(schema,rr) in schemas.items():
 o.execute(f'create table {t}({schema})');o.executemany(f'insert into {t} values ({",".join("?" for _ in rr[0])})',rr)
 with (r/(t+'.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow([x[1] for x in o.execute(f'pragma table_info({t})')]);w.writerows(rr)
o.commit();assert o.execute('pragma integrity_check').fetchall()==[('ok',)]
newset={(d,s) for d,s,*_ in cite}
p=dict(reviewed_this_round=len(rev),fixed_queue=532,final_reviewed=532,positive_same_denominator=pos,positive_pct=100*pos/532,final_status_counts=dict(count),new_registered_citations=len(cite),new_registered_pairs=len(newset-pairs),previous_registered_pairs=len(pairs),current_registered_pairs=len(pairs|newset),previous_citation_occurrences=len(prior),current_citation_occurrences=len(prior)+len(cite),new_exact_mirror_reference=1,v42_state_report_summary_verified=33,v42_target_count=total,v42_source_scope_completed=completed,historical_state_unique=13,historical_stage_rows=44,pinned_admin_file_count=13,registered_input_count=len(verify),procedural_navigation_rows=len(navigation),document_coverage='417/419',research_doc_coverage='417/417',closure_holds_3d=11,conclusion='Document-level and fixed reference queue review complete with explicit holds; 3-E eligible for review closure only; not complete semantic claim validation or canonical migration.')
(r/'progress_nineteenth.json').write_text(json.dumps(p,indent=2)+'\n');print(json.dumps(p,indent=2))
