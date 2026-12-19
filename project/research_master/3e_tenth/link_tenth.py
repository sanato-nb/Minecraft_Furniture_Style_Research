"""Replay new D evidence only. Prior checkpoints remain immutable."""
import csv,hashlib,json,sqlite3,sys,collections
from pathlib import Path
root,out=map(lambda x:Path(x).resolve(),sys.argv[1:3])
regdb=sqlite3.connect(root/'stage3e_first/linked_3e.sqlite')
reg={s:(p,b,f) for s,p,b,f in regdb.execute('select sid,path,blob,format from source_snapshot')}
n=sqlite3.connect(root/'stage3e_ninth/linked_3e_ninth.sqlite')
c=sqlite3.connect(root/'stage3e_eighth/linked_3e_eighth.sqlite')
assert hashlib.file_digest((root/'stage3e_ninth/linked_3e_ninth.sqlite').open('rb'),'sha256').hexdigest()=='26b57edfee90e5c1ad37ff1548b185899056147e108813f7ad7dc936aa4f6bf6'
used={}
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def raw(s):
 b=(out/'evidence_cache'/str(s)).read_bytes()
 p,h,f=reg[s];assert blob(b)==h,(s,p,blob(b),h)
 used[s]=(s,p,h,f,hashlib.sha256(b).hexdigest());return b
def rows(s):return list(csv.DictReader(raw(s).decode('utf-8-sig').splitlines()))
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def props(s):return dict(x.split('=',1) for x in s.split(',')) if s not in ('','<empty>') else {}
original={}
source_batches=[*range(1640,1654),*range(1676,1682),*range(1686,1703),*range(1717,1734),*range(1748,1765)]
for sid in source_batches:
 for loc,r in enumerate(json.loads(raw(sid))['sources'],1):
  p=r['path']; h=r.get('git_blob_sha',r.get('actual_sha')); b=r['json_text'].encode()
  assert blob(b)==h and r.get('expected_sha',h)==h,(sid,loc,p)
  assert p not in original,p
  original[p]=(sid,loc,h,json.loads(b))
old={(s,l):(p,int(ri),int(ai),json.loads(opt)) for s,l,p,ri,ai,opt in n.execute("select rule_sid,rule_loc,source_path,rule_index,alternative_index,option from d_rule_ninth where status='verified_recorded_apply'")}
R=[]; seen=collections.defaultdict(set)
for sid in (1654,1669,1703,1734,1765):
 for loc,r in enumerate(rows(sid),1):
  k=(sid,loc)
  if k not in old:continue
  p,ri,ai,opt=old[k]; dif=[]; osid=oloc=0; h=''
  if p!=r['blockstate_path'] or ri!=int(r['rule_index']) or ai!=int(r.get('alternative_index',r.get('option_index'))):dif.append('prior_identity')
  if p not in original:dif.append('missing_original')
  else:
   osid,oloc,h,j=original[p]
   try:
    typ=r['rule_type']
    if typ=='variants':
     oc,oa=list(j['variants'].items())[ri];oc=props(oc);rc=props(r['variant_key'])
    elif typ=='multipart':
     rule=j['multipart'][ri];oc=rule.get('when',{});oa=rule['apply'];rc=json.loads(r['multipart_when_json'] or '{}')
    else:raise ValueError(typ)
    oa=oa if isinstance(oa,list) else [oa]; a=oa[ai]
    if h!=r['blockstate_sha']:dif.append('blockstate_sha')
    if oc!=rc:dif.append('condition')
    if a!=json.loads(r['raw_apply']):dif.append('raw_apply')
    if len(oa)!=opt['alternative_count'] or a['model']!=opt['model_ref']:dif.append('option')
    for f in ('x','y','uvlock','weight'):
     if (f in a,a.get(f))!=(opt[f+'_explicit'],opt[f+'_value']):dif.append(f)
    seen[p].add((ri,ai))
   except (KeyError,IndexError,ValueError,TypeError):dif.append('rule_lookup')
  R.append([sid,loc,p,ri,ai,osid,oloc,h,enc(dif),'verified_original' if not dif else 'deferred'])
assert len(R)==len(old)
bad=set()
for p,(_,_,_,j) in original.items():
 rules=list(j['variants'].values()) if 'variants' in j else [x['apply'] for x in j['multipart']]
 expect={(i,k) for i,a in enumerate(rules) for k in range(len(a) if isinstance(a,list) else 1)}
 if seen[p]!=expect:bad.add(p)
for r in R:
 if r[2] in bad:r[-2]=enc(json.loads(r[-2])+['original_coverage']);r[-1]='deferred'
slots={}
for s in (1522,1534,1547,1560,1583):
 for i,r in enumerate(rows(s),1):
  key=(r['leaf_path'],r['slot'],reg[s][0],reg[s][1]);assert key not in slots
  slots[key]=(s,i,r)
proof={(s,l):(p,k,status) for s,l,p,k,status in c.execute('select binding_sid,binding_loc,source_path,slot,status from c_binding_eighth')}
png={r['png_path']:(i,r) for i,r in enumerate(rows(1571),1)}
pngproof={(p,sha,rgba) for p,sha,rgba in c.execute("select png_path,png_sha,rgba_sha256 from c_png_eighth where status='verified'")}
T=[]
for s in (1659,1708,1739,1770):
 for i,r in enumerate(rows(s),1):
  p,k=r['model_path'],r['slot'];d=[];bs=bl=ps=pl=0;pn='';rgba=''
  b=slots.get((p,k,r['C_binding_file'],r['C_binding_blob_sha']))
  if not b:d.append('binding_identity')
  else:
   bs,bl,q=b
   for a,z in [('model_git_sha','leaf_sha'),('resolved_texture','resolved_texture'),('binding_status','status')]:
    if r[a]!=q[z]:d.append(a)
   v=proof.get((bs,bl))
   if not v or v[:2]!=(p,k) or not v[2].startswith('verified'):d.append('prior_binding')
  if r['D_new_PNG_RGBA_decoded']!='0':d.append('unexpected_new_png')
  if b and r['binding_status']=='resolved':
   ns,sep,tx=r['resolved_texture'].partition(':')
   if not sep:tx=ns;ns='minecraft'
   candidate=f'1.21.11/assets/{ns}/textures/{tx}.png'
   if candidate in png:
    ix,q=png[candidate]
    if (candidate,q['png_sha'],q['rgba_sha256']) in pngproof:ps,pl,pn,rgba=1571,ix,candidate,q['rgba_sha256']
  status='deferred' if d else 'verified_binding_png_prior' if ps else 'verified_binding_only'
  T.append([s,i,p,k,bs,bl,r['binding_status'],r['resolved_texture'],ps,pl,pn,rgba,enc(d),status])
db=sqlite3.connect(out/'linked_3e_tenth.sqlite')
def emit(t,cols,data):
 cols=cols.split()
 db.execute('create table '+t+' ('+','.join(k+' '+('integer' if k.endswith(('_sid','_loc','_index')) or k=='sid' else 'text')+' not null' for k in cols)+', primary key ('+','.join(cols[:2])+'))')
 db.executemany('insert into '+t+' values ('+','.join('?' for k in cols)+')',data)
 with (out/(t+'.csv')).open('w',newline='') as f:w=csv.writer(f);w.writerow(cols);w.writerows(data)
emit('d_original_tenth','rule_sid rule_loc source_path rule_index alternative_index original_sid original_loc original_blob differences status',R)
emit('d_texture_tenth','texture_sid texture_loc model_path slot binding_sid binding_loc binding_status resolved_texture png_sid png_loc png_path rgba_sha256 differences status',T)
emit('source_tenth','sid path blob format sha256',sorted(used.values()))
db.commit()
assert db.execute('pragma integrity_check').fetchone()==('ok',)
stats={t:dict(db.execute('select status,count(*) from '+t+' group by status')) for t in ('d_original_tenth','d_texture_tenth')}
report=dict(records=stats,sources=len(used),original_documents=len(original),incomplete_original_documents=len(bad),integrity='ok',new_extraction=0,texture_png_proof='prior C evidence only; no fresh PNG decode, D ledger does not assert a PNG hash',prior_rule_review='original evidence upgrades recorded apply; not new rule values')
(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
for t in stats:print(t,db.execute("select differences,count(*) from "+t+" where status='deferred' group by differences").fetchall())
