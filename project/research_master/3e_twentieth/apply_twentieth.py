"""Append date-bounded historical reference audit, preserving all earlier tables."""
import csv,sqlite3,json,hashlib,shutil,sys
from pathlib import Path
base,out,e=map(Path,sys.argv[1:4]); root=e.parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def js(p):return json.loads(p.read_text())
r=js(root/'remote_readback.json')
assert sha(base)=='fa5d0f887172c4940818c45b80b0219d5af696bdf6f0bb6b92349f51aa3d7adc'
assert not out.exists()
for f in r['files']:assert blob(e/(f['name']+'.json'))==f['blob']
assert blob(e/'manifest17.json')=='4759697c0c3210d851412d323b6255cc204f60ae'
assert blob(e/'C_AUDIT.json')==r['c_audit_blob']=='32de17199b77d818230ffdb0664555a11d78794f'
assert blob(e/'C_DATA.md')=='f9a13e2fc1867a3db8f549a1400a4107c68c427e'
assert blob(e/'TEX09-R002_REPORT.md')=='89bbd3fb6446b510fdf9e13b7fdf8e9abf7af7fa'
assert blob(e/'TEX09-R002_SUMMARY.json')=='2b6765fc37ec7bb83a1161a2f983df57b17bb819'
assert blob(e/'runtime_workflow.yml')==r['runtime_workflow_blob']
assert '2026-11-13' in (e/'TEX09-R002_REPORT.md').read_text()
assert 'mojang/version_manifest_v2.json' in (e/'TEX09-R002_REPORT.md').read_text().splitlines()[38]
last=r['manifest_daystart'][0]; end=r['manifest_dayend'][0]
assert last==end and last['sha']=='9c8f7beb3443ade7f6e71df12cfb1271ce115d77'
assert last['date']<'2026-11-12T15:00:00Z' and min(x['date'] for x in r['manifest_next'])>'2026-11-14T00:00:00Z'
assert js(e/'TEX09-R002_SUMMARY.json')['third_party_metadata']['client_sha1']=='ba2df812c2d12e0219c489c4cd9a5e1f0760f5bd'
m10={x['id']:x for x in js(e/'historical.json')['versions']};m17={x['id']:x for x in js(e/'manifest17.json')['versions']}
assert m10['1.21.11']['sha1']=='812ee7fdfdf648bb872f7a1dca33718de4e786b4'
assert all(x['status']==404 and '404' in x['response'] for x in r['negative'])
assert all(not x['commits'] for x in r['history_checks']) and all(x['total']==0 for x in r['artifacts'])
assert r['storage_tree']['count']==403 and not r['storage_tree']['truncated']
shutil.copyfile(base,out);c=sqlite3.connect(out);c.execute('pragma foreign_keys=on')
c.execute('attach ? as old',(str(base.resolve()),))
tables=[x[0] for x in c.execute("select name from old.sqlite_master where type='table' and name not like 'sqlite_%'")]
c.executescript("""
create table reference_review_twentieth(doc_sid integer references document(sid),line_no integer,token text,prior_status text,status text,reason text,primary key(doc_sid,line_no,token)) without rowid;
create table external_target_twentieth(doc_sid integer,line_no integer,token text,repository text,path text,revision text,blob text,sha256 text,date_from text,date_next_change text,scope text,primary key(doc_sid,line_no,token,blob),foreign key(doc_sid,line_no,token) references reference_review_twentieth) without rowid;
create table metadata_comparison_twentieth(doc_sid integer,line_no integer,token text,candidate_revision text,blob text,sha256 text,raw_sha1 text,manifest_expected_sha1 text,jar_sha1 text,jar_size integer,jar_url text,jar_tuple_match integer,exact_original_metadata_confirmed integer,primary key(doc_sid,line_no,token,candidate_revision),foreign key(doc_sid,line_no,token) references reference_review_twentieth) without rowid;
create table negative_path_twentieth(doc_sid integer,line_no integer,token text,repository text,path text,revision text,http_status integer,primary key(doc_sid,line_no,token),foreign key(doc_sid,line_no,token) references reference_review_twentieth) without rowid;
create table final_reference_status_twentieth(doc_sid integer references document(sid),line_no integer,token text,status text,reason text,review_round integer,primary key(doc_sid,line_no,token)) without rowid;
insert into final_reference_status_twentieth select * from old.final_reference_status_nineteenth;
""")
def review(k,status,reason):
 old=c.execute('select status from final_reference_status_twentieth where (doc_sid,line_no,token)=(?,?,?)',k).fetchone()[0]
 c.execute('insert into reference_review_twentieth values(?,?,?,?,?,?)',(*k,old,status,reason))
 c.execute('update final_reference_status_twentieth set status=?,reason=?,review_round=20 where (doc_sid,line_no,token)=(?,?,?)',(status,reason,*k))
k=(1022,39,'mojang/version_manifest_v2.json')
review(k,'LINKED_MIRROR_HISTORICAL_DATE','Path history before and after document date proves public default-branch manifest snapshot stable 2026-11-10 through 2026-11-16; this is a dated historical third-party reference, not proof of the original local session bytes or official JAR.')
c.execute('insert into external_target_twentieth values(?,?,?,?,?,?,?,?,?,?,?)',(*k,'PrismLauncher/meta-upstream','mojang/version_manifest_v2.json',last['sha'],blob(e/'historical.json'),sha(e/'historical.json'),last['date'],min(x['date'] for x in r['manifest_next']),'historical public path at documented date; not exact local session byte capture'))
audit=js(e/'C_AUDIT.json')['vanilla_sources']
for v in ('1.21.1','1.21.11'):
 k=(136,21,v+'.json')
 review(k,'HOLD_METADATA_EXACT','Two independently verified historical mirror variants match the recorded client JAR tuple but differ in JSON bytes; neither matches the corresponding official manifest package raw SHA-1. Original local metadata bytes remain unknown.')
 for tag,rev,m in [('nov10','9c8f7beb3443ade7f6e71df12cfb1271ce115d77',m10),('nov17','8b29028c2110c880c109bb01a732f98c4802a619',m17)]:
  p=e/(tag+'_'+v+'.json');d=js(p);jar=d['downloads']['client'];assert d['id']==v
  assert {x:jar[x] for x in ('sha1','size','url')}==audit[v]
  raw=hashlib.sha1(p.read_bytes()).hexdigest();expected=m[v]['sha1'];assert raw!=expected
  c.execute('insert into metadata_comparison_twentieth values(?,?,?,?,?,?,?,?,?,?,?,?,?)',(*k,rev,blob(p),sha(p),raw,expected,jar['sha1'],jar['size'],jar['url'],1,0))
 assert blob(e/('nov10_'+v+'.json'))!=blob(e/('nov17_'+v+'.json'))
for d,l,t in c.execute("select doc_sid,line_no,token from old.final_reference_status_nineteenth where status='NEGATIVE_EVIDENCE'").fetchall():
 if d in (74,117):
  repo='crispytwig/AnotherFurniture';rev='57eb624cbb7f408d43398c7434b0d38d312cb55d';p='common/src/main/resources/assets/another_furniture/'+('blockstates/white_awning.json' if d==74 else 'models/block/awning/white_double.json')
 else:
  repo='sanato-nb/Minecraft_Furniture_Style_Research';rev='176f7f34de2336eb7984c4734e97b6eb156c19f4';p='1.21.11/assets/minecraft/blockstates/'+t.split('/')[-1]
 review((d,l,t),'NEGATIVE_EVIDENCE','Exact historical source path re-read at fixed revision: HTTP 404, consistent with earlier registered negative evidence; not a positive asset link.')
 c.execute('insert into negative_path_twentieth values(?,?,?,?,?,?,?)',(d,l,t,repo,p,rev,404))
for d,l,t,st,why in c.execute("select doc_sid,line_no,token,status,reason from old.final_reference_status_nineteenth where status in ('NON_EVIDENCE_REFERENCE','PLAN_TO_ACTUAL_NAVIGATION')").fetchall():
 reason=('Exact named runtime Actions artifact lookup returned zero available archives for both version names; no runtime execution.' if d==217 else
 'Pinned ancestor history for candidate output path returned zero commits; no exact original file established.' if d in (473,1274,1608,2078) else 'Generic extension wording in the report, not an individual file reference.')
 review((d,l,t),st,why+'; '+reason)
c.commit()
# Exact previous object equality and counts; no old table rewritten.
for t in tables:
 for a,b in [('main','old'),('old','main')]:
  assert not c.execute(f'select * from {a}."{t}" except select * from {b}."{t}" limit 1').fetchone(),t
assert c.execute('select count(*) from closure_hold').fetchone()==(11,)
n=c.execute('select count(*) from final_reference_status_twentieth').fetchone()[0]
pos=lambda table:c.execute(f"select count(*) from {table} where status like 'LINKED_%' and status!='LINKED_MIRROR_EXAMPLE'").fetchone()[0]
oldn=pos('old.final_reference_status_nineteenth');newn=pos('main.final_reference_status_twentieth')
assert (n,oldn,newn)==(532,436,437)
reviewed=c.execute('select count(*) from reference_review_twentieth').fetchone()[0];assert reviewed==24
assert c.execute('pragma main.integrity_check').fetchall()==[('ok',)] and not c.execute('pragma main.foreign_key_check').fetchall()
for t in ['reference_review_twentieth','external_target_twentieth','metadata_comparison_twentieth','negative_path_twentieth','final_reference_status_twentieth']:
 with (root/(t+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  it=c.execute('select * from '+t);w=csv.writer(f);w.writerow([x[0] for x in it.description]);w.writerows(it)
counts=dict(c.execute('select status,count(*) from final_reference_status_twentieth group by status'))
c.close()
result=dict(prior_sha256=sha(base),output_sha256=sha(out),fixed_reference_denominator=n,previous_positive=oldn,current_positive=newn,positive_pct=100*newn/n,positive_new=1,reviewed_this_round=reviewed,negative_references=8,unique_negative_paths=5,metadata_holds=2,metadata_candidate_variants=4,planned_output_refs_reviewed=13,prior_tables_equal_both_ways=len(tables),new_tables=5,registered_citation_pairs=2002,registered_citation_occurrences=2250,external_historical_reference_new=1,document_coverage='417/419',research_document_coverage='417/417',closure_holds_preserved=11,integrity_check='ok',foreign_key_violations=0,status_counts=counts)
(root/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
