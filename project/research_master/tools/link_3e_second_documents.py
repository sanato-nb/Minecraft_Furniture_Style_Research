"""3-E second: contextual exact paths, document edges, indexed literal anchors. No semantic merging."""
import sqlite3,hashlib,pathlib,sys,re,posixpath,json,collections,csv,urllib.parse
from pathlib import Path
base,first,docs,out=map(Path,sys.argv[1:5]);assert not out.exists()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
assert sha(first)=='3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8'
c=sqlite3.connect(out,uri=True)
c.execute('attach ? as b',(base.resolve().as_uri()+'?immutable=1',));c.execute('attach ? as p',(first.resolve().as_uri()+'?immutable=1',))
c.executescript("""
create table reference_review(doc_sid int,line_no int,token text,status text,method text,excerpt text,primary key(doc_sid,line_no,token)) without rowid;
create table citation_second(doc_sid int,target_sid int,line_no int,token text,excerpt text,method text,context text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table doc_reference_second(doc_sid int,target_sid int,line_no int,token text,excerpt text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table anchor_second(doc_sid int,line_no int,token text,target_sid int,sec text,loc text,col int,ptr text,field text,role text,typ text,outcome text,raw_hash text,rep_sid int,rep_sec text,rep_loc text,rep_col int,rep_ptr text,method text,excerpt text,primary key(doc_sid,line_no,token,target_sid,sec,loc,col,ptr)) without rowid;
create table anchor_ambiguity(doc_sid int,line_no int,token text,target_sid int,matching_addresses int,method text,primary key(doc_sid,line_no,token,target_sid,method)) without rowid;
create table second_target_scope(sid int primary key,address_count int,pending_3d int,held_3i int);
create table second_receipt(key text primary key,value text not null);
""")
reg={p:(sid,blob,stage,fmt) for sid,p,blob,stage,fmt in c.execute('select * from p.source_snapshot')}
byid={v[0]:(p,*v[1:]) for p,v in reg.items()}
struct={p:v for p,v in reg.items() if v[-1] in ('TABLE','JSON','SQLITE')}
docids={x[0] for x in c.execute('select sid from p.document')}
doclines={}
for sid in docids:
 raw=(docs/str(sid)).read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==byid[sid][1]
 doclines[sid]=raw.decode('utf-8-sig').splitlines()
def clean(s):return urllib.parse.unquote(s.strip().strip('<>')).split('#',1)[0].split('?',1)[0]
def ancestor_candidates(token,dp):
 if token.startswith(('/','~','$')) or '://' in token or '\\' in token or token.startswith(('./','../','research/')):return []
 cand=set()
 d=posixpath.dirname(dp)
 # Only stages under the same research domain. Never use a repository-wide basename guess.
 root='/'.join(dp.split('/')[:2])
 while d.startswith(root) and len(d)>=len(root):
  p=posixpath.normpath(posixpath.join(d,token))
  if p in struct:cand.add(p)
  d=posixpath.dirname(d)
 return sorted(cand)
def scoped_run(token,dp,line):
 # Explicit Rxxx reference on same line, within the same TEX stage folder, not a global name guess.
 if '/' in token:return []
 m=re.search(r'/((?:TEX\d+-R\d+))/',dp)
 if not m:return []
 refs=set(re.findall(r'(?<![A-Za-z0-9])R(\d{3})(?!\d)',line))
 if len(refs)!=1:return []
 r=next(iter(refs));cur=m.group(1)
 p=dp[:m.start(1)]+cur.split('-')[0]+'-R'+r+'/'+token
 return [p] if p in struct else []
def expand_range(token,dp):
 m=re.fullmatch(r'(.+?)(\d{2})~(\d{2})(\.json)',token)
 if not m:return []
 pref,a,z,suff=m.groups()
 if not 1<=int(z)-int(a)<=40:return []
 paths=[posixpath.join(posixpath.dirname(dp),pref+f'{n:02}'+suff) for n in range(int(a),int(z)+1)]
 return paths if all(x in struct for x in paths) else []
def expand_batches(token,dp):
 m=re.fullmatch(r'(.+?_batch_)(\d+(?:/\d+)+)(_of_(\d+)\.csv)',token)
 if not m:return []
 pre,nums,suff,n=m.groups();ns=list(map(int,nums.split('/')))
 if ns!=list(range(1,int(n)+1)):return []
 paths=[posixpath.join(posixpath.dirname(dp),pre+str(i)+suff) for i in ns]
 return paths if all(x in struct for x in paths) else []
for ds,ln,t,_ in c.execute('select * from p.unresolved_reference').fetchall():
 dp=byid[ds][0];line=doclines[ds][ln-1];assert t in line
 token=clean(t);paths=[];method=''
 r=expand_range(token,dp) or expand_batches(token,dp)
 if r:paths=r;method='explicit_complete_file_range'
 else:
  a=ancestor_candidates(token,dp)
  if len(a)==1:paths=a;method='unique_exact_ancestor_path'
  elif not a:
   paths=scoped_run(token,dp,line)
   if paths:method='explicit_same_stage_run_reference'
 if paths:
  status='resolved_structured'
  for path in paths:
   c.execute('insert or ignore into citation_second values(?,?,?,?,?,?,?)',(ds,struct[path][0],ln,t,line,method,'document_text'))
 else:
  status='deferred';method='ambiguous_or_not_registered_structured_path'
 c.execute('insert into reference_review values(?,?,?,?,?,?)',(ds,ln,t,status,method,line))
# Exact Markdown document links and explicit inline document paths: keep distinct from structured citations.
md=re.compile(r'\]\(\s*<?([^<>\s)]+)>?(?:\s+"[^"]*")?\s*\)')
code=re.compile(r'`([^`\r\n]+)`')
for ds,ls in doclines.items():
 dp=byid[ds][0];fence=False
 for ln,line in enumerate(ls,1):
  if line.lstrip().startswith(('```','~~~')):fence=not fence;continue
  if fence:continue
  for t in set(m[1] for rx in (md,code) for m in rx.finditer(line)):
   token=clean(t)
   if not token.lower().endswith(('.md','.txt')) or '://' in token or token.startswith(('/','$','~')):continue
   path=posixpath.normpath(token if token.startswith('research/') else posixpath.join(posixpath.dirname(dp),token))
   if path in reg and reg[path][0] in docids and reg[path][0]!=ds:
    c.execute('insert or ignore into doc_reference_second values(?,?,?,?,?)',(ds,reg[path][0],ln,t,line))
# Link exact literal identifiers to indexed cells within a directly cited dataset.
# No approximate value match. A unique matching address within the dataset is required.
c.execute('''create temp table direct_pairs as select distinct doc_sid,target_sid from (select doc_sid,target_sid from p.citation union select doc_sid,target_sid from citation_second)''')
c.execute('create index temp.pair_doc on direct_pairs(doc_sid)')
pairs=collections.defaultdict(set)
for ds,ts in c.execute('select doc_sid,target_sid from direct_pairs'):pairs[ds].add(ts)
CJ=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
hashraw=lambda s:hashlib.sha256(CJ(s).encode()).digest()
id_rx=re.compile(r'(?<![a-zA-Z0-9_./:-])(?:[a-z0-9_.-]+:(?:[a-z0-9_.-]+/)*[a-z0-9_.-]+|(?:assets/|models/|blockstates/|textures/)[a-zA-Z0-9_./-]+(?:\.json|\.png)|[0-9a-fA-F]{64}|[0-9a-fA-F]{40})(?![a-zA-Z0-9_./:-])')
assign=re.compile(r'`([A-Za-z_][A-Za-z0-9_]{2,})\s*(?:=|:)\s*([A-Za-z0-9_./:+-]+)`')
c.execute('create temp table candidate(doc_sid int,line_no int,token text,target_sid int,h blob,method text,expected_field text,primary key(doc_sid,line_no,token,target_sid,h,method,expected_field)) without rowid')
for ds,targets in pairs.items():
 fence=False
 for ln,line in enumerate(doclines[ds],1):
  if line.lstrip().startswith(('```','~~~')):fence=not fence;continue
  if fence:continue
  for token in set(m[0] for m in id_rx.finditer(line)):
   if token.endswith(('.','-')):continue
   method='exact_sha_literal' if re.fullmatch(r'[a-fA-F0-9]{40}|[a-fA-F0-9]{64}',token) else 'exact_resource_identifier'
   c.executemany('insert or ignore into candidate values(?,?,?,?,?,?,?)',[(ds,ln,token,ts,hashraw(token),method,'') for ts in targets])
  for m in assign.finditer(line):
   f,val=m.groups();raws={hashraw(val)}
   try:raws.add(hashraw(json.loads(val)))
   except ValueError:pass
   c.executemany('insert or ignore into candidate values(?,?,?,?,?,?,?)',[(ds,ln,m[0],ts,h,'explicit_field_assignment',f) for ts in targets for h in raws])
c.execute('create index temp.candidate_lookup on candidate(target_sid,h)')
# use only address_state and exact raw hash. Field must be semantically compatible with identifier class.
c.execute('''create temp table hits as
select distinct q.doc_sid,q.line_no,q.token,q.target_sid,a.sec,a.loc,a.col,a.ptr,
coalesce(a.field,substr(a.ptr,length(rtrim(a.ptr,replace(a.ptr,'/','')))+1)) field,a.role,a.typ,a.outcome,hex(a.raw_hash) hash,q.method
from b.address_state a join candidate q on q.target_sid=a.sid and q.h=a.raw_hash
where a.outcome in ('equivalent_proved','merged','single_logical_scope','verified','verified_distinct_declaration','verified_distinct_derived','verified_existing_literal_scope','verified_single_logical_scope')
and a.role in ('V','K','C','R')
and ((q.method='explicit_field_assignment' and (a.field=q.expected_field or (a.field is null and a.ptr like '%/'||q.expected_field)))
or (q.method='exact_sha_literal' and (lower(coalesce(a.field,a.ptr)) like '%sha%' or lower(coalesce(a.field,a.ptr)) like '%hash%' or lower(coalesce(a.field,a.ptr)) like '%blob%'))
or (q.method='exact_resource_identifier' and (lower(coalesce(a.field,a.ptr)) like '%path%' or lower(coalesce(a.field,a.ptr)) like '%model%' or lower(coalesce(a.field,a.ptr)) like '%texture%' or lower(coalesce(a.field,a.ptr)) like '%blockstate%' or lower(coalesce(a.field,a.ptr)) like '%resource%' or lower(coalesce(a.field,a.ptr)) like '%registry%')))
''')
print('raw exact hits',c.execute('select count(*) from hits').fetchone(),flush=True)
# uniqueness by location, per literal, document line and dataset. Avoid double count from multiple methods.
c.execute('''create temp table unique_hits as select doc_sid,line_no,token,target_sid,count(*) n from (select distinct doc_sid,line_no,token,target_sid,sec,loc,col,ptr from hits) group by doc_sid,line_no,token,target_sid''')
c.execute('''insert into anchor_ambiguity select h.doc_sid,h.line_no,h.token,h.target_sid,u.n,h.method from hits h join unique_hits u using(doc_sid,line_no,token,target_sid) where u.n>1 group by 1,2,3,4,6''')
for row in c.execute('''select h.doc_sid,h.line_no,h.token,h.target_sid,h.sec,h.loc,h.col,h.ptr,h.field,h.role,h.typ,h.outcome,h.hash,r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr,h.method from hits h join unique_hits u using(doc_sid,line_no,token,target_sid) join b.address_representative r on (r.sid,r.sec,r.loc,r.col,r.ptr)=(h.target_sid,h.sec,h.loc,h.col,h.ptr) where u.n=1'''):
 c.execute('insert or ignore into anchor_second values('+','.join('?'*20)+')',(*row,doclines[row[0]][row[1]-1]))
c.execute('''insert into second_target_scope with wanted as(select distinct target_sid sid from direct_pairs),a as(select a.sid,count(*) n,sum(case when outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope') then 1 else 0 end) pending from b.address_state a join wanted w using(sid) group by a.sid),h as(select h.sid,count(*) n from b.held h join wanted w using(sid) group by h.sid) select w.sid,coalesce(a.n,0),coalesce(a.pending,0),coalesce(h.n,0) from wanted w left join a using(sid) left join h using(sid)''')
sc=lambda q:c.execute(q).fetchone()[0]
v=dict(base_sha256=sha(base),first_delta_sha256=sha(first),unresolved_reviewed=sc('select count(*) from reference_review'),resolved_occurrences=sc("select count(*) from reference_review where status='resolved_structured'"),deferred_occurrences=sc("select count(*) from reference_review where status='deferred'"),new_citations=sc('select count(*) from citation_second'),new_document_dataset_pairs=sc('select count(*) from direct_pairs')-1708,cumulative_document_dataset_pairs=sc('select count(*) from direct_pairs'),cumulative_linked_documents=sc('select count(distinct doc_sid) from direct_pairs'),cumulative_indexed_linked_documents=sc('select count(distinct doc_sid) from direct_pairs d join second_target_scope t on d.target_sid=t.sid where t.address_count>t.pending_3d'),cumulative_target_datasets=sc('select count(*) from second_target_scope'),cumulative_navigable_addresses=sc('select sum(address_count-pending_3d) from second_target_scope'),doc_doc_pairs=sc('select count(*) from (select distinct doc_sid,target_sid from doc_reference_second)'),doc_doc_occurrences=sc('select count(*) from doc_reference_second'),previous_unlinked_documents_reviewed=88,previous_unlinked_now_structured=sc('select count(distinct doc_sid) from direct_pairs where doc_sid not in(select doc_sid from p.citation)'),previous_unlinked_now_doc_reference_only=sc('select count(distinct doc_sid) from doc_reference_second where doc_sid not in(select doc_sid from direct_pairs) and doc_sid not in(select doc_sid from p.citation)'),direct_unique_literal_anchors=sc('select count(*) from anchor_second'),anchor_documents=sc('select count(distinct doc_sid) from anchor_second'),anchor_distinct_addresses=sc('select count(*) from (select distinct target_sid,sec,loc,col,ptr from anchor_second)'),ambiguous_anchor_candidates=sc('select count(*) from anchor_ambiguity'),original_research_updates=0,semantic_claim_equivalences=0)
v['resolution_methods']=dict(c.execute("select method,count(*) from reference_review where status='resolved_structured' group by method"))
v['anchor_methods']=dict(c.execute('select method,count(*) from anchor_second group by method'))
v['sample_anchors']=[list(r) for r in c.execute('select doc_sid,line_no,token,target_sid,loc,field,method from anchor_second limit 15')]
assert v['unresolved_reviewed']==653
c.executemany('insert into second_receipt values(?,?)',[(k,json.dumps(val,ensure_ascii=False)) for k,val in v.items()])
for table in ('reference_review','citation_second','doc_reference_second','anchor_second','anchor_ambiguity'):
 with (out.parent/(table+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  cur=c.execute('select * from '+table);w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
c.commit();assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
(out.parent/'verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps(v,ensure_ascii=False,indent=2),flush=True)
