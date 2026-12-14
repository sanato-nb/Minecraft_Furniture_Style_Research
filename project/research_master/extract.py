"""Extract the second-pass corpus in one additive SQLite transaction."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from extract_rules import ROLES, VALUES, ledger, ledger_extension, rule, value_role

TOTAL = 16457492
PRIOR = 1796042
STAGES = {'1-3': 0, '1-4': 1, '1-5': 2, '1-2': 3, '1-1': 4, 'other': 5}
SCHEMA = """
CREATE TABLE extraction_role(code TEXT PRIMARY KEY,label TEXT NOT NULL);
CREATE TABLE extraction_group(id INTEGER PRIMARY KEY,stage TEXT,format TEXT,shape TEXT,
 signature TEXT UNIQUE NOT NULL,profile TEXT NOT NULL);
CREATE TABLE extraction_section(source_id INTEGER,section TEXT,group_id INTEGER NOT NULL REFERENCES extraction_group,
 fields TEXT NOT NULL,base_rules TEXT NOT NULL,PRIMARY KEY(source_id,section),
 FOREIGN KEY(source_id,section) REFERENCES source_schema(source_id,section)) WITHOUT ROWID;
CREATE TABLE extraction_tabular(source_id INTEGER,section TEXT,locator TEXT,roles TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator),FOREIGN KEY(source_id,section,locator)
 REFERENCES source_record(source_id,section,locator)) WITHOUT ROWID;
CREATE TABLE extraction_json(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,json_path TEXT NOT NULL,
 group_id INTEGER NOT NULL REFERENCES extraction_group,role TEXT NOT NULL REFERENCES extraction_role,
 value_type TEXT NOT NULL,scalar_json TEXT,PRIMARY KEY(source_id,section,locator,pointer),
 FOREIGN KEY(source_id,section,locator) REFERENCES source_record(source_id,section,locator)) WITHOUT ROWID;
CREATE TABLE extraction_document(source_id INTEGER,line_number INTEGER,class TEXT NOT NULL,basis TEXT NOT NULL,
 prior_class TEXT,reference_count INTEGER NOT NULL,PRIMARY KEY(source_id,line_number),
 FOREIGN KEY(source_id,line_number) REFERENCES document_line(source_id,line_number)) WITHOUT ROWID;
CREATE TABLE extraction_totals(source_id INTEGER REFERENCES source,group_id INTEGER REFERENCES extraction_group,
 code TEXT REFERENCES extraction_role,positions INTEGER NOT NULL,PRIMARY KEY(source_id,group_id,code)) WITHOUT ROWID;
CREATE VIEW extraction_tabular_positions AS
 SELECT s.path,s.stage,r.source_id,r.section,r.locator,CAST(j.key AS INTEGER) column_index,
 json_extract(m.fields,'$['||j.key||']') field,
 substr(t.roles,j.key+1,1) role,
 CASE WHEN s.format='SQLITE' THEN json_extract(j.value,'$[0]') ELSE j.type END value_type,
 CASE WHEN s.format='SQLITE' THEN json_extract(j.value,'$[1]') ELSE j.value END value,
 s.git_blob,m.group_id
 FROM extraction_tabular t JOIN source_record r USING(source_id,section,locator)
 JOIN extraction_section m USING(source_id,section)
 JOIN source s ON s.id=r.source_id CROSS JOIN json_each(r.payload) j;
CREATE VIEW extraction_json_positions AS
 SELECT s.path,s.stage,s.git_blob,n.* FROM extraction_json n JOIN source s ON s.id=n.source_id;
CREATE VIEW extraction_document_knowledge AS
 SELECT s.path,s.stage,s.git_blob,d.*,l.heading,l.text FROM extraction_document d
 JOIN document_line l USING(source_id,line_number) JOIN source s ON s.id=d.source_id;
CREATE VIEW extraction_research_values AS
 SELECT path,stage,source_id,section,locator,column_index,field,NULL pointer,
 role,value_type,value,git_blob,group_id FROM extraction_tabular_positions WHERE role IN ('V','C','R','K')
 UNION ALL SELECT path,stage,source_id,section,locator,NULL,NULL,pointer,role,value_type,scalar_json,git_blob,group_id
 FROM extraction_json_positions WHERE role IN ('V','C','R','K');
CREATE VIEW extraction_open_positions AS
 SELECT path,source_id,section,locator,column_index,field,NULL pointer,role FROM extraction_tabular_positions
 WHERE role IN ('H','U','?') UNION ALL
 SELECT path,source_id,section,locator,NULL,NULL,pointer,role FROM extraction_json_positions WHERE role IN ('H','U','?');
"""
TAGS=re.compile(r'(?<![a-z])(?:runtime|ingame|geometry|model|models|element|elements|face|faces|texture|textures|png|rgba|pixel|uv|comparison|parity|blockstate|blockstates|state|option|rule)(?![a-z])',re.I)
DOC_ADMIN=re.compile(r'체크포인트|후속 작업|재개 지점|커밋|업로드|워크플로|다음 작업|^\s*(?:TODO|NEXT|Run|Execute)\b|github action|git (?:push|commit)|작업 지시',re.I)
DOC_SCOPE=re.compile(r'제외|범위|조건|적용 대상|예외|limitation|scope|except|only when|restricted to',re.I)
DOC_SUBJECT=re.compile(r'모델|블록|면\b|요소|형상|텍스처|재질|가구|연결|상속|렌더|투명|색상|좌표|스케일|애니메이션|비율|메시|\b(?:block|model|geometry|element|face|furniture|texture|palette|material|uv|render|inheritance|rotation|alpha|pixels?|multipart)\b',re.I)
DOC_CLAIM=re.compile(r'확인되|확인했|관찰되|관찰했|일치|차이|표현한|표현된다|사용한다|적용한다|권장|피해야|구성된다|구성한다|계산된다|측정했|드러|\b(?:measured|observed|uses?|matches|differs|consists|resolved|produces|contains|recommend|avoid|must|should|inherits?|renders?|found|requires?)\b',re.I)
DOC_HOLD=re.compile(r'가능성|추정|가설|불명|미검증|미확인|추측|판단 보류|추가 검증|unconfirmed|uncertain|hypothes|\bmay\b|unknown|suspected|unverified',re.I)
DOC_MEASURE=re.compile(r'(?<![a-z])(?:\d+(?:\.\d+)?\s*(?:px|UV|도|°|%|blocks?)\b|\[[\d., -]+\]|\d+\s*[×x]\s*\d+)',re.I)
DOC_GUIDE=re.compile(r'권장|피하|제작 방법|recommend|avoid|should|best practice',re.I)
DOC_COMPARE=re.compile(r'비교|차이|일치|대조|공통|compare|differs|matches|contrast',re.I)

def dump(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)

def escape(k):
    return str(k).replace('~','~0').replace('/','~1')

def groups_roles(db, source, summaries):
    sid,path,stage,fmt=source
    for group,tally in summaries.items():
        db.executemany('INSERT INTO extraction_totals VALUES(?,?,?,?)',
                       ((sid,group,k,n) for k,n in tally.items()))

class Extraction:
    def __init__(self,db):
        self.db=db
        self.ids={}
        self.unmapped=Counter()

    def group(self,stage,fmt,shape,keys,profile,tags):
        signature=(stage,fmt,shape,keys,profile,tags)
        if signature not in self.ids:
            payload=dump(signature)
            uid=hashlib.sha256(payload.encode()).hexdigest()
            self.ids[signature]=self.db.execute('INSERT INTO extraction_group(stage,format,shape,signature,profile) VALUES(?,?,?,?,?)',
                (stage,fmt,shape,uid,dump({'fields':keys,'profile':profile,'scope':tags}))).lastrowid
        return self.ids[signature]

    def earlier(self,sid):
        q="""SELECT section,locator,record_pointer,field,'L' FROM cleanup_origin WHERE source_id=?
             UNION ALL SELECT section,locator,record_pointer,field,'H' FROM cleanup_hold WHERE source_id=?"""
        old=defaultdict(dict)
        for sec,loc,p,k,status in self.db.execute(q,(sid,sid)):
            old[sec,loc][p,k]=status
        return old

    def tabular(self,source,old):
        sid,path,stage,fmt=source
        tags=tuple(sorted(set(w.lower() for w in TAGS.findall(Path(path).name))))
        output={}
        for sec,definition in self.db.execute("SELECT section,definition FROM source_schema WHERE source_id=? AND (section='table' OR section LIKE 'table:%')",(sid,)):
            spec=json.loads(definition)
            keys=tuple(spec['columns'])
            assert len(set(keys))==len(keys),(sid,sec)
            profile=ledger(stage,sec,keys,tags)
            base=''.join(rule(f,profile) for f in keys)
            group=self.group(stage,fmt,sec if fmt=='SQLITE' else spec['source_format'],keys,profile,tags)
            self.db.execute('INSERT INTO extraction_section VALUES(?,?,?,?,?)',(sid,sec,group,dump(keys),base))
            counts=output.setdefault(group,Counter())
            def batches():
                for loc,payload in self.db.execute('SELECT locator,payload FROM source_record WHERE source_id=? AND section=?',(sid,sec)):
                    raw=json.loads(payload)
                    assert len(raw)==len(base)
                    previous=old.pop((sec,loc),{})
                    mask=[]
                    for key,role,v in zip(keys,base,raw):
                        val=v[1] if fmt=='SQLITE' else v
                        former=previous.pop(('',key),None) if previous else None
                        mask.append(former or value_role(role,val))
                    if previous:
                        self.unmapped[fmt]+=len(previous)
                    roles=''.join(mask)
                    counts.update(roles)
                    yield sid,sec,loc,roles
            self.db.executemany('INSERT INTO extraction_tabular VALUES(?,?,?,?)',batches())
        return output

    def json(self,source,old):
        sid,path,stage,fmt=source
        summaries=defaultdict(Counter)
        outer=tuple(sorted(set(w.lower() for w in TAGS.findall(Path(path).name))))
        rows={}
        for sec,loc,node,parent,key,kind,atom,jpath in self.db.execute("""
          SELECT r.section,r.locator,j.id,j.parent,j.key,j.type,j.atom,j.fullkey
          FROM source_record r CROSS JOIN json_tree(r.payload) j
          WHERE r.source_id=?""",(sid,)):
            rows.setdefault((sec,loc),[]).append((node,parent,key,kind,atom,jpath))
        for (sec,loc),records in rows.items():
            children=defaultdict(list)
            for node,parent,key,kind,atom,_ in records:
                if isinstance(key,str):
                    children[parent].append(key)
            positions={}
            previous=old.pop((sec,loc),{})
            def nodes():
                for node,parent,key,kind,atom,jpath in records:
                    parent_pointer,parent_profile,parent_semantic,parent_role,parent_tags=positions.get(
                        parent,('',(False,)*7,'', 'N',outer))
                    field=str(key) if key is not None else ''
                    pointer=parent_pointer+'/'+escape(key) if key is not None else ''
                    domain=tuple(sorted(set(parent_tags)|{w.lower() for w in TAGS.findall(field)}))
                    shape=tuple(children[node]) if kind=='object' else tuple(children[parent])
                    local=ledger(stage,'json',shape,domain)
                    profile=tuple(a or b for a,b in zip(local,parent_profile))
                    gid=self.group(stage,'JSON',kind if parent is None else 'node',shape,profile,domain)
                    direct=rule(field,profile,node=True) if isinstance(key,str) else 'N'
                    role=previous.pop((parent_pointer,field),None) if isinstance(key,str) else None
                    if not role:
                        if kind in ('object','array'):
                            role='N' if direct in VALUES or direct in ('N','?','U') else direct
                        elif isinstance(key,int) and parent_role in VALUES+'IEQT':
                            role=parent_role
                        elif isinstance(key,str) and direct=='?' and parent_semantic in ('textures','texture_defaults') and kind=='text':
                            role='V'
                        elif isinstance(key,str) and direct=='?' and ':' in field and parent_semantic=='textures' and kind=='text':
                            role='V'
                        else:
                            role=value_role(direct,atom)
                    semantic=field if isinstance(key,str) else parent_semantic
                    positions[node]=(pointer,profile,semantic,direct,domain)
                    encoded=None if kind in ('array','object') else dump(
                        True if kind=='true' else False if kind=='false' else atom)
                    summaries[gid][role]+=1
                    yield sid,sec,loc,pointer,jpath,gid,role,kind,encoded
            self.db.executemany('INSERT INTO extraction_json VALUES(?,?,?,?,?,?,?,?,?)',nodes())
            if previous:
                self.unmapped[fmt]+=len(previous)
        return summaries

    def run(self):
        for source in sorted(self.db.execute('SELECT id,path,stage,format FROM source'),key=lambda r:(STAGES[r[2]],r[0])):
            sid,path,stage,fmt=source
            if fmt not in ('TABLE','SQLITE','JSON'):
                continue
            old=self.earlier(sid)
            summaries=self.json(source,old) if fmt=='JSON' else self.tabular(source,old)
            groups_roles(self.db,source,summaries)
            if old:
                self.unmapped[fmt]+=sum(map(len,old.values()))
            if sid%125==0:
                print(stage,sid,path,flush=True)

def refine_tabular(db):
    changes=0
    sections=db.execute("""SELECT m.source_id,m.section,m.group_id,m.fields,s.stage
      FROM extraction_section m JOIN source s ON s.id=m.source_id WHERE s.format='TABLE'""").fetchall()
    for sid,sec,gid,fields,stage in sections:
        patch=ledger_extension(stage,json.loads(fields))
        if not patch:
            continue
        delta=Counter()
        rows=[]
        for loc,roles,payload in db.execute("""SELECT t.locator,t.roles,r.payload FROM extraction_tabular t
          JOIN source_record r USING(source_id,section,locator) WHERE t.source_id=? AND t.section=?""",(sid,sec)):
            if not any(roles[i] in '?U' for i in patch):
                continue
            values=json.loads(payload)
            revised=list(roles)
            for i,role in patch.items():
                if revised[i] not in '?U':
                    continue
                val=values[i]
                if role=='C' and val and not re.fullmatch(r'-?\d+(?:\.\d+)?',val):
                    continue
                delta[revised[i]]-=1
                revised[i]=value_role(role,val)
                delta[revised[i]]+=1
                changes+=1
            if revised!=list(roles):
                rows.append((''.join(revised),sid,sec,loc))
        db.executemany('UPDATE extraction_tabular SET roles=? WHERE source_id=? AND section=? AND locator=?',rows)
        for k,n in delta.items():
            db.execute("""INSERT INTO extraction_totals VALUES(?,?,?,?)
               ON CONFLICT(source_id,group_id,code) DO UPDATE SET positions=positions+excluded.positions""",(sid,gid,k,n))
        db.execute('DELETE FROM extraction_totals WHERE source_id=? AND group_id=? AND positions=0',(sid,gid))
    return changes


def documents(db):
    linked=dict(((s,n),k) for s,n,k in db.execute('SELECT source_id,line_number,count(DISTINCT target_source_id) FROM document_reference GROUP BY source_id,line_number'))
    def rows():
        for sid,line,heading,kind,text,candidate,prior,fmt in db.execute("""
          SELECT d.source_id,d.line_number,d.heading,d.kind,d.text,d.candidate,c.classification,s.path
          FROM document_line d JOIN source s ON s.id=d.source_id LEFT JOIN cleanup_document c USING(source_id,line_number)
          ORDER BY d.source_id,d.line_number"""):
            if kind in ('BLANK','HEADING','FENCE'):
                continue
            references=linked.get((sid,line),0)
            value=text.strip().replace('**','')
            subject=DOC_SUBJECT.search(value)
            claim=DOC_CLAIM.search(value)
            measured=DOC_MEASURE.search(value)
            if Path(fmt).suffix.lower() not in ('.md','.txt','.rst') or kind=='CODE_BLOCK':
                status,reason='CODE_OR_REFERENCE','SOURCE_CODE_OR_FENCED_TEXT'
            elif prior in ('ROW_COUNT_CHECK','COUNT_VARIANCE_HOLD') or DOC_ADMIN.search(value):
                status,reason='ADMINISTRATION','OPERATIONS_OR_LEDGER_COUNT'
            elif DOC_HOLD.search(value) and (subject or candidate):
                status,reason='INTERPRETATION_HOLD','EXPLICIT_OR_CANDIDATE_UNCERTAINTY'
            elif len(value)>12 and subject and (claim or measured or references and DOC_SCOPE.search(value)):
                if DOC_SCOPE.search(value):
                    status='CONDITION_OR_EXCEPTION'
                elif DOC_GUIDE.search(value):
                    status='MODELING_GUIDANCE'
                elif DOC_COMPARE.search(value):
                    status='COMPARISON'
                else:
                    status='MEASUREMENT_OR_OBSERVATION' if measured or references else 'RESEARCH_CLAIM'
                reason='RESOLVED_LEDGER_REFERENCE' if references else 'EXPLICIT_RECORDED_CLAIM_OR_MEASUREMENT'
            elif candidate:
                status,reason='INTERPRETATION_HOLD','AMBIGUOUS_EXISTING_CANDIDATE'
            else:
                status,reason='UNCLASSIFIED','NO_EXPLICIT_RESEARCH_STATEMENT_IDENTIFIED'
            yield sid,line,status,reason,prior,references
    db.executemany('INSERT INTO extraction_document VALUES(?,?,?,?,?,?)',rows())

def report(db,out,unmapped):
    def write(name,query):
        with (out/name).open('w',encoding='utf-8',newline='') as f:
            q=db.execute(query)
            w=csv.writer(f)
            w.writerow([v[0] for v in q.description])
            w.writerows(q)
    db.execute("""CREATE TEMP VIEW file_summary AS SELECT s.id,s.stage,s.path,s.format,
      p.raw_table_cells+p.raw_json_nodes positions,coalesce(sum(t.positions),0) indexed_positions,
      coalesce(sum(t.positions) FILTER(WHERE t.code IN ('L','H')),0) prior,
      coalesce(sum(t.positions) FILTER(WHERE t.code IN ('V','C','R','K')),0) research,
      coalesce(sum(t.positions) FILTER(WHERE t.code='?'),0) unclassified,
      coalesce(sum(t.positions) FILTER(WHERE t.code='U'),0) held,
      coalesce(sum(t.positions) FILTER(WHERE t.code NOT IN ('L','H','V','C','R','K','?','U')),0) contextual_or_nonresearch
      FROM source s JOIN source_knowledge_coverage p ON s.id=p.source_id
      LEFT JOIN extraction_totals t ON t.source_id=s.id GROUP BY s.id""")
    codes=dict(db.execute('SELECT code,sum(positions) FROM extraction_totals GROUP BY code'))
    rows=db.execute('SELECT count(*),sum(positions),sum(indexed_positions),sum(prior) FROM file_summary').fetchone()
    assert rows==(2911,TOTAL,TOTAL,PRIOR),(rows,unmapped)
    assert not unmapped,unmapped
    assert not db.execute('SELECT 1 FROM file_summary WHERE positions!=indexed_positions LIMIT 1').fetchone()
    research=sum(codes.get(x,0) for x in VALUES)
    unclassified=codes.get('?',0)
    held=codes.get('U',0)
    unique_classified=TOTAL-unclassified-held
    scope={'total_files':rows[0],'total_positions':TOTAL,'prior_positions':PRIOR,
           'new_classified_positions':unique_classified-PRIOR,'cumulative_classified_positions':unique_classified,
           'new_research_value_positions':research,'unclassified_positions':unclassified,
           'new_interpretation_holds':held,'prior_address_unmapped':dict(unmapped),
           'role_positions':{ROLES[k]:v for k,v in codes.items()},
           'by_stage':[dict(zip(('stage','files','positions','prior','research','unclassified','held','contextual_or_nonresearch'),r)) for r in db.execute(
             'SELECT stage,count(*),sum(positions),sum(prior),sum(research),sum(unclassified),sum(held),sum(contextual_or_nonresearch) FROM file_summary GROUP BY stage')],
           'groups':db.execute('SELECT count(*) FROM extraction_group').fetchone()[0],
           'document_classes':dict(db.execute('SELECT class,count(*) FROM extraction_document GROUP BY class')),
           'document_research_new_vs_prior':dict(db.execute("""SELECT
              CASE WHEN prior_class LIKE 'ATTRIBUTED_%' THEN 'PRIOR_ATTRIBUTED' ELSE 'NEWLY_EXTRACTED' END,count(*)
              FROM extraction_document WHERE class IN ('CONDITION_OR_EXCEPTION','MODELING_GUIDANCE','COMPARISON','MEASUREMENT_OR_OBSERVATION','RESEARCH_CLAIM') GROUP BY 1""")),
           'preserved_table_counts':{t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in (
             'source','source_body','source_record','verified_fact','verified_fact_source','mod_projection_row','cleanup_value','cleanup_origin','cleanup_hold','cleanup_document')}}
    write('file_status.csv','SELECT * FROM file_summary ORDER BY stage,path')
    write('remaining.csv','SELECT * FROM file_summary WHERE unclassified+held>0 ORDER BY CASE stage WHEN \'1-3\' THEN 0 WHEN \'1-4\' THEN 1 WHEN \'1-5\' THEN 2 ELSE 3 END,(unclassified+held) DESC,path')
    write('groups.csv',"""SELECT g.id,g.stage,g.format,g.shape,g.signature,g.profile,t.code,sum(t.positions) positions,count(*) files
        FROM extraction_group g JOIN extraction_totals t ON t.group_id=g.id GROUP BY g.id,t.code ORDER BY g.stage,g.id,t.code""")
    write('document_holds.csv',"""SELECT s.path,s.stage,d.line_number,l.heading,d.class,d.prior_class,d.basis
      FROM extraction_document d JOIN source s ON s.id=d.source_id JOIN document_line l USING(source_id,line_number)
      WHERE d.class='INTERPRETATION_HOLD' ORDER BY s.path,d.line_number""")
    write('top_remaining_groups.csv',"""SELECT g.id,g.stage,g.format,g.shape,g.signature,g.profile,sum(t.positions) positions
      FROM extraction_group g JOIN extraction_totals t ON t.group_id=g.id WHERE t.code IN ('?','U') GROUP BY g.id ORDER BY positions DESC LIMIT 50""")
    return scope

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--db',required=True,type=Path)
    ap.add_argument('--output',required=True,type=Path)
    ap.add_argument('--refine-existing',action='store_true',help='Apply the ledger refinement to a saved preliminary phase-2 checkpoint')
    args=ap.parse_args()
    if not args.db.is_file():
        ap.error('restore the phase-1 database first')
    args.output.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(args.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA cache_size=-65536')
        work=Extraction(db)
        if args.refine_existing:
            db.execute('BEGIN IMMEDIATE')
        else:
            db.executescript('BEGIN IMMEDIATE;'+SCHEMA)
            db.executemany('INSERT INTO extraction_role VALUES(?,?)',ROLES.items())
            work.run()
            documents(db)
        refinements=refine_tabular(db)
        print('prior-address unmapped',work.unmapped,'ledger refinements',refinements,flush=True)
        scope=report(db,args.output,work.unmapped)
        scope['ledger_refined_positions']=refinements
        scope['integrity']=[r[0] for r in db.execute('PRAGMA integrity_check')]
        scope['foreign_key_errors']=len(db.execute('PRAGMA foreign_key_check').fetchall())
        assert scope['integrity']==['ok'] and scope['foreign_key_errors']==0
        db.commit()
    with args.db.open('rb') as f:
        scope['database_sha256']=hashlib.file_digest(f,'sha256').hexdigest()
    scope['database_bytes']=args.db.stat().st_size
    (args.output/'audit.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(scope,ensure_ascii=False),flush=True)

if __name__=='__main__':
    main()
