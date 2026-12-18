import sys
sys.path.insert(0,'stage3e_fifth')
from scan_fifth import *
R=Path('stage3e_sixth')
for f in (R/'evidence_cache').iterdir():
 if f.is_file() and f.name.isdigit():cache[int(f.name)]=f
def flatten(d,p=''):
 if isinstance(d,dict):
  for k,v in d.items():yield from flatten(v,p+'/'+k.replace('~','~0').replace('/','~1'))
 elif type(d) in (int,float):yield p,d
def obj(sid):return json.loads(raw(sid))
def lookup(obj,pointer):
 for k in pointer[1:].split('/'):
  obj=obj[k.replace('~1','/').replace('~0','~')]
 return obj
if __name__=='__main__':
 prev=sqlite3.connect('stage3e_fifth/linked_3e_fifth.sqlite')
 done={(ds,sid,p) for ds,sid,p in prev.execute('select doc_sid,target_sid,pointer from scalar_review_fifth')}
 for x in json.loads((R/'summary_candidates.json').read_text()):
  ds,sid=x['ds'],x['sid'];d=obj(sid)
  if not isinstance(d,dict):continue
  scal=[(p,v) for p,v in flatten(d) if (ds,sid,p) not in done and type(v)==int]
  if not scal:continue
  print('\n',ds,sid,reg[ds][0].split('/')[-2],len(scal),sep='\t')
  print(' | '.join(f'{p}={v}' for p,v in scal if v>0)[:3500])
