"""Index original report statements and raw research ledger coverage.

All extracted document candidates are verbatim and retain their source line.
Topic/claim candidates are not certified knowledge. Explicit ledger row counts
are checked against staged originals; no cross-source semantic decisions.
"""
import argparse,csv,hashlib,json,posixpath,re,sqlite3
from pathlib import Path
from collections import Counter
from contextlib import closing

SCHEMA="""
CREATE TABLE document_line(
 source_id INTEGER NOT NULL REFERENCES source(id),line_number INTEGER NOT NULL,
 heading TEXT NOT NULL,kind TEXT NOT NULL,text TEXT NOT NULL,topics TEXT NOT NULL,
 candidate INTEGER NOT NULL CHECK(candidate IN (0,1)),
 PRIMARY KEY(source_id,line_number)) WITHOUT ROWID;
CREATE TABLE document_reference(
 source_id INTEGER NOT NULL,line_number INTEGER NOT NULL,
 target_source_id INTEGER NOT NULL REFERENCES source(id),
 original_reference TEXT NOT NULL,
 PRIMARY KEY(source_id,line_number,target_source_id,original_reference),
 FOREIGN KEY(source_id,line_number) REFERENCES document_line(source_id,line_number)) WITHOUT ROWID;
CREATE TABLE ledger_count_claim(
 source_id INTEGER NOT NULL,line_number INTEGER NOT NULL,target_source_id INTEGER NOT NULL REFERENCES source(id),
 claimed_rows INTEGER NOT NULL,actual_rows INTEGER NOT NULL,status TEXT NOT NULL,
 PRIMARY KEY(source_id,line_number,target_source_id,claimed_rows),
 FOREIGN KEY(source_id,line_number) REFERENCES document_line(source_id,line_number)) WITHOUT ROWID;
CREATE INDEX document_candidate ON document_line(source_id,line_number) WHERE candidate=1;
CREATE INDEX document_target ON document_reference(target_source_id);
CREATE VIEW document_knowledge_candidates AS
 SELECT s.path,s.stage,d.line_number,d.heading,d.kind,d.topics,d.text,'REVIEW_CANDIDATE' AS status
 FROM document_line d JOIN source s ON s.id=d.source_id WHERE d.candidate=1;
CREATE VIEW document_ledger_claims AS
 SELECT s.path,c.line_number,d.text,t.path AS target_path,c.claimed_rows,c.actual_rows,c.status
 FROM ledger_count_claim c JOIN source s ON s.id=c.source_id
 JOIN source t ON t.id=c.target_source_id
 JOIN document_line d ON (d.source_id,d.line_number)=(c.source_id,c.line_number);
CREATE VIEW raw_table_fields AS
 SELECT s.path,s.stage,r.source_id,r.section,r.locator,CAST(j.key AS INTEGER) AS column_index,
 json_extract(m.definition,'$.columns['||j.key||']') AS field,
 CASE WHEN s.format='SQLITE' THEN json_extract(j.value,'$[0]') ELSE j.type END AS value_type,
 CASE WHEN s.format='SQLITE' THEN json_extract(j.value,'$[1]') ELSE j.value END AS value
 FROM source s CROSS JOIN source_record r ON r.source_id=s.id
 CROSS JOIN source_schema m ON m.source_id=r.source_id AND m.section=r.section
 CROSS JOIN json_each(r.payload) j
 WHERE s.format IN ('TABLE','SQLITE');
CREATE VIEW raw_json_nodes AS
 SELECT s.path,s.stage,r.source_id,r.section,r.locator,j.fullkey AS json_path,j.type AS value_type,j.value
 FROM source s CROSS JOIN source_record r ON r.source_id=s.id
 CROSS JOIN json_tree(r.payload) j WHERE s.format='JSON';
CREATE TABLE source_knowledge_coverage(
 source_id INTEGER PRIMARY KEY REFERENCES source(id),
 raw_records INTEGER NOT NULL,raw_table_cells INTEGER NOT NULL,raw_json_nodes INTEGER NOT NULL,
 static_origin_positions INTEGER NOT NULL,mod_projection_positions INTEGER NOT NULL,
 document_candidates INTEGER NOT NULL,prior_content_scope TEXT NOT NULL,scope_status TEXT NOT NULL);
CREATE VIEW research_source_coverage AS
 SELECT s.path,s.stage,s.format,s.state,c.* FROM source_knowledge_coverage c JOIN source s ON s.id=c.source_id;
"""
TOPICS={
"model_geometry":r"\b(?:model|geometry|element|cuboid|bbox|pivot|rotation|parent|inheritance|face|mesh)\b|모델|형상|요소|큐브|좌표|회전|상속|부모|구성\s*요소",
"texture_material":r"\b(?:texture|pixel|palette|material|shade|color|colour|alpha|rgba|tint|pattern)\b|텍스처|재질|색상|명암|픽셀|투명|팔레트",
"uv":r"\b(?:uv|uvlock|cullface|tintindex)\b|UV\s*매핑|면\s*방향",
"blockstate":r"\b(?:blockstate|multipart|variant|selector|facing|state rule)\b|블록상태|블록\s*상태|방향별|상태\s*규칙",
"design":r"\b(?:furniture|chair|table|seat|leg|backrest|style|proportion|silhouette)\b|가구|의자|좌판|등받이|비율|스타일",
"runtime":r"\b(?:runtime|render|collision|occlusion|animation|in-game)\b|렌더링|충돌|인게임|런타임",
"comparison":r"\b(?:comparison|compare|difference|similarity|exception)\b|비교|차이|공통|예외",
}
TOPICS={k:re.compile(v,re.I) for k,v in TOPICS.items()}
REF=re.compile(r"\x60(?P<inline>[\w./-]+\.(?:csv|tsv)(?:\.(?:gz|xz))?)\x60|\[[^\]]+\]\((?P<link>[\w./-]+\.(?:csv|tsv)(?:\.(?:gz|xz))?)\)|(?P<bare>[\w./-]+\.(?:csv|tsv)(?:\.(?:gz|xz))?)\s*\(")
TRAIL=re.compile(r"^\s*[:—–\-]?[\s*(]*(?:원문\s+)?(?P<number>[\d,]+)\s*(?:rows?\b|행)(?![\d/])",re.I)
HEADING=re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
FENCE=re.compile(r"^\s{0,3}(\x60{3,}|~{3,})")
def require(ok,msg):
    if not ok: raise ValueError(msg)
def scalar(db,q):
    return db.execute(q).fetchone()[0]
def batch(db,q,rows):
    buf=[]
    for r in rows:
        buf.append(r)
        if len(buf)>=5000: db.executemany(q,buf);buf.clear()
    if buf: db.executemany(q,buf)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",type=Path,required=True);p.add_argument("--audit",type=Path,required=True)
    p.add_argument("--root",type=Path,default=Path.cwd())
    a=p.parse_args();out=a.db.resolve()
    require(out.name=="minecraft_research_master.sqlite" and out.is_file(),"master DB required")
    with closing(sqlite3.connect(out.as_uri()+"?mode=rw",uri=True)) as db:
        db.execute("pragma foreign_keys=ON")
        baseline={t:scalar(db,"select count(*) from "+t) for t in ("source","source_record","verified_fact","verified_fact_source","comparison_receipt","mod_subject")}
        require(baseline=={"source":2911,"source_record":1041550,"verified_fact":199689,"verified_fact_source":494043,"comparison_receipt":267825,"mod_subject":186205},"baseline")
        db.executescript("BEGIN IMMEDIATE;\n"+SCHEMA)
        paths={path:(sid,fmt,state,n) for sid,path,fmt,state,n in db.execute("select id,path,format,state,records from source")}
        docs=list(db.execute("select s.id,s.path,r.payload from source s join source_record r on r.source_id=s.id and r.section='document' where s.format='TEXT' order by s.id"))
        counts=Counter();topic_counts=Counter();refs=[];claims=set()
        def lines():
            for sid,path,payload in docs:
                text=json.loads(payload); require(isinstance(text,str),"document body type")
                report=Path(path).suffix.lower() in (".md",".txt")
                counts["report_files" if report else "code_or_other_text_files"]+=1
                heading="";fence=None
                for n,line in enumerate(text.splitlines(),1):
                    h=HEADING.match(line);f=FENCE.match(line)
                    if report and f:
                        token=f.group(1)
                        if fence is None:fence=token
                        elif token[0]==fence[0] and len(token)>=len(fence):fence=None
                        kind="FENCE"
                    elif not report:kind="CODE_OR_TEXT"
                    elif fence:kind="CODE_BLOCK"
                    elif not line.strip():kind="BLANK"
                    elif h:heading=h.group(1);kind="HEADING"
                    elif re.match(r"^\s*\|",line):kind="TABLE_ROW"
                    elif re.match(r"^\s*(?:[-*+]|\d+[.)])\s+",line):kind="LIST"
                    else:kind="PROSE"
                    topics=[k for k,v in TOPICS.items() if v.search(line)]
                    candidate=int(report and kind in ("TABLE_ROW","LIST","PROSE") and bool(topics) and bool(re.search(r"[A-Za-z가-힣]",line)))
                    counts["lines"]+=1;counts["candidates"]+=candidate
                    if candidate:topic_counts.update(topics)
                    if report and kind in ("TABLE_ROW","LIST","PROSE"):
                        for m in REF.finditer(line):
                            name=next(x for x in m.groupdict().values() if x)
                            other=name if name.startswith("research/") else posixpath.normpath(posixpath.join(posixpath.dirname(path),name))
                            target=paths.get(other)
                            if not target or target[1]!="TABLE" or target[2] not in ("PARSED","PARSED_WITH_REPAIR"):continue
                            refs.append((sid,n,target[0],name))
                            tail=TRAIL.match(line[m.end():])
                            if tail:
                                claimed=int(tail["number"].replace(",",""))
                                actual=target[3]
                                status="ROW_COUNT_EQUAL" if claimed==actual else "ROW_COUNT_DIFFERS_SCOPE_REVIEW"
                                claims.add((sid,n,target[0],claimed,actual,status))
                    yield (sid,n,heading,kind,line,json.dumps(topics,separators=(",",":")),candidate)
        batch(db,"insert into document_line values(?,?,?,?,?,?,?)",lines())
        db.executemany("insert or ignore into document_reference values(?,?,?,?)",refs)
        db.executemany("insert into ledger_count_claim values(?,?,?,?,?,?)",sorted(claims))
        require(len(docs)==551,"text file coverage")
        # Verify exact line addresses against the staged document; no altered text.
        for sid,path,payload in docs:
            actual=[x[0] for x in db.execute("select text from document_line where source_id=? order by line_number",(sid,))]
            require(actual==json.loads(payload).splitlines(),"document line mismatch "+path)
        require(counts["lines"]==scalar(db,"select count(*) from document_line"),"line totals")
        # Count actual staged cells/nodes per file without materializing millions of duplicate rows.
        db.execute("CREATE TEMP TABLE cell_totals AS SELECT source_id,count(*) n FROM raw_table_fields GROUP BY source_id")
        db.execute("CREATE UNIQUE INDEX temp.cell_sid ON cell_totals(source_id)")
        db.execute("CREATE TEMP TABLE json_totals AS SELECT source_id,count(*) n FROM raw_json_nodes GROUP BY source_id")
        db.execute("CREATE UNIQUE INDEX temp.json_sid ON json_totals(source_id)")
        cell_total=scalar(db,"select coalesce(sum(n),0) from cell_totals")
        node_total=scalar(db,"select coalesce(sum(n),0) from json_totals")
        require(cell_total==12739162+2482338 and node_total==1235992,"raw field view totals")
        require(scalar(db,"select count(*) from raw_table_fields where field is null")==0,"unaddressed table field")
        static=dict(db.execute("select source_id,count(*) from verified_fact_source group by source_id"))
        mod=dict(db.execute("select p.source_id,count(*) from mod_projection p CROSS JOIN mod_projection_row m ON m.projection_id=p.id CROSS JOIN mod_projection_field f ON f.projection_id=p.id AND (m.mask & (1<<f.bit))<>0 group by p.source_id"))
        require(sum(static.values())==494043 and sum(mod.values())==785443,"origin coverage totals")
        document=dict(db.execute("select source_id,count(*) from document_line where candidate=1 group by source_id"))
        cells=dict(db.execute("select source_id,n from cell_totals"));nodes=dict(db.execute("select source_id,n from json_totals"))
        coverage=[]
        for sid,fmt,n,state,scope in db.execute("select s.id,s.format,s.records,s.state,p.content_scope from source s join prior_review p on p.source_id=s.id order by s.id"):
            st,mo,dc=static.get(sid,0),mod.get(sid,0),document.get(sid,0)
            status="HAS_EXISTING_VALUE_LINKS" if st or mo else ("HAS_DOCUMENT_CANDIDATES" if dc else ("IMAGE_REFERENCE" if fmt=="IMAGE_REFERENCE" else "RAW_ONLY_OR_OTHER_EVIDENCE"))
            coverage.append((sid,n,cells.get(sid,0),nodes.get(sid,0),st,mo,dc,scope,status))
        db.executemany("insert into source_knowledge_coverage values(?,?,?,?,?,?,?,?,?)",coverage)
        require(len(coverage)==2911,"coverage population")
        for t,n in baseline.items():require(scalar(db,"select count(*) from "+t)==n,"baseline changed "+t)
        require(db.execute("pragma integrity_check").fetchall()==[("ok",)],"integrity")
        require(not db.execute("pragma foreign_key_check").fetchall(),"foreign keys")
        report={"document_counts":dict(counts),"topic_candidate_counts_overlapping":dict(topic_counts),"document_references":scalar(db,"select count(*) from document_reference"),"row_count_claims":dict(db.execute("select status,count(*) from ledger_count_claim group by status")),"raw_table_cells":cell_total,"raw_json_nodes_including_containers":node_total,"source_coverage":dict(db.execute("select scope_status,count(*) from source_knowledge_coverage group by scope_status")),"stage_coverage":[list(x) for x in db.execute("select stage,scope_status,count(*) from research_source_coverage group by stage,scope_status")],"baseline_preserved":baseline,"integrity":"ok","foreign_key_errors":0,"scope":"verbatim document line/topic candidates, explicit ledger-count checks and raw-field views; no new semantic verification or cross-catalog deduplication"}
        db.commit()
    report["database_bytes"]=out.stat().st_size
    with out.open("rb") as f:report["sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
    a.audit.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":main()
