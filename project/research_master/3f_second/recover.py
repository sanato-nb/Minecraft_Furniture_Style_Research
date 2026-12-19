import sqlite3,csv,gzip,lzma,hashlib,json,pathlib,shutil,sys,collections
from decimal import Decimal,InvalidOperation
P=pathlib.Path
base=P(sys.argv[1]); evidence=P(sys.argv[2]); out=P(sys.argv[3]); refs=P(sys.argv[4])
assert not out.exists()
shutil.copyfile(base,out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-160000')
c.executescript("""
create table recovery_source(sid integer primary key references source,git_blob text not null,sha256 text not null,header_json text not null,row_count integer not null,alignment_json text not null);
create table recovery_row(sid integer references recovery_source,loc text,row_json text not null,primary key(sid,loc)) without rowid;
""")
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
cache={sid:P(f) for sid,n,path,f in json.loads((evidence.parent/'cache.json').read_text())}
cache.update({int(f.name):f for f in evidence.iterdir() if f.name.isdigit()})
report=[]
origin='3F_existing_source_row_recovery'
for sid,f in sorted(cache.items()):
 path,blob=c.execute('select path,blob from source where sid=?',(sid,)).fetchone()
 raw=f.read_bytes(); sha=hashlib.sha256(raw).hexdigest()
 got=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if got!=blob: report.append({'sid':sid,'error':'blob_mismatch'});continue
 opener=gzip.open if path.endswith('.gz') else lzma.open if path.endswith('.xz') else open
 with opener(f,'rt',encoding='utf-8-sig',newline='') as h:
  reader=csv.reader(h); header=next(reader); rows=list(reader)
 # Validate the entire missing population's row/column indexing against the original source's exact header.
 target=c.execute("select sec,loc,col,ptr,field,hex(raw_hash) from unstructured_root where sid=? and reason='no_retained_value_payload' and sec='table'",(sid,)).fetchall()
 if not target:continue
 def aligned(loc,col,field):
  return loc.isdigit() and 1<=int(loc)<=len(rows) and 0<=col<len(header) and col<len(rows[int(loc)-1]) and header[col]==field
 invalid=sum(not aligned(loc,col,field) or ptr!='' for sec,loc,col,ptr,field,rh in target)
 # Independent existing payload witnesses. Exact text/JSON or equal decimal values establish row numbering.
 anchor_count=0;anchor_match=0;anchor_rows=set()
 def match(v,p):
  if v==p:return True
  try:
   vj=json.loads(v)
   if vj==p:return True
  except:pass
  try:return Decimal(v)==Decimal(str(p))
  except: return False
 for loc,col,field,val in c.execute("select loc,col,field,value_json from research_value where sid=? and sec='table' and ptr='' limit 6000",(sid,)):
  if not aligned(loc,col,field): continue
  anchor_count+=1
  if match(rows[int(loc)-1][col],json.loads(val)):
   anchor_match+=1;anchor_rows.add(loc)
 # Raw-value hash is absent in most historical CSV roots. Where present, require exact recognized encoding.
 c.execute('insert into recovery_source values(?,?,?,?,?,?)',(sid,blob,sha,J(header),len(rows),J({'address_header_mismatches':invalid,'existing_value_witnesses':anchor_count,'matching_witnesses':anchor_match,'matching_witness_rows':len(anchor_rows),'row_index':'1-based data row, 0-based column','identity':'fixed Git blob + exact registered row/field address'})))
 payload=[]; selected=[]; rowset={}; skipped=collections.Counter()
 for sec,loc,col,ptr,field,rh in target:
  if not aligned(loc,col,field) or ptr!='':skipped['address_mismatch']+=1;continue
  v=rows[int(loc)-1][col]; val=J(v)
  if rh:
   hashes={hashlib.sha256(x.encode()).hexdigest().upper() for x in (v,val,json.dumps(v))}
   if rh not in hashes:skipped['raw_hash_not_matched']+=1;continue
  rowset[loc]=J(rows[int(loc)-1])
  condition=J({'type':'existing_source_row_context','sid':sid,'row':loc,'column':col,'field':field,'semantic_scope':'address_scoped_only'})
  ev=J({'git_blob':blob,'source_sha256':sha,'method':'exact_source_cell','original_raw_hash':rh or None})
  key=(sid,sec,loc,col,ptr,origin,'self')
  payload.append((*key,5,condition,val,ev));selected.append((*key,'text','object'))
 c.executemany('insert into recovery_row values(?,?,?)',((sid,l,r) for l,r in rowset.items()))
 c.executemany('insert into payload values(?,?,?,?,?,?,?,?,?,?,?)',payload)
 c.executemany('insert into selected values(?,?,?,?,?,?,?,?,?)',selected);c.commit()
 rec={'sid':sid,'path':path,'blob':blob,'sha256':sha,'rows':len(rows),'target':len(target),'added':len(payload),'skipped':dict(skipped),'address_mismatches':invalid,'anchor_count':anchor_count,'anchor_match':anchor_match,'anchor_rows':len(anchor_rows)}
 report.append(rec);print(rec,flush=True)
with refs.open(encoding='utf-8-sig',newline='') as h:
 for r in csv.DictReader(h):
  assert c.execute('select blob from source where sid=?',(r['target_sid'],)).fetchone()[0]==r['target_blob']
  c.execute('insert into source_citation values(?,?,?,?,?,?)',(int(r['doc_sid']),int(r['target_sid']),int(r['line_no']),r['token'],r['origin_table'],r['method']))
c.commit()
(out.parent/'recovery_receipts.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('total newly recovered',sum(r.get('added',0) for r in report),flush=True)
c.close()
