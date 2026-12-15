import sqlite3,json,hashlib,collections,pathlib,shutil,csv,sys
P=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2]); OUT.mkdir(exist_ok=True,parents=True)
BASE='bb1e36bb5c69043bf781e68aab6d13a5553773baee6277b490e208acfde7dbc4'
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(P)==BASE
D=sqlite3.connect(f'file:{P}?mode=ro',uri=True)
def records(sid):
 f=json.loads(D.execute('select fields from extraction_section where source_id=? and section=\'table\'',(sid,)).fetchone()[0]);return [(loc,dict(zip(f,json.loads(raw)))) for loc,raw in D.execute('select locator,payload from source_record where source_id=? and section=\'table\'',(sid,))]
assets={i:(p,h,json.loads(s)) for i,p,h,s in D.execute('select * from mod_asset')}; subs={i:(k,a,json.loads(q)) for i,k,a,q in D.execute('select * from mod_subject')}
lookup={}; models={}; states={}
for sid in (122,124,127):
 for loc,r in records(sid):lookup.setdefault((r['mod_id'],r['path'],r['sha']),[]).append((sid,loc,r['asset_id']))
for loc,r in records(143):
 v=list(r.values());lookup.setdefault(('VANILLA_PROVIDER',v[3],v[4]),[]).append((143,loc,v[2]));models[v[0]]=(v[3],v[4],'VANILLA_PROVIDER')
for loc,r in records(149):models[r['model_key']]=(r['path'],r['source_hash'],r['mod'])
for loc,r in records(153):states[r['mod'],r['state_id']]=(r['path'],r['source_sha'],r['mod'])
release_rows=list(D.execute('select * from org3a_mod_releases'))
# Runtime release identity is distinct from source identity. References are recorded reports, not fresh JAR checks.
for n,needle in [(32,'Fabric 4.0.2'),(33,'Fabric 4.0.3'),(34,'Fabric 3.4.2')]:assert needle in D.execute('select text from document_line where source_id=206 and line_number=?',(n,)).fetchone()[0]
asset_rows=[]
for aid,(path,h,sc) in assets.items():
 e=lookup.get((sc[0],path,h),[]); assert len(e)<=1,(aid,e)
 asset_rows.append((aid,*e[0], 'EXACT_LEDGER_PATH_HASH') if e else (aid,None,None,None,'NO_EXACT_LEDGER_MATCH'))
counts=collections.Counter(x[-1] for x in asset_rows); print('asset evidence',counts,flush=True)
# Check all six projection families against actual source row keys, qualifiers, and masks.
proj_rows=[]; tally=collections.Counter(); overlap=0; field_links=0; seen_sub=set()
for pid,sid,kind in D.execute('select id,source_id,kind from mod_projection order by id'):
 raw={loc:r for loc,r in records(sid)}; masks=dict(D.execute('select locator,roles from extraction_tabular where source_id=? and section=\'table\'',(sid,)));fields=list(D.execute('select bit,column_index,field from mod_projection_field where projection_id=?',(pid,)))
 cols=json.loads(D.execute('select fields from extraction_section where source_id=? and section=\'table\'',(sid,)).fetchone()[0]);assert all(cols[j]==f for b,j,f in fields)
 for rn,mask,sub in D.execute('select source_record,mask,subject_id from mod_projection_row where projection_id=?',(pid,)):
  loc=str(rn-1);r=raw[loc];role=masks[loc];assert len(role)==len(cols)
  bits=[(b,j,f) for b,j,f in fields if mask&(1<<b)];assert all(r[f]!='' for b,j,f in bits);field_links+=len(bits);overlap+=sum(role[j] in 'VCRK' for b,j,f in bits)
  status='NO_SUBJECT'
  if sub is not None:
   k,aid,q=subs[sub];p,h,sc=assets[aid];assert k==kind;seen_sub.add(sub)
   if kind=='model+geometry':expected=models[r['model_key']];g=models.get(r['geometry_source_key']); qual_ok=bool(g and q and q[0][0]==g[0] and q[0][1]==g[1] and q[0][2][0]==g[2]);assert r['source_hash']==h
   elif kind in ('element','face'):expected=models[r['source_key']];qual_ok=q==([r['element_index']] + ([r['direction']] if kind=='face' else []))
   else:expected=states[r['mod'],r['state_id']];qual_ok=q==([] if kind=='state' else [r['rule_index']]+([r['option_index']] if kind=='option+state' else []))
   status='EXACT_SOURCE_IDENTITY' if expected==(p,h,sc[0]) and qual_ok else 'IDENTITY_REVIEW'
  tally[status]+=1;proj_rows.append((pid,rn,sid,loc,sub,status,len(bits)))
 print('projection',pid,tally,flush=True)
assert len(seen_sub)==len(subs);assert len(proj_rows)==186313; assert field_links==785443;assert overlap==476898
# Durable append-only output. Use exact original identifiers and links, no semantic merge.
db=OUT/'minecraft_research_master.sqlite';shutil.copyfile(P,db);c=sqlite3.connect(db);c.execute('pragma foreign_keys=on');c.executescript('''BEGIN IMMEDIATE;
CREATE TABLE org3b_mod_asset_evidence(asset_id INTEGER PRIMARY KEY REFERENCES mod_asset(id),source_id INTEGER,locator TEXT,resource_id TEXT,status TEXT NOT NULL);
CREATE TABLE org3b_mod_projection_identity(projection_id INTEGER,source_record INTEGER,source_id INTEGER NOT NULL,locator TEXT NOT NULL,subject_id INTEGER REFERENCES mod_subject(id),status TEXT NOT NULL,field_count INTEGER NOT NULL,PRIMARY KEY(projection_id,source_record),FOREIGN KEY(projection_id,source_record) REFERENCES mod_projection_row);
CREATE TABLE org3b_release_context(release_scope TEXT PRIMARY KEY,mod_id TEXT,source_pin TEXT,minecraft_version TEXT,mod_version TEXT,assets INTEGER,source_identity_kind TEXT,loader_scope TEXT);
CREATE TABLE org3b_runtime_context(mod_id TEXT,mc_version TEXT,mod_version TEXT,loader TEXT,jar_sha256 TEXT,report_source INTEGER,line_number INTEGER,PRIMARY KEY(mod_id,mc_version,mod_version,loader),FOREIGN KEY(report_source,line_number) REFERENCES document_line);
''');c.executemany('insert into org3b_mod_asset_evidence values(?,?,?,?,?)',asset_rows);c.executemany('insert into org3b_mod_projection_identity values(?,?,?,?,?,?,?)',proj_rows)
c.executemany('insert into org3b_release_context values(?,?,?,?,?,?,?,?)',[(*r,'GIT_SOURCE' if r[1] in ('AF','HC') else 'JAR_SHA256' if r[1]=='MACAW' else 'VANILLA_PROVIDER','SOURCE_LOADER_NOT_SINGLE' if r[1] in ('AF','HC') else 'Fabric' if r[1]=='MACAW' else 'NOT_APPLICABLE') for r in release_rows]);c.executemany('insert into org3b_runtime_context values(?,?,?,?,?,?,?)',[('AF','1.21.1','4.0.2','Fabric','3f0e6c276dde5cd6390e9c14bc4c283e4043f25d812c1f5ecc36b7b2f61642b5',206,32),('HC','1.21.1','4.0.3','Fabric','9609c27e2eeaed4c633ade2d68ad980cfbed0442a10239846a67e9c62bc1b230',206,33),('MACAW','1.21.11','3.4.2','Fabric','e55d7a78b878043af82875cb8738941b0bba1a3c77652dea3d75a434dbba1a0e',206,34)])
# Only new tables are written. Check original schema and each table count; full row equality is not claimed.
old=list(D.execute("select name,sql from sqlite_master where type in ('table','view') and sql is not null"));assert all(c.execute('select sql from sqlite_master where name=?',(n,)).fetchone()==(s,) for n,s in old)
assert c.execute('select count(*) from org3b_mod_projection_identity').fetchone()[0]==len(proj_rows)
for t in ('org3b_mod_asset_evidence','org3b_mod_projection_identity','org3b_release_context','org3b_runtime_context'):
 assert not c.execute('pragma foreign_key_check('+t+')').fetchall()
c.commit();c.close();D.close()
audit=dict(baseline_sha256=BASE,assets=len(assets),asset_evidence=dict(counts),subjects=len(subs),projection_rows=len(proj_rows),projection_status=dict(tally),projection_fields=field_links,provisional_address_overlap=overlap,release_scopes=len(release_rows),runtime_contexts=3,original_schema_verified=len(old),new_table_fk_errors=0,full_integrity='NOT_RUN',full_old_row_comparison='NOT_RUN',database_sha256=digest(db),database_bytes=db.stat().st_size,status='PARTIAL_3B_MOD_IDENTITY')
(OUT/'audit.json').write_text(json.dumps(audit,indent=2));print(audit,flush=True)
