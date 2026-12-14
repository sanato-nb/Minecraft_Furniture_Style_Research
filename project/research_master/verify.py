"""Independent readback of staging payloads against pinned research originals.

Raw-byte checks cover all embedded bodies. Images are reference-only.
CSV repair projections are checked against the prior repaired copy, separately.
No cross-file semantic inference or encyclopedia access.
"""
import argparse,csv,gzip,hashlib,io,json,lzma,sqlite3,tempfile
from collections import Counter
from contextlib import closing
from itertools import zip_longest
from pathlib import Path

INVENTORY="project/encyclopedia/v2/results/MC_ENC/04/research_file_inventory.csv"
TRIAGE="project/encyclopedia/v2/migration/triage/"
REPAIRS={
"research/vanilla_textures/by_stage/1-1-05/TEX05-R004/SOURCE_LEDGER.csv":"TEX05-R004_SOURCE_LEDGER.csv",
"research/vanilla_textures/by_stage/1-1-05/TEX05-R007/BLOCK_VS_TERRAIN_SHADER.csv":"TEX05-R007_BLOCK_VS_TERRAIN_SHADER.csv"}
def require(condition,msg):
    if not condition: raise ValueError(msg)
def gitblob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def typed(value):
    if value is None: return ["NULL",None]
    if isinstance(value,bytes): return ["BLOB",value.hex()]
    if isinstance(value,int): return ["INTEGER",str(value)]
    if isinstance(value,float): return ["REAL",repr(value)]
    return ["TEXT",value]
def q(s): return '"'+s.replace('"','""')+'"'
def strict_equal(a,b):
    # JSON equality must distinguish booleans, integers, floats and null.
    if type(a) is not type(b): return False
    if isinstance(a,dict): return list(a)==list(b) and all(strict_equal(a[k],b[k]) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(strict_equal(x,y) for x,y in zip(a,b))
    if isinstance(a,float): return repr(a)==repr(b)
    return a==b
def node_counts(v):
    if isinstance(v,dict): return 1+sum(node_counts(x) for x in v.values())
    if isinstance(v,list): return 1+sum(node_counts(x) for x in v)
    return 1
def compare_rows(db,sid,section,expected,numeric=False):
    order="CAST(locator AS INTEGER)" if numeric else "locator"
    rows=db.execute("SELECT locator,payload FROM source_record WHERE source_id=? AND section=? ORDER BY "+order,(sid,section))
    n=0
    for original,actual in zip_longest(expected,rows):
        require(original is not None and actual is not None,"record count mismatch: "+section)
        key,value=original
        require(str(key)==actual[0] and strict_equal(value,json.loads(actual[1])),"payload mismatch: "+section+"/"+str(key))
        n+=1
    return n
def read_schema(db,sid,section):
    r=db.execute("select definition from source_schema where source_id=? and section=?",(sid,section)).fetchone()
    require(r is not None,"missing schema "+section)
    return json.loads(r[0])
def verify_file(db,root,r,counts):
    sid,path,blob,size,stage,fmt,state,note,n=r
    raw=(root/path).read_bytes()
    require(len(raw)==size and gitblob(raw)==blob,"source identity mismatch")
    counts["source_identity"]+=1
    b=db.execute("select codec,body from source_body where source_id=?",(sid,)).fetchone()
    if fmt=="IMAGE_REFERENCE":
        require(state=="IMAGE_LINKED" and b is None and n==0,"image reference mismatch")
        counts["image_references"]+=1
        return
    require(b is not None and b[0]=="gzip" and gzip.decompress(b[1])==raw,"embedded raw bytes mismatch")
    counts["embedded_raw_exact"]+=1
    name=path.lower(); data=raw
    if name.endswith(".xz"): data=lzma.decompress(raw); name=name[:-3]
    elif name.endswith(".gz"): data=gzip.decompress(raw); name=name[:-3]
    ext=Path(name).suffix
    total=0; sections=set(); schemas=set()
    if fmt=="TABLE":
        if state=="PARSED_WITH_REPAIR":
            require(path in REPAIRS,"unexpected repaired source")
            data=(root/TRIAGE/"work_mass_2_20261213"/REPAIRS[path]).read_bytes()
            counts["repair_projection_files"]+=1
        rows=csv.reader(io.StringIO(data.decode("utf-8-sig"),newline=""),delimiter="\t" if ext==".tsv" else ",",strict=True)
        h=next(rows,[]); sch=read_schema(db,sid,"table")
        require(sch["columns"]==h and sch["source_format"]==ext,"table header mismatch")
        def expected():
            for j,row in enumerate(rows,1):
                require(len(row)==len(h),"row width mismatch")
                counts["table_cells"]+=len(row)
                yield j,row
        total=compare_rows(db,sid,"table",expected(),True)
        sections.add("table"); schemas.add("table"); counts["table_files"]+=1
    elif fmt=="JSON":
        txt=data.decode("utf-8-sig")
        if ext==".jsonl":
            section="jsonl"
            def expected():
                for j,line in enumerate(txt.splitlines(),1):
                    if line.strip():
                        v=json.loads(line); counts["json_nodes_including_containers"]+=node_counts(v)
                        yield j,v
            total=compare_rows(db,sid,section,expected(),True)
        else:
            section="json"; v=json.loads(txt); counts["json_nodes_including_containers"]+=node_counts(v)
            total=compare_rows(db,sid,section,[("",v)])
        sections.add(section); counts["json_files"]+=1
    elif fmt=="SQLITE":
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"original.sqlite"; p.write_bytes(data)
            with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as src:
                require(src.execute("pragma quick_check").fetchall()==[("ok",)],"source SQLite check failed")
                objects=src.execute("select type,name,tbl_name,sql from sqlite_schema order by type,name").fetchall()
                require(strict_equal([list(x) for x in objects],read_schema(db,sid,"sqlite_schema")),"SQLite schema mismatch")
                schemas.add("sqlite_schema")
                for kind,table,_,sql in objects:
                    if kind!="table": continue
                    section="table:"+table; cur=src.execute("select * from "+q(table))
                    sch={"columns":[x[0] for x in cur.description],"xinfo":[list(x) for x in src.execute("pragma table_xinfo("+q(table)+")")],"foreign_keys":[list(x) for x in src.execute("pragma foreign_key_list("+q(table)+")")]}
                    require(strict_equal(sch,read_schema(db,sid,section)),"table definition mismatch "+table)
                    def expected():
                        for j,row in enumerate(cur,1):
                            counts["sqlite_cells"]+=len(row)
                            yield j,[typed(x) for x in row]
                    total+=compare_rows(db,sid,section,expected(),True)
                    sections.add(section); schemas.add(section); counts["sqlite_tables"]+=1
        counts["sqlite_files"]+=1
    elif fmt=="TEXT":
        total=compare_rows(db,sid,"document",[("body",data.decode("utf-8-sig"))]); sections.add("document"); counts["text_files"]+=1
    else: raise ValueError("unverified format: "+str(fmt))
    actual_sections={x[0] for x in db.execute("select distinct section from source_record where source_id=?",(sid,))}
    require(actual_sections<=sections,"unexpected record section")
    require({x[0] for x in db.execute("select section from source_schema where source_id=?",(sid,))}==schemas,"unexpected schema section")
    require(n==total,"source record count mismatch")
    counts["record_payloads_exact"]+=total
    counts["payload_files"]+=1
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--root",type=Path,default=Path.cwd()); ap.add_argument("--db",type=Path,required=True); ap.add_argument("--audit",type=Path,required=True); a=ap.parse_args()
    root=a.root.resolve(); counts=Counter(); failures=[]; by_stage=Counter()
    with (root/INVENTORY).open(encoding="utf-8-sig",newline="") as f: inv={r["path"]:r for r in csv.DictReader(f)}
    with closing(sqlite3.connect(a.db.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        require(db.execute("pragma integrity_check").fetchall()==[("ok",)],"master integrity failure")
        require(not db.execute("pragma foreign_key_check").fetchall(),"master FK failure")
        sources=db.execute("select id,path,git_blob,byte_count,stage,format,state,note,records from source order by id").fetchall()
        require(len(sources)==len(inv)==2911 and {s[1] for s in sources}==set(inv),"inventory mismatch")
        for r in sources:
            try:
                p=inv[r[1]]; require((r[2],r[3],r[4])==(p["blob"],int(p["bytes"]),p["stage"]),"inventory metadata mismatch")
                verify_file(db,root,r,counts); by_stage[r[4]]+=1
            except Exception as e: failures.append([r[1],str(e)])
        require(counts["record_payloads_exact"]==db.execute("select count(*) from source_record").fetchone()[0],"global payload total mismatch")
        for path,digest,codec,body in db.execute("select path,sha256,codec,body from prior_evidence"):
            raw=(root/path).read_bytes(); require(codec=="gzip" and gzip.decompress(body)==raw and hashlib.sha256(raw).hexdigest()==digest,"evidence mismatch "+path)
            counts["prior_evidence_exact"]+=1
        with (root/TRIAGE/"work_mass_6_full_comparison/file_status.csv").open(encoding="utf-8-sig",newline="") as f: old={r["path"]:r for r in csv.DictReader(f)}
        summary=Counter()
        for p,id,scope,outcome,target,dispositions in db.execute("select s.path,p.evidence_row_id,p.content_scope,p.outcome,p.comparison_target,p.dispositions from prior_review p join source s on s.id=p.source_id"):
            r=old[p]
            require((id,scope,outcome,target,dispositions)==(int(r["id"]),r["content_scope"],r["outcome"],r["comparison_target"],r["dispositions"]),"review mapping mismatch "+p)
            summary.update(json.loads(dispositions)); counts["prior_review_linked"]+=1
        require(counts["prior_review_linked"]==2911,"prior review coverage mismatch")
        for k in range(1,10):
            p=TRIAGE+"work_mass_6_full_comparison/field_positions_%02d.csv.gz"%k
            require(db.execute("select 1 from prior_evidence where path=?",(p,)).fetchone(),"missing position evidence "+p)
        p=TRIAGE+"work_mass_6_full_comparison/field_schema.csv.gz"
        require(db.execute("select 1 from prior_evidence where path=?",(p,)).fetchone(),"missing schema evidence")
    report={"counts":dict(counts),"by_stage":dict(by_stage),"failures":failures,"prior_dispositions":dict(summary),"database_bytes":a.db.stat().st_size,"integrity":"ok","scope":"raw readback; no semantic validation; images reference-only; repaired projection separately counted"}
    with a.db.open("rb") as f: report["sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
    a.audit.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
    if failures: raise SystemExit(2)
if __name__=="__main__": main()
