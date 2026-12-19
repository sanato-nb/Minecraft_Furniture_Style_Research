"""Extract modeling knowledge from unresolved phase-3 positions."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from cleanup_history import atoms
from extract import DOC_HOLD, DOC_MEASURE, STAGES, report
from extract_pass3 import adjust_totals
from extract_pass4_rules import FURNITURE_DB, json_role, table_rules
from extract_pass3_rules import NUM
from extract_rules import VALUES, norm

BASELINE = 'e129495e7952b3117cfb01152a863b3aabdc2e4f32b6b240d6ddaa7e2e9f5d78'
SCHEMA = """
CREATE TABLE phase4_tabular_delta(source_id INTEGER,section TEXT,locator TEXT,previous_roles TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator), FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE TABLE phase4_json_delta(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,previous_role TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator,pointer), FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json) WITHOUT ROWID;
CREATE TABLE phase4_document_delta(source_id INTEGER,line_number INTEGER,previous_class TEXT NOT NULL,
 previous_basis TEXT NOT NULL,context_line INTEGER NOT NULL,
 PRIMARY KEY(source_id,line_number), FOREIGN KEY(source_id,line_number) REFERENCES extraction_document,
 FOREIGN KEY(source_id,context_line) REFERENCES document_line(source_id,line_number)) WITHOUT ROWID;
CREATE TABLE phase4_face_correspondence(source_id INTEGER,section TEXT,locator TEXT,other_source_id INTEGER,
 other_section TEXT,other_locator TEXT,matching_columns INTEGER NOT NULL,
 PRIMARY KEY(source_id,section,locator), FOREIGN KEY(source_id,section,locator) REFERENCES source_record,
 FOREIGN KEY(other_source_id,other_section,other_locator) REFERENCES source_record) WITHOUT ROWID;
CREATE TABLE phase4_claim_evidence(source_id INTEGER,line_number INTEGER,target_id INTEGER,section TEXT,locator TEXT,
 PRIMARY KEY(source_id,line_number,target_id,section,locator),
 FOREIGN KEY(source_id,line_number) REFERENCES phase4_document_delta,
 FOREIGN KEY(target_id,section,locator) REFERENCES source_record) WITHOUT ROWID;
CREATE VIEW phase4_new_document_knowledge AS
 SELECT s.path,p.source_id,p.line_number,p.previous_class,d.class,d.basis,p.context_line,c.text context_text,d.reference_count,l.heading,l.text
 FROM phase4_document_delta p JOIN extraction_document d USING(source_id,line_number)
 JOIN source s ON s.id=p.source_id JOIN document_line l USING(source_id,line_number)
 JOIN document_line c ON c.source_id=p.source_id AND c.line_number=p.context_line;
CREATE VIEW phase4_image_observation AS SELECT a.image_id,a.source_id,a.line_number,
 s.path image_path,l.text FROM phase3_image_document a JOIN phase4_document_delta p USING(source_id,line_number)
 JOIN source s ON s.id=a.image_id JOIN document_line l USING(source_id,line_number)
 JOIN extraction_document d USING(source_id,line_number)
 WHERE d.class IN ('MEASUREMENT_OR_OBSERVATION','COMPARISON','RESEARCH_CLAIM','CONDITION_OR_EXCEPTION','MODELING_GUIDANCE');
"""
SUBJECT = re.compile(r'의자|스툴|벤치|소파|침대|테이블|책장|선반|수납|서랍|등받이|좌판|상판|손잡이|다리|램프|화분|문짝|기하|텍스처|화소|스프라이트|모델|면 |부품|좌표|원목|\b(?:chair|seat|bench|shelf|cabinet|table|geometry|model|texture|UV|pixels?|sprite|renderer|parts?)\b',re.I)
PHYSICAL = re.compile(r'요소|두께|높이|깊이|너비|넓이|색|재질|기하|UV|화소|PNG|모델 조립|텍스처|면 배치|경계|점등|좌표|알파|맵핑|렌더|조립|\b(?:texture|geometry|elements?|alpha|mapping|dimensions?|pixels?|shape|material|height)\b',re.I)
ASSERT = re.compile(r'갖는다|같다|달랐|달라진|바뀌|넘는다|쓴다|쓰는|조립한|조립한다|채운다|확정했다|없었다|겹치지 않았다|기록했다|구성된다|형성한다|이었다|였다|\b(?:contains?|comprises?|varies|changes?|matched|remains?|resolved|provides?|replaces?)\b',re.I)
NEED = re.compile(r'(?:확인해야|검증해야|후속 관찰|검토해야|추가 조사|추가.*필요|확인 필요|해야 한다|\b(?:must verify|to be checked|needs? testing|to investigate)\b)',re.I)
OPS = re.compile(r'체크포인트|커밋|인벤토리|다운로드|무결성|분모|전체 행 수|경로 수|마이그레이션|\b(?:workflow|commit|checklist)\b',re.I)
GUIDE = re.compile(r'제작 원칙|모델링.*권장|제작.*권장|권장 사항|권장사항|\b(?:modeling guideline|design rule|construction tip)\b',re.I)
NORMALIZED_FACE = re.compile(r'^(?:north|south|east|west|up|down)$')

def resolve_tables(db,tally,delta):
    sections=db.execute("""SELECT m.source_id,m.section,m.group_id,m.fields,s.stage,s.path,s.format
      FROM extraction_section m JOIN source s ON s.id=m.source_id WHERE EXISTS(
      SELECT 1 FROM extraction_totals x WHERE x.source_id=m.source_id AND x.group_id=m.group_id AND x.code IN ('?','U'))""")
    for sid,sec,gid,fields,stage,path,fmt in sorted(sections,key=lambda r:(STAGES[r[4]],r[0],r[1])):
        fields=json.loads(fields)
        patch=table_rules(stage,path,sec,fields)
        indices=[(i,patch[norm(f)]) for i,f in enumerate(fields) if norm(f) in patch]
        if not indices:
            continue
        previous=[]
        changes=[]
        for loc,roles,raw in db.execute("""SELECT t.locator,t.roles,r.payload FROM extraction_tabular t JOIN source_record r USING(source_id,section,locator)
          WHERE t.source_id=? AND t.section=? AND (instr(t.roles,'?') OR instr(t.roles,'U'))""",(sid,sec)):
            if not any(roles[i] in '?U' for i,role in indices):
                continue
            values=json.loads(raw)
            assert len(roles)==len(values)==len(fields)
            updated=list(roles)
            for i,role in indices:
                old=roles[i]
                if old not in '?U':
                    continue
                val=values[i][1] if fmt=='SQLITE' else values[i]
                if val is None or val=='':
                    continue
                if role=='measure_or_reference':
                    if NUM.fullmatch(str(val)):
                        role='C'
                    elif str(val).startswith(('SEE_ENTRY','PRIOR_ENTRY')):
                        role='E'
                    else:
                        continue
                updated[i]=role
                tally[stage,fmt,old,role]+=1
                delta[sid,gid,old]-=1
                delta[sid,gid,role]+=1
            result=''.join(updated)
            if result!=roles:
                previous.append((sid,sec,loc,roles))
                changes.append((result,sid,sec,loc))
        db.executemany('INSERT INTO phase4_tabular_delta VALUES(?,?,?,?)',previous)
        db.executemany('UPDATE extraction_tabular SET roles=? WHERE source_id=? AND section=? AND locator=?',changes)


def resolve_json(db,tally,delta):
    previous=[]
    updates=[]
    for sid,sec,loc,pointer,gid,old,kind,scalar,stage,path in db.execute("""SELECT j.source_id,j.section,j.locator,j.pointer,
        j.group_id,j.role,j.value_type,j.scalar_json,s.stage,s.path FROM extraction_json j JOIN source s ON s.id=j.source_id
        WHERE j.role IN ('?','U') AND s.stage IN ('1-1','1-2','1-5')"""):
        role=json_role(stage,path,pointer,kind,json.loads(scalar) if scalar is not None else None)
        if role:
            previous.append((sid,sec,loc,pointer,old))
            updates.append((role,sid,sec,loc,pointer))
            tally[stage,'JSON',old,role]+=1
            delta[sid,gid,old]-=1
            delta[sid,gid,role]+=1
    db.executemany('INSERT INTO phase4_json_delta VALUES(?,?,?,?,?)',previous)
    db.executemany('UPDATE extraction_json SET role=? WHERE source_id=? AND section=? AND locator=? AND pointer=?',updates)


def face_correspondence(db):
    face='research/furniture_mods/phase_1-3/C/MODEL_FACES.csv.gz'
    sid=db.execute('SELECT id FROM source WHERE path=?',(face,)).fetchone()[0]
    other=db.execute('SELECT id FROM source WHERE path=?',(FURNITURE_DB,)).fetchone()[0]
    faces={}
    for loc,payload in db.execute("SELECT locator,payload FROM source_record WHERE source_id=? AND section='table:face'",(other,)):
        vals=atoms(payload)
        key=tuple(vals[:3])
        assert key not in faces
        faces[key]=(loc,vals)
    for loc,payload in db.execute("SELECT locator,payload FROM source_record WHERE source_id=? AND section='table'",(sid,)):
        vals=json.loads(payload)
        assert NORMALIZED_FACE.fullmatch(vals[2])
        for i in (1,5,6):
            vals[i]=int(vals[i])
        original=faces.get(tuple(vals[:3]))
        if original and original[1]==vals:
            db.execute('INSERT INTO phase4_face_correspondence VALUES(?,?,?,?,?,?,?)',(sid,'table',loc,other,'table:face',original[0],len(vals)))
    return db.execute('SELECT count(*) FROM phase4_face_correspondence').fetchone()[0]


def resolve_documents(db):
    doc=defaultdict(list)
    for row in db.execute("""SELECT l.source_id,s.path,l.line_number,l.kind,l.heading,l.text,x.class,x.basis
        FROM document_line l JOIN source s ON s.id=l.source_id LEFT JOIN extraction_document x USING(source_id,line_number)
        WHERE s.path LIKE 'research/%' AND (s.path LIKE '%.md' OR s.path LIKE '%.txt') ORDER BY l.source_id,l.line_number"""):
        doc[row[0]].append(row)
    matched=Counter()
    for sid,lines in doc.items():
        previous=None
        table=None
        anchor=None
        for _,path,n,kind,heading,text,old,basis in lines:
            body=text.strip().replace('**','')
            if kind=='HEADING':
                anchor=(n,body)
                table=None
            if kind=='TABLE_ROW' and re.fullmatch(r'[| :\-]+',body) and previous and previous[1]=='TABLE_ROW':
                table=previous
            elif kind not in ('TABLE_ROW','BLANK'):
                table=None
            previous=(n,kind,body)
            if old not in ('INTERPRETATION_HOLD','UNCLASSIFIED') or len(body)<27 or OPS.search(body):
                continue
            if NEED.search(body) or DOC_HOLD.search(body):
                continue
            context=f'{heading} {table[2] if table else ""}'
            if not SUBJECT.search(body+' '+context) or not PHYSICAL.search(body) or not ASSERT.search(body):
                continue
            if kind=='TABLE_ROW':
                # Summary row counts alone are not modeling know-how.
                if not table or n==table[0] or body.count('|')!=table[2].count('|') or not re.search(r'판정|결과|구조|근거|관찰|측정|구현|finding|measure|observation|result',context,re.I):
                    continue
                context_line=table[0]
            elif kind in ('LIST','PROSE'):
                if not anchor or not SUBJECT.search(heading+' '+body) or not (DOC_MEASURE.search(body) or re.search(r'슬롯|부품|형상|텍스처|UV|렌더|[\d/]+블록|coordinate|assembly|vertex',body,re.I)):
                    continue
                context_line=anchor[0]
            else:
                continue
            label='MODELING_GUIDANCE' if GUIDE.search(context) else 'COMPARISON' if re.search(r'비교|교차|같다|달랐|다르|compare',context+' '+body,re.I) else 'MEASUREMENT_OR_OBSERVATION'
            db.execute('INSERT INTO phase4_document_delta VALUES(?,?,?,?,?)',(sid,n,old,basis,context_line))
            db.execute('UPDATE extraction_document SET class=?,basis=? WHERE source_id=? AND line_number=?',
                       (label,'RECORDED_MODELING_CONTEXT',sid,n))
            matched[old]+=1
    target='research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv'
    findings=dict((json.loads(raw)[0],(sid,section,loc)) for sid,section,loc,raw in db.execute(
        'SELECT r.source_id,r.section,r.locator,r.payload FROM source_record r JOIN source s ON s.id=r.source_id WHERE s.path=?',(target,)))
    for sid,line,txt in db.execute("""SELECT v.source_id,v.line_number,v.text FROM phase4_new_document_knowledge v
        WHERE v.path='research/furniture_mods/phase_1-5/C/REPORT.md'"""):
        mentioned=set(re.findall(r'\bC(?:0[1-9]|1[0-9]|2[01])\b',txt))
        for lo,hi in re.findall(r'\bC(\d\d)[–-]C(\d\d)\b',txt):
            if 1<=int(lo)<=int(hi)<=21:
                mentioned.update(f'C{i:02}' for i in range(int(lo),int(hi)+1))
        for token in sorted(mentioned & findings.keys()):
            db.execute('INSERT INTO phase4_claim_evidence VALUES(?,?,?,?,?)',(sid,line,*findings[token]))
    return dict(matched)


def export(db,out):
    queries={
      'document_phase4.csv':'SELECT * FROM phase4_new_document_knowledge ORDER BY path,line_number',
      'document_open.csv':"""SELECT s.path,d.line_number,l.heading,l.text,d.class,d.basis FROM extraction_document d
        JOIN document_line l USING(source_id,line_number) JOIN source s ON s.id=d.source_id
        WHERE d.class IN ('UNCLASSIFIED','INTERPRETATION_HOLD') ORDER BY s.path,d.line_number""",
      'image_observation_links.csv':'SELECT * FROM phase4_image_observation ORDER BY image_path,source_id,line_number',
      'face_reuse.csv':'SELECT * FROM phase4_face_correspondence ORDER BY locator',
      'comparative_claim_ledger_links.csv':'SELECT * FROM phase4_claim_evidence ORDER BY source_id,line_number,locator',
      'structured_open.csv.gz':'SELECT * FROM phase3_open_positions',
    }
    for name,query in queries.items():
        opener=gzip.open if name.endswith('.gz') else open
        with opener(out/name,'wt',encoding='utf-8',newline='') as stream:
            rows=db.execute(query)
            writer=csv.writer(stream)
            writer.writerow([x[0] for x in rows.description])
            writer.writerows(rows)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--db',required=True,type=Path)
    ap.add_argument('--output',required=True,type=Path)
    args=ap.parse_args()
    with args.db.open('rb') as f:
        baseline=hashlib.file_digest(f,'sha256').hexdigest()
    if baseline!=BASELINE:
        ap.error('restore a verified phase-3 work copy')
    args.output.mkdir(parents=True,exist_ok=True)
    tally=Counter()
    delta=Counter()
    with sqlite3.connect(args.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA cache_size=-65536')
        db.executescript('BEGIN IMMEDIATE;'+SCHEMA)
        resolve_tables(db,tally,delta)
        resolve_json(db,tally,delta)
        adjust_totals(db,delta)
        reused=face_correspondence(db)
        docs=resolve_documents(db)
        result=report(db,args.output,Counter())
        result['phase4']={
            'baseline_sha256':baseline,'new_positions':tally.total(),
            'from_unclassified':sum(n for (s,f,o,k),n in tally.items() if o=='?'),
            'from_interpretation_hold':sum(n for (s,f,o,k),n in tally.items() if o=='U'),
            'new_interpretation_holds':0,
            'new_research_positions':sum(n for (s,f,o,k),n in tally.items() if k in VALUES),
            'roles':dict(Counter({k:sum(n for (s,f,o,c),n in tally.items() if c==k) for s,f,o,k in tally})),
            'transitions_by_stage_format':[[s,f,o,k,n] for (s,f,o,k),n in sorted(tally.items())],
            'prior_hold_in_cumulative':result['role_positions']['PRIOR_HOLD'],
            'cumulative_without_prior_hold':result['cumulative_classified_positions']-result['role_positions']['PRIOR_HOLD'],
            'new_document_research_from':docs,'exact_historical_face_row_reuse':reused,
            'document_finding_ledger_links':db.execute('SELECT count(*) FROM phase4_claim_evidence').fetchone()[0],
            'images_with_new_recorded_document_observations':db.execute('SELECT count(DISTINCT image_id) FROM phase4_image_observation').fetchone()[0],
            'image_status_preserved':dict(db.execute('SELECT status,count(*) FROM phase3_image GROUP BY status')),
        }
        assert result['phase4']['new_positions']==result['cumulative_classified_positions']-14589155
        assert result['phase4']['new_research_positions']==result['new_research_value_positions']-3245061
        assert result['phase4']['from_unclassified']==1764064-result['unclassified_positions']
        assert result['phase4']['from_interpretation_hold']==104273-result['new_interpretation_holds']
        export(db,args.output)
        result['integrity']=[r[0] for r in db.execute('PRAGMA integrity_check')]
        result['foreign_key_errors']=len(db.execute('PRAGMA foreign_key_check').fetchall())
        assert result['integrity']==['ok'] and result['foreign_key_errors']==0
        db.commit()
    with args.db.open('rb') as f:
        result['database_sha256']=hashlib.file_digest(f,'sha256').hexdigest()
    result['database_bytes']=args.db.stat().st_size
    (args.output/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
