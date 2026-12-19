import sqlite3,csv,gzip,lzma,hashlib,json,pathlib,shutil,sys,collections,tempfile,base64
P=pathlib.Path
prior,evidence,out=map(P,sys.argv[1:])
assert not out.exists()
shutil.copyfile(prior,out)
c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-160000')
c.executescript("""
create table recovery3_source(sid integer primary key references source,git_blob text not null,sha256 text not null,format text not null);
create table recovery3_context(sid integer references recovery3_source,sec text,loc text,context_json text not null,primary key(sid,sec,loc)) without rowid;
""")
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
H=lambda x:hashlib.sha256(x.encode()).hexdigest().upper()
def safe(x):
 if isinstance(x,bytes):return {'base64':base64.b64encode(x).decode(),'sqlite_type':'blob'}
 return x
def ptrget(o,ptr):
 for item in ptr.split('/')[1:]:
  k=item.replace('~1','/').replace('~0','~');o=o[int(k)] if isinstance(o,list) else o[k]
 return o
def qident(x):return '"'+x.replace('"','""')+'"'
def csvload(f,path):
 opener=gzip.open if path.endswith('.gz') else lzma.open if path.endswith('.xz') else open
 with opener(f,'rt',encoding='utf-8-sig',newline='') as h:
  rd=csv.reader(h);return next(rd),list(rd)
origin='3F_existing_source_recovery_third'
receipts=[]
for sid,path,blob,n in json.loads((evidence.parent/'sources.json').read_text()):
 f=evidence/str(sid);rec={'sid':sid,'path':path,'target':n,'added':0}
 if not f.exists():rec['error']='missing_blob';receipts.append(rec);continue
 raw=f.read_bytes();sha=hashlib.sha256(raw).hexdigest();git=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 rec.update(blob=blob,sha256=sha)
 if git!=blob:rec['error']='blob_mismatch';receipts.append(rec);continue
 target=c.execute("select sec,loc,col,ptr,field,typ,hex(raw_hash) from unstructured_root where sid=? and reason='no_retained_value_payload'",(sid,)).fetchall()
 assert len(target)==n
 fmt='sqlite' if '.sqlite' in path else 'json' if path.endswith('.json') else 'csv'
 context={};payload=[];selected=[];skipped=collections.Counter();section_data={};tmp=None
 try:
  if fmt=='sqlite':
   tmp=tempfile.TemporaryDirectory();fdb=P(tmp.name)/'source.sqlite'
   fdb.write_bytes(lzma.decompress(raw) if path.endswith('.xz') else gzip.decompress(raw) if path.endswith('.gz') else raw)
   db=sqlite3.connect(fdb.resolve().as_uri()+'?mode=ro',uri=True)
   assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
   for sec in sorted({x[0] for x in target}):
    t=sec.split(':',1)[1]; ti=db.execute(f'pragma table_info({qident(t)})').fetchall();head=[x[1] for x in ti]; pk=[x[1] for x in sorted((x for x in ti if x[5]),key=lambda x:x[5])]
    sql=db.execute('select sql from sqlite_master where type=? and name=?',('table',t)).fetchone()[0]
    rows=db.execute(f'select * from {qident(t)}').fetchall()
    if 'WITHOUT ROWID' in sql.upper():
     ordering='primary_key_order';ordered=db.execute(f'select * from {qident(t)} order by '+','.join(map(qident,pk))).fetchall();assert ordered==rows
    else:
     ordering='rowid_order'; withid=db.execute(f'select rowid,* from {qident(t)} order by rowid').fetchall(); assert [x[1:] for x in withid]==rows and [x[0] for x in withid]==list(range(1,len(rows)+1))
    # Existing root witnesses are typed pairs; verify sampled direct scalar values where available.
    anchors=c.execute("select loc,col,field,value_json from research_value where sid=? and sec=? limit 5000",(sid,sec)).fetchall()
    checked=matched=0
    for loc,col,field,v in anchors:
     if loc.isdigit() and 1<=int(loc)<=len(rows) and 0<=col<len(head) and head[col]==field:
      p=json.loads(v);a=rows[int(loc)-1][col]
      if isinstance(p,list) and len(p)==2:
       checked+=1;matched+=str(a)==str(p[1])
    section_data[sec]=(head,rows,pk,ordering,checked,matched)
   db.close()
  elif fmt=='json': obj=json.loads(raw)
  else: section_data['table']=(*csvload(f,path),[],'1_based_csv_data_row',0,0)
  for sec,loc,col,ptr,field,typ,rh in target:
   try:
    if fmt=='json':
     if sec!='json' or loc!='' or col!=-1:raise ValueError('address_mismatch')
     v=ptrget(obj,ptr); parentptr=ptr.rsplit('/',1)[0];parent=ptrget(obj,parentptr) if parentptr else obj
     code=J(v); hashes={H(code),H(J(code)),H(json.dumps(json.dumps(v,ensure_ascii=False),ensure_ascii=False))}
     if rh and rh not in hashes:raise ValueError('raw_hash_mismatch')
     cloc=parentptr;ctx={'json_parent_pointer':parentptr,'parent':parent}; method='exact_json_pointer_double_encoding_hash' if rh else 'exact_json_pointer';cond={'type':'existing_source_json_context','sid':sid,'parent_pointer':parentptr,'pointer':ptr,'semantic_scope':'address_scoped_only'}
    else:
     head,rows,pk,order,checked,matched=section_data[sec]
     if not loc.isdigit() or not 1<=int(loc)<=len(rows) or not 0<=col<len(head) or col>=len(rows[int(loc)-1]) or head[col]!=field or ptr!='':raise ValueError('address_mismatch')
     row=rows[int(loc)-1];v=safe(row[col]);code=J(v)
     if rh and rh not in {H(code),H(str(v)),H(J(J(v)))}:raise ValueError('raw_hash_mismatch')
     cloc=loc;ctx={'columns':head,'values':[safe(x) for x in row],'ordering':order,'primary_key':{p:safe(row[head.index(p)]) for p in pk}};method='exact_csv_cell' if fmt=='csv' else 'exact_sqlite_ordinal_cell'
     cond={'type':'existing_source_row_context','sid':sid,'section':sec,'row':loc,'column':col,'field':field,'semantic_scope':'address_scoped_only'}
    context[sec,cloc]=J(ctx);cond['context_locator']=cloc
    ev=J({'git_blob':blob,'source_sha256':sha,'method':method,'original_raw_hash':rh or None})
    key=(sid,sec,loc,col,ptr,origin,'self')
    payload.append((*key,6,J(cond),code,ev));selected.append((*key,c.execute('select json_type(?)',(code,)).fetchone()[0],'object'))
   except (ValueError,IndexError,KeyError,TypeError) as e:skipped[str(e)[:100]]+=1
  c.execute('insert into recovery3_source values(?,?,?,?)',(sid,blob,sha,fmt))
  c.executemany('insert into recovery3_context values(?,?,?,?)',((sid,s,l,v) for (s,l),v in context.items()))
  c.executemany('insert into payload values(?,?,?,?,?,?,?,?,?,?,?)',payload);c.executemany('insert into selected values(?,?,?,?,?,?,?,?,?)',selected);c.commit()
  rec.update(added=len(payload),skipped=dict(skipped),context_count=len(context),format=fmt,sections={s:{'rows':len(d[1]),'order':d[3],'anchors':d[4],'matching_anchors':d[5]} for s,d in section_data.items()})
 except Exception as e:
  c.rollback(); rec['error']=repr(e)
 finally:
  if tmp:tmp.cleanup()
 receipts.append(rec);print(rec,flush=True)
(out.parent/'recovery_receipts.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2)); print('total',sum(x['added'] for x in receipts),flush=True)
