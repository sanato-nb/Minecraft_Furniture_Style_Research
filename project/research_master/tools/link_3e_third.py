"""3-E third: explicit version/run-scoped references, exact repeated-key row groups, indexed-cell proofs."""
import sqlite3,hashlib,pathlib,sys,re,posixpath,json,collections,csv,io,gzip,lzma
from pathlib import Path
base,first,second,docs,cache,out=map(Path,sys.argv[1:7]);assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
assert sha(first)=='3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8'
assert sha(second)=='2107673286cb662d2730ffcdef2e9f2221f7469fdaf0148d7c3cf6daba9bc7e8'
c=sqlite3.connect(out,uri=True)
for alias,p in [('b',base),('p',first),('q',second)]:c.execute('attach ? as '+alias,(p.resolve().as_uri()+'?immutable=1',))
c.executescript("""
create table reference_review_third(doc_sid int,line_no int,token text,status text,method text,excerpt text,primary key(doc_sid,line_no,token)) without rowid;
create table citation_third(doc_sid int,target_sid int,line_no int,token text,excerpt text,method text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table doc_reference_third(doc_sid int,target_sid int,line_no int,token text,excerpt text,method text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table unlinked_doc_review_third(doc_sid int primary key,path text,outcome text,outbound_structured int,outbound_document int,inbound_document int);
create table source_third(sid int primary key,path text,blob text,sha256 text,rows int,key_fields text,status text);
create table row_group_third(gid integer primary key,doc_sid int,line_no int,token text,target_sid int,key_field text,matched_rows int,verified_rows int,excerpt text,method text);
create table row_member_third(gid int,loc text,verified_cells int,primary key(gid,loc)) without rowid;
create table cell_proof_third(target_sid int,sec text,loc text,col int,ptr text,field text,raw_hash text,outcome text,rep_sid int,rep_sec text,rep_loc text,rep_col int,rep_ptr text,primary key(target_sid,sec,loc,col,ptr)) without rowid;
create table group_deferred_third(doc_sid int,line_no int,token text,target_sid int,reason text,primary key(doc_sid,line_no,token,target_sid)) without rowid;
create table third_target_scope(sid int primary key,address_count int,pending_3d int,held_3i int);
create table third_receipt(key text primary key,value text);
""")
reg={p:(sid,blob,stage,fmt) for sid,p,blob,stage,fmt in c.execute('select * from p.source_snapshot')}
byid={v[0]:(p,*v[1:]) for p,v in reg.items()};structured={p:v for p,v in reg.items() if v[-1] in ('TABLE','JSON','SQLITE')}
docids={r[0] for r in c.execute('select sid from p.document')};lines={}
for ds in docids:
 raw=(docs/str(ds)).read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==byid[ds][1];lines[ds]=raw.decode('utf-8-sig').splitlines()
baseidx=collections.defaultdict(list)
for p in structured:baseidx[posixpath.basename(p)].append(p)
def resolve(t,line,dp):
 # Use nearest explicit prefixed version marker in the same clause, never global basename.
 if '/' in t or t not in baseidx:return None
 pos=line.find('`'+t+'`')
 if pos<0:pos=line.find(t)
 if pos<0:return None
 before=line[max(0,pos-140):pos]
 # A semicolon or sentence terminator breaks the reference context.
 before=re.split(r'[;。]|\.\s',before)[-1]
 markers=list(re.finditer(r'(?<![A-Za-z0-9])(?:R\d{3}|v\d{1,2})(?!\d)',before,re.I))
 if not markers:return None
 # Nearest named run/version before filename; avoid explicit ranged marker.
 m=markers[-1];mark=m[0];suffix=before[m.end():]
 if len(suffix)>100 or re.search(r'[–~→]',suffix):return None
 cand=[]
 if mark.upper().startswith('R'):
  scope=re.search(r'/(TEX\d+-R\d{3})/',dp)
  if scope:
   run=scope[1].split('-')[0]+'-'+mark.upper();p=dp[:scope.start(1)]+run+'/'+t
   if p in structured:cand=[p]
 else:
  v=mark.lower()
  cand=[p for p in baseidx[t] if any(x.lower()==v or x.lower().startswith(v+'_') for x in p.split('/'))]
  # Unique explicit version and exact source filename across registry; do not prefer same domain arbitrarily.
 if len(cand)==1:return cand[0], 'explicit_preceding_run_or_version'
 return None
for ds,ln,t,status,method,line in c.execute("select * from q.reference_review where status='deferred'").fetchall():
 dp=byid[ds][0];assert line==lines[ds][ln-1] and t in line
 result=resolve(t,line,dp)
 # Two manually checked explicit scope references: exact pinned registry paths, not bare basename.
 manual={(155,18,'SOURCE_REGISTRY.csv'):'research/furniture_mods/phase_1-3/B/SOURCE_REGISTRY.csv',(1364,5,'round2/A_TO_BCDEFG_HANDOFF_QUEUE.csv'):'research/vanilla_models/phase_1-2-A_completion/round2/A_TO_BCDEFG_HANDOFF_QUEUE.csv',(1592,30,'HEAVY_CORE_FACE_ERRATUM.csv'):'research/vanilla_models/phase_1-2-C/entry5/HEAVY_CORE_FACE_ERRATUM.csv'}
 if (ds,ln,t) in manual and manual[(ds,ln,t)] in structured:result=(manual[(ds,ln,t)],'explicit_named_phase_context')
 # Explicit group of 26 summaries: resolve every archived member, never just the range endpoint.
 range_paths=[f'research/vanilla_models/v{n}/SUMMARY.json' for n in range(44,70)] if (ds,ln,t)==(1346,15,'SUMMARY.json') else []
 if range_paths and all(x in structured for x in range_paths):
  status='resolved_structured';method='explicit_complete_version_range'
  c.executemany('insert into citation_third values(?,?,?,?,?,?)',[(ds,structured[p][0],ln,t,line,method) for p in range_paths])
 elif result:
  p,r=result;status='resolved_structured';method=r
  c.execute('insert into citation_third values(?,?,?,?,?,?)',(ds,structured[p][0],ln,t,line,r))
 else:
  status='deferred'
  if t.endswith('STATE.json') or t in ('version.json','1.21.11/version.json','1.21.1/version.json'):method='state_or_version_metadata_not_research_ledger'
  elif t.endswith('.json') and t not in baseidx:method='unregistered_json_or_asset_reference'
  elif t in baseidx:method='registered_name_without_unique_explicit_scope'
  else:method='not_in_pinned_structured_registry'
 c.execute('insert into reference_review_third values(?,?,?,?,?,?)',(ds,ln,t,status,method,line))
# Additional exact plain same-directory document filename references; distinguish from dataset refs.
known=collections.defaultdict(dict)
for ds in docids:
 p=byid[ds][0];known[posixpath.dirname(p)][posixpath.basename(p)]=ds
old_doc_refs=set(c.execute('select doc_sid,target_sid,line_no,token from q.doc_reference_second'))
for ds,ls in lines.items():
 dp=byid[ds][0];names=known[posixpath.dirname(dp)];names={n:t for n,t in names.items() if t!=ds}
 if not names:continue
 pat=re.compile(r'(?<![\w./-])(?:'+'|'.join(re.escape(n) for n in sorted(names,key=len,reverse=True))+r')(?![\w./-])')
 fence=False
 for ln,line in enumerate(ls,1):
  if line.lstrip().startswith(('```','~~~')):fence=not fence;continue
  if fence:continue
  for t in set(m[0] for m in pat.finditer(line)):
   target=names[t]
   if (ds,target,ln,t) not in old_doc_refs:c.execute('insert or ignore into doc_reference_third values(?,?,?,?,?,?)',(ds,target,ln,t,line,'exact_same_directory_doc_filename'))
c.execute('''create temp table pairs as select doc_sid,target_sid from p.citation union select doc_sid,target_sid from q.citation_second union select doc_sid,target_sid from citation_third''')
c.execute('''create temp table docpairs as select doc_sid,target_sid from q.doc_reference_second union select doc_sid,target_sid from doc_reference_third''')
for ds,p in c.execute('''select s.sid,s.path from p.document d join p.source_snapshot s using(sid) where d.sid not in(select doc_sid from p.citation union select doc_sid from q.citation_second union select doc_sid from q.doc_reference_second)''').fetchall():
 a=c.execute('select count(*) from pairs where doc_sid=?',(ds,)).fetchone()[0]
 b=c.execute('select count(*) from docpairs where doc_sid=?',(ds,)).fetchone()[0]
 i=c.execute('select count(*) from docpairs where target_sid=?',(ds,)).fetchone()[0]
 oc='direct_structured' if a else 'outbound_doc_only' if b else 'inbound_doc_only' if i else 'no_exact_reference'
 c.execute('insert into unlinked_doc_review_third values(?,?,?,?,?,?)',(ds,p,oc,a,b,i))
# Extend actual row verification: all rows under an exact repeated key form a group, never a unique row.
pairs=collections.defaultdict(set)
for ds,ts in c.execute('select * from pairs'):pairs[ts].add(ds)
sources={int(s):p for s,p in json.loads(cache.read_text()).items()}
keynames=set('case case_id finding_id test_id model_key model_id model model_path model_file leaf_model leaf_model_path leaf_path blockstate blockstate_path blockstate_file state_path state_id texture texture_path png_path png_id resource_id source_path asset_path path file filename block block_id texture_id name material material_id'.split())
code=re.compile(r'`([A-Za-z0-9_./:-]{3,180})`')
ident=re.compile(r'(?<![A-Za-z0-9_./:-])(?:[SV]\d{2,3}|[a-z0-9_.-]+:(?:[a-z0-9_.-]+/)*[a-z0-9_.-]+|(?:assets/|models/|blockstates/|textures/)[A-Za-z0-9_./-]+\.(?:json|png))(?![A-Za-z0-9_./:-])')
doc_tokens={}
for ds in set().union(*pairs.values()):
 d=collections.defaultdict(list);fence=False
 for ln,line in enumerate(lines[ds],1):
  if line.lstrip().startswith(('```','~~~')):fence=not fence;continue
  if fence:continue
  for t in set([m[1] for m in code.finditer(line)]+[m[0] for m in ident.finditer(line)]):
   if t.lower() in ('true','false','pass','fail','unknown','null','none','json','csv','png','pending','not_run'):continue
   d[t].append((ln,line))
 doc_tokens[ds]=d
CJ=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
hashval=lambda v:hashlib.sha256(CJ(v).encode()).hexdigest().upper()
verified_status={'equivalent_proved','merged','single_logical_scope','verified','verified_distinct_declaration','verified_distinct_derived','verified_existing_literal_scope','verified_single_logical_scope'}
prior_unique=set(c.execute('select doc_sid,line_no,token,target_sid,loc from q.row_anchor_second'))
for sid in sorted(pairs):
 p,blob,stage,fmt=byid[sid]
 if fmt!='TABLE' or sid not in sources:continue
 # Only tables with existing indexed addresses, no unextracted data imported.
 if not c.execute('select 1 from b.address_state where sid=? limit 1',(sid,)).fetchone():continue
 raw=Path(sources[sid]).read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob,(sid,p)
 try:
  body=lzma.decompress(raw) if p.endswith('.xz') else gzip.decompress(raw) if p.endswith('.gz') else raw
  fname=re.sub(r'\.(xz|gz)$','',p)
  if not fname.endswith(('.csv','.tsv')):continue
  reader=csv.reader(io.StringIO(body.decode('utf-8-sig')),delimiter='\t' if fname.endswith('.tsv') else ',')
  header=next(reader);ix=[i for i,v in enumerate(header) if v.lower() in keynames]
  if not ix:continue
  keys=collections.defaultdict(lambda:collections.defaultdict(set));values={}
  wanted=set().union(*(doc_tokens[ds].keys() for ds in pairs[sid]));rowcount=0
  for rn,row in enumerate(reader,1):
   rowcount=rn
   if len(row)!=len(header):continue
   for i in ix:
    if row[i] in wanted:keys[row[i]][i].add(rn);values[rn]=row
 except (UnicodeError,ValueError,StopIteration,EOFError,lzma.LZMAError):continue
 c.execute('insert into source_third values(?,?,?,?,?,?,?)',(sid,p,blob,hashlib.sha256(raw).hexdigest(),rowcount,CJ([header[i] for i in ix]),'verified_archive'))
 if not keys:continue
 locs={str(rn) for fields in keys.values() for rs in fields.values() for rn in rs}
 state=collections.defaultdict(list)
 for r in c.execute('''select a.sec,a.loc,a.col,a.ptr,a.field,hex(a.raw_hash),a.outcome,r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr from b.address_state a join b.address_representative r using(sid,sec,loc,col,ptr) where a.sid=? and a.sec='table' ''',(sid,)):
  if r[1] not in locs:continue
  sec,l,col,ptr,field,expected,oc,*rep=r
  if oc not in verified_status or not 0<=col<len(header) or header[col]!=field or ptr:continue
  if hashval(values[int(l)][col])!=expected:continue
  state[l].append(r)
 for ds in pairs[sid]:
  for t in doc_tokens[ds].keys() & keys.keys():
   fields=keys[t];sets={frozenset(rs) for rs in fields.values()}
   if len(sets)!=1:
    for ln,line in doc_tokens[ds][t]:c.execute('insert or ignore into group_deferred_third values(?,?,?,?,?)',(ds,ln,t,sid,'different key fields identify different row sets'))
    continue
   rs=next(iter(sets));keyfield=header[min(fields)];member=[str(r) for r in sorted(rs) if state[str(r)]]
   if not member:continue
   for ln,line in doc_tokens[ds][t]:
    if len(rs)==1 and (ds,ln,t,sid,str(next(iter(rs)))) in prior_unique:continue
    cur=c.execute('insert into row_group_third(doc_sid,line_no,token,target_sid,key_field,matched_rows,verified_rows,excerpt,method) values(?,?,?,?,?,?,?,?,?)',(ds,ln,t,sid,keyfield,len(rs),len(member),line,'exact_repeated_key_group' if len(rs)>1 else 'new_exact_unique_row'))
    gid=cur.lastrowid
    for loc in member:
     valid=state[loc]
     c.execute('insert into row_member_third values(?,?,?)',(gid,loc,len(valid)))
     c.executemany('insert or ignore into cell_proof_third values('+','.join('?'*13)+')',[(sid,*r) for r in valid])
c.execute('''insert into third_target_scope with wanted as(select distinct target_sid sid from pairs),a as(select a.sid,count(*) n,sum(case when outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope') then 1 else 0 end) pending from b.address_state a join wanted w using(sid) group by a.sid),h as(select h.sid,count(*) n from b.held h join wanted w using(sid) group by h.sid) select w.sid,coalesce(a.n,0),coalesce(a.pending,0),coalesce(h.n,0) from wanted w left join a using(sid) left join h using(sid)''')
sc=lambda q:c.execute(q).fetchone()[0]
v=dict(base_sha256=sha(base),first_delta_sha256=sha(first),second_delta_sha256=sha(second),reviewed_refs=sc('select count(*) from reference_review_third'),resolved_refs=sc("select count(*) from reference_review_third where status='resolved_structured'"),remaining_refs=sc("select count(*) from reference_review_third where status='deferred'"),new_citation_occurrences=sc('select count(*) from citation_third'),cumulative_pairs=sc('select count(*) from pairs'),cumulative_linked_documents=sc('select count(distinct doc_sid) from pairs'),cumulative_indexed_linked_documents=sc('select count(distinct doc_sid) from pairs p join third_target_scope t on p.target_sid=t.sid where address_count>pending_3d'),cumulative_target_datasets=sc('select count(*) from third_target_scope'),cumulative_navigable_addresses=sc('select sum(address_count-pending_3d) from third_target_scope'),doc_doc_pairs=sc('select count(*) from docpairs'),prior_unlinked_reviewed=sc('select count(*) from unlinked_doc_review_third'),table_sources_reviewed=sc('select count(*) from source_third'),new_row_groups=sc('select count(*) from row_group_third'),new_repeated_groups=sc("select count(*) from row_group_third where method='exact_repeated_key_group'"),new_unique_row_occurrences=sc("select count(*) from row_group_third where method='new_exact_unique_row'"),row_group_members=sc('select count(*) from row_member_third'),unique_rows=sc('select count(*) from (select distinct target_sid,loc from cell_proof_third)'),unique_cells=sc('select count(*) from cell_proof_third'),new_cells_not_in_second=sc('select count(*) from cell_proof_third c where not exists(select 1 from q.row_cell_second r where (r.target_sid,r.sec,r.loc,r.col,r.ptr)=(c.target_sid,c.sec,c.loc,c.col,c.ptr))'),group_cell_navigation_pairs=sc('select coalesce(sum(verified_cells),0) from row_member_third'),linked_row_documents=sc('select count(distinct doc_sid) from row_group_third'),ambiguous_key_groups=sc('select count(*) from group_deferred_third'),semantic_claim_equivalence_asserted=0,original_research_updates=0)
v['deferred_types']=dict(c.execute("select method,count(*) from reference_review_third where status='deferred' group by method"))
v['previous_unlinked_outcomes']=dict(c.execute('select outcome,count(*) from unlinked_doc_review_third group by outcome'))
v['examples']=[list(r) for r in c.execute('select doc_sid,line_no,token,target_sid,key_field,matched_rows,verified_rows,method from row_group_third order by verified_rows desc limit 12')]
assert v['reviewed_refs']==576 and v['prior_unlinked_reviewed']==72
c.executemany('insert into third_receipt values(?,?)',[(k,CJ(val)) for k,val in v.items()])
c.commit();assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
for t in ('reference_review_third','citation_third','doc_reference_third','unlinked_doc_review_third','source_third','row_group_third','row_member_third','cell_proof_third','group_deferred_third'):
 with (out.parent/(t+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  cur=c.execute('select * from '+t);w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
(out.parent/'verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps(v,ensure_ascii=False,indent=2),flush=True)
