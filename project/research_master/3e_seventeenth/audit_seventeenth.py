import sqlite3,json,hashlib,re,csv,collections,pathlib,sys
from pathlib import Path
root=Path(__file__).resolve().parent
prev=root.parent/'round16'
old=Path(sys.argv[1]) if len(sys.argv)>1 else prev/'MC_3E_Linked_Cumulative_Sixteenth.sqlite'
assert hashlib.file_digest(old.open('rb'),'sha256').hexdigest()=='bbccfdd1edc33d9ff03c82a9cf3cf308ac056fd6543343a71e171bfb7bc2f9de'
pin='176f7f34de2336eb7984c4734e97b6eb156c19f4'
db=sqlite3.connect(old)
src={s:(p,b,st,f) for s,p,b,st,f in db.execute('select * from source_snapshot')}
research={'research/'+p:(sha,n) for p,sha,n in map(json.loads,(prev/'research_tree.jsonl').open())}
assert all(research[p][0]==b for p,b,_,_ in src.values())
tree={}
for fn in root.glob('tree_*.jsonl'):
 for r in map(json.loads,fn.open()):
  if r['type']=='blob':
   p=r['path']; assert p not in tree or tree[p]==r
   tree[p]=r
base='1.21.11/assets/minecraft/'
idx=collections.defaultdict(list)
for p in tree:
 if p.startswith(base) or p=='1.21.11/version.json' or '/worldgen/biome/' in p: idx[p.rsplit('/',1)[-1]].append(p)
docs={}
for sid,h,n in db.execute('select * from document'):
 b=(prev/'document_cache'/str(sid)).read_bytes()
 assert hashlib.sha256(b).hexdigest()==h
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==src[sid][1]
 lines=b.decode('utf-8-sig').splitlines();assert len(lines)==n
 docs[sid]=lines
ranges={(1611,26):range(1616,1622),(2081,15):range(2089,2103),(2598,5):range(2573,2589),(2794,5):range(2781,2787),(2795,21):range(2781,2787),(2819,8):range(2799,2809),(2837,24):range(2823,2827)}
M='models/block/';B='blockstates/'
manual={}
for sid,ln,role in [(613,34,M),(641,31,B),(641,32,B),(773,38,B),(1045,37,M),(1060,21,B),(1060,22,B),(1066,32,M),(1318,50,M),(2280,68,M),(2296,45,M),(2296,58,M),(2306,10,B),(2370,58,M),(2382,38,B),(2435,9,M),(2479,8,M),(2480,12,M),(2498,27,M),(2668,22,M),(2668,28,B),(2682,29,B),(2682,31,B),(2744,28,M),(2744,36,B),(2754,11,M),(2756,5,M),(2757,6,M),(2758,21,M),(2776,5,M),(2777,24,M),(2777,26,M),(2835,5,B),(2852,36,M)]:
 manual[sid,ln]=role
excluded={74,117,162,52}
oldkeys=set()
for (t,) in db.execute("select name from sqlite_master where type='table' and name like 'citation%'"):
 oldkeys.update(db.execute(f'select doc_sid,target_sid,line_no,token from {t}'))
oldpairs={(d,s) for d,s,l,t in oldkeys}
queue=list(db.execute("select doc_sid,line_no,token,status from reference_review_sixteenth where status like 'HOLD%' order by 1,2,3"))
assert len(queue)==532
review=[];targets=[];cit=[]
for sid,ln,t,prior in queue:
 p,_,stage,_=src[sid]; line=docs[sid][ln-1]; assert t in line,(sid,ln,t)
 k=sid,ln; status='HOLD'; reason='Insufficient unambiguous path/version/role evidence'; cand=[]; chosen=[]
 if k in ranges and (t in ('BATCH6_16.json','182.json') or '..' in t or '…' in t):
  ids=list(ranges[k]); status='LINKED_RESEARCH_RANGE';reason='Explicit named same-release batch range; registry paths and pinned Git blobs verified, not semantic claim validation'
  for target in ids:
   tp,sha,_,_=src[target]; assert tp.rsplit('/',1)[0].startswith(p.rsplit('/',1)[0])
   targets.append((sid,ln,t,tp,sha,research[tp][1],target,'research_range',pin))
   if (sid,target,ln,t) not in oldkeys:cit.append((sid,target,ln,t,line,reason))
 elif t.endswith('STATE.json') or t=='1-2-A_ACCEPTANCE_CONTRACT.json':
  status='ADMIN_REFERENCE';reason='Administrative/status file; historical state not treated as research link'
  if t=='1-2-A_ACCEPTANCE_CONTRACT.json':chosen=[q for q in tree if q.endswith('/'+t)]
  elif 'handoff/STATE.json' in t:chosen=['handoff/STATE.json']
  elif t.startswith('docs/'):chosen=[t] if t in tree else []
  elif (m:=re.search(r'/by_stage/(1-1-\d\d)/',p)):chosen=[f'docs/vanilla_texture_1-1/stages/{m[1]}/STATE.json']
  elif sid in (1255,1261) and ln in (36,37,18):chosen=['docs/vanilla_texture_1-1/stages/1-1-02/STATE.json']
  chosen=[q for q in chosen if q in tree]
 elif (sid in excluded and 'awning' in t) or sid==525 or t in ('1.21.1.json','1.21.11.json') or t.startswith(('PrismLauncher/','mojang/','net.minecraft/')):
  status='OUTSIDE_PINNED_ASSET_SCOPE';reason='External/mod/version-specific input, not pinned vanilla 1.21.11 research asset'
 elif sid in (217,473,1608,2078,1274) and not t.startswith('1.21.11/') or t=='.json':
  status='NON_EVIDENCE_REFERENCE';reason='Output/plan/generic extension; not linked as existing research evidence'
 elif stage in ('1-1','1-2'):
  # Explicit paths only when exact or explicitly role-scoped shorthand.
  if t.startswith('1.21.11/'):cand=[t] if t in tree else []
  elif t.startswith('assets/minecraft/'):cand=['1.21.11/'+t] if '1.21.11/'+t in tree else []
  elif t.startswith(('models/','items/','blockstates/','atlases/')):cand=[base+t] if base+t in tree else []
  elif t in ('block/block.json','item/generated.json') or (t=='model/vine.json' and sid in (1066,1077)):
   q=base+('models/block/vine.json' if t=='model/vine.json' else 'models/'+t);cand=[q] if q in tree else []
  elif '/' not in t:
   cand=sorted(idx[t]); role=manual.get(k)
   if '/phase_1-2-D/' in p:role=B
   if re.search(r'/phase_1-2-[BEF]/',p):role=M
   if role: cand=[q for q in cand if q==base+role+t]
   elif k==(613,35) and t=='soul_campfire.json':cand=[q for q in cand if q in (base+B+t,base+M+t)]
   elif sid==2819 and ln in (46,47):
    h=re.search(r'[a-f0-9]{40}',line).group();cand=[q for q in cand if tree[q]['sha']==h]
   elif k==(2895,45) and t=='barrel.json':cand=[q for q in cand if q==base+M+t]
   elif sid==2895 and ln==45:cand=[]
   elif sid==634 and t in ('stone.json','deepslate.json'):pass
   elif len(cand)==1 and (cand[0].startswith(base+'models/') or cand[0].startswith(base+'atlases/') or cand[0]=='1.21.11/version.json' or (sid==1096 and '/worldgen/biome/' in cand[0])):pass
   else:pass
  if (sid,ln) in [(2448,11),(2449,21)]:
   status='HISTORICAL_MISSING_PATH';reason='Document explicitly reports missing exact blockstate basename; no alternate model substituted';cand=[]
  elif len(cand)==1 or (k==(613,35) and len(cand)==2):
   chosen=cand
   status='LINKED_PINNED_PATH';reason='Unique pinned 1.21.11 path in explicit path or source-kind context; historical byte identity not certified'
   if sid==789 and ln==7:status='MIRROR_COUNTERPART';reason='External mirror explicitly named; pinned counterpart only, not a link to mirror provenance'
   if sid==2819 and ln in (46,47):status='LINKED_PINNED_BLOB';reason='Filename and explicit document Git blob match pinned asset path'
  elif len(cand)>1:reason='Multiple pinned candidates; no unique supported role'
 for q in chosen:
  r=tree[q];targets.append((sid,ln,t,q,r['sha'],r['size'],None,status,pin))
 review.append((sid,ln,t,prior,status,reason,json.dumps(cand,ensure_ascii=False),len(chosen) if status!='LINKED_RESEARCH_RANGE' else len(ids),line))
# All positive references must have actual target; no overlap exact keys.
assert len(set(x[:4] for x in targets))==len(targets)
assert len(set(x[:4] for x in cit))==len(cit)
assert not set(tuple(x[:4]) for x in cit)&oldkeys
newpairs={(d,s) for d,s,*_ in cit}-oldpairs
stats=collections.Counter(r[4] for r in review)
out=root/'linked_3e_seventeenth.sqlite'
assert not out.exists()
c=sqlite3.connect(out)
schemas={
'reference_review_seventeenth':'doc_sid integer,line_no integer,token text,prior_status text,status text,reason text,candidates text,target_count integer,excerpt text,primary key(doc_sid,line_no,token)',
'reference_target_seventeenth':'doc_sid integer,line_no integer,token text,target_path text,target_blob text,target_bytes integer,target_sid integer,kind text,pinned_revision text,primary key(doc_sid,line_no,token,target_path)',
'citation_seventeenth':'doc_sid integer,target_sid integer,line_no integer,token text,excerpt text,method text,primary key(doc_sid,target_sid,line_no,token)'}
for (table,definition),rows in zip(schemas.items(),(review,targets,cit)):
 c.execute(f'create table {table}({definition})')
 c.executemany(f'insert into {table} values ({",".join("?" for _ in rows[0])})',rows)
 with (root/(table+'.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow([x[1] for x in c.execute(f'pragma table_info({table})')]);w.writerows(rows)
c.commit();assert c.execute('pragma integrity_check').fetchone()==('ok',);c.close()
progress=dict(pinned_revision=pin,prior_queue=532,reviewed=len(review),status_counts=dict(stats),new_registered_range_ref_occurrences=stats['LINKED_RESEARCH_RANGE'],new_research_citation_occurrences=len(cit),new_distinct_registered_pairs=len(newpairs),previous_distinct_pairs=len(oldpairs),cumulative_distinct_pairs=len(oldpairs|{(d,s) for d,s,*_ in cit}),new_pinned_asset_ref_occurrences=stats['LINKED_PINNED_PATH']+stats['LINKED_PINNED_BLOB'],new_pinned_asset_target_rows=sum(x[7] in ('LINKED_PINNED_PATH','LINKED_PINNED_BLOB') for x in targets),admin_refs=stats['ADMIN_REFERENCE'],hold=stats['HOLD'],document_linked=417,document_total=419,research_document_linked=417,research_document_total=417,closure_hold=11,documents_verified=len(docs),target_rows=len(targets),source_scope='Pinned tree metadata; no original asset bytes downloaded, no historical byte identity except explicit Git blob match. Research range link verifies source path/blob, not claim equivalence.')
(root/'progress_seventeenth.json').write_text(json.dumps(progress,indent=2)+'\n')
print(json.dumps(progress,indent=2))
