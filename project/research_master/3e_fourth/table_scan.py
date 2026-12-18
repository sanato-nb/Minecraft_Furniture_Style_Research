import sqlite3,csv,json,re,collections,io,gzip,lzma
from pathlib import Path
from decimal import Decimal,InvalidOperation
p=sqlite3.connect('stage3e_first/linked_3e.sqlite')
reg=dict(p.execute('select sid,path from source_snapshot'))
pairs=collections.defaultdict(set)
for path,t in [('stage3e_first/linked_3e.sqlite','citation'),('stage3e_second/linked_3e_second.sqlite','citation_second'),('stage3e_third/linked_3e_third.sqlite','citation_third')]:
 c=sqlite3.connect(path)
 for a,b in c.execute('select distinct doc_sid,target_sid from '+t):pairs[a].add(b)
bundle=Path(__file__).resolve().parent/'evidence_cache'
cache={int(f.name):str(f) for f in bundle.iterdir() if f.is_file()} if bundle.is_dir() else {int(k):v for k,v in json.load(open('stage3e_third/source_cache.json')).items()}
def clean(s):return s.strip().strip('*`').strip()
def decimal(s):
 try:return Decimal(clean(s).replace(',',''))
 except:return None
def equal(a,b):
 x,y=decimal(a),decimal(b);return x is not None and y is not None and x.is_finite() and y.is_finite() and x==y
def read(s):
 try:
  raw=Path(cache[s]).read_bytes()
  if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
  if raw[:6]==b'\xfd7zXZ\x00':raw=lzma.decompress(raw)
  return list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t' if '.tsv' in reg[s] else ','))
 except:return []
def tables(ds):
 lines=Path('stage3e_first/documents/'+str(ds)).read_text(encoding='utf-8-sig').splitlines()
 i=0
 while i<len(lines)-1:
  if lines[i].startswith('|') and re.match(r'^\|[ :|-]+\|\s*$',lines[i+1]):
   header=[clean(x) for x in lines[i].strip().strip('|').split('|')];rows=[];start=i+1;i+=2
   while i<len(lines) and lines[i].startswith('|'):
    row=[clean(x) for x in lines[i].strip().strip('|').split('|')]
    if len(row)==len(header):rows.append((i+1,row))
    i+=1
   if rows:yield start,header,rows
  else:i+=1
if __name__=='__main__':
 for ds,targets in pairs.items():
  tt=list(tables(ds))
  if not tt:continue
  for sid in targets & cache.keys():
   s=read(sid)
   if len(s)<2 or len(s[0])<2 or len(s)>20000:continue
   h=s[0]
   for ln,hd,rows in tt:
    for k in range(len(h)):
     found=collections.defaultdict(list)
     for i,r in enumerate(s[1:],1):
      if len(r)==len(h):found[clean(r[k])].append((i,r))
     matches=[(r,found[r[0]][0]) for _,r in rows if len(found[r[0]])==1]
     if len(matches)<2 or len(matches)<len(rows)*.6:continue
     m=[]
     for j in range(1,len(hd)):
      for l in range(len(h)):
       if l==k:continue
       n=sum(equal(r[j],v[l]) for r,(i,v) in matches)
       if n>=2 and n>=len(matches)*.7:m.append((j,l,hd[j],h[l],n))
     if m:print(ds,sid,ln,'key',h[k],len(matches),'/',len(rows),reg[ds].split('/')[-1],reg[sid].split('/')[-1],m,flush=True)
