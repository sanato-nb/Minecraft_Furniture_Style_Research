"""Append-only normalization of recorded vanilla 1.21.11 identities. No fact merges or new engine readback."""
import sqlite3,json,hashlib,collections,pathlib,shutil,sys,re
BASE='a99197ac17d6445b5ee82465c5458ff7614fe8b52c185599151865a1bdae5a65'
P=pathlib.Path(sys.argv[1]); O=pathlib.Path(sys.argv[2]); O.mkdir(exist_ok=True,parents=True)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
assert digest(P)==BASE
D=sqlite3.connect(P.resolve().as_uri()+'?mode=ro',uri=True)
D.execute('pragma cache_size=-65536')
R=re.compile(r'^1\.21\.11/assets/minecraft/(models|blockstates|textures)/(.+)\.(json|png)$'); H=re.compile('[0-9a-f]{40}')
def asset_key(p,h):
 if not R.fullmatch(p) or not H.fullmatch(h):return None
 m=R.fullmatch(p);return (p,h)
def records(sid):
 cols=json.loads(D.execute("select fields from extraction_section where source_id=? and section='table'",(sid,)).fetchone()[0]);
 for loc,payload in D.execute("select locator,payload from source_record where source_id=? and section='table'",(sid,)):
  row=json.loads(payload);assert len(cols)==len(row);yield loc,dict(zip(cols,row))
# Fixed universe and recorded source recheck: independently compare the two original ledgers.
reg={}; evidence=collections.defaultdict(list)
for loc,r in records(1324):
 p,h=r['full_source_path'],r['git_blob_sha'];assert asset_key(p,h) and r['current_git_tree_sha']==h and r['source_tree_identity_sha_match']=='PASS';assert p not in reg;reg[p]=h;evidence[p,h].append((1324,loc,'FIXED_TREE_LEDGER'))
final={}
for loc,r in records(2272):
 p,h=r['path'],r['sha'];assert r['source_sha_match']=='True' and p not in final;final[p]=h;evidence[p,h].append((2272,loc,'RECORDED_FINAL_READBACK'))
assert reg==final and len(reg)==4669
# Additional exact path/hash references. Contracts specify paired fields, never guess from adjacent hashes.
contracts={576:[('repo_png_path','git_blob_sha1')],1571:[('png_path','png_sha')],1385:[('leaf_path','leaf_sha'),('provider_path','provider_sha')],1386:[('leaf_path','leaf_sha'),('provider_path','provider_sha')],1387:[('leaf_path','leaf_sha'),('provider_path','provider_sha')],1388:[('leaf_path','leaf_sha'),('provider_path','provider_sha')],1394:[('full_source_path','git_blob_sha'),('geometry_provider_path','geometry_provider_sha')],2087:[('source_path','source_git_sha'),('geometry_provider_path','geometry_provider_sha')],2136:[('source_path','source_git_sha_expected'),('geometry_provider_path','geometry_provider_sha')]}
# Curated schema families with exact source path and provider tuple.
row_contracts={}
for sid,path,fields in D.execute("select s.id,s.path,e.fields from source s join extraction_section e on e.source_id=s.id where s.stage='1-2' and e.section='table'"):
 f=set(json.loads(fields)); name=path.rsplit('/',1)[-1]
 if name=='FACE_UV_EVIDENCE.csv' and {'leaf_path','leaf_sha','geometry_path','geometry_sha','element_index','direction'}<=f:row_contracts[sid]=('face','leaf_path','leaf_sha','geometry_path','geometry_sha','element_index','direction')
 elif re.fullmatch(r'G_ENTRY[2-6]_(ORIGINAL_FACES_\d+|SOURCE_FACE_TEXTURE_PART_\w+)\.csv',name) and {'model_path','model_sha','provider_path','provider_sha','element','direction'}<=f:row_contracts[sid]=('face','model_path','model_sha','provider_path','provider_sha','element','direction')
 elif name=='F_GEOMETRY_ELEMENTS.csv' and {'model_path','model_sha','provider_path','provider_sha','element_index'}<=f:row_contracts[sid]=('element','model_path','model_sha','provider_path','provider_sha','element_index')
 elif sid in (1385,1386,1387,1388):row_contracts[sid]=('element','leaf_path','leaf_sha','provider_path','provider_sha','element_index')
 elif re.fullmatch(r'G_ENTRY[3-6]_D_ORIGINAL_OPTIONS\.csv',name) and {'blockstate_path','sha','kind','condition_json','rule_index','alternative_index'}<=f:row_contracts[sid]=('state_option','blockstate_path','sha','kind','condition_json','rule_index','alternative_index')
 elif name=='C_PNG_UNIQUE_ALL.csv':row_contracts[sid]=('texture','png_path','png_sha')
for sid,con in row_contracts.items():
 k,p,h,*rest=con;contracts.setdefault(sid,[]).append((p,h))
 if k in ('element','face'):contracts[sid].append(tuple(rest[:2]))
for sid,pairs in contracts.items():
 for loc,r in records(sid):
  for p,h in set(pairs):
   if asset_key(r[p],r[h]):evidence[r[p],r[h]].append((sid,loc,'RECORDED_PATH_HASH:'+p+':'+h))
# Asset registry covers the fixed 4669 plus catalog references, retaining distinct paths even when bytes match.
rows={}; catalog=[]; keys=set(reg.items()); kvals={}; prior_links=0
for t,qcol in [('verified_fact','qualifiers'),('cleanup_value','conditions')]:
 for i,k,p,h,q in D.execute(f"select id,kind,asset,asset_blob,{qcol} from {t} where asset like '1.21.11/%' order by id"):
  assert asset_key(p,h),(i,p,h);q=json.loads(q);keys.add((p,h));valid=True
  if k in ('model','element','face'):
   valid=(k=='model' and not q) or (len(q)=={'model':2,'element':3,'face':4}[k] and bool(asset_key(q[0],q[1])))
   if q and valid:keys.add((q[0],q[1]))
   if k in ('element','face'):valid=valid and type(q[2]) is int and q[2]>=0
   if k=='face':valid=valid and q[3] in ('north','south','east','west','up','down')
  elif k=='state_option':valid=len(q)==4 and q[0] in ('variant','variants','multipart') and isinstance(q[1],str) and all(type(x) is int and x>=0 for x in q[2:]);json.loads(q[1])
  else:valid=k in ('texture','blockstate') and not q
  assert valid,(i,k,p,q)
  # Canonical tuple preserves recorded selector JSON string verbatim; no condition equivalence assumptions.
  sk=(k,p,h,js(q));catalog.append((t,i,sk));kvals.setdefault(sk,0);kvals[sk]+=1
print('catalog scanned',len(catalog),'subjects',len(kvals),'assets',len(keys),flush=True)
# Existing explicit links must agree on all identity and fact fields, not just path.
prior_links=D.execute('select count(*) from cleanup_value c join verified_fact v on c.existing_fact_id=v.id where (c.kind,c.asset,c.asset_blob,c.conditions,c.metric,c.unit,c.value)=(v.kind,v.asset,v.asset_blob,v.qualifiers,v.metric,v.unit,v.value)').fetchone()[0]
assert prior_links==D.execute('select count(*) from cleanup_value where existing_fact_id is not null').fetchone()[0]==198374
A={k:i for i,k in enumerate(sorted(keys),1)}; S={k:i for i,k in enumerate(sorted(kvals),1)}
asset_rows=[];asset_status=collections.Counter();asset_kinds=collections.Counter();evrows=[]
for (p,h),aid in A.items():
 m=R.fullmatch(p);cat=m[1];rid='minecraft:'+m[2] # includes block/ for model and texture; type stored separately.
 status='FIXED_REGISTRY_MATCH' if reg.get(p)==h else 'REGISTRY_HASH_MISMATCH' if p in reg else 'ADDITIONAL_LEDGER_MATCH' if evidence[p,h] else 'CATALOG_ONLY'
 asset_status[status]+=1;asset_kinds[cat]+=1;asset_rows.append((aid,p,h,'1.21.11',cat,rid,status))
 for sid,loc,basis in sorted(set(evidence[p,h])):evrows.append((aid,sid,'table',loc,basis))
print('assets',asset_status,'evidence',len(evrows),flush=True)
# Match subject qualifiers against actual selected ledger rows, not model names alone.
links=[];subject_evidence=collections.Counter();role_positions=0;seen_addr=set();unmatched=collections.Counter(); matched_by_kind=collections.Counter()
for sid,con in sorted(row_contracts.items()):
 k,p,h,*rest=con
 roles=dict(D.execute("select locator,roles from extraction_tabular where source_id=? and section='table'",(sid,)))
 for loc,r in records(sid):
  a,b=r[p],r[h];q=[]
  if k in ('face','element'):
   q=[r[rest[0]],r[rest[1]],int(r[rest[2]])];
   if k=='face':q.append(r[rest[3]])
  elif k=='state_option':
   # G ledgers use 'variants' whereas the historical catalog uses 'variant'. Only explicitly identified enum conversion.
   q=['variant' if r[rest[0]]=='variants' else r[rest[0]],r[rest[1]],int(r[rest[2]]),int(r[rest[3]])]
  sk=(k,a,b,js(q));s=S.get(sk);n=sum(x in 'VCRK' for x in roles[loc]);assert (sid,loc) not in seen_addr;seen_addr.add((sid,loc));
  if s:
   links.append((sid,'table',loc,s,n,'EXACT_RECORDED_SUBJECT'));subject_evidence[s]+=1;role_positions+=n;matched_by_kind[k]+=1
  else:unmatched[k]+=1
print('row subjects',len(links),'unmatched',unmatched,'positions',role_positions,flush=True)
# Same bytes in mod catalog: record every group and distinct resource paths. Never alias or merge.
alias=[]
for sc,blob,n in D.execute("select release_scope,blob,count(distinct asset) from mod_asset where blob<>'' group by release_scope,blob having count(distinct asset)>1 order by release_scope,blob"):
 alias.append((sc,blob,n,'SHARED_BYTES_DISTINCT_RESOURCE_PATHS'))
assert len(alias)==1026
out=O/'minecraft_research_master.sqlite';shutil.copyfile(P,out);c=sqlite3.connect(out);c.execute('pragma foreign_keys=on');c.execute('pragma cache_size=-65536');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3b_vanilla_asset(id INTEGER PRIMARY KEY,path TEXT NOT NULL,blob TEXT NOT NULL,game_version TEXT NOT NULL,resource_type TEXT NOT NULL,resource_id TEXT NOT NULL,status TEXT NOT NULL,UNIQUE(path,blob));
CREATE TABLE org3b_vanilla_asset_evidence(asset_id INTEGER REFERENCES org3b_vanilla_asset(id),source_id INTEGER,section TEXT,locator TEXT,basis TEXT,PRIMARY KEY(asset_id,source_id,section,locator,basis),FOREIGN KEY(source_id,section,locator) REFERENCES source_record) WITHOUT ROWID;
CREATE TABLE org3b_vanilla_subject(id INTEGER PRIMARY KEY,kind TEXT NOT NULL,asset_id INTEGER NOT NULL REFERENCES org3b_vanilla_asset(id),qualifiers TEXT NOT NULL,provider_id INTEGER REFERENCES org3b_vanilla_asset(id),status TEXT NOT NULL,UNIQUE(kind,asset_id,qualifiers));
CREATE TABLE org3b_vanilla_verified_link(fact_id INTEGER PRIMARY KEY REFERENCES verified_fact(id),subject_id INTEGER NOT NULL REFERENCES org3b_vanilla_subject(id));
CREATE TABLE org3b_vanilla_cleanup_link(value_id INTEGER PRIMARY KEY REFERENCES cleanup_value(id),subject_id INTEGER NOT NULL REFERENCES org3b_vanilla_subject(id));
CREATE TABLE org3b_vanilla_row_identity(source_id INTEGER,section TEXT,locator TEXT,subject_id INTEGER REFERENCES org3b_vanilla_subject(id),provisional_positions INTEGER NOT NULL,status TEXT NOT NULL,PRIMARY KEY(source_id,section,locator),FOREIGN KEY(source_id,section,locator) REFERENCES source_record) WITHOUT ROWID;
CREATE TABLE org3b_shared_mod_bytes(release_scope TEXT,blob TEXT,distinct_paths INTEGER NOT NULL,status TEXT NOT NULL,PRIMARY KEY(release_scope,blob)) WITHOUT ROWID;
CREATE VIEW org3b_shared_mod_bytes_members AS SELECT g.release_scope,g.blob,g.status,a.id asset_id,a.asset FROM org3b_shared_mod_bytes g JOIN mod_asset a USING(release_scope,blob);
CREATE VIEW org3b_vanilla_catalog_identity AS SELECT 'verified_fact' catalog,fact_id record_id,subject_id FROM org3b_vanilla_verified_link UNION ALL SELECT 'cleanup_value',value_id,subject_id FROM org3b_vanilla_cleanup_link;
''')
c.executemany('insert into org3b_vanilla_asset values(?,?,?,?,?,?,?)',asset_rows);c.executemany('insert into org3b_vanilla_asset_evidence values(?,?,?,?,?)',evrows)
subrows=[];substat=collections.Counter();subkinds=collections.Counter()
for (k,p,h,q),i in S.items():
 qual=json.loads(q);provider=A[qual[0],qual[1]] if k in ('model','element','face') and qual else None
 status='EXACT_ROW_QUALIFIERS' if i in subject_evidence else 'RECORDED_CATALOG_QUALIFIERS_ONLY';substat[status]+=1;subkinds[k]+=1;subrows.append((i,k,A[p,h],q,provider,status))
c.executemany('insert into org3b_vanilla_subject values(?,?,?,?,?,?)',subrows)
for t,tab in [('verified_fact','org3b_vanilla_verified_link'),('cleanup_value','org3b_vanilla_cleanup_link')]:c.executemany('insert into '+tab+' values(?,?)',((i,S[sk]) for cat,i,sk in catalog if cat==t))
c.executemany('insert into org3b_vanilla_row_identity values(?,?,?,?,?,?)',links);c.executemany('insert into org3b_shared_mod_bytes values(?,?,?,?)',alias)
# Exact identities reconstructed from link views, verifying no silent qualifier change.
for t,q,link,idcol in [('verified_fact','qualifiers','org3b_vanilla_verified_link','fact_id'),('cleanup_value','conditions','org3b_vanilla_cleanup_link','value_id')]:
 count, bad=c.execute(f'''select count(*),sum(not (v.kind=s.kind and v.asset=a.path and v.asset_blob=a.blob and json(v.{q})=s.qualifiers)) from {t} v join {link} l on l.{idcol}=v.id join org3b_vanilla_subject s on s.id=l.subject_id join org3b_vanilla_asset a on a.id=s.asset_id''').fetchone();assert count==sum(x[0]==t for x in catalog) and bad==0,(t,count,bad)
old=list(D.execute("select name,type,sql from sqlite_master where sql is not null"));assert all(c.execute('select type,sql from sqlite_master where name=?',(n,)).fetchone()==(t,s) for n,t,s in old)
newtables=[n for n, in c.execute("select name from sqlite_master where type='table' and name like 'org3b_%'") if n not in {x[0] for x in old}]
for t in newtables:assert not c.execute('pragma foreign_key_check('+t+')').fetchall()
c.commit();c.close();D.close()
audit=dict(baseline_sha256=BASE,baseline_commit='40507933691dc0a7214c9a46079b708311b22397',fixed_registry=4669,registry_final_readback_match=4669,assets=len(A),asset_status=asset_status,asset_types=asset_kinds,asset_evidence_links=len(evrows),subjects=len(S),subject_status=substat,subject_kinds=subkinds,verified_fact_links=sum(x[0]=='verified_fact' for x in catalog),cleanup_value_links=sum(x[0]=='cleanup_value' for x in catalog),explicit_prior_fact_links_equal=prior_links,selected_ledger_sources=len(row_contracts),selected_rows_matched=len(links),selected_rows_unmatched=unmatched,matched_rows_by_kind=matched_by_kind,linked_provisional_positions=role_positions,shared_mod_byte_groups=len(alias),shared_mod_byte_group_status='DISTINCT_PATHS_PRESERVED_NOT_ALIAS_CONFIRMED',new_tables=newtables,new_table_fk_errors=0,original_schema_objects=len(old),database_sha256=digest(out),database_bytes=out.stat().st_size,status='PARTIAL_3B_VANILLA_IDENTITY',limitations=['Recorded 1.21.11 source identities, not fresh JAR authentication. Catalog-only and qualifier-only records remain distinguishable.','Selected ledger rows only; provisional positions count addresses linked to a subject, not same metric or fact.','No alias or semantic merges; other historical catalogs and remaining provisional address identities still open.','Existing table full row and FK checks performed separately.'])
(O/'audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n');print(audit,flush=True)
