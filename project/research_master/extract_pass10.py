"""Apply explicitly reviewed document decisions to a verified pass-9 copy."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from posixpath import normpath
import sqlite3

from extract_pass3 import adjust_totals


BASELINE = '4483fc13b2ec8d3912459f554c5227aa4dab4cff8d15eca89f0294960debb138'
SCHEMA = """
CREATE TABLE phase10_report(
 source_id INTEGER PRIMARY KEY REFERENCES source(id),
 review TEXT NOT NULL CHECK(review IN ('full','partial')),
 note TEXT NOT NULL
);
CREATE TABLE phase10_knowledge(
 id INTEGER PRIMARY KEY, source_id INTEGER NOT NULL REFERENCES phase10_report,
 topic TEXT NOT NULL, subject TEXT NOT NULL, kind TEXT NOT NULL,
 summary TEXT NOT NULL, application TEXT NOT NULL, conditions TEXT NOT NULL,
 relation TEXT NOT NULL CHECK(relation IN ('semantic_package','existing_context')),
 UNIQUE(source_id,topic,subject)
);
CREATE TABLE phase10_evidence(
 knowledge_id INTEGER REFERENCES phase10_knowledge, source_id INTEGER,
 line_number INTEGER, line_sha256 TEXT NOT NULL,
 PRIMARY KEY(knowledge_id,source_id,line_number),
 FOREIGN KEY(source_id,line_number) REFERENCES document_line
) WITHOUT ROWID;
CREATE TABLE phase10_ledger(
 knowledge_id INTEGER REFERENCES phase10_knowledge, source_id INTEGER REFERENCES source,
 scope TEXT NOT NULL, section TEXT NOT NULL, locator TEXT NOT NULL,
 evidence_sha256 TEXT NOT NULL,
 PRIMARY KEY(knowledge_id,source_id,section,locator)
) WITHOUT ROWID;
CREATE TABLE phase10_prior(
 knowledge_id INTEGER REFERENCES phase10_knowledge,
 block_id INTEGER REFERENCES phase9_knowledge_block,
 PRIMARY KEY(knowledge_id,block_id)
) WITHOUT ROWID;
CREATE TABLE phase10_document_delta(
 source_id INTEGER, line_number INTEGER, previous_class TEXT NOT NULL,
 previous_basis TEXT NOT NULL, new_class TEXT NOT NULL, reason TEXT NOT NULL,
 line_sha256 TEXT NOT NULL, PRIMARY KEY(source_id,line_number),
 FOREIGN KEY(source_id,line_number) REFERENCES extraction_document
) WITHOUT ROWID;
CREATE TABLE phase10_tabular_delta(
 source_id INTEGER, section TEXT, locator TEXT, previous_roles TEXT NOT NULL,
 new_roles TEXT NOT NULL, reason TEXT NOT NULL, payload_sha256 TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator),
 FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular
) WITHOUT ROWID;
"""
# Exact reviewed contracts. Only originally open positions are updated.
CONTRACTS = {
 'research/furniture_mods/phase_1-3/B/source_verification/B_MACAW_ENTRY_QUEUE.csv': (
     28, 'Macaw source-verification batches, routing and workflow status',
     dict(asset_family='Q',resource_kind='Q',file_count='M',start_source_path='E',
          end_source_path='E',next_stage='M',processing_status='T')),
 'research/furniture_mods/phase_1-3/followup/D_COLLISION_PROBES.csv': (
     18, 'Recorded runtime centered armor-stand probe, in milliblocks and blocks',
     dict(sample='I',armor_stand_y_milliblocks='R',height_above_floor='R')),
 'research/vanilla_textures/by_stage/1-1-06/TEX06-R002/EDGE_SEAM_PAIRWISE.csv': (
     64, 'Existing static horizontal or vertical PNG seam metric, over 48 channel pairs',
     dict(boundary='Q',rotation_left_or_top_image_cw_deg='Q',
          rotation_right_or_bottom_image_cw_deg='Q',abs_channel_delta_sum_over_48='C')),
 'research/vanilla_textures/by_stage/1-1-06/TEX06-R005/PANEL_PIXEL_METRICS.csv': (
     4, 'Existing static 2×2 image seam panel, plus prior-result check',
     dict(panel='I',TL_TR_BL_BR='Q',comparison_count='Q',exact_equal_pairs='C',
          nonmatching_pairs='C',prior_R002_metrics_reproduced='T')),
 'research/vanilla_textures/by_stage/1-1-06/TEX06-R005/SOURCE_UV_TOP_CORNERS.csv': (
     40, 'Existing static top-face coordinate trace, conditional on projection',
     dict(context='Q',conditional_image_cw_deg='Q',screen_corner='I',screen_x='Q',
          screen_y='Q',source_png_x='C',source_png_y='C')),
 'research/vanilla_textures/by_stage/1-1-06/TEX06-R005/TOP_SEAM_PIXEL_COORDS.csv': (
     256, 'Existing exact comparison of paired source RGB triplets in the static seam audit',
     dict(exact_match='C')),
}


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def file_digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def one(db, query, args):
    result = db.execute(query,args).fetchone()
    if result is None:
        raise ValueError(f'Missing validated address {args!r}')
    return result


def apply_documents(db, decisions):
    for report in decisions:
        path = Path(report['path'])
        sid, = one(db,'SELECT id FROM source WHERE path=?',(path.as_posix(),))
        db.execute('INSERT INTO phase10_report VALUES(?,?,?)',(sid,report['review'],report['note']))
        for claim in report['claims']:
            kid = db.execute('INSERT INTO phase10_knowledge VALUES(NULL,?,?,?,?,?,?,?,?)',
                             (sid,*(claim[k] for k in ('topic','subject','kind','summary',
                                                      'application','conditions','relation')))).lastrowid
            for number in claim['lines']:
                line, = one(db,'SELECT text FROM document_line WHERE source_id=? AND line_number=?',(sid,number))
                db.execute('INSERT INTO phase10_evidence VALUES(?,?,?,?)',(kid,sid,number,digest(line)))
            for bid in claim['prior']:
                db.execute('INSERT INTO phase10_prior VALUES(?,?)',(kid,bid))
            for ledger in claim['ledgers']:
                target = normpath((path.parent / ledger).as_posix())
                lid,blob = one(db,'SELECT id,git_blob FROM source WHERE path=?',(target,))
                locators = claim['anchors'].get(ledger,[])
                if not locators:
                    db.execute('INSERT INTO phase10_ledger VALUES(?,?,?,?,?,?)',
                               (kid,lid,'source_context','','',blob))
                for locator in locators:
                    section,payload = one(db,'SELECT section,payload FROM source_record WHERE source_id=? AND locator=?',(lid,str(locator)))
                    db.execute('INSERT INTO phase10_ledger VALUES(?,?,?,?,?,?)',
                               (kid,lid,'record',section,str(locator),digest(payload)))
        for line,role in report['roles'].items():
            old,basis,body = one(db,'SELECT d.class,d.basis,l.text FROM extraction_document d JOIN document_line l USING(source_id,line_number) WHERE d.source_id=? AND d.line_number=?',(sid,line))
            if old not in ('UNCLASSIFIED','INTERPRETATION_HOLD','CODE_OR_REFERENCE'):
                raise ValueError(f'Unexpected document role {old} at {path}:{line}')
            reason = 'Manual reading of full report, with linked contextual evidence'
            db.execute('INSERT INTO phase10_document_delta VALUES(?,?,?,?,?,?,?)',(sid,line,old,basis,role,reason,digest(body)))
            db.execute('UPDATE extraction_document SET class=?,prior_class=?,basis=? WHERE source_id=? AND line_number=?',(role,old,reason,sid,line))


def apply_structured(db):
    totals = Counter()
    by_stage = {}
    for path,(count,reason,rules) in CONTRACTS.items():
        sid,stage,group,fields = one(db,"SELECT s.id,s.stage,e.group_id,e.fields FROM source s JOIN extraction_section e ON s.id=e.source_id WHERE s.path=? AND e.section='table'",(path,))
        columns = json.loads(fields)
        if not rules.keys() <= set(columns) or len(columns) != len(set(columns)):
            raise ValueError(f'Schema drift at {path}')
        records = db.execute("SELECT locator,roles,payload FROM extraction_tabular JOIN source_record USING(source_id,section,locator) WHERE source_id=? AND section='table' ORDER BY locator",(sid,)).fetchall()
        if len(records) != count:
            raise ValueError(f'Unexpected record count at {path}')
        observed = by_stage.setdefault(stage,Counter())
        for locator,old,payload in records:
            row = json.loads(payload)
            if not len(old) == len(row) == len(columns):
                raise ValueError(f'Row width drift at {path}:{locator}')
            new = ''.join(rules.get(field,code) if code in '?U' and value != '' else code
                          for field,value,code in zip(columns,row,old))
            if new == old:
                continue
            for before,after in zip(old,new):
                if before != after:
                    totals[sid,group,before] -= 1
                    totals[sid,group,after] += 1
                    observed[after] += 1
            db.execute('INSERT INTO phase10_tabular_delta VALUES(?,?,?,?,?,?,?)',
                       (sid,'table',locator,old,new,reason,digest(payload)))
            db.execute("UPDATE extraction_tabular SET roles=? WHERE source_id=? AND section='table' AND locator=?",(new,sid,locator))
    adjust_totals(db,totals)
    return by_stage


EXPORTS = {
 'reports.csv': 'SELECT s.path,s.stage,r.review,r.note,(SELECT count(*) FROM phase10_knowledge WHERE source_id=s.id) packages FROM phase10_report r JOIN source s ON s.id=r.source_id ORDER BY s.stage,s.path',
 'knowledge.csv': 'SELECT s.path,s.stage,k.* FROM phase10_knowledge k JOIN source s ON s.id=k.source_id ORDER BY k.id',
 'knowledge_sources.csv': 'SELECT e.knowledge_id,s.path,s.git_blob,e.line_number,e.line_sha256,l.text FROM phase10_evidence e JOIN source s ON s.id=e.source_id JOIN document_line l ON l.source_id=e.source_id AND l.line_number=e.line_number ORDER BY e.knowledge_id,e.line_number',
 'ledger_links.csv': 'SELECT l.knowledge_id,s.path,l.scope,l.section,l.locator,l.evidence_sha256 FROM phase10_ledger l JOIN source s ON s.id=l.source_id ORDER BY 1,2,3,4,5',
 'prior_links.csv': 'SELECT * FROM phase10_prior ORDER BY 1,2',
 'document_changes.csv': 'SELECT s.path,d.* FROM phase10_document_delta d JOIN source s ON s.id=d.source_id ORDER BY 1,3',
 'structured_changes.csv': 'SELECT s.path,d.* FROM phase10_tabular_delta d JOIN source s ON s.id=d.source_id ORDER BY 1,4',
 'remaining_documents.csv': """SELECT s.path,s.stage,d.line_number,d.class FROM extraction_document d JOIN source s ON s.id=d.source_id WHERE d.class IN ('INTERPRETATION_HOLD','UNCLASSIFIED') ORDER BY s.path,d.line_number""",
 'file_progress.csv': """WITH pos AS (SELECT source_id,sum(positions) all_positions,sum(CASE WHEN code IN ('?','U') THEN positions ELSE 0 END) open_positions FROM extraction_totals GROUP BY source_id), doc AS (SELECT source_id,count(*) document_lines,sum(class IN ('UNCLASSIFIED','INTERPRETATION_HOLD')) open_lines FROM extraction_document GROUP BY source_id) SELECT s.path,s.stage,coalesce(pos.all_positions,0) positions,coalesce(pos.open_positions,0) structured_open,coalesce(doc.document_lines,0) document_lines,coalesce(doc.open_lines,0) document_open,r.review FROM source s LEFT JOIN pos ON s.id=pos.source_id LEFT JOIN doc ON s.id=doc.source_id LEFT JOIN phase10_report r ON s.id=r.source_id ORDER BY s.path""",
}


def export(db,folder,name,query):
    with (folder/name).open('w',encoding='utf-8',newline='') as stream:
        cur = db.execute(query)
        out = csv.writer(stream)
        out.writerow([col[0] for col in cur.description])
        out.writerows(cur)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('db',type=Path)
    parser.add_argument('decisions',type=Path)
    parser.add_argument('reports',type=Path)
    args = parser.parse_args()
    if file_digest(args.db) != BASELINE:
        parser.error('Expected byte-for-byte verified pass-9 database copy')
    decisions = json.loads(args.decisions.read_text(encoding='utf-8'))
    args.reports.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(args.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        before_docs = dict(db.execute('SELECT class,count(*) FROM extraction_document GROUP BY class'))
        before_struct = dict(db.execute('SELECT code,sum(positions) FROM extraction_totals GROUP BY code'))
        db.executescript('BEGIN IMMEDIATE;\n'+SCHEMA)
        apply_documents(db,decisions)
        by_stage = apply_structured(db)
        db.commit()
        audit = dict(baseline_sha256=BASELINE,
                     before_documents=before_docs,before_structured=before_struct,
                     after_documents=dict(db.execute('SELECT class,count(*) FROM extraction_document GROUP BY class')),
                     after_structured=dict(db.execute('SELECT code,sum(positions) FROM extraction_totals GROUP BY code')),
                     structured_new_roles=by_stage,
                     eligible_report_files=db.execute("SELECT count(*) FROM source WHERE format='TEXT' AND (lower(path) LIKE '%.md' OR lower(path) LIKE '%.txt') AND EXISTS (SELECT 1 FROM document_line WHERE source_id=source.id)").fetchone()[0],
                     report_coverage=list(db.execute('SELECT r.review,count(*) FROM phase10_report r GROUP BY r.review')),
                     knowledge_by_kind=list(db.execute('SELECT relation,kind,count(*) FROM phase10_knowledge GROUP BY relation,kind')),
                     ledger_links=list(db.execute('SELECT scope,count(*) FROM phase10_ledger GROUP BY scope')),
                     integrity=[row[0] for row in db.execute('PRAGMA integrity_check')],
                     foreign_key_failures=list(db.execute('PRAGMA foreign_key_check')))
        for table in ('phase10_knowledge','phase10_evidence','phase10_prior','phase10_document_delta','phase10_tabular_delta'):
            audit[table] = db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
        for name,query in EXPORTS.items():
            export(db,args.reports,name,query)
        audit['structured_open_by_stage'] = dict(db.execute("SELECT stage,SUM(positions) FROM extraction_totals JOIN source ON source_id=id WHERE code IN ('?','U') GROUP BY stage"))
        audit['document_open_by_stage'] = dict(db.execute("SELECT stage,count(*) FROM extraction_document JOIN source ON source_id=id WHERE class IN ('UNCLASSIFIED','INTERPRETATION_HOLD') GROUP BY stage"))
    if audit['integrity'] != ['ok'] or audit['foreign_key_failures']:
        raise ValueError('Final SQLite integrity check failed')
    audit['database_sha256'] = file_digest(args.db)
    audit['database_bytes'] = args.db.stat().st_size
    (args.reports/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
