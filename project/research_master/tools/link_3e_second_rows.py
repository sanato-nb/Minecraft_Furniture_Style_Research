"""Exact cited table row-key navigation, with archived file and indexed cell hash proof."""
import pathlib,sqlite3,json,csv,io,lzma,gzip,hashlib,re,sys,collections
from pathlib import Path
base,first,second,docs,cache=map(Path,sys.argv[1:6])
c=sqlite3.connect(second,uri=True);c.execute('attach ? as b',(base.resolve().as_uri()+'?immutable=1',));c.execute('attach ? as p',(first.resolve().as_uri()+'?immutable=1',))
assert c.execute("select count(*) from sqlite_master where name='row_anchor_second'").fetchone()==(0,)
c.executescript("""
create table row_source_second(sid int primary key,path text,blob text,sha256 text,row_count int,key_fields text,status text);
create table row_anchor_second(doc_sid int,line_no int,token text,target_sid int,loc text,key_field text,excerpt text,indexed_cells int,verified_cells int,primary key(doc_sid,line_no,token,target_sid,loc,key_field)) without rowid;
create table row_cell_second(doc_sid int,line_no int,token text,target_sid int,sec text,loc text,col int,ptr text,field text,raw_hash text,outcome text,rep_sid int,rep_sec text,rep_loc text,rep_col int,rep_ptr text,primary key(doc_sid,line_no,token,target_sid,sec,loc,col,ptr)) without rowid;
create table row_anchor_deferred(doc_sid int,line_no int,token text,target_sid int,matching_rows int,reason text,primary key(doc_sid,line_no,token,target_sid)) without rowid;
""")
pairs=collections.defaultdict(set)
for ds,ts in c.execute('select doc_sid,target_sid from p.document_dataset union select doc_sid,target_sid from citation_second'):pairs[ts].add(ds)
registry={s:(p,b,f) for s,p,b,f in c.execute('select sid,path,blob,format from p.source_snapshot')}
sourcepaths={int(s):p for s,p in json.loads(cache.read_text()).items()}
keynames=set('case case_id finding_id test_id model_key model_id model model_path model_file leaf_model leaf_model_path leaf_path blockstate blockstate_path blockstate_file state_path state_id texture texture_path png_path png_id resource_id source_path asset_path path file filename block block_id texture_id name material material_id'.split())
code=re.compile(r'`([A-Za-z0-9_./:-]{3,180})`')
ident=re.compile(r'(?<![A-Za-z0-9_./:-])(?:[SV]\d{2,3}|[a-z0-9_.-]+:(?:[a-z0-9_.-]+/)*[a-z0-9_.-]+|(?:assets/|models/|blockstates/|textures/)[A-Za-z0-9_./-]+\.(?:json|png))(?![A-Za-z0-9_./:-])')
doc_tokens={}
for ds in set().union(*pairs.values()):
 ls=(docs/str(ds)).read_text(encoding='utf-8-sig').splitlines();d=collections.defaultdict(list);fence=False
 for ln,line in enumerate(ls,1):
  if line.lstrip().startswith(('```','~~~')):fence=not fence;continue
  if fence:continue
  for t in set([m[1] for m in code.finditer(line)]+[m[0] for m in ident.finditer(line)]):
   if t.lower() in ('true','false','pass','fail','unknown','null','none','json','csv','png','pending','not_run'):continue
   d[t].append((ln,line))
 doc_tokens[ds]=d
CJ=lambda value:json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
hashval=lambda value:hashlib.sha256(CJ(value).encode()).hexdigest().upper()
verified_status={'equivalent_proved','merged','single_logical_scope','verified','verified_distinct_declaration','verified_distinct_derived','verified_existing_literal_scope','verified_single_logical_scope'}
totals=collections.Counter()
for sid in sorted(pairs):
 p,blob,fmt=registry[sid]
 if fmt!='TABLE' or sid not in sourcepaths:continue
 raw=Path(sourcepaths[sid]).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob
 h=hashlib.sha256(raw).hexdigest()
 try:
  body=lzma.decompress(raw) if p.endswith('.xz') else gzip.decompress(raw) if p.endswith('.gz') else raw
  fname=re.sub(r'\.(xz|gz)$','',p)
  if not fname.endswith(('.csv','.tsv')):continue
  reader=csv.reader(io.StringIO(body.decode('utf-8-sig')),delimiter='\t' if fname.endswith('.tsv') else ',')
  header=next(reader);ix=[i for i,v in enumerate(header) if v.lower() in keynames]
  if not ix:continue
  keys=collections.defaultdict(set);values={}
  wanted=set().union(*(doc_tokens[ds].keys() for ds in pairs[sid]))
  rowcount=0
  for rn,row in enumerate(reader,1):
   rowcount=rn
   if len(row)!=len(header):continue
   touched=False
   for i in ix:
    if row[i] in wanted:keys[row[i]].add((rn,i));touched=True
   if touched:values[rn]=row
 except (UnicodeError,ValueError,StopIteration,EOFError,lzma.LZMAError):continue
 c.execute('insert into row_source_second values(?,?,?,?,?,?,?)',(sid,p,blob,h,rowcount,json.dumps([header[i] for i in ix]),'verified_archive'))
 totals['sources']+=1
 # Exact document token and unique physical row. No representative inferred from repeated key value.
 locs={str(next(iter({r for r,i in hits}))) for t,hits in keys.items() if len({r for r,i in hits})==1}
 if not locs:continue
 state=collections.defaultdict(list)
 for r in c.execute('select a.sec,a.loc,a.col,a.ptr,a.field,hex(a.raw_hash),a.outcome,r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr from b.address_state a join b.address_representative r using(sid,sec,loc,col,ptr) where a.sid=? and a.sec="table"',(sid,)):
  if r[1] in locs:state[r[1]].append(r)
 for ds in pairs[sid]:
  for token in doc_tokens[ds].keys() & keys.keys():
   hits=keys[token];rows={r for r,i in hits}
   if len(rows)!=1:
    for ln,line in doc_tokens[ds][token]:c.execute('insert or ignore into row_anchor_deferred values(?,?,?,?,?,?)',(ds,ln,token,sid,len(rows),'identifier repeats in dataset; no unique row inferred'))
    continue
   rn=next(iter(rows));loc=str(rn);keyfield=header[min(i for r,i in hits)]
   indexed=state[loc];valid=[]
   for r in indexed:
    sec,l,col,ptr,field,expected,outcome,*rep=r
    if outcome not in verified_status or not 0<=col<len(header) or header[col]!=field or ptr:continue
    if hashval(values[rn][col])!=expected:continue
    valid.append(r)
   if not valid:continue
   for ln,line in doc_tokens[ds][token]:
    c.execute('insert into row_anchor_second values(?,?,?,?,?,?,?,?,?)',(ds,ln,token,sid,loc,keyfield,line,len(indexed),len(valid)))
    for sec,l,col,ptr,field,expected,outcome,*rep in valid:
     c.execute('insert or ignore into row_cell_second values('+','.join('?'*16)+')',(ds,ln,token,sid,sec,l,col,ptr,field,expected,outcome,*rep))
c.commit()
sc=lambda q:c.execute(q).fetchone()[0]
v=dict(archive_table_sources_reviewed=sc('select count(*) from row_source_second'),row_anchor_occurrences=sc('select count(*) from row_anchor_second'),row_documents=sc('select count(distinct doc_sid) from row_anchor_second'),unique_dataset_rows=sc('select count(*) from (select distinct target_sid,loc from row_anchor_second)'),verified_row_cell_navigation_pairs=sc('select count(*) from row_cell_second'),unique_indexed_cells=sc('select count(*) from (select distinct target_sid,sec,loc,col,ptr from row_cell_second)'),deferred_repeated_keys=sc('select count(*) from row_anchor_deferred'),claim_equivalences_asserted=0)
v['examples']=[list(r) for r in c.execute('select doc_sid,line_no,token,target_sid,loc,key_field,verified_cells from row_anchor_second order by verified_cells desc limit 15')]
c.executemany('insert into second_receipt values(?,?)',[(k,json.dumps(val,ensure_ascii=False)) for k,val in v.items()]);c.commit()
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)]
for t in ('row_source_second','row_anchor_second','row_cell_second','row_anchor_deferred'):
 with (second.parent/(t+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  cur=c.execute('select * from '+t);w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
(second.parent/'row_verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(v,ensure_ascii=False,indent=2),flush=True)
