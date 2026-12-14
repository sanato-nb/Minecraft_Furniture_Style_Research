"""Lossless research staging: one SQLite, no encyclopedia writes or semantic merges."""
import argparse, csv, gzip, hashlib, io, json, lzma, sqlite3, tempfile
from pathlib import Path
from collections import Counter
from contextlib import closing

INVENTORY="project/encyclopedia/v2/results/MC_ENC/04/research_file_inventory.csv"
TRIAGE="project/encyclopedia/v2/migration/triage/"
REPAIRS={
"research/vanilla_textures/by_stage/1-1-05/TEX05-R004/SOURCE_LEDGER.csv":"TEX05-R004_SOURCE_LEDGER.csv",
"research/vanilla_textures/by_stage/1-1-05/TEX05-R007/BLOCK_VS_TERRAIN_SHADER.csv":"TEX05-R007_BLOCK_VS_TERRAIN_SHADER.csv"}
SCHEMA="""
PRAGMA foreign_keys=ON;
CREATE TABLE source(id INTEGER PRIMARY KEY,path TEXT UNIQUE NOT NULL,git_blob TEXT NOT NULL,byte_count INTEGER,stage TEXT,format TEXT,state TEXT NOT NULL,note TEXT,records INTEGER DEFAULT 0);
CREATE TABLE source_body(source_id INTEGER PRIMARY KEY REFERENCES source(id),codec TEXT NOT NULL,body BLOB NOT NULL);
CREATE TABLE source_schema(source_id INTEGER REFERENCES source(id),section TEXT,definition TEXT NOT NULL,PRIMARY KEY(source_id,section));
CREATE TABLE source_record(source_id INTEGER REFERENCES source(id),section TEXT,locator TEXT,payload TEXT NOT NULL,PRIMARY KEY(source_id,section,locator)) WITHOUT ROWID;
CREATE TABLE hold(source_id INTEGER REFERENCES source(id),locator TEXT,reason TEXT,detail TEXT);
CREATE TABLE prior_evidence(path TEXT PRIMARY KEY,sha256 TEXT,codec TEXT,body BLOB);
CREATE TABLE prior_review(source_id INTEGER PRIMARY KEY REFERENCES source(id),evidence_path TEXT NOT NULL,evidence_row_id INTEGER NOT NULL,content_scope TEXT NOT NULL,outcome TEXT NOT NULL,comparison_target TEXT,dispositions TEXT NOT NULL);
CREATE VIEW prior_open_review AS SELECT s.path,p.* FROM prior_review p JOIN source s ON s.id=p.source_id WHERE json_extract(p.dispositions,'$.D')>0 OR json_extract(p.dispositions,'$.F')>0 OR json_extract(p.dispositions,'$.R')>0 OR json_extract(p.dispositions,'$.N')>0 OR json_extract(p.dispositions,'$.U')>0 OR json_extract(p.dispositions,'$.X')>0;
CREATE INDEX source_stage ON source(stage,format,state);
CREATE INDEX hold_source ON hold(source_id);
CREATE VIEW research_rows AS SELECT s.path,s.stage,s.format,r.section,r.locator,r.payload FROM source_record r JOIN source s ON s.id=r.source_id;
"""
def dump(x): return json.dumps(x,ensure_ascii=False,separators=(",",":"),allow_nan=False)
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def decode(b): return b.decode("utf-8-sig")
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError("duplicate JSON key: "+k)
        d[k]=v
    return d
def bad_constant(s): raise ValueError("invalid JSON constant: "+s)
def parse_json(s): return json.loads(s,object_pairs_hook=unique,parse_constant=bad_constant)
def atom(v):
    if isinstance(v,bytes): return ["BLOB",v.hex()]
    if isinstance(v,float): return ["REAL",repr(v)]
    if v is None: return ["NULL",None]
    if isinstance(v,int): return ["INTEGER",str(v)]
    return ["TEXT",v]
def ident(n): return '"'+n.replace('"','""')+'"'
def schema(db,i,section,value): db.execute("INSERT INTO source_schema VALUES(?,?,?)",(i,section,dump(value)))
def records(db,i,section,rows):
    count=0; batch=[]
    for locator,value in rows:
        batch.append((i,section,str(locator),dump(value))); count+=1
        if len(batch)>=2000: db.executemany("INSERT INTO source_record VALUES(?,?,?,?)",batch); batch.clear()
    if batch: db.executemany("INSERT INTO source_record VALUES(?,?,?,?)",batch)
    return count
def process(db,i,p,raw,root):
    name=p.lower(); data=raw
    if name.endswith(".xz"): data=lzma.decompress(raw); name=name[:-3]
    elif name.endswith(".gz"): data=gzip.decompress(raw); name=name[:-3]
    ext=Path(name).suffix
    if ext in (".png",".jpg",".jpeg",".svg"):
        # Existing public image evidence stays linked; no asset redistribution.
        return "IMAGE_REFERENCE","IMAGE_LINKED",0,"original path and Git blob; not a visual interpretation"
    db.execute("INSERT INTO source_body VALUES(?,?,?)",(i,"gzip",gzip.compress(raw,mtime=0)))
    if ext in (".csv",".tsv"):
        def table(b):
            rows=list(csv.reader(io.StringIO(decode(b),newline=""),delimiter="\t" if ext==".tsv" else ",",strict=True))
            if not rows: return [],[]
            h=rows[0]
            if any(len(r)!=len(h) for r in rows[1:]): raise ValueError("inconsistent row width")
            return h,rows[1:]
        note=""
        try: h,rows=table(data)
        except (ValueError,csv.Error):
            if p not in REPAIRS: raise
            repaired=root/TRIAGE/"work_mass_2_20261213"/REPAIRS[p]
            h,rows=table(repaired.read_bytes())
            note="prior documented repair; original raw preserved; "+str(repaired.relative_to(root))
            db.execute("INSERT INTO hold VALUES(?,?,?,?)",(i,"","REPAIRED_PROJECTION",note))
        schema(db,i,"table",{"columns":h,"source_format":ext,"repair":note})
        n=records(db,i,"table",enumerate(rows,1))
        return "TABLE","PARSED_WITH_REPAIR" if note else "PARSED",n,note
    if ext in (".json",".jsonl"):
        if ext==".json":
            obj=parse_json(decode(data)); n=records(db,i,"json",[("",obj)])
        else:
            n=records(db,i,"jsonl",((j,parse_json(line)) for j,line in enumerate(decode(data).splitlines(),1) if line.strip()))
        return "JSON","PARSED",n,"original JSON bytes retained; JSON values queryable; not semantic validation"
    if ext in (".sqlite",".db"):
        n=0
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/"source.sqlite"; f.write_bytes(data)
            with closing(sqlite3.connect(f.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as src:
                if src.execute("pragma quick_check").fetchall()!=[("ok",)]: raise ValueError("source quick_check failed")
                objects=src.execute("select type,name,tbl_name,sql from sqlite_schema order by type,name").fetchall()
                schema(db,i,"sqlite_schema",objects)
                for kind,table,_,sql in objects:
                    if kind!="table": continue
                    q=ident(table)
                    cur=src.execute("select * from "+q)
                    schema(db,i,"table:"+table,{"columns":[d[0] for d in cur.description],"xinfo":src.execute("pragma table_xinfo("+q+")").fetchall(),"foreign_keys":src.execute("pragma foreign_key_list("+q+")").fetchall()})
                    n+=records(db,i,"table:"+table,((j,[atom(v) for v in row]) for j,row in enumerate(cur,1)))
        return "SQLITE","PARSED",n,"typed cells; exact source DB bytes preserved"
    text=decode(data)
    n=records(db,i,"document",[("body",text)])
    return "TEXT","BODY_PRESERVED",n,"document or code preserved; research claim extraction not certified"
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--root",type=Path,default=Path.cwd()); ap.add_argument("--out",type=Path,required=True); ap.add_argument("--audit",type=Path,required=True); ap.add_argument("--limit",type=int); a=ap.parse_args()
    root=a.root.resolve(); out=a.out.resolve()
    if out.exists(): raise SystemExit("refuse overwrite: "+str(out))
    if out.name!="minecraft_research_master.sqlite": raise SystemExit("use minecraft_research_master.sqlite")
    if root in out.parents and (root/"research" in out.parents or root/"project/encyclopedia" in out.parents): raise SystemExit("output must not be in original research or encyclopedia")
    with (root/INVENTORY).open(encoding="utf-8-sig",newline="") as f: inv=list(csv.DictReader(f))
    assert len(inv)==2911 and len({r["path"] for r in inv})==2911
    order={"1-3":0,"1-4":1,"1-5":2,"1-1":3,"1-2":4,"other":5}
    inv.sort(key=lambda r:(order[r["stage"]],r["path"]))
    out.parent.mkdir(parents=True,exist_ok=True); a.audit.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(out)) as db:
        db.executescript(SCHEMA); db.execute("pragma journal_mode=DELETE")
        db.executemany("INSERT INTO source(id,path,git_blob,byte_count,stage,state) VALUES(?,?,?,?,?,?)",((i,r["path"],r["blob"],int(r["bytes"]),r["stage"],"PENDING") for i,r in enumerate(inv,1))); db.commit()
        for i,r in enumerate(inv,1):
            if a.limit is not None and i>a.limit: break
            p=r["path"]; raw=None
            try:
                src=(root/p).resolve()
                if root/"research" not in src.parents: raise ValueError("outside research scope")
                raw=src.read_bytes()
                if len(raw)!=int(r["bytes"]) or blob(raw)!=r["blob"]: raw=None; raise ValueError("source hash or size mismatch")
                db.execute("SAVEPOINT one")
                try:
                    fmt,state,n,note=process(db,i,p,raw,root)
                    db.execute("UPDATE source SET format=?,state=?,records=?,note=? WHERE id=?",(fmt,state,n,note,i))
                    db.execute("RELEASE one")
                except Exception:
                    db.execute("ROLLBACK TO one"); db.execute("RELEASE one"); raise
            except Exception as e:
                if raw is not None: db.execute("INSERT OR IGNORE INTO source_body VALUES(?,?,?)",(i,"gzip",gzip.compress(raw,mtime=0)))
                db.execute("UPDATE source SET state='HOLD',note=? WHERE id=?",(str(e),i))
                db.execute("INSERT INTO hold VALUES(?,?,?,?)",(i,"","INGEST_ERROR",str(e)))
            if i%50==0: db.commit()
        # Preserve existing evidence without claiming that it has been newly resolved.
        for folder in sorted((root/TRIAGE).glob("work_mass*")):
            for f in sorted(folder.iterdir()):
                if f.is_file() and (f.name in ("audit.json","file_status.csv","SHA256SUMS","residual_delta_manifest.csv","value_catalog_audit.json") or f.name in ("field_schema.csv.gz","task_ledger_evidence.csv","report_ledger_claims.csv","visual_tile_positions.csv","TEX01_R001_fields.csv") or f.name.startswith(("field_positions_","value_catalog_","value_sources_","value_index_delta_","prior_value_ids","subject_index_","mod_subject_manifest","canonical_positive_delta_","differences.csv","unmatched.csv"))):
                    b=f.read_bytes(); db.execute("INSERT INTO prior_evidence VALUES(?,?,?,?)",(str(f.relative_to(root)),hashlib.sha256(b).hexdigest(),"gzip",gzip.compress(b,mtime=0)))
        evidence=TRIAGE+"work_mass_6_full_comparison/file_status.csv"
        with (root/evidence).open(encoding="utf-8-sig",newline="") as f:
            reviews=list(csv.DictReader(f))
        ids=dict(db.execute("select path,id from source"))
        assert len(reviews)==len(ids)==len({r["path"] for r in reviews})
        db.executemany("INSERT INTO prior_review VALUES(?,?,?,?,?,?,?)",((ids[r["path"]],evidence,int(r["id"]),r["content_scope"],r["outcome"],r["comparison_target"],r["dispositions"]) for r in reviews))
        db.commit()
        check=db.execute("pragma integrity_check").fetchall()
        fk=db.execute("pragma foreign_key_check").fetchall()
        stats=dict(db.execute("select state,count(*) from source group by state"))
        report={"inventory":len(inv),"states":stats,"records":db.execute("select count(*) from source_record").fetchone()[0],"source_bodies":db.execute("select count(*) from source_body").fetchone()[0],"prior_review_files":db.execute("select count(*) from prior_review").fetchone()[0],"prior_evidence_files":db.execute("select count(*) from prior_evidence").fetchone()[0],"stage":[list(x) for x in db.execute("select stage,state,count(*),sum(records) from source group by stage,state")],"integrity":check,"foreign_key_errors":len(fk),"holds":[list(x) for x in db.execute("select path,note from source where state='HOLD'")],"scope":"raw staging only; no new semantic claims, no encyclopedia merge"}
    report["database_bytes"]=out.stat().st_size
    with out.open("rb") as f: report["database_sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
    a.audit.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="holds"},ensure_ascii=False))
    if check!=[("ok",)] or fk: raise SystemExit(2)
if __name__=="__main__": main()
