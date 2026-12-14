"""Reuse verified mod projection links and detect exact original file duplicates.

No original row deletion, no new semantic equivalence, no encyclopedia read/write.
Values are retrieved from existing master records, not duplicated as another copy.
"""
import argparse,csv,gzip,hashlib,json,sqlite3
from pathlib import Path
from contextlib import closing
from collections import Counter

TRIAGE=Path("project/encyclopedia/v2/migration/triage")
M4="work_mass_4_20261214"
M5="work_mass_5_20261214"
SCHEMA="""
CREATE TABLE mod_asset(id INTEGER PRIMARY KEY,asset TEXT NOT NULL,blob TEXT NOT NULL,release_scope TEXT NOT NULL);
CREATE TABLE mod_subject(id INTEGER PRIMARY KEY,kind TEXT NOT NULL,asset_id INTEGER NOT NULL REFERENCES mod_asset(id),qualifiers TEXT NOT NULL);
CREATE TABLE mod_projection(id INTEGER PRIMARY KEY,source_id INTEGER NOT NULL UNIQUE REFERENCES source(id),target_id INTEGER NOT NULL REFERENCES source(id),kind TEXT NOT NULL,key_fields TEXT NOT NULL,fields TEXT NOT NULL,receipt TEXT NOT NULL);
CREATE TABLE mod_projection_field(projection_id INTEGER NOT NULL REFERENCES mod_projection(id),bit INTEGER NOT NULL,column_index INTEGER NOT NULL,field TEXT NOT NULL,PRIMARY KEY(projection_id,bit)) WITHOUT ROWID;
CREATE TABLE mod_projection_row(projection_id INTEGER NOT NULL REFERENCES mod_projection(id),source_record INTEGER NOT NULL,mask INTEGER NOT NULL,subject_id INTEGER REFERENCES mod_subject(id),PRIMARY KEY(projection_id,source_record)) WITHOUT ROWID;
CREATE INDEX mod_subject_asset ON mod_subject(asset_id,kind);
CREATE INDEX mod_asset_name ON mod_asset(asset);
CREATE INDEX mod_projection_subject ON mod_projection_row(subject_id);
CREATE TABLE exact_file_alias(source_id INTEGER PRIMARY KEY REFERENCES source(id),representative_source_id INTEGER NOT NULL REFERENCES source(id),git_blob TEXT NOT NULL,CHECK(source_id<>representative_source_id));
CREATE VIEW exact_original_file_duplicates AS SELECT a.path AS source_path,b.path AS representative_path,x.git_blob FROM exact_file_alias x JOIN source a ON a.id=x.source_id JOIN source b ON b.id=x.representative_source_id;
CREATE VIEW mod_verified_values AS
 SELECT a.asset,a.blob,a.release_scope,s.kind AS subject_kind,s.qualifiers,p.kind AS projection_kind,
 f.field,json_extract(r.payload,'$['||f.column_index||']') AS value,
 src.path AS source_path,m.source_record AS original_logical_row,m.subject_id,
 dst.path AS prior_comparison_target,p.receipt
 FROM mod_projection p
 CROSS JOIN mod_projection_row m ON m.projection_id=p.id
 CROSS JOIN source_record r ON r.source_id=p.source_id AND r.section='table' AND r.locator=CAST(m.source_record-1 AS TEXT)
 CROSS JOIN mod_projection_field f ON f.projection_id=p.id AND (m.mask & (1<<f.bit))<>0
 JOIN source src ON src.id=p.source_id JOIN source dst ON dst.id=p.target_id
 LEFT JOIN mod_subject s ON s.id=m.subject_id LEFT JOIN mod_asset a ON a.id=s.asset_id;
CREATE VIEW mod_unqualified_values AS SELECT * FROM mod_verified_values WHERE subject_id IS NULL;
"""
def require(ok,msg):
    if not ok: raise ValueError(msg)
def rows(p):
    opener=gzip.open if p.suffix==".gz" else open
    with opener(p,"rt",encoding="utf-8-sig",newline="") as f: yield from csv.DictReader(f)
def shards(p,prefix):
    files=sorted(p.glob(prefix+"_*.csv.gz"))
    require(files,"missing "+prefix)
    for f in files: yield from rows(f)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=Path.cwd());ap.add_argument("--db",type=Path,required=True);ap.add_argument("--audit",type=Path,required=True)
    a=ap.parse_args();root=a.root.resolve();m4=root/TRIAGE/M4;m5=root/TRIAGE/M5
    require(a.db.name=="minecraft_research_master.sqlite" and a.db.is_file(),"master DB required")
    with closing(sqlite3.connect(a.db.resolve().as_uri()+"?mode=rw",uri=True)) as db:
        db.execute("pragma foreign_keys=ON")
        baseline=dict((t,db.execute("select count(*) from "+t).fetchone()[0]) for t in ("source","source_record","verified_fact","verified_fact_source","comparison_receipt"))
        require(baseline=={"source":2911,"source_record":1041550,"verified_fact":199689,"verified_fact_source":494043,"comparison_receipt":267825},"prior counts")
        sources={p:(i,b) for i,p,b in db.execute("select id,path,git_blob from source")}
        db.executescript("BEGIN IMMEDIATE;\n"+SCHEMA)
        db.executemany("INSERT INTO mod_asset VALUES(?,?,?,?)",((int(r["id"]),r["asset"],r["blob"],r["release_scope"]) for r in shards(m5,"mod_subject_assets")))
        db.executemany("INSERT INTO mod_subject VALUES(?,?,?,?)",((int(r["id"]),r["kind"],int(r["asset_id"]),r["qualifiers"]) for r in shards(m5,"mod_subject_index")))
        require(db.execute("select count(*) from mod_subject").fetchone()[0]==186205,"subject total")
        link_files={r["mass4_projection"]:r for r in rows(m5/"mod_subject_manifest.csv")}
        totals=Counter();reports=[]
        for i,p in enumerate(rows(m4/"mod_projection_manifest.csv"),1):
            sid,blob=sources[p["source_path"]]; target,_=sources[p["representative_db"]]
            require(blob==p["source_git_blob"],"projection original blob mismatch")
            fields=json.loads(p["verified_value_fields"]);keys=json.loads(p["typed_key_fields"])
            header=json.loads(db.execute("select definition from source_schema where source_id=? and section='table'",(sid,)).fetchone()[0])["columns"]
            require(len(set(header))==len(header) and set(fields+keys)<=set(header),"projection schema")
            db.execute("INSERT INTO mod_projection VALUES(?,?,?,?,?,?,?)",(i,sid,target,p["sql_projection"],p["typed_key_fields"],p["verified_value_fields"],str((m4/p["shard"]).relative_to(root))))
            db.executemany("INSERT INTO mod_projection_field VALUES(?,?,?,?)",((i,k,header.index(f),f) for k,f in enumerate(fields)))
            link=link_files[p["shard"]]
            subjects={int(r["source_record"]):int(r["qualified_subject_id"]) for r in rows(m5/link["mass5_subject_links"])}
            require(len(subjects)==int(link["rows"]),"subject link count")
            counts=Counter(); entries=[];seen=set()
            for r in rows(m4/p["shard"]):
                n=int(r["source_record"]);mask=int(r["verified_value_mask"],16)
                require(2<=n<=int(p["source_rows"])+1 and 0<mask<1<<len(fields) and n not in seen,"projection mask")
                seen.add(n); subject=subjects.get(n);num=mask.bit_count()
                counts["pairs"]+=num; counts["qualified" if subject is not None else "unqualified"]+=num
                entries.append((i,n,mask,subject))
            require(set(subjects)<=seen,"orphan subject")
            require(counts["pairs"]==int(p["linked_value_positions"]),"pair count")
            require(db.execute("select count(*) from source_record where source_id=? and section='table'",(sid,)).fetchone()[0]==int(p["source_rows"]),"source row count")
            db.executemany("INSERT INTO mod_projection_row VALUES(?,?,?,?)",entries)
            totals.update(counts);reports.append({"path":p["source_path"],**dict(counts)})
        require(totals=={"pairs":785443,"qualified":785227,"unqualified":216},"projection totals")
        print("Mod masks and subject links loaded; checking indexed lookup",flush=True)
        print(db.execute("explain query plan select count(*) from mod_verified_values").fetchall(),flush=True)
        actual=db.execute("select count(*),sum(subject_id is not null),sum(subject_id is null),sum(value is null or value='') from mod_verified_values").fetchone()
        require(actual==(785443,785227,216,0),"query readback mismatch")
        # Ensure exact-file alias candidates are backed by the pinned raw byte equality.
        # Images remain external references; compare original files from the pinned checkout.
        groups=list(db.execute("select git_blob,min(id),count(*) from source group by git_blob having count(*)>1"))
        for blob,rep,n in groups:
            originals=list(db.execute("select id,path,byte_count from source where git_blob=? order by id",(blob,)))
            raw=(root/originals[0][1]).read_bytes()
            for sid,path,size in originals[1:]:
                require(size==len(raw) and (root/path).read_bytes()==raw,"same blob but different original bytes")
                db.execute("insert into exact_file_alias values(?,?,?)",(sid,rep,blob))
        aliases=db.execute("select count(*) from exact_file_alias").fetchone()[0]
        require(aliases==sum(n-1 for _,_,n in groups),"alias count")
        for t,n in baseline.items(): require(db.execute("select count(*) from "+t).fetchone()[0]==n,"prior data count changed")
        require(db.execute("pragma integrity_check").fetchall()==[("ok",)],"integrity")
        require(not db.execute("pragma foreign_key_check").fetchall(),"foreign keys")
        db.commit()
        report={"mod_verified_pairs":actual[0],"mod_qualified_pairs":actual[1],"mod_unqualified_pairs":actual[2],"mod_subjects":186205,"mod_assets":db.execute("select count(*) from mod_asset").fetchone()[0],"mod_projections":reports,"exact_file_duplicate_groups":len(groups),"exact_file_aliases":aliases,"exact_file_group_members":sum(n for _,_,n in groups),"baseline_preserved":baseline,"integrity":"ok","foreign_key_errors":0,"scope":"historical mod evidence linked without new validation; byte-identical file aliases only, originals retained; not a semantic dedup or canonical merge"}
    report["database_bytes"]=a.db.stat().st_size
    with a.db.open("rb") as f: report["sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
    a.audit.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__": main()
