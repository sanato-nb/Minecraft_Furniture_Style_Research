"""Conservative exact-scope grouping of existing static and mod observations.

Only already verified evidence is considered. Exact equality is not cross-version
or cross-catalog semantic equivalence. Keep all originals and source links.
A multi-valued exact scope is a review candidate, not a proven conflict.
"""
import argparse,hashlib,json,sqlite3
from pathlib import Path
from contextlib import closing

SCHEMA="""
CREATE TABLE static_scope_review(
 scope_id INTEGER PRIMARY KEY REFERENCES verified_fact(id),
 observations INTEGER NOT NULL CHECK(observations>1),
 distinct_values INTEGER NOT NULL CHECK(distinct_values BETWEEN 1 AND observations));
CREATE TABLE static_scope_member(
 fact_id INTEGER PRIMARY KEY REFERENCES verified_fact(id),
 scope_id INTEGER NOT NULL REFERENCES static_scope_review(scope_id),
 value_representative INTEGER NOT NULL REFERENCES verified_fact(id));
CREATE INDEX static_scope_members ON static_scope_member(scope_id);
CREATE TABLE mod_scope_review(
 subject_id INTEGER NOT NULL REFERENCES mod_subject(id),
 projection_kind TEXT NOT NULL,field TEXT NOT NULL,
 observations INTEGER NOT NULL CHECK(observations>1),
 distinct_values INTEGER NOT NULL CHECK(distinct_values BETWEEN 1 AND observations),
 PRIMARY KEY(subject_id,projection_kind,field)) WITHOUT ROWID;
CREATE TABLE mod_scope_member(
 projection_id INTEGER NOT NULL,source_record INTEGER NOT NULL,bit INTEGER NOT NULL,
 subject_id INTEGER NOT NULL,projection_kind TEXT NOT NULL,field TEXT NOT NULL,
 value_rank INTEGER NOT NULL CHECK(value_rank>=1),
 PRIMARY KEY(projection_id,source_record,bit),
 FOREIGN KEY(projection_id,source_record) REFERENCES mod_projection_row(projection_id,source_record),
 FOREIGN KEY(projection_id,bit) REFERENCES mod_projection_field(projection_id,bit),
 FOREIGN KEY(subject_id,projection_kind,field) REFERENCES mod_scope_review(subject_id,projection_kind,field)) WITHOUT ROWID;
CREATE INDEX mod_scope_members ON mod_scope_member(subject_id,projection_kind,field);
CREATE VIEW static_scope_clear AS
 SELECT f.* FROM verified_fact f
 LEFT JOIN static_scope_member m ON m.fact_id=f.id
 LEFT JOIN static_scope_review g ON g.scope_id=m.scope_id
 WHERE f.asset<>'' AND f.asset_blob<>'' AND f.kind<>'' AND f.metric<>''
 AND (m.fact_id IS NULL OR (g.distinct_values=1 AND f.id=m.value_representative));
CREATE VIEW static_scope_held AS
 SELECT f.*,CASE WHEN f.asset='' OR f.asset_blob='' OR f.kind='' OR f.metric=''
 THEN 'MISSING_SCOPE_IDENTITY' ELSE 'MULTIPLE_EXACT_SCOPE_VALUES' END AS review_reason
 FROM verified_fact f LEFT JOIN static_scope_member m ON m.fact_id=f.id
 LEFT JOIN static_scope_review g ON g.scope_id=m.scope_id
 WHERE f.asset='' OR f.asset_blob='' OR f.kind='' OR f.metric='' OR g.distinct_values>1;
CREATE VIEW mod_observation_keys AS
 SELECT p.id AS projection_id,m.source_record,f.bit,m.subject_id,p.kind AS projection_kind,
 f.field,json_extract(r.payload,'$['||f.column_index||']') AS value
 FROM mod_projection p
 CROSS JOIN mod_projection_row m ON m.projection_id=p.id
 CROSS JOIN source_record r ON r.source_id=p.source_id AND r.section='table' AND r.locator=CAST(m.source_record-1 AS TEXT)
 CROSS JOIN mod_projection_field f ON f.projection_id=p.id AND (m.mask & (1<<f.bit))<>0;
CREATE VIEW mod_scope_clear AS
 SELECT k.* FROM mod_observation_keys k
 LEFT JOIN mod_scope_member m ON (m.projection_id,m.source_record,m.bit)=(k.projection_id,k.source_record,k.bit)
 LEFT JOIN mod_scope_review g ON (g.subject_id,g.projection_kind,g.field)=(m.subject_id,m.projection_kind,m.field)
 WHERE k.subject_id IS NOT NULL AND (m.projection_id IS NULL OR (g.distinct_values=1 AND m.value_rank=1));
CREATE VIEW mod_scope_held AS
 SELECT k.*,CASE WHEN k.subject_id IS NULL THEN 'MISSING_QUALIFIED_SUBJECT'
 ELSE 'MULTIPLE_EXACT_SCOPE_VALUES' END AS review_reason
 FROM mod_observation_keys k
 LEFT JOIN mod_scope_member m ON (m.projection_id,m.source_record,m.bit)=(k.projection_id,k.source_record,k.bit)
 LEFT JOIN mod_scope_review g ON (g.subject_id,g.projection_kind,g.field)=(m.subject_id,m.projection_kind,m.field)
 WHERE k.subject_id IS NULL OR g.distinct_values>1;
CREATE VIEW mod_scope_clear_with_origin AS
 SELECT a.asset,a.blob,a.release_scope,s.kind AS subject_kind,s.qualifiers,
 k.*,src.path AS source_path,p.receipt
 FROM mod_scope_clear k JOIN mod_subject s ON s.id=k.subject_id
 JOIN mod_asset a ON a.id=s.asset_id JOIN mod_projection p ON p.id=k.projection_id
 JOIN source src ON src.id=p.source_id;
"""
STATIC="""
CREATE TEMP TABLE static_scan AS
 SELECT id,
 min(id) OVER (PARTITION BY kind,asset,asset_blob,qualifiers,metric,unit) AS scope_id,
 min(id) OVER (PARTITION BY kind,asset,asset_blob,qualifiers,metric,unit,value) AS value_id
 FROM verified_fact WHERE asset<>'' AND asset_blob<>'' AND kind<>'' AND metric<>'';
INSERT INTO static_scope_review
 SELECT scope_id,count(*),count(DISTINCT value_id) FROM static_scan GROUP BY scope_id HAVING count(*)>1;
INSERT INTO static_scope_member
 SELECT t.id,t.scope_id,t.value_id FROM static_scan t JOIN static_scope_review g ON g.scope_id=t.scope_id;
"""
MOD="""
CREATE TEMP TABLE mod_scan AS SELECT * FROM mod_observation_keys WHERE subject_id IS NOT NULL;
INSERT INTO mod_scope_review
 SELECT subject_id,projection_kind,field,count(*),count(DISTINCT value)
 FROM mod_scan GROUP BY subject_id,projection_kind,field HAVING count(*)>1;
INSERT INTO mod_scope_member
 SELECT t.projection_id,t.source_record,t.bit,t.subject_id,t.projection_kind,t.field,
 row_number() OVER (PARTITION BY t.subject_id,t.projection_kind,t.field,t.value
 ORDER BY t.projection_id,t.source_record,t.bit)
 FROM mod_scan t JOIN mod_scope_review g
 ON (g.subject_id,g.projection_kind,g.field)=(t.subject_id,t.projection_kind,t.field);
"""
def require(ok,msg):
    if not ok: raise ValueError(msg)
def scalar(db,q):
    return db.execute(q).fetchone()[0]
def summary(db,kind,total):
    g=kind+"_scope_review";m=kind+"_scope_member"
    out={
      "input_observations":total,
      "exact_single_value_repeat_groups":scalar(db,"select count(*) from "+g+" where distinct_values=1"),
      "exact_duplicate_observations_suppressed_in_clear_view":scalar(db,"select coalesce(sum(observations-1),0) from "+g+" where distinct_values=1"),
      "multiple_value_candidate_groups":scalar(db,"select count(*) from "+g+" where distinct_values>1"),
      "multiple_value_candidate_observations":scalar(db,"select coalesce(sum(observations),0) from "+g+" where distinct_values>1"),
      "missing_scope_observations":scalar(db,"select count(*) from "+kind+"_scope_held where review_reason in ('MISSING_SCOPE_IDENTITY','MISSING_QUALIFIED_SUBJECT')"),
      "clear_view_observations":scalar(db,"select count(*) from "+kind+"_scope_clear"),
      "held_observations":scalar(db,"select count(*) from "+kind+"_scope_held")}
    require(out["held_observations"]==out["multiple_value_candidate_observations"]+out["missing_scope_observations"],kind+" hold partition")
    require(total==out["clear_view_observations"]+out["held_observations"]+out["exact_duplicate_observations_suppressed_in_clear_view"],kind+" population partition")
    require(scalar(db,"select count(*) from "+m)==scalar(db,"select coalesce(sum(observations),0) from "+g),kind+" membership coverage")
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",type=Path,required=True);p.add_argument("--audit",type=Path,required=True)
    a=p.parse_args();out=a.db.resolve()
    require(out.name=="minecraft_research_master.sqlite" and out.is_file(),"master DB required")
    with closing(sqlite3.connect(out.as_uri()+"?mode=rw",uri=True)) as db:
        db.execute("pragma foreign_keys=ON")
        baseline={t:scalar(db,"select count(*) from "+t) for t in ("source","source_record","verified_fact","verified_fact_source","comparison_receipt","mod_subject")}
        require(baseline=={"source":2911,"source_record":1041550,"verified_fact":199689,"verified_fact_source":494043,"comparison_receipt":267825,"mod_subject":186205},"baseline counts")
        require(scalar(db,"select count(*) from mod_verified_values")==785443,"mod value total")
        db.executescript("BEGIN IMMEDIATE;\n"+SCHEMA+STATIC+MOD)
        require(scalar(db,"select count(*) from mod_scan")==785227,"qualified mod count")
        require(scalar(db,"select count(*) from mod_scan where value is null or value=''")==0,"empty qualified mod value")
        static=summary(db,"static",baseline["verified_fact"])
        mod=summary(db,"mod",785443)
        require(mod["missing_scope_observations"]==216,"unqualified mod count")
        for t,n in baseline.items():require(scalar(db,"select count(*) from "+t)==n,"original count changed "+t)
        require(db.execute("pragma integrity_check").fetchall()==[("ok",)],"integrity")
        require(not db.execute("pragma foreign_key_check").fetchall(),"foreign keys")
        db.commit()
        report={"static":static,"mod":mod,"baseline_preserved":baseline,"integrity":"ok","foreign_key_errors":0,
                "scope":"exact stored identity and stored value only; no cross-catalog or cross-version merge; multi-value groups are candidates; clear views are not semantic certification; all sources remain"}
    report["database_bytes"]=out.stat().st_size
    with out.open("rb") as f:report["sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
    a.audit.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":main()
