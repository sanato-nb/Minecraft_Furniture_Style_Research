"""Refine unresolved positions in the phase-2 master, without rebuilding sources."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import sqlite3
from urllib.parse import unquote

from extract import DOC_CLAIM, DOC_COMPARE, DOC_HOLD, DOC_MEASURE, DOC_SCOPE, DOC_SUBJECT, STAGES, report
from extract_pass3_rules import classify_cell, classify_json, tabular_rules
from extract_rules import ROLES, VALUES, norm

SCHEMA = """
CREATE TABLE phase3_tabular_delta(source_id INTEGER,section TEXT,locator TEXT,previous_roles TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator), FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE TABLE phase3_json_delta(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,previous_role TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator,pointer), FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json) WITHOUT ROWID;
CREATE TABLE phase3_document_delta(source_id INTEGER,line_number INTEGER,previous_class TEXT NOT NULL,
 previous_basis TEXT NOT NULL,context_line INTEGER NOT NULL,
 PRIMARY KEY(source_id,line_number), FOREIGN KEY(source_id,line_number) REFERENCES extraction_document,
 FOREIGN KEY(source_id,context_line) REFERENCES document_line(source_id,line_number)) WITHOUT ROWID;
CREATE TABLE phase3_image(image_id INTEGER PRIMARY KEY REFERENCES source,status TEXT NOT NULL);
CREATE TABLE phase3_image_document(image_id INTEGER REFERENCES phase3_image,source_id INTEGER,
 line_number INTEGER,reference TEXT NOT NULL,has_recorded_observation INTEGER NOT NULL,
 PRIMARY KEY(image_id,source_id,line_number), FOREIGN KEY(source_id,line_number) REFERENCES document_line) WITHOUT ROWID;
CREATE TABLE phase3_image_record(image_id INTEGER REFERENCES phase3_image,source_id INTEGER,section TEXT,
 locator TEXT,reference TEXT NOT NULL,PRIMARY KEY(image_id,source_id,section,locator),
 FOREIGN KEY(source_id,section,locator) REFERENCES source_record) WITHOUT ROWID;
CREATE TABLE phase3_image_tile(image_id INTEGER REFERENCES phase3_image,evidence_path TEXT REFERENCES prior_evidence,
 line_number INTEGER,tile_index INTEGER,original_png TEXT NOT NULL,matched_box TEXT NOT NULL,
 opaque_pixels_confirmed INTEGER NOT NULL,tile_pixels INTEGER NOT NULL,verdict TEXT NOT NULL,
 PRIMARY KEY(image_id,evidence_path,line_number)) WITHOUT ROWID;
CREATE VIEW phase3_open_positions AS
 SELECT *,CASE role WHEN 'H' THEN 'PRESERVED_PHASE1_CONFLICT'
 WHEN 'U' THEN 'INSUFFICIENT_SEMANTIC_CONTEXT' ELSE 'NO_APPLICABLE_SCHEMA_RULE' END reason FROM extraction_open_positions;
CREATE VIEW phase3_new_document_knowledge AS SELECT s.path,d.source_id,d.line_number,
 x.previous_class,d.class,d.basis,x.context_line,c.text context_text,l.heading,l.text
 FROM phase3_document_delta x JOIN extraction_document d USING(source_id,line_number)
 JOIN source s ON s.id=d.source_id JOIN document_line l USING(source_id,line_number)
 JOIN document_line c ON c.source_id=x.source_id AND c.line_number=x.context_line;
"""
TABLE_ROLE = re.compile(r'(?:치수|좌표|두께|비율|UV|밝기|투명도|재질|텍스처|render|opacity|dimension|measurement|geometry|rotation|elements?|faces?)',re.I)
DOCUMENT_RESULT = re.compile(r'(?:관찰|비교 결과|좌표|치수|정점|원점|회전|바인딩|상속|투명|색상|픽셀|부품|층|경계|오프셋|실측|\b(?:observed|geometry|vertices|offset|mapped|inheritance|layer|alpha|width|height)\b)',re.I)
DOCUMENT_ASSERT = re.compile(r'(?:이다|였다|한다|됐다|사용|유지|변환|이어|겹|선택|배치|나타|없다|포함|으로 연결|불일치|\b(?:is|are|shows?|preserves?|uses?|maps?|remains?|yield|set|has|have|does)\b)',re.I)
PROCESS = re.compile(r'(?:커밋|인벤토리|대기열|업로드|무결성|GitHub Actions|파일 수|경로 수|분모|행 수|SHA256|체크포인트|시작점|download|workflow|\bSHA\b)',re.I)
MD_LINK = re.compile(r'\]\(<?([^\s)>]+)>?\)')
REF_TOKEN = re.compile(r'[\w./%+\-가-힣]+\.(?:png|jpe?g|svg)(?![\w.])',re.I)
DOC_RESEARCH = ('CONDITION_OR_EXCEPTION','MODELING_GUIDANCE','COMPARISON','MEASUREMENT_OR_OBSERVATION','RESEARCH_CLAIM')


def adjust_totals(db,delta):
    for (sid,gid,code),amount in delta.items():
        if amount:
            db.execute("""INSERT INTO extraction_totals VALUES(?,?,?,?)
                ON CONFLICT(source_id,group_id,code) DO UPDATE SET positions=positions+excluded.positions""",
                (sid,gid,code,amount))
    db.execute('DELETE FROM extraction_totals WHERE positions=0')
    assert not db.execute('SELECT 1 FROM extraction_totals WHERE positions<0 LIMIT 1').fetchone()


def tabular(db,tally,delta):
    sections=db.execute("""SELECT m.source_id,m.section,m.group_id,m.fields,s.stage,s.path,s.format
      FROM extraction_section m JOIN source s ON s.id=m.source_id WHERE EXISTS(
      SELECT 1 FROM extraction_totals x WHERE x.source_id=m.source_id AND x.group_id=m.group_id AND x.code IN ('?','U'))""")
    for sid,sec,gid,fields,stage,path,fmt in sorted(sections,key=lambda r:(STAGES[r[4]],r[0],r[1])):
        fields=json.loads(fields)
        patch=tabular_rules(stage,path,sec,fields)
        changes=[]
        previous=[]
        for loc,roles,raw in db.execute("""SELECT t.locator,t.roles,r.payload FROM extraction_tabular t
          JOIN source_record r USING(source_id,section,locator) WHERE t.source_id=? AND t.section=?
          AND (instr(t.roles,'?')>0 OR instr(t.roles,'U')>0)""",(sid,sec)):
            values=json.loads(raw)
            assert len(values)==len(roles)==len(fields)
            updated=list(roles)
            for i,(old,field,value) in enumerate(zip(roles,fields,values)):
                if old not in '?U':
                    continue
                value=value[1] if fmt=='SQLITE' else value
                new=classify_cell(patch.get(norm(field)),value)
                if new:
                    updated[i]=new
                    tally[stage,fmt,old,new]+=1
                    delta[sid,gid,old]-=1
                    delta[sid,gid,new]+=1
            result=''.join(updated)
            if result!=roles:
                previous.append((sid,sec,loc,roles))
                changes.append((result,sid,sec,loc))
        db.executemany('INSERT INTO phase3_tabular_delta VALUES(?,?,?,?)',previous)
        db.executemany('UPDATE extraction_tabular SET roles=? WHERE source_id=? AND section=? AND locator=?',changes)


def json_positions(db,tally,delta):
    changes=[]
    previous=[]
    for sid,sec,loc,pointer,kind,value,gid,old,stage,path in db.execute("""
      SELECT j.source_id,j.section,j.locator,j.pointer,j.value_type,j.scalar_json,j.group_id,j.role,s.stage,s.path
      FROM extraction_json j JOIN source s ON s.id=j.source_id WHERE j.role IN ('?','U')"""):
        new=classify_json(path,pointer,kind,json.loads(value) if value is not None else None)
        if new:
            previous.append((sid,sec,loc,pointer,old))
            changes.append((new,sid,sec,loc,pointer))
            tally[stage,'JSON',old,new]+=1
            delta[sid,gid,old]-=1
            delta[sid,gid,new]+=1
    db.executemany('INSERT INTO phase3_json_delta VALUES(?,?,?,?,?)',previous)
    db.executemany('UPDATE extraction_json SET role=? WHERE source_id=? AND section=? AND locator=? AND pointer=?',changes)


def documents(db):
    doc_rows=defaultdict(list)
    for row in db.execute("""
      SELECT l.source_id,l.line_number,l.kind,l.heading,l.text,x.class,x.basis
      FROM document_line l LEFT JOIN extraction_document x USING(source_id,line_number)
      JOIN source s ON s.id=l.source_id WHERE s.path LIKE '%.md' OR s.path LIKE '%.txt' OR s.path LIKE '%.rst'
      ORDER BY l.source_id,l.line_number"""):
        doc_rows[row[0]].append(row)
    references={(i,n) for i,n in db.execute('SELECT DISTINCT source_id,line_number FROM document_reference')}
    results=Counter()
    for sid,lines in doc_rows.items():
        anchor=None
        table=None
        previous=None
        for _,n,kind,heading,line,old,basis in lines:
            clean=line.strip().replace('**','')
            if kind=='HEADING':
                anchor=(n,clean)
                table=None
            if kind=='TABLE_ROW' and re.fullmatch(r'[| :\-]+',clean) and previous and previous[2]=='TABLE_ROW':
                table=(previous[1],previous[4],clean.count('|'))
            elif kind not in ('BLANK','TABLE_ROW'):
                table=None
            previous=(sid,n,kind,heading,clean)
            if old not in ('UNCLASSIFIED','INTERPRETATION_HOLD') or DOC_HOLD.search(clean) or len(clean)<16:
                continue
            subject=bool(DOC_SUBJECT.search(clean))
            result=bool(DOCUMENT_RESULT.search(clean))
            assertion=bool(DOCUMENT_ASSERT.search(clean) or DOC_CLAIM.search(clean))
            measured=bool(DOC_MEASURE.search(clean))
            cited=(sid,n) in references
            context=anchor if anchor and anchor[1].lstrip('# ').strip()==heading.strip() else None
            choice=None
            if kind=='TABLE_ROW' and table and table[0]!=n and clean.count('|')==table[2] and TABLE_ROLE.search(table[1]):
                if measured or subject and result and assertion or cited and subject and result:
                    choice=('MEASUREMENT_OR_OBSERVATION','RECORDED_TABLE_MEASUREMENT',table[0])
            elif kind in ('LIST','PROSE'):
                topic=bool(subject or context and DOC_SUBJECT.search(context[1]))
                if topic and (measured or result and assertion) and (result or cited or measured):
                    if not PROCESS.search(clean) or measured or cited and result:
                        label='COMPARISON' if DOC_COMPARE.search(clean) else 'CONDITION_OR_EXCEPTION' if DOC_SCOPE.search(clean) else 'MEASUREMENT_OR_OBSERVATION' if measured else 'RESEARCH_CLAIM'
                        choice=(label,'RECORDED_CONTEXTUAL_DOCUMENT_CLAIM',context[0] if context else n)
            if choice:
                label,method,context_line=choice
                db.execute('INSERT INTO phase3_document_delta VALUES(?,?,?,?,?)',(sid,n,old,basis,context_line))
                db.execute('UPDATE extraction_document SET class=?,basis=? WHERE source_id=? AND line_number=?',(label,method,sid,n))
                results[old]+=1
    return dict(results)


def images(db):
    candidates=dict(db.execute("SELECT path,id FROM source WHERE format='IMAGE_REFERENCE'"))
    db.executemany("INSERT INTO phase3_image VALUES(?,'REFERENCE_ONLY')",((n,) for n in candidates.values()))
    by_name=defaultdict(list)
    for path,i in candidates.items():
        by_name[PurePosixPath(path).name].append(path)

    def resolve(source,text):
        seen=set()
        for token in (*MD_LINK.findall(text),*REF_TOKEN.findall(text)):
            ref=unquote(token)
            if '://' in token or not REF_TOKEN.fullmatch(ref) or ref in seen:
                continue
            seen.add(ref)
            relative=posixpath.normpath(posixpath.join(posixpath.dirname(source),ref))
            if ref in candidates:
                yield candidates[ref],ref
            elif relative in candidates:
                yield candidates[relative],ref
            elif '/' not in ref and len(by_name[ref])==1:
                path=by_name[ref][0]
                a=PurePosixPath(path).parts
                b=PurePosixPath(source).parts
                if a[:4]==b[:4]:
                    yield candidates[path],ref

    for sid,path,n,t,c in db.execute("""
      SELECT l.source_id,s.path,l.line_number,l.text,x.class FROM document_line l JOIN source s ON s.id=l.source_id
      LEFT JOIN extraction_document x USING(source_id,line_number)
      WHERE l.kind!='CODE_BLOCK' AND (s.path LIKE '%.md' OR s.path LIKE '%.txt' OR s.path LIKE '%.rst')"""):
        for i,ref in resolve(path,t):
            flag=int(c in DOC_RESEARCH)
            db.execute('INSERT OR IGNORE INTO phase3_image_document VALUES(?,?,?,?,?)',(i,sid,n,ref,flag))

    for sid,path,sec,loc,raw in db.execute("""
      SELECT s.id,s.path,r.section,r.locator,r.payload FROM source_record r JOIN source s ON s.id=r.source_id
      WHERE (s.format='TABLE' OR s.format='JSON') AND
      (s.path LIKE '%visual%' OR s.path LIKE '%evidence%' OR s.path LIKE '%manifest%' OR
       s.path LIKE '%followup%' OR s.path LIKE '%TEX11-%' OR s.path LIKE '%OBSERV%')
      AND (r.payload LIKE '%.jpg%' OR r.payload LIKE '%.jpeg%' OR r.payload LIKE '%.png%' OR r.payload LIKE '%.svg%')"""):
        for i,ref in resolve(path,raw):
            db.execute('INSERT OR IGNORE INTO phase3_image_record VALUES(?,?,?,?,?)',(i,sid,sec,loc,ref))

    evidence,codec,body=db.execute("SELECT path,codec,body FROM prior_evidence WHERE path LIKE '%/visual_tile_positions.csv'").fetchone()
    assert codec=='gzip'
    tile_reader=csv.DictReader(io.StringIO(gzip.decompress(body).decode('utf-8-sig')))
    for n,row in enumerate(tile_reader,2):
        i=candidates.get(row['path'])
        if i is not None:
            db.execute('INSERT INTO phase3_image_tile VALUES(?,?,?,?,?,?,?,?,?)',(
                i,evidence,n,int(row['tile_index']),row['original_png'],row['matched_box'],
                int(row['opaque_pixels_confirmed']),int(row['tile_pixels']),row['verdict']))
    db.execute("""UPDATE phase3_image SET status=CASE
      WHEN EXISTS(SELECT 1 FROM phase3_image_tile t WHERE t.image_id=phase3_image.image_id) THEN 'PRIOR_TILE_EVIDENCE'
      WHEN EXISTS(SELECT 1 FROM phase3_image_document d WHERE d.image_id=phase3_image.image_id AND d.has_recorded_observation=1)
        THEN 'DOCUMENTED_RESEARCH_LINK'
      WHEN EXISTS(SELECT 1 FROM phase3_image_document d WHERE d.image_id=phase3_image.image_id)
        OR EXISTS(SELECT 1 FROM phase3_image_record r WHERE r.image_id=phase3_image.image_id)
        THEN 'EXPLICIT_REFERENCE_LINK'
      ELSE 'REFERENCE_ONLY' END""")


def export(db,out):
    queries={
      'document_phase3.csv':'SELECT * FROM phase3_new_document_knowledge ORDER BY path,line_number',
      'document_open.csv':"""SELECT s.path,d.line_number,l.heading,l.text,d.class,d.basis
        FROM extraction_document d JOIN document_line l USING(source_id,line_number) JOIN source s ON s.id=d.source_id
        WHERE d.class IN ('UNCLASSIFIED','INTERPRETATION_HOLD') ORDER BY s.path,d.line_number""",
      'image_status.csv':"""SELECT s.path,s.git_blob,s.byte_count,p.status,
        (SELECT count(*) FROM phase3_image_document d WHERE d.image_id=p.image_id) document_links,
        (SELECT count(*) FROM phase3_image_record r WHERE r.image_id=p.image_id) record_links,
        (SELECT count(*) FROM phase3_image_tile t WHERE t.image_id=p.image_id) prior_tile_rows
        FROM phase3_image p JOIN source s ON s.id=p.image_id ORDER BY s.path""",
      'image_document_links.csv':"""SELECT i.path image,d.path document, x.line_number,x.reference,x.has_recorded_observation,
        l.text,group_concat(o.path,' | ') co_cited_ledgers FROM phase3_image_document x
        JOIN source i ON i.id=x.image_id JOIN source d ON d.id=x.source_id JOIN document_line l USING(source_id,line_number)
        LEFT JOIN document_reference r USING(source_id,line_number) LEFT JOIN source o ON o.id=r.target_source_id
        GROUP BY x.image_id,x.source_id,x.line_number ORDER BY image,document,x.line_number""",
      'image_record_links.csv':"""SELECT i.path image,s.path ledger,x.section,x.locator,x.reference
        FROM phase3_image_record x JOIN source i ON i.id=x.image_id JOIN source s ON s.id=x.source_id
        ORDER BY image,ledger,x.section,x.locator""",
      'image_prior_tiles.csv':"""SELECT s.path,t.* FROM phase3_image_tile t JOIN source s ON s.id=t.image_id ORDER BY s.path,t.tile_index""",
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
    if baseline!='de9fe71d2bfd161e893eb766d2ca30a4f462b0a85ac799d65b612d0dcc1975d4':
        ap.error('use a fresh verified copy of the phase-2 database')
    args.output.mkdir(parents=True,exist_ok=True)
    tally=Counter()
    delta=Counter()
    with sqlite3.connect(args.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA cache_size=-65536')
        db.executescript('BEGIN IMMEDIATE;'+SCHEMA)
        tabular(db,tally,delta)
        print('tabular positions refined:',tally.total(),flush=True)
        json_positions(db,tally,delta)
        print('positions refined with JSON:',tally.total(),flush=True)
        adjust_totals(db,delta)
        doc=documents(db)
        images(db)
        result=report(db,args.output,Counter())
        result['phase3']={
            'baseline_sha256':baseline,
            'new_positions':tally.total(),
            'from_unclassified':sum(n for (s,f,o,k),n in tally.items() if o=='?'),
            'from_interpretation_hold':sum(n for (s,f,o,k),n in tally.items() if o=='U'),
            'new_interpretation_holds':0,
            'new_research_positions':sum(n for (s,f,o,k),n in tally.items() if k in VALUES),
            'roles':dict(Counter({k:sum(n for (s,f,o,c),n in tally.items() if c==k) for k in ROLES})),
            'transitions_by_stage_format':[[s,f,o,k,n] for (s,f,o,k),n in sorted(tally.items())],
            'prior_hold_in_cumulative':result['role_positions']['PRIOR_HOLD'],
            'cumulative_without_prior_hold':result['cumulative_classified_positions']-result['role_positions']['PRIOR_HOLD'],
            'new_document_research_from':doc,
            'image_status':dict(db.execute('SELECT status,count(*) FROM phase3_image GROUP BY status')),
            'image_links':{t:db.execute('SELECT count(*) FROM phase3_image_'+t).fetchone()[0] for t in ('document','record','tile')},
        }
        assert result['phase3']['new_positions']==result['cumulative_classified_positions']-12927433
        assert result['phase3']['new_research_positions']==result['new_research_value_positions']-2959103
        assert result['phase3']['from_unclassified']==3401635-result['unclassified_positions']
        assert result['phase3']['from_interpretation_hold']==128424-result['new_interpretation_holds']
        assert sum(result['phase3']['image_status'].values())==70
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
