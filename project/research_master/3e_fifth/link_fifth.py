"""3-E fifth: explicit report counts, selected JSON summary fields, table cells and summary/ledger row counts.
Run from project root. No source content/3D decision writes."""
from scan_fifth import *
from json_selection import M
from decimal import Decimal
from table_candidates import tables
from functools import lru_cache
R=Path('stage3e_fifth');O=R/'linked_3e_fifth.sqlite';assert not O.exists()
assert hashlib.file_digest(open('stage3e_fourth/linked_3e_fourth.sqlite','rb'),'sha256').hexdigest()=='c18ceee3b30e334ee2a8ec232f8db07a9e3dc4cc9db420b35969a23ec6e57b72'
base=sqlite3.connect('file:integrated_thirtysecond.sqlite?immutable=1',uri=True)
c=sqlite3.connect(O)
c.executescript("""
create table source_fifth(sid integer primary key,path text,blob text,sha256 text,cache_path text,format text);
create table aggregate_review_fifth(doc_sid int,target_sid int,line_no int,claim_type text,report_value int,actual_value int,rows int,cols int,indexed_rows int,verified_indexed_rows int,indexed_cells int,status text,excerpt text,primary key(doc_sid,target_sid,line_no,claim_type)) without rowid;
create table scalar_review_fifth(doc_sid int,target_sid int,line_no int,pointer text,report_value int,source_value int,value_sha256 text,status text,excerpt text,primary key(doc_sid,target_sid,line_no,pointer)) without rowid;
create table cell_review_fifth(doc_sid int,target_sid int,line_no int,report_col int,source_field text,row_key text,report_value text,source_value text,loc text,col int,value_sha256 text,db_hash text,outcome text,rep_sid int,rep_sec text,rep_loc text,rep_col int,rep_ptr text,status text,primary key(doc_sid,target_sid,line_no,report_col,source_field)) without rowid;
create table summary_ledger_review_fifth(summary_sid int,pointer text,ledger_sid int,summary_rows int,actual_rows int,status text,primary key(summary_sid,pointer)) without rowid;
""")
occset={(ds,sid,ln) for ds,sid,ln,*_ in occurrences}
def pin(sid):
 b=raw(sid);path,blob,fmt=reg[sid]
 c.execute('insert or ignore into source_fifth values(?,?,?,?,?,?)',(sid,path,blob,hashlib.sha256(b).hexdigest(),str(cache[sid]),fmt))
 return b
@lru_cache(maxsize=256)
def shape(sid):
 pin(sid)
 if reg[sid][0].endswith('.jsonl'):
  rows=[json.loads(x) for x in raw(sid).decode('utf-8-sig').splitlines() if x.strip()]
  assert all(isinstance(x,dict) for x in rows)
  return len(rows),None
 r=tbl(sid);return len(r)-1,len(r[0])
@lru_cache(maxsize=None)
def coverage(sid):
 return base.execute("""select count(distinct loc),count(distinct case when outcome not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope') then loc end),count(*) from address_state where sid=? and sec='table'""",(sid,)).fetchone()
def nums(line):return [int(x.replace(',','')) for x in re.findall(r'\d[\d,]*',line)]
def insert_count(ds,sid,ln,n,ex,decision):
 assert (ds,sid,ln) in occset and doc(ds)[ln-1]==ex
 assert n in nums(ex)
 if decision!='explicit_file_population':
  row=(ds,sid,ln,'data_rows',n,None,None,None,None,None,None,'deferred_scope_not_explicit',ex)
 else:
  try:
   nr,nc=shape(sid);ir,vr,ic=coverage(sid)
   row=(ds,sid,ln,'data_rows',n,nr,nr,nc,ir,vr,ic,'source_count_verified' if n==nr else 'deferred_count_mismatch',ex)
  except Exception:
   row=(ds,sid,ln,'data_rows',n,None,None,None,None,None,None,'deferred_source_unavailable',ex)
 c.execute('insert into aggregate_review_fifth values('+','.join('?'*13)+')',row)
 # Explicit row x column dimensions, only named exact file shape directly associated.
 if row[-2]=='source_count_verified' and row[7] is not None and (ds,sid,ln)!=(1105,1101,27):
  nc=row[7]
  bn=reg[sid][0].split('/')[-1]
  # Require directly adjacent shape after filename, or precise markdown link label.
  pat=re.escape(bn)+r'`?\s*(?:\*\*)?([\d,]+)\s*(?:행\s*)?[×x]\s*([\d,]+)\s*(?:열)?'
  m=re.search(pat,ex)
  if not m:
   m=re.search(r'\[([^\]]+)\]\([^)]*'+re.escape(bn)+r'\)',ex)
   if m:m=re.search(r'([\d,]+)행\s*[·×x]\s*([\d,]+)열',m[1])
  if m and int(m[1].replace(',',''))==n:
   expected=int(m[2].replace(',',''))
   c.execute('insert into aggregate_review_fifth values('+','.join('?'*13)+')',(ds,sid,ln,'columns',expected,nc,n,nc,*coverage(sid),'source_count_verified' if expected==nc else 'deferred_count_mismatch',ex))
   c.execute('insert into aggregate_review_fifth values('+','.join('?'*13)+')',(ds,sid,ln,'data_cells',n*expected,n*nc,n,nc,*coverage(sid),'source_count_verified' if expected==nc else 'deferred_count_mismatch',ex))
for r in csv.DictReader((R/'count_selection.csv').open()):
 insert_count(int(r['doc_sid']),int(r['target_sid']),int(r['line_no']),int(r['report_rows']),r['excerpt'],r['scope_decision'])
for r in json.loads((R/'remote_candidates.json').read_text()):
 insert_count(r['doc_sid'],r['target_sid'],r['line_no'],r['report_rows'],r['excerpt'],r['scope_decision'])
# explicit JSONL count, no source object value extraction
insert_count(1611,1623,26,884,doc(1611)[25],'explicit_file_population')
# Report explicitly counts three colormap lookup fields, not total ledger columns.
sid=1101; ds=1105; ln=27; ex=doc(ds)[ln-1]; h,*rows=tbl(sid)
fields=['foliage_colormap_rgb','grass_colormap_rgb','dry_foliage_colormap_rgb']
indices=[h.index(f) for f in fields]
n=sum(bool(re.fullmatch(r'#[0-9A-Fa-f]{6}',r[i])) for r in rows for i in indices)
assert len(rows)==65 and n==195
for kind,expected,actual in [('colormap_lookup_fields',3,len(indices)),('colormap_lookup_cells',195,n)]:
 c.execute('insert into aggregate_review_fifth values('+','.join('?'*13)+')',(ds,sid,ln,kind,expected,actual,len(rows),len(h),*coverage(sid),'source_count_verified',ex))
# exact JSON scalar evidence. JSON summary fields are outside the raw address index for this scope;
# store in additive claim table, do not create original source address entries.
@lru_cache(maxsize=None)
def jdoc(sid):return json.loads(pin(sid))
for ds,sid,ln,ps in M:
 assert sid in pairs[ds];ex=doc(ds)[ln-1]
 for ptr,n in ps.items():
  assert n in nums(ex)
  val=jdoc(sid)
  for k in ptr[1:].split('/'):val=val[k.replace('~1','/').replace('~0','~')]
  assert type(val)==int
  h=hashlib.sha256(json.dumps(val,separators=(',',':')).encode()).hexdigest()
  c.execute('insert into scalar_review_fifth values(?,?,?,?,?,?,?,?,?)',(ds,sid,ln,ptr,n,val,h,'source_scalar_verified' if n==val else 'deferred_mismatch',ex))
# Selected newly evaluated table fields, keys & units reviewed against report; component parsing strict.
maps=[
(256,257,37,'category',[(1,'nonempty','plain'),(2,'elements','plain'),(3,'rotated_elements','plain'),(4,'flat_elements','plain'),(5,'bbox_outside_models','plain')]),
(1066,1067,14,'texture_id',[(1,'png_bytes','plain'),(2,'visible_pixels','before_space'),(3,'transparent_pixels','plain'),(4,'unique_visible_rgb','plain'),(5,'transparent_internal_holes_4conn','plain'),(6,'dominant_rgb','plain')]),
(1211,1216,26,'wood',[(3,'transparent_texels','plain'),(4,'alpha_mismatch_180','plain'),(5,'RGBA_equal_180','out_of_256')]),
# Additional, previously untested representative RGB corresponding to same directly cited v4 source.
(778,1308,26,'texture_id',[(5,'dominant_rgb','plain')])]
for ds,sid,ln,key,ms in maps:
 assert sid in pairs[ds];doc(ds);pin(sid)
 h,*rr=tbl(sid);ki=h.index(key);idx=collections.defaultdict(list)
 for i,r in enumerate(rr,1):idx[r[ki]].append((i,r))
 _,hd,rows=next(x for x in tables(ds) if x[0]==ln)
 for j,f,mode in ms:
  col=h.index(f)
  for l,row in rows:
   rv=row[j];keyval=row[0];loc=sv=sh=dh=oc=None;rep=[None]*5
   if mode=='before_space':rv=rv.split(' ')[0]
   if mode=='out_of_256':
    rv,den=rv.split('/');assert den=='256'
   candidates=idx[keyval];status='deferred_key'
   if len(candidates)==1:
    i,r=candidates[0];loc=str(i);sv=r[col]
    sh=hashlib.sha256(json.dumps(sv,ensure_ascii=False,separators=(',',':')).encode()).hexdigest().upper()
    try:eq=Decimal(rv.replace(',',''))==Decimal(sv)
    except:eq=rv==sv
    if not eq:status='deferred_value_mismatch'
    else:
     a=base.execute("""select a.field,hex(a.raw_hash),a.outcome,r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr from address_state a join address_representative r using(sid,sec,loc,col,ptr) where a.sid=? and a.sec='table' and a.loc=? and a.col=? and a.ptr=''""",(sid,loc,col)).fetchone()
     if not a:status='source_verified_no_address'
     else:
      field,dh,oc,*rep=a
      if field==f and dh==sh and oc not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope'):status='integrated_verified'
      elif field==f and not dh and oc=='merged':status='source_verified_address_only'
      else:status='deferred_db_field_hash_or_outcome'
   c.execute('insert into cell_review_fifth values('+','.join('?'*19)+')',(ds,sid,l,j,f,keyval,rv,sv,loc,col,sh,dh,oc,*rep,status))
# Explicit JSON keys naming sibling ledger files. Not a document claim; count consistency between existing sources.
summ=133;summ_path=Path(reg[summ][0]).parent
by_path={v[0]:s for s,v in reg.items()}
for fn,n in jdoc(summ)['rows_by_file'].items():
 sid=by_path.get(str(summ_path/fn));ptr='/rows_by_file/'+fn.replace('~','~0').replace('/','~1')
 if sid is None:continue
 try:a,_=shape(sid);st='source_count_verified' if a==n else 'deferred_count_mismatch'
 except Exception:a=None;st='deferred_source_unavailable'
 c.execute('insert into summary_ledger_review_fifth values(?,?,?,?,?,?)',(summ,ptr,sid,n,a,st))
c.commit()
for t in ['source_fifth','aggregate_review_fifth','scalar_review_fifth','cell_review_fifth','summary_ledger_review_fifth']:
 cur=c.execute('select * from '+t)
 with (R/(t+'.csv')).open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
for t in ['aggregate_review_fifth','scalar_review_fifth','cell_review_fifth','summary_ledger_review_fifth']:
 print(t,c.execute('select status,count(*) from '+t+' group by status').fetchall())
print('unique sources',c.execute('select count(*) from source_fifth').fetchone())
print('indexed scope',c.execute("select sum(rows),sum(indexed_rows),sum(verified_indexed_rows),sum(indexed_cells) from (select distinct target_sid,rows,indexed_rows,verified_indexed_rows,indexed_cells from aggregate_review_fifth where status='source_count_verified' and claim_type='data_rows')").fetchone())
assert c.execute('pragma integrity_check').fetchall()==[('ok',)]
