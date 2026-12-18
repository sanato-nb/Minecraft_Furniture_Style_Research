"""3-E first pass: exact documentary references; no assertion of claim equivalence."""
import sqlite3, pathlib, re, hashlib, json, sys, collections, posixpath, urllib.parse, csv
from pathlib import Path
base,docs,out=map(Path,sys.argv[1:4])
assert not out.exists()
sha=hashlib.file_digest(base.open('rb'),'sha256').hexdigest()
assert sha=='1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05'
c=sqlite3.connect(out,uri=True);c.execute('pragma foreign_keys=on');c.execute('attach ? as b',(base.resolve().as_uri()+'?mode=ro&immutable=1',))
c.executescript("""
create table metadata(key text primary key,value text not null);
create table source_snapshot(sid integer primary key,path text unique not null,blob text not null,stage text not null,format text not null);
create table document(sid integer primary key references source_snapshot,sha256 text not null,line_count integer not null);
create table closure_hold(sid int references source_snapshot,sec text,loc text,col int,ptr text,field text,original_outcome text,reason text,raw_hash text,primary key(sid,sec,loc,col,ptr)) without rowid;
create table citation(doc_sid integer references document,target_sid integer references source_snapshot,line_no integer not null,token text not null,excerpt text not null,method text not null,context text not null,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table target_scope(sid integer primary key references source_snapshot,address_count integer not null,pending_3d integer not null,held_3i integer not null);
create table unresolved_reference(doc_sid integer references document,line_no int,token text,reason text,primary key(doc_sid,line_no,token)) without rowid;
create view document_dataset as select doc_sid,target_sid,count(*) citation_occurrences,min(line_no) first_line from citation group by doc_sid,target_sid;
create view document_dataset_scope as select d.*,s.address_count,s.pending_3d,s.held_3i from document_dataset d join target_scope s on s.sid=d.target_sid;
""")
c.execute("insert into metadata values('base_sha256',?)",(sha,))
c.execute("insert into metadata values('archive_revision','176f7f34de2336eb7984c4734e97b6eb156c19f4')")
c.execute("insert into metadata values('scope','document explicit reference to indexed structured source; not claim equivalence or new research extraction')")
c.execute('insert into source_snapshot select * from b.source_registry')
c.execute("""insert into closure_hold select sid,sec,loc,col,ptr,field,outcome,'prior evidence insufficient; 3-D ordinary queue exhausted; defer without changing outcome',hex(raw_hash) from b.address_state where outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')""")
assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
registry={p:(sid,blob,stage,fmt) for sid,p,blob,stage,fmt in c.execute('select * from source_snapshot')}
byid={v[0]:(k,*v[1:]) for k,v in registry.items()}
structured={p:v for p,v in registry.items() if v[3] in ('TABLE','JSON','SQLITE')}
dirnames=collections.defaultdict(dict)
for p,v in structured.items(): dirnames[posixpath.dirname(p)][posixpath.basename(p)]=v[0]
suffix=re.compile(r'\.(?:csv(?:\.xz|\.gz|\.zst)?|tsv(?:\.xz|\.gz)?|json(?:\.xz|\.gz|\.zst)?|jsonl(?:\.xz|\.gz)?|sqlite(?:3|\.xz|\.zst)?|db(?:\.xz|\.zst)?)(?:$|[#?])',re.I)
# Exact explicit relative/absolute registry path, or exact same-directory filename. No global basename guessing.
def resolve(token,docpath):
 token=urllib.parse.unquote(token.strip().strip('<>')).split('#',1)[0].split('?',1)[0]
 if '://' in token or token.startswith(('/','~','$')) or '\\' in token:return None
 options=set()
 if token.startswith('research/'):options.add(posixpath.normpath(token))
 else: options.add(posixpath.normpath(posixpath.join(posixpath.dirname(docpath),token)))
 matches=[structured[p][0] for p in options if p in structured]
 return matches[0] if len(matches)==1 else None
rx_md=re.compile(r'\]\(\s*<?([^<>\s)]+)>?(?:\s+"[^"]*")?\s*\)')
rx_code=re.compile(r'`([^`\r\n]+)`')
rx_path=re.compile(r'(?<![\w./-])(?:research/|\.\.?/)[\w./%+\-\u0080-\uffff]+\.(?:csv(?:\.xz|\.gz|\.zst)?|json(?:\.xz|\.gz|\.zst)?|jsonl|sqlite(?:3|\.xz|\.zst)?|tsv|db)(?![\w./-])',re.I)
doc_expected={sid for sid,(p,b,s,f) in byid.items() if f=='TEXT' and p.lower().endswith(('.md','.txt'))}
assert len(doc_expected)==419
assert {int(p.name) for p in docs.iterdir() if p.name.isdigit()}==doc_expected
for sid in sorted(doc_expected):
 p,blob,stage,fmt=byid[sid]; raw=(docs/str(sid)).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob,(sid,p)
 lines=raw.decode('utf-8-sig').splitlines()
 c.execute('insert into document values(?,?,?)',(sid,hashlib.sha256(raw).hexdigest(),len(lines)))
 names=dirnames[posixpath.dirname(p)]
 # Whole-token same-directory names only; exclude suffix matches and path fragments.
 rx_local=re.compile(r'(?<![\w./%+-])(?:'+'|'.join(re.escape(x) for x in sorted(names,key=len,reverse=True))+r')(?![\w./%+-])') if names else None
 fence=False
 for lineno,line in enumerate(lines,1):
  if line.lstrip().startswith(('```','~~~')): fence=not fence;continue
  found={}
  def add(token,method):
   if not suffix.search(token):return
   target=resolve(token,p)
   if target is None:
    if method in ('markdown_link','inline_code','relative_path') and '://' not in token and not re.search(r'[\s*{}<>]',token):
     c.execute('insert or ignore into unresolved_reference values(?,?,?,?)',(sid,lineno,token,'not exact registered structured source in explicit path'))
    return
   found.setdefault((target,token),method)
  if not fence:
   for m in rx_md.finditer(line):add(m[1],'markdown_link')
   for m in rx_code.finditer(line):add(m[1],'inline_code')
  for m in rx_path.finditer(line):add(m[0],'relative_path')
  if rx_local:
   for m in rx_local.finditer(line):add(m[0],'same_directory_explicit_filename')
  for (target,token),method in found.items():
   c.execute('insert into citation values(?,?,?,?,?,?,?)',(sid,target,lineno,token,line,method,'reproduction_code' if fence else 'document_text'))
c.execute("""insert into target_scope
with wanted as(select distinct target_sid sid from citation),
 a as(select a.sid,count(*) n,sum(case when outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope') then 1 else 0 end) pending from b.address_state a join wanted w using(sid) group by a.sid),
 h as(select h.sid,count(*) n from b.held h join wanted w using(sid) group by h.sid)
select w.sid,coalesce(a.n,0),coalesce(a.pending,0),coalesce(h.n,0) from wanted w left join a using(sid) left join h using(sid)""")
c.commit()
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
assert not c.execute('pragma main.foreign_key_check').fetchone()
# Exact citation replay: token must be present verbatim on the original line and resolve to the same indexed path.
for ds,ts,ln,token,excerpt,method,context in c.execute('select * from citation'):
 assert token in excerpt and resolve(token,byid[ds][0])==ts
# Only confirmed/non-pending addresses exposed as indexed citations; original outcome stays visible. Held 3-I not in address_state.
c.execute("""create temp view linked_address as select d.doc_sid,d.target_sid,a.sid,a.sec,a.loc,a.col,a.ptr,a.rep_sid,a.rep_sec,a.rep_loc,a.rep_col,a.rep_ptr,a.outcome from main.document_dataset d join b.address_representative a on a.sid=d.target_sid where a.outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')""")
def scalar(q):return c.execute(q).fetchone()[0]
v=dict(base_sha256=sha,document_total=len(doc_expected),document_verified=scalar('select count(*) from document'),citation_occurrences=scalar('select count(*) from citation'),document_dataset_pairs=scalar('select count(*) from document_dataset'),linked_documents=scalar('select count(distinct doc_sid) from citation'),target_datasets=scalar('select count(*) from target_scope'),target_datasets_with_indexed_addresses=scalar('select count(*) from target_scope where address_count>0'),documents_linked_to_indexed_addresses=scalar('select count(distinct doc_sid) from document_dataset_scope where address_count>0'),indexed_addresses_in_unique_targets=scalar('select sum(address_count) from target_scope'),pending_3d_in_targets=scalar('select sum(pending_3d) from target_scope'),held_3i_in_targets_excluded=scalar('select sum(held_3i) from target_scope'),document_address_navigation_pairs=scalar('select sum(address_count-pending_3d) from document_dataset_scope'),documents_without_exact_structured_citation=scalar('select count(*) from document where sid not in(select doc_sid from citation)'),unresolved_reference_occurrences=scalar('select count(*) from unresolved_reference'),closure_holds=scalar('select count(*) from closure_hold'),integrity_check='ok',foreign_key_violations=0,claim_level_equivalence_asserted=0,raw_new_research_values=0)
v['by_stage']=[dict(stage=s,documents=n,linked=l,links=p) for s,n,l,p in c.execute('''select s.stage,count(distinct d.sid),count(distinct l.doc_sid),count(l.target_sid) from document d join source_snapshot s on s.sid=d.sid left join document_dataset l on l.doc_sid=d.sid group by s.stage''')]
v['method_counts']=dict(c.execute('select method,count(*) from citation group by method'))
v['context_counts']=dict(c.execute('select context,count(*) from citation group by context'))
v['sample_links']=[dict(doc=dp,dataset=tp,line=ln,ref=tok) for dp,tp,ln,tok in c.execute('''select d.path,t.path,c.line_no,c.token from citation c join source_snapshot d on d.sid=c.doc_sid join source_snapshot t on t.sid=c.target_sid where c.method='markdown_link' order by c.doc_sid,c.line_no limit 10''')]
for name,q in [('document_links.csv','select d.path document,t.path target,c.line_no,c.token,c.method,c.context,c.excerpt from citation c join source_snapshot d on d.sid=c.doc_sid join source_snapshot t on t.sid=c.target_sid order by d.path,c.line_no,t.path'),('documents_without_links.csv','select s.stage,s.path,s.blob from document d join source_snapshot s on s.sid=d.sid where d.sid not in(select doc_sid from citation) order by s.stage,s.path'),('3D_holds.csv','select s.stage,s.path,h.* from closure_hold h join source_snapshot s using(sid) order by s.stage,h.sid,h.loc,h.col'),('unresolved_references.csv','select s.path,u.line_no,u.token,u.reason from unresolved_reference u join source_snapshot s on s.sid=u.doc_sid order by u.doc_sid,u.line_no')]:
 with (out.parent/name).open('w',encoding='utf-8-sig',newline='') as f:
  cur=c.execute(q);w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
c.close()
(out.parent/'verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(v,ensure_ascii=False,indent=2))
