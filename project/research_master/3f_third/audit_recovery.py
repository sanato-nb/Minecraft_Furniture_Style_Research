import sqlite3,sys,pathlib,csv,gzip,lzma,json,hashlib,tempfile,base64,collections
P=pathlib.Path
db,evidence=map(P,sys.argv[1:]);c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def ptr(o,p):
 for k in p.split('/')[1:]:
  k=k.replace('~1','/').replace('~0','~');o=o[int(k)] if isinstance(o,list) else o[k]
 return o
def safe(x):return {'base64':base64.b64encode(x).decode(),'sqlite_type':'blob'} if isinstance(x,bytes) else x
def ident(x):return '"'+x.replace('"','""')+'"'
origin='3F_existing_source_recovery_third'
cnt=collections.Counter()
for sid,path,blob,sha,fmt in c.execute('select sid,path,git_blob,sha256,recovery3_source.format from recovery3_source join source using(sid)'):
 f=evidence/str(sid);raw=f.read_bytes()
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob and hashlib.sha256(raw).hexdigest()==sha
 cnt['source_hashes']+=1
 if fmt=='json': doc=json.loads(raw)
 elif fmt=='csv':
  op=gzip.open if path.endswith('.gz') else lzma.open if path.endswith('.xz') else open
  with op(f,'rt',encoding='utf-8-sig',newline='') as h:
   reader=csv.reader(h);header=next(reader);rows=list(reader)
 else:
  temp=tempfile.TemporaryDirectory();p=P(temp.name)/'db';p.write_bytes(lzma.decompress(raw));s=sqlite3.connect(p)
  tables={}
  for sec, in c.execute('select distinct sec from payload where sid=? and origin=?',(sid,origin)):
   t=sec.split(':',1)[1]; info=s.execute(f'pragma table_info({ident(t)})').fetchall();heads=[x[1] for x in info];pk=[x[1] for x in sorted((x for x in info if x[5]),key=lambda x:x[5])]
   # Independently enumerate primary-key order for every table; rowid order for regular tables must agree.
   a=s.execute(f'select * from {ident(t)} order by '+','.join(map(ident,pk))).fetchall()
   assert a==s.execute(f'select * from {ident(t)}').fetchall()
   tables[sec]=(heads,a)
  s.close();temp.cleanup()
 for sec,loc,col,pointer,field,rh,value,condition in c.execute('select p.sec,p.loc,p.col,p.ptr,r.field,hex(r.raw_hash),p.value_json,p.condition_json from payload p join root r using(sid,sec,loc,col,ptr) where p.sid=? and p.origin=?',(sid,origin)):
  if fmt=='json':
   v=ptr(doc,pointer);ctx=ptr(doc,pointer.rsplit('/',1)[0]);cloc=pointer.rsplit('/',1)[0]
   actual=json.loads(c.execute('select context_json from recovery3_context where sid=? and sec=? and loc=?',(sid,sec,cloc)).fetchone()[0]);assert actual['parent']==ctx
  else:
   h,rs=(header,rows) if fmt=='csv' else tables[sec];assert h[col]==field;v=safe(rs[int(loc)-1][col])
  assert J(v)==value,(sid,sec,loc,col,pointer)
  if rh:
   candidates=[J(v),J(J(v)),str(v),json.dumps(json.dumps(v,ensure_ascii=False),ensure_ascii=False)]
   assert rh in {hashlib.sha256(x.encode()).hexdigest().upper() for x in candidates}
   cnt['retained_raw_hash_match']+=1
  cnt[fmt]+=1
print(dict(cnt));assert sum(cnt[k] for k in ('csv','sqlite','json'))==91688
(db.parent/'independent_audit.json').write_text(json.dumps(dict(cnt),indent=2))
