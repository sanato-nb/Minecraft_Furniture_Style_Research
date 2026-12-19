from pathlib import Path
import sqlite3,hashlib,json,csv,collections,lzma
r=Path(__file__).parent;cache=r/'cache';old=r.parent/'round17/MC_3E_Linked_Cumulative_Seventeenth.sqlite'
pin='176f7f34de2336eb7984c4734e97b6eb156c19f4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
assert sha(old)=='728c5402cf90a7a2cd282ffe6c11f975fbd90eee013c2f5f8e98a13911f8e99a'
db=sqlite3.connect(f'file:{old}?mode=ro',uri=True)
src={s:(p,b) for s,p,b in db.execute('select sid,path,blob from source_snapshot')}
verified={}
for f in cache.iterdir():
 if f.name.isdigit():
  sid=int(f.name);assert blob(f.read_bytes())==src[sid][1]
  verified[sid]=(sid,src[sid][0],src[sid][1],sha(f),f.stat().st_size)
q=list(db.execute("select doc_sid,line_no,token,status,excerpt from reference_review_seventeenth where status in ('HOLD','OUTSIDE_PINNED_ASSET_SCOPE') order by doc_sid,line_no,token"))
assert len(q)==25
for sid,ln,t,st,e in q:
 b=(cache/str(sid)).read_bytes(); h,n=db.execute('select sha256,line_count from document where sid=?',(sid,)).fetchone();assert hashlib.sha256(b).hexdigest()==h
 lines=b.decode('utf-8-sig').splitlines();assert len(lines)==n and lines[ln-1]==e and t in e
def rows(s):return list(csv.DictReader((cache/str(s)).open(encoding='utf-8-sig')))
def js(s):return json.loads((cache/str(s)).read_bytes())
# Independently join all 313 reused bindings: 8 fields and exact source SHA.
bindings=rows(1675);assert len(bindings)==313
cf=['leaf_path','leaf_sha','slot','raw_value','resolved_texture','slot_chain','status','defining_source_path']
df=['model_path','model_git_sha','slot','raw_value','resolved_texture','slot_chain','binding_status','defining_model_path']
join=[];cids=[1534,1547,1560,1583]
for s in cids:
 ix=collections.defaultdict(list)
 for i,x in enumerate(rows(s),2):ix[tuple(x[k] for k in cf)].append(i)
 for i,x in enumerate(bindings,2):
  if x['C_binding_file']!=src[s][0]:continue
  assert x['C_binding_blob_sha']==src[s][1]
  key=tuple(x[k] for k in df);assert len(ix[key])==1
  join.append((i,s,ix[key][0],*key))
assert len(join)==313 and len({x[0] for x in join})==313
assert js(1662)['C_texture_slot_evidence_rows']==313 and js(1670)['C_prior_texture_slot_rows']==313
assert 'D_ENTRY3_SUBBATCH1_48_SOURCE_MANIFEST.json' in js(1667)['verified_sources']
assert js(1670)['next_source_queue_row']==49 and js(1670)['investigated_original_JSON']==48
assert 'assert (replay / "E-replayed/E_FIXTURE_PLAN_86.csv").read_bytes() == (E / "E_FIXTURE_PLAN_86.csv").read_bytes()' in (cache/'2278').read_text()
assert len(rows(1821))==86 and js(2277)['E']['models']==86
af=cache/'af';assert blob(af.read_bytes())=='f1330a172a20d47a24d40288317293bc47c59511'
assert sum('another_furniture:block/awning/white_double' in json.dumps(x) for x in json.loads(af.read_bytes())['variants'].values())==4
assert len([x for x in rows(156) if x['state_id']=='another_furniture:unused/white_awning' and x['model_id']=='another_furniture:block/awning/white_double'])==4
assert rows(73)[0]['source_state_sha']==blob(af.read_bytes())
# Historical mirrors: exact blobs verified; never official client authentication.
external={}
for name,repo,path,h in [('prism_manifest','PrismLauncher/meta-upstream','mojang/version_manifest_v2.json','ca1a480811400bd5b55ab0ffa6bcddfa7e25bc20'),('prism_version','PrismLauncher/meta-upstream','mojang/versions/1.21.11.json','578fbc7890857517695c7a381c58f117ed191415'),('prism_launcher','PrismLauncher/meta-launcher','net.minecraft/1.21.11.json','e7974624c6d46b9189e09a8efc2a9db1173649fb'),('assets_mirror','InventivetalentDev/minecraft-assets','1.21.11.json','b3abe8da90018d855f57dc76f51256df75dea68e')]:
 f=r/'external'/f'{name}.json';b=f.read_bytes();assert blob(b)==h
 external[name]=(repo,path,h,sha(f),len(b),json.loads(b))
assert [x for x in external['prism_manifest'][5]['versions'] if x['id']=='1.21.11'][0]['sha1']=='812ee7fdfdf648bb872f7a1dca33718de4e786b4'
for n in ['prism_version','assets_mirror']:assert external[n][5]['downloads']['client']['sha1']=='ba2df812c2d12e0219c489c4cd9a5e1f0760f5bd'
assert hashlib.sha1((r/'external/prism_version.json').read_bytes()).hexdigest()=='eecf92276648e276e0b108a1f14fff2316ae805c'
assert external['prism_launcher'][5]['mainJar']['downloads']['artifact']['sha1']=='ba2df812c2d12e0219c489c4cd9a5e1f0760f5bd'
# S22 provider: re-open the existing research comparison database, never execute game.
cmp=cache/'528.sqlite';cmp.write_bytes(lzma.decompress((cache/'528').read_bytes()))
c=sqlite3.connect(f'file:{cmp}?mode=ro',uri=True)
assert c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall()
provider=c.execute("select a.minecraft,a.path,h.algorithm,h.digest from application_source s join asset a using(asset_id) join asset_hash h using(asset_id) where case_id='S22' and role='provider'").fetchone()
assert provider==('1.21.1','assets/minecraft/models/block/cube.json','SHA256','3e4aacd02e816aeba38f83076596e18ded4cf49c01e17c62d1fce79850ffb84e')
assert any(x['sha256']==provider[3] and x['path']==provider[1] and x['minecraft']=='1.21.1' for x in rows(143))
assert blob((cache/'v8').read_bytes())==src[2902][1]
assert sqlite3.connect(f'file:{cache/"v8"}?mode=ro',uri=True).execute('pragma integrity_check').fetchall()==[('ok',)]
tree={}
for f in (r.parent/'round17').glob('tree_*.jsonl'):
 for x in map(json.loads,f.open()):
  if x['type']=='blob':tree[x['path']]=x['sha']
assert '1.21.11/assets/minecraft/blockstates/skull.json' not in tree
prior=set()
for (t,) in db.execute("select name from sqlite_master where type='table' and name like 'citation%'"):
 prior.update(db.execute(f'select doc_sid,target_sid,line_no,token from {t}'))
priorpair={(d,s) for d,s,*_ in prior}
review=[];cit=[];target=[]
def obj(d,l,t,repo,path,alg,digest,scope,detail):target.append((d,l,t,repo,path,alg,digest,scope,detail))
for d,l,t,previous,e in q:
 st='HOLD';why='Actual historical metadata JSON not identified by exact path/hash; prior C_AUDIT provides only JAR provenance';ids=[]
 if d in (52,74,117,162):
  if t=='white_awning.json' or t.startswith('models/'):
   st='NEGATIVE_EVIDENCE';why='Prior report explicitly documents exact absent path; fixed source exception evidence, not asset linkage';ids=[73] if t.startswith('models/') else []
   obj(d,l,t,'crispytwig/AnotherFurniture','common/src/main/resources/assets/another_furniture/'+('models/block/awning/white_double.json' if t.startswith('models/') else 'blockstates/white_awning.json'),'NONE','','pin_57eb624c_exact_path_404',why)
  else:
   st='LINKED_EXTERNAL_ASSET';why='Pinned AnotherFurniture state file Git blob reverified, fixed ledger reports missing target model, not runtime status';ids=[73,153,156]
   obj(d,l,t,'crispytwig/AnotherFurniture','common/src/main/resources/assets/another_furniture/blockstates/unused/white_awning.json','GIT_BLOB_SHA1',blob(af.read_bytes()),'pin_57eb624c',why)
 elif d==525:
  st='LINKED_RESEARCH_PROVIDER';why='S22 provider role in existing comparison SQLite; 1.21.1 SHA256 equals earlier dependency row, no claim of new JAR download';ids=[528,143]
  obj(d,l,t,'existing 1.21.1 JAR evidence',provider[1],provider[2],provider[3],'prior research provider',why)
 elif d==634:
  st='LINKED_DUAL_ROLE';why='R003 model and blockstate crosscheck rows both match pinned source, keep both roles rather than guess historical basename';ids=[628]
  rr=[x for x in rows(628) if x['id']==t[:-5]];assert len(rr)==2 and {x['kind'] for x in rr}=={'model','blockstate'}
  for x in rr:
   assert tree[x['user_extraction_path']]==x['user_git_blob_sha']
   obj(d,l,t,'sanato-nb/Minecraft_Furniture_Style_Research',x['user_extraction_path'],'GIT_BLOB_SHA1',x['user_git_blob_sha'],pin,x['kind'])
 elif (d,l) in [(783,8),(837,47),(885,5),(1022,37),(1022,39),(1172,28),(1179,43)]:
  n={(783,8):'prism_manifest',(837,47):'prism_version',(885,5):'prism_manifest',(1022,37):'prism_launcher',(1022,39):'prism_manifest',(1172,28):'assets_mirror',(1179,43):'assets_mirror'}[d,l]
  st='LINKED_MIRROR_PROVENANCE' if (d,l)!=(1022,39) else 'LINKED_MIRROR_EXAMPLE'
  why='Historical third-party blob independently rehashed; expected client data or version JSON metadata only, official JAR bytes not verified' if st!='LINKED_MIRROR_EXAMPLE' else 'Verified historical manifest example supports source path; exact November R002 snapshot not identified'
  ids={(783,8):[],(837,47):[836],(885,5):[],(1022,37):[1027],(1022,39):[],(1172,28):[1173],(1179,43):[1173]}[d,l]
  repo,p,h,sh,b,_=external[n];obj(d,l,t,repo,p,'GIT_BLOB_SHA1',h,'historical mirror evidence',why)
 elif d==1666:
  st='LINKED_RESEARCH_MANIFEST';why='Explicit next row 49 and 48-source manifest match, remote readback names exact SOURCE_MANIFEST';ids=[1670,1667]
 elif d==1668:
  st='LINKED_RESEARCH_ROW_JOIN';why='313/313 D links match eight C binding fields and pinned source blob; 6+98+99+110 rows across entries 2–5';ids=cids+[1675]
 elif d==2276:
  st='LINKED_RESEARCH_REPLAY_SOURCE';why='Existing audit script explicitly compares regenerated path bytes to registered E plan, historical report scope 86; no replay performed now';ids=[1821,2278]
 elif d==2279:
  st='LINKED_RESEARCH_ALIAS';why='Original relative data SQLite path and registered v8 SQLite same Git blob; fetched data SQLite integrity ok';ids=[2902]
  obj(d,l,t,'sanato-nb/Minecraft_Furniture_Style_Research','data/MC_Furniture_Style_Stage1_Research_v8.sqlite','GIT_BLOB_SHA1',src[2902][1],pin,why)
 elif d in (2598,2599):
  st='NEGATIVE_EVIDENCE';why='Report explicitly records 404, exact path absent in pinned blockstate tree; no alternate asset inferred'
 elif d==2895:
  st='LINKED_DUAL_ROLE';why='Existing v8 row gives model and blockstate separate paths and SHA; both match pinned paths';ids=[2896]
  x=next(x for x in rows(2896) if x['block']=='chiseled_bookshelf')
  for kind in ['model','blockstate']:
   p='1.21.11/'+x[kind+'_path'];h=x[kind+'_git_sha1'];assert tree[p]==h
   obj(d,l,t,'sanato-nb/Minecraft_Furniture_Style_Research',p,'GIT_BLOB_SHA1',h,pin,kind)
 for s in ids:
  assert s in verified
  if (d,s,l,t) not in prior:cit.append((d,s,l,t,e,why,src[s][1],verified[s][3]))
 review.append((d,l,t,previous,st,why,json.dumps(ids)))
assert len(review)==25
schemas={
'reference_review_eighteenth':('doc_sid integer,line_no integer,token text,prior_status text,status text,reason text,evidence_sids text,primary key(doc_sid,line_no,token)',review),
'citation_eighteenth':('doc_sid integer,target_sid integer,line_no integer,token text,excerpt text,method text,target_blob text,target_sha256 text,primary key(doc_sid,target_sid,line_no,token)',cit),
'reference_target_eighteenth':('doc_sid integer,line_no integer,token text,repository text,path text,hash_algorithm text,digest text,scope text,detail text,primary key(doc_sid,line_no,token,repository,path)',target),
'texture_binding_join_eighteenth':('d_line integer primary key,c_sid integer,c_line integer,model_path text,model_sha text,slot text,raw_value text,resolved_texture text,slot_chain text,status text,defining_model text',join),
'readback_eighteenth':('sid integer primary key,path text,git_blob text,sha256 text,bytes integer',list(verified.values()))}
o=sqlite3.connect(r/'linked_3e_eighteenth.sqlite')
for t,(schema,rr) in schemas.items():
 o.execute(f'create table {t}({schema})');o.executemany(f'insert into {t} values ({",".join("?" for _ in rr[0])})',rr)
 with (r/(t+'.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow([x[1] for x in o.execute(f'pragma table_info({t})')]);w.writerows(rr)
o.commit();assert o.execute('pragma integrity_check').fetchall()==[('ok',)]
counts=collections.Counter(x[4] for x in review)
pairs={(d,s) for d,s,*_ in cit}
progress=dict(prior_queue=25,reviewed=len(review),status_counts=dict(counts),positive_reference_count=sum(n for k,n in counts.items() if k.startswith('LINKED_') and k!='LINKED_MIRROR_EXAMPLE'),mirror_example_count=counts['LINKED_MIRROR_EXAMPLE'],negative_evidence_count=counts['NEGATIVE_EVIDENCE'],hold_count=counts['HOLD'],new_registered_citations=len(cit),new_registered_pairs=len(pairs-priorpair),prior_registered_pairs=len(priorpair),current_registered_pairs=len(priorpair|pairs),prior_citation_occurrences=len(prior),current_citation_occurrences=len(prior)+len(cit),row_level_C_bindings_verified=313,verified_registered_inputs=len(verified),document_coverage='417/419',research_document_coverage='417/417',historic_mirror_not_official_jar=True)
(r/'progress_eighteenth.json').write_text(json.dumps(progress,indent=2)+'\n');print(json.dumps(progress,indent=2))
