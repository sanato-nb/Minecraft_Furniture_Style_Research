"""Incremental role extraction on pinned pass-5 database. Contracts are exact source path, section, field or typed JSON pointer; no new semantic verification."""
import argparse,collections,csv,hashlib,json,re,sqlite3
from pathlib import Path
BASE='f5ef37a59ae42fe7facb5505bbe273da7615b202fdd4d2c8ba3b63847deda0ec'
TOTAL=16457492
NUM=re.compile(r'[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?\Z')
FLAG=re.compile(r'^(?:not_|no_|yes_|none_|unverified|unknown|pending|prior_|not |n/a$|none$|true$|false$)',re.I)
BOOL={'true','false','yes','no'}
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def scalar(d,q,args=()):return d.execute(q,args).fetchone()[0]
def counts(d):return dict(d.execute('select code,sum(positions) from extraction_totals group by code'))
def role_of(rule,value):
 if value is None or value=='':return None
 if rule=='C_OR_T':
  if not isinstance(value,bool) and NUM.fullmatch(str(value)):return 'C'
  if FLAG.search(str(value)):return 'T'
  return None
 if rule=='C' and not (isinstance(value,bool) or NUM.fullmatch(str(value)) or str(value).casefold() in BOOL):return None
 return rule
def norm_ptr(ptr):return '/'.join('*' if k.isdecimal() else k for k in ptr.split('/'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--db',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--contracts',type=Path,default=Path(__file__).with_name('role_contracts.json'));a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 assert digest(a.db)==BASE,'wrong baseline'
 rules=json.loads(a.contracts.read_text());d=sqlite3.connect(a.db);d.execute('pragma foreign_keys=on');d.execute('pragma busy_timeout=30000');before=counts(d);assert sum(before.values())==TOTAL and before['?']==902361 and before['U']==51179
 protected={t:scalar(d,'select count(*) from '+t) for t in ('source','source_body','source_record','verified_fact','verified_fact_source','cleanup_value','cleanup_origin','cleanup_hold','extraction_json','extraction_document','phase4_face_correspondence','phase5_chat_tabular_delta')}
 d.executescript('''BEGIN IMMEDIATE;
 CREATE TABLE phase6_chat_tabular_delta(source_id INTEGER,section TEXT,locator TEXT,previous_roles TEXT NOT NULL,new_roles TEXT NOT NULL,PRIMARY KEY(source_id,section,locator),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
 CREATE TABLE phase6_chat_json_delta(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,previous_role TEXT NOT NULL,new_role TEXT NOT NULL,PRIMARY KEY(source_id,section,locator,pointer),FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json) WITHOUT ROWID;
 ''')
 tally=collections.Counter();delta=collections.Counter();report=[];by_type=collections.Counter()
 sections=d.execute('select s.id,s.stage,s.path,s.format,e.section,e.fields,e.group_id from extraction_section e join source s on s.id=e.source_id order by case s.stage when \'1-3\' then 0 when \'1-4\' then 1 when \'1-5\' then 2 when \'1-2\' then 3 else 4 end,s.path,e.section').fetchall()
 for sid,stage,path,fmt,sec,fields,gid in sections:
  mapping=rules['tabular'].get(path+'\t'+sec)
  if not mapping:continue
  fields=json.loads(fields);use={i:mapping[f] for i,f in enumerate(fields) if f in mapping};assert len(use)==len(mapping)
  local=collections.Counter();changes=[]
  for loc,old,raw in d.execute("select t.locator,t.roles,r.payload from extraction_tabular t cross join source_record r using(source_id,section,locator) where t.source_id=? and t.section=? and (instr(t.roles,'?') or instr(t.roles,'U'))",(sid,sec)):
   vals=json.loads(raw);assert len(vals)==len(old)==len(fields);new=list(old)
   for i,rule in use.items():
    if old[i] not in '?U':continue
    value=vals[i][1] if fmt=='SQLITE' else vals[i];role=role_of(rule,value)
    if role is None:continue
    new[i]=role;tally[stage,old[i],role]+=1;delta[sid,gid,old[i]]-=1;delta[sid,gid,role]+=1;local[old[i],role]+=1
   nr=''.join(new)
   if nr!=old:changes.append((sid,sec,loc,old,nr))
  if changes:
   d.executemany('insert into phase6_chat_tabular_delta values(?,?,?,?,?)',changes);d.executemany('update extraction_tabular set roles=? where source_id=? and section=? and locator=? and roles=?',((n,s,se,l,o) for s,se,l,o,n in changes));by_type[fmt]+=sum(local.values());report.append(dict(path=path,section=sec,stage=stage,positions=sum(local.values()),research=sum(n for (o,r),n in local.items() if r in 'VCRK'),rows=len(changes)))
 print('tabular changes',sum(tally.values()),flush=True)
 for sid,stage,path in d.execute('select id,stage,path from source').fetchall():
  mapping=rules['json'].get(path)
  if not mapping:continue
  changes=[];local=collections.Counter()
  for sec,loc,ptr,old,kind,val,gid in d.execute("select section,locator,pointer,role,value_type,scalar_json,group_id from extraction_json where source_id=? and role in ('?','U')",(sid,)):
   rule=mapping.get(norm_ptr(ptr)+'\t'+kind)
   if not rule or kind in ('array','object','null'):continue
   role=role_of(rule,json.loads(val) if val is not None else None)
   if not role:continue
   changes.append((sid,sec,loc,ptr,old,role));tally[stage,old,role]+=1;delta[sid,gid,old]-=1;delta[sid,gid,role]+=1;local[old,role]+=1
  if changes:
   d.executemany('insert into phase6_chat_json_delta values(?,?,?,?,?,?)',changes);d.executemany('update extraction_json set role=? where source_id=? and section=? and locator=? and pointer=? and role=?',((n,s,se,l,p,o) for s,se,l,p,o,n in changes));by_type['JSON']+=sum(local.values());report.append(dict(path=path,section='JSON nodes',stage=stage,positions=sum(local.values()),research=sum(n for (o,r),n in local.items() if r in 'VCRK'),rows=len(changes)))
 print('all changes',sum(tally.values()),flush=True)
 for (sid,gid,c),n in delta.items():
  d.execute('insert into extraction_totals values(?,?,?,?) on conflict(source_id,group_id,code) do update set positions=positions+excluded.positions',(sid,gid,c,n))
 d.execute('delete from extraction_totals where positions=0');assert not scalar(d,'select count(*) from extraction_totals where positions<0');after=counts(d);new=sum(tally.values());assert new==before['?']+before['U']-after['?']-after['U'];assert sum(after.values())==TOTAL
 # Independent changed-address readback, replay of exact rule on original stored values.
 checked=collections.Counter();tr=jr=0
 for stage,path,fmt,sec,fields,old,nr,actual,raw in d.execute('select s.stage,s.path,s.format,x.section,e.fields,x.previous_roles,x.new_roles,t.roles,r.payload from phase6_chat_tabular_delta x cross join extraction_tabular t using(source_id,section,locator) cross join source_record r using(source_id,section,locator) cross join source s on s.id=x.source_id cross join extraction_section e on e.source_id=x.source_id and e.section=x.section'):
  vals=json.loads(raw);fields=json.loads(fields);assert actual==nr and len(old)==len(nr)==len(vals)==len(fields);tr+=1
  mapping=rules['tabular'][path+'\t'+sec]
  for i,(o,n) in enumerate(zip(old,nr)):
   if o!=n:
    assert o in '?U' and n==role_of(mapping[fields[i]],vals[i][1] if fmt=='SQLITE' else vals[i]);checked[stage,o,n]+=1
 for stage,path,ptr,old,n,actual,kind,val in d.execute('select s.stage,s.path,x.pointer,x.previous_role,x.new_role,j.role,j.value_type,j.scalar_json from phase6_chat_json_delta x cross join extraction_json j using(source_id,section,locator,pointer) cross join source s on s.id=x.source_id'):
  assert old in '?U' and n==actual==role_of(rules['json'][path][norm_ptr(ptr)+'\t'+kind],json.loads(val));checked[stage,old,n]+=1;jr+=1
 assert checked==tally;assert all(scalar(d,'select count(*) from '+t)==n for t,n in protected.items());print('readback',tr,jr,flush=True)
 stages=[dict(stage=s,positions=n,unclassified=u,held=h) for s,n,u,h in d.execute("select s.stage,sum(t.positions),sum(case when t.code='?' then t.positions else 0 end),sum(case when t.code='U' then t.positions else 0 end) from extraction_totals t join source s on s.id=t.source_id group by s.stage order by s.stage")]
 remaining=d.execute("select s.stage,s.path,sum(case when t.code='?' then t.positions else 0 end) unclassified,sum(case when t.code='U' then t.positions else 0 end) held from extraction_totals t join source s on s.id=t.source_id where t.code in ('?','U') group by s.id order by case s.stage when '1-3' then 0 when '1-4' then 1 when '1-5' then 2 when '1-2' then 3 else 4 end,sum(t.positions) desc,s.path").fetchall()
 doc=dict(d.execute('select class,count(*) from extraction_document group by class'));integrity=d.execute('pragma integrity_check').fetchall();print('integrity',integrity,flush=True);fk=d.execute('pragma foreign_key_check').fetchall();print('foreign keys',len(fk),flush=True);assert integrity==[('ok',)] and not fk
 d.commit();d.close()
 with (a.out/'remaining.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(('stage','path','unclassified','held'));w.writerows(remaining)
 audit=dict(baseline_sha256=BASE,positions_total=TOTAL,before=before,after=after,new_classified=new,cumulative_classified=TOTAL-after['?']-after['U'],new_research=sum(n for (s,o,r),n in tally.items() if r in 'VCRK'),from_unclassified=before['?']-after['?'],from_held=before['U']-after['U'],transitions=[list(k)+[n] for k,n in sorted(tally.items())],stages=stages,positions_by_format=dict(by_type),changed_tabular_rows_checked=tr,changed_json_nodes_checked=jr,changed_sections=len(report),protected_table_counts=protected,document_classes=doc,integrity='ok',foreign_key_errors=0,database_bytes=a.db.stat().st_size,database_sha256=digest(a.db),contracts_sha256=digest(a.contracts),remaining_files=len(remaining),semantics='Role assignments to existing recorded values; not semantic validation or deduplication. Unchanged document classifications.')
 (a.out/'extract_06_chat_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n');(a.out/'extract_06_chat_sections.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(audit,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
