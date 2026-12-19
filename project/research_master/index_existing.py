"""Make already verified facts and historical comparison receipts queryable in the master.

No semantic merging of newly ingested values, no new correctness claims, no canon access.
The raw source tables are immutable in this step.
"""
import argparse,csv,gzip,json,hashlib,sqlite3
from collections import Counter,defaultdict
from contextlib import closing
from pathlib import Path

TRIAGE=Path("project/encyclopedia/v2/migration/triage")
M4="work_mass_4_20261214"
M5="work_mass_5_20261214"
M6="work_mass_6_full_comparison"
SCHEMA="""
CREATE TABLE verified_fact(
 id INTEGER PRIMARY KEY,stable_hash TEXT UNIQUE NOT NULL,kind TEXT NOT NULL,asset TEXT NOT NULL,
 asset_blob TEXT NOT NULL,qualifiers TEXT NOT NULL,metric TEXT NOT NULL,unit TEXT NOT NULL,value TEXT NOT NULL,
 representative_source INTEGER NOT NULL REFERENCES source(id),representative_locator TEXT NOT NULL,
 representative_field TEXT NOT NULL,prior_catalog TEXT NOT NULL,prior_id TEXT NOT NULL,
 UNIQUE(prior_catalog,prior_id));
CREATE TABLE verified_fact_source(
 source_id INTEGER NOT NULL REFERENCES source(id),locator TEXT NOT NULL,field TEXT NOT NULL,
 fact_id INTEGER NOT NULL REFERENCES verified_fact(id),literal TEXT,evidence TEXT,receipt TEXT NOT NULL,
 PRIMARY KEY(source_id,locator,field)) WITHOUT ROWID;
CREATE TABLE comparison_schema(
 source_id INTEGER PRIMARY KEY REFERENCES source(id),format TEXT NOT NULL,original_address_schema TEXT NOT NULL);
CREATE TABLE comparison_receipt(
 source_id INTEGER NOT NULL REFERENCES source(id),source_ordinal_start INTEGER NOT NULL,group_count INTEGER NOT NULL,
 target_locator TEXT NOT NULL,disposition_codes TEXT NOT NULL,pinned_evidence TEXT NOT NULL,
 differing_positions INTEGER NOT NULL,unpaired_positions INTEGER NOT NULL,
 PRIMARY KEY(source_id,source_ordinal_start)) WITHOUT ROWID;
CREATE INDEX fact_asset_metric ON verified_fact(asset,metric);
CREATE INDEX fact_kind_metric ON verified_fact(kind,metric);
CREATE INDEX fact_sources_reverse ON verified_fact_source(fact_id);
CREATE INDEX receipt_differences ON comparison_receipt(source_id) WHERE differing_positions>0;
CREATE INDEX receipt_unpaired ON comparison_receipt(source_id) WHERE unpaired_positions>0;
CREATE VIEW verified_modeling_values AS
 SELECT f.*,s.path AS representative_path FROM verified_fact f JOIN source s ON s.id=f.representative_source;
CREATE VIEW verified_value_origins AS
 SELECT s.path AS source_path,s.stage,l.locator,l.field,l.fact_id,l.literal,l.evidence,l.receipt
 FROM verified_fact_source l JOIN source s ON s.id=l.source_id;
CREATE VIEW comparison_open_groups AS
 SELECT s.path AS source_path,p.comparison_target,c.source_ordinal_start,c.group_count,c.target_locator,
 c.disposition_codes,c.pinned_evidence,c.differing_positions,c.unpaired_positions
 FROM comparison_receipt c JOIN source s ON s.id=c.source_id JOIN prior_review p ON p.source_id=c.source_id
 WHERE c.differing_positions>0 OR c.unpaired_positions>0;
"""
def require(test,msg):
    if not test: raise ValueError(msg)
def rows(path):
    with gzip.open(path,"rt",encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)
def shard_rows(folder,prefix):
    files=sorted(folder.glob(prefix+"_*.csv.gz"))
    require(files,"missing shards "+str(folder/prefix))
    for f in files:
        for n,r in enumerate(rows(f),2):
            yield f,n,r
def insert_many(db,sql,items):
    batch=[]
    for item in items:
        batch.append(item)
        if len(batch)>=5000:
            db.executemany(sql,batch); batch.clear()
    if batch: db.executemany(sql,batch)
def fact_tuple(id,r,m,source):
    if m==M4:
        key=("fact_sha256","type","asset","asset_blob","typed_scope","metric","unit","value")
        p=r["source_id"]
    else:
        key=("stable_value_sha256","kind","asset","blob","qualifiers","metric","unit","value")
        p=r["representative_path_id"]
    vals=[r[k] for k in key]
    require(len(vals[0])==64,"bad fact hash")
    json.loads(vals[4]);json.loads(vals[7])
    return (id,*vals,source[p],r["locator"],r["field"],m,r["id"])
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=Path.cwd())
    ap.add_argument("--db",type=Path,required=True)
    ap.add_argument("--audit",type=Path,required=True)
    a=ap.parse_args()
    root=a.root.resolve(); folders={x:root/TRIAGE/x for x in (M4,M5,M6)}
    out=a.db.resolve()
    require(out.name=="minecraft_research_master.sqlite","wrong DB name")
    require(out.is_file(),"master absent")
    with closing(sqlite3.connect(out.resolve().as_uri()+"?mode=rw",uri=True)) as db:
        db.execute("pragma foreign_keys=ON")
        db.execute("pragma busy_timeout=30000")
        require(db.execute("select count(*) from source").fetchone()[0]==2911,"master inventory")
        require(not db.execute("select 1 from sqlite_schema where name='verified_fact'").fetchone(),"index already exists")
        source=dict(db.execute("select path,id from source"))
        original_count=db.execute("select count(*) from source_record").fetchone()[0]
        require(original_count==1041550,"unexpected raw record count")
        old_paths={r["id"]:source[r["path"]] for r in rows(folders[M4]/"source_registry.csv.gz")}
        new_paths={r["id"]:source[r["path"]] for r in rows(folders[M5]/"source_paths.csv.gz")}
        # DDL and inserts are one transaction; no partial index is left on failure.
        db.executescript("BEGIN IMMEDIATE;\n"+SCHEMA)
        old_ids={};new_ids={};n=0
        def facts():
            nonlocal n
            for m,prefix,paths,ids in ((M4,"value_catalog",old_paths,old_ids),(M5,"value_index_delta",new_paths,new_ids)):
                for _,_,r in shard_rows(folders[m],prefix):
                    n+=1
                    require(r["id"] not in ids,"duplicate catalog ID")
                    ids[r["id"]]=n
                    yield fact_tuple(n,r,m,paths)
        insert_many(db,"INSERT INTO verified_fact VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",facts())
        require(len(old_ids)==49471 and len(new_ids)==150218 and n==199689,"fact totals")
        # MASS-5 also uses local IDs for facts that originated in MASS-4.
        for r in rows(folders[M5]/"prior_value_ids.csv.gz"):
            require(r["id"] not in new_ids,"old/new local ID conflict")
            new_ids[r["id"]]=old_ids[r["prior_value_id"]]
        def origins():
            for f,line,r in shard_rows(folders[M4],"value_sources"):
                yield (old_paths[r["source_id"]],r["locator"],r["field"],old_ids[r["value_id"]],r["literal"],r["evidence"],str(f.relative_to(root))+":"+str(line))
            for f,line,r in shard_rows(folders[M5],"value_sources_delta"):
                yield (new_paths[r["path_id"]],r["locator"],r["field"],new_ids[r["id"]],None,None,str(f.relative_to(root))+":"+str(line))
        insert_many(db,"INSERT INTO verified_fact_source VALUES(?,?,?,?,?,?,?)",origins())
        links=db.execute("select count(*) from verified_fact_source").fetchone()[0]
        require(links==494043,"origin total mismatch")
        require(db.execute("select count(*) from verified_fact f where not exists (select 1 from verified_fact_source s where s.fact_id=f.id and s.source_id=f.representative_source and s.locator=f.representative_locator and s.field=f.representative_field)").fetchone()[0]==0,"representative link absent")
        file_ids={str(n):sid for sid,n in db.execute("select source_id,evidence_row_id from prior_review")}
        require(len(file_ids)==2911,"comparison ID mapping")
        insert_many(db,"INSERT INTO comparison_schema VALUES(?,?,?)",((file_ids[r["id"]],r["format"],r["original_address_schema"]) for r in rows(folders[M6]/"field_schema.csv.gz")))
        require(db.execute("select count(*) from comparison_schema").fetchone()[0]==2911,"comparison schema coverage")
        by_file=defaultdict(Counter);ends=defaultdict(lambda:1);totals=Counter();group_rows=0
        def receipts():
            nonlocal group_rows
            for _,_,r in shard_rows(folders[M6],"field_positions"):
                sid=file_ids[r["file_id"]]
                start,count=int(r["source_ordinal_start"]),int(r["group_count"])
                codes=r["disposition_codes"]
                require(count>0 and start==ends[sid] and codes and set(codes)<=set("EVDFRNUX"),"invalid receipt range")
                ends[sid]+=count
                c=Counter(codes)
                d={k:v*count for k,v in c.items()}
                totals.update(d);by_file[sid].update(d);group_rows+=1
                yield (sid,start,count,r["target_locator"],codes,r["pinned_evidence"],d.get("D",0),sum(d.get(k,0) for k in "FRNUX"))
        insert_many(db,"INSERT INTO comparison_receipt VALUES(?,?,?,?,?,?,?,?)",receipts())
        for sid,raw in db.execute("select source_id,dispositions from prior_review"):
            expected=Counter({k:v for k,v in json.loads(raw).items() if v})
            require(by_file[sid]==expected,"historical position counts differ: "+str(sid))
        require(totals["D"]==74200,"difference count")
        require(db.execute("select count(*) from source_record").fetchone()[0]==original_count,"raw record count changed")
        require(db.execute("pragma integrity_check").fetchall()==[("ok",)],"master integrity")
        require(not db.execute("pragma foreign_key_check").fetchall(),"master FK failure")
        db.commit()
        report={
            "verified_facts":n,"source_positions":links,"duplicate_source_positions":links-n,
            "mass4_facts":len(old_ids),"mass5_new_facts":150218,
            "comparison_receipt_groups":group_rows,"comparison_files":len(file_ids),
            "historical_dispositions":dict(totals),"differing_positions":totals["D"],
            "unpaired_positions":sum(totals[k] for k in "FRNUX"),
            "raw_records_preserved":original_count,"integrity":"ok","foreign_key_errors":0,
            "scope":"existing MASS-4/5 fact evidence and MASS-6 comparison receipts indexed; no new semantic decisions or canon merge"}
    report["database_bytes"]=out.stat().st_size
    with out.open("rb") as f: report["sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
    a.audit.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__": main()
