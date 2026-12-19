import sqlite3, pathlib, json, re, csv, gzip, lzma, io, hashlib, collections
from pathlib import Path
P=sqlite3.connect('stage3e_first/linked_3e.sqlite')
reg={s:(p,b,f) for s,p,b,f in P.execute('select sid,path,blob,format from source_snapshot')}
pairs=collections.defaultdict(set); occurrences=[]
for n,t in [('first','citation'),('second','citation_second'),('third','citation_third'),('fourth','citation_fourth')]:
 path={'first':'linked_3e.sqlite'}.get(n,'linked_3e_'+n+'.sqlite')
 c=sqlite3.connect('stage3e_'+n+'/'+path)
 for ds,sid,ln,tk,ex in c.execute('select doc_sid,target_sid,line_no,token,excerpt from '+t):
  pairs[ds].add(sid);occurrences.append((ds,sid,ln,tk,ex))
cache={}
for d in sorted(Path('.').glob('evidence*'))+[Path('stage3e_third/fetched'),Path('stage3e_fourth/evidence_cache')]:
 if not d.is_dir():continue
 for f in d.iterdir():
  if f.is_file() and f.name.isdigit():cache[int(f.name)]=f
for s,f in json.load(open('stage3e_third/source_cache.json')).items():
 if Path(f).is_file():cache[int(s)]=Path(f)
bundle=Path(__file__).parent/'evidence_cache'
if bundle.is_dir():
 for f in bundle.iterdir():
  if f.is_file() and f.name.isdigit():cache[int(f.name)]=f
def sha_blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def raw(sid):
 b=cache[sid].read_bytes()
 if sha_blob(b)!=reg[sid][1]:raise ValueError('blob mismatch')
 return b
def doc(ds):
 b=Path('stage3e_first/documents/'+str(ds)).read_bytes();assert sha_blob(b)==reg[ds][1]
 return b.decode('utf-8-sig').splitlines()
def tbl(sid):
 b=raw(sid)
 if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
 if b[:6]==b'\xfd7zXZ\x00':b=lzma.decompress(b)
 rs=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t' if '.tsv' in reg[sid][0] else ',',strict=True))
 if not rs or not rs[0] or any(len(r)!=len(rs[0]) for r in rs[1:]):raise ValueError('nonrectangular')
 return rs
def count_candidates():
 counts={}
 for sid in set(s for _,s,*_ in occurrences)&cache.keys():
  if reg[sid][2]!='TABLE':continue
  try:
   rs=tbl(sid);counts[sid]=(len(rs)-1,len(rs[0]))
  except Exception:pass
 seen=set()
 for ds,sid,ln,tk,ex in occurrences:
  if sid not in counts or (ds,sid,ln) in seen:continue
  seen.add((ds,sid,ln));n,cols=counts[sid]
  # Candidate only; manually confirm explicit row count or named unit in each line.
  name=reg[sid][0].split('/')[-1]
  if name not in ex:continue
  pos=ex.index(name);part=ex[max(0,pos-90):pos]+ex[pos+len(name):pos+len(name)+100]
  nums=[int(x.replace(',','')) for x in re.findall(r'(?<![\d.])\d[\d,]*(?![\d.])',part)]
  if n in nums and n>0:print(ds,sid,ln,n,cols,ex,sep='\t')
if __name__=='__main__':count_candidates()
