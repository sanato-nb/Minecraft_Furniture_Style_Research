"""F04 independent read-only cross-check; no imports from F01–F03 implementation."""
import hashlib, json, sqlite3, struct, itertools, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"results/F04/preflight.json"
plan=json.loads(P.read_text())
e=plan["expected"]
db=ROOT/"data/encyclopedia.sqlite"
results={}
def verify(test, cond, detail):
    if not cond: raise AssertionError(f"{test}: {detail}")
    results[test]=detail
    print("F04_CASE "+json.dumps({"test":test,"observed":detail},ensure_ascii=False),flush=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
def png(p):
    b=p.read_bytes()
    assert b[:8]==b"\x89PNG\r\n\x1a\n" and b[12:16]==b"IHDR"
    return list(struct.unpack(">II",b[16:24]))
def read_json(p):return json.loads(p.read_text())
def main():
    paths={**plan["source_receipts"],"units/F04.json":plan["unit_blob"]}
    pin_ok=all(blob(ROOT/k)==v for k,v in paths.items())
    verify("P01_pins",pin_ok and blob(db)==plan["db_blob"] and sha(db)==plan["db_sha256"],{"receipt_and_unit_pins":len(paths),"db_blob":blob(db),"sha256":sha(db)})
    con=sqlite3.connect(db.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    con.execute("PRAGMA query_only=ON")
    r=con.execute("SELECT revision_id FROM current_revision").fetchall()
    assert r==[(plan["revision"],)]
    r=r[0][0]
    n=lambda table:con.execute("SELECT count(*) FROM "+table+" WHERE revision_id=?",(r,)).fetchone()[0]
    obs={k:n(t) for k,t in {"records":"record","slots":"field_slot","field_claim":"field_claim","claims":"claim_detail","links":"typed_link","directions":"link_bidirectional","pages":"page","cases":"case_context"}.items()}
    integ=con.execute("PRAGMA integrity_check").fetchall()
    fk=con.execute("PRAGMA foreign_key_check").fetchall()
    verify("P02_database",all(e[k]==v for k,v in obs.items()) and integ==[("ok",)] and not fk,{**obs,"integrity":integ,"fk_count":len(fk)})
    states=dict(con.execute("SELECT value_status,count(*) FROM field_slot WHERE revision_id=? GROUP BY value_status",(r,)))
    bad=con.execute("""SELECT count(*) FROM field_slot WHERE revision_id=? AND ((value_status='KNOWN' AND (value_json IS NULL OR json_type(value_json)='null')) OR (value_status='UNKNOWN' AND (value_json IS NOT NULL OR coalesce(trim(reason),'')='' OR coalesce(trim(resume_condition),'')='')))""",(r,)).fetchone()[0]
    verify("P03_states",states==e["states"] and bad==0,{"states":states,"invalid_states":bad,"known_fraction":states["KNOWN"]/sum(states.values())})
    cov=con.execute("SELECT numerator,denominator FROM coverage WHERE revision_id=? AND metric_id='MIGRATION'",(r,)).fetchone()
    synthetic=con.execute("SELECT count(*) FROM record WHERE record_id LIKE 'F02-%'").fetchone()[0]
    verify("P04_coverage",list(cov)==e["approved"] and synthetic==0,{"approved_batch":cov,"synthetic_rows":synthetic,"global_knowledge":"UNMEASURED"})
    rev=con.execute("SELECT revision_id,parent_revision,state FROM revision").fetchall()
    mapping={x[0]:x[1:] for x in rev}
    lineage=[]; cur=r
    while cur:
        assert cur not in lineage
        lineage.append(cur); assert mapping[cur][1]=="SEALED";cur=mapping[cur][0]
    verify("P05_history",len(rev)==len(lineage)==e["revisions"],{"lineage":lineage,"pages_by_revision":dict(con.execute("SELECT revision_id,count(*) FROM page GROUP BY revision_id"))})
    con.close()
    trial=ROOT/"results/F03/trial"
    for path,pin in plan["model_files"].items():
        q=trial/path;assert sha(q)==pin["sha256"] and blob(q)==pin["git_blob"],path
    m=read_json(trial/"assets/f03/models/block/medium_table.json")
    atlas=png(trial/"assets/f03/textures/block/medium_table.png")
    boxes=m["elements"]
    lo=[min(b["from"][i] for b in boxes) for i in range(3)]
    hi=[max(b["to"][i] for b in boxes) for i in range(3)]
    verify("P06_model",len(boxes)==e["elements"]==len({b["name"] for b in boxes}) and [lo,hi]==e["bounds"] and atlas==e["atlas"] and all(all(y>x for x,y in zip(b["from"],b["to"])) for b in boxes),{"elements":len(boxes),"bounds":[lo,hi],"atlas":atlas})
    axes={"up":(0,2),"down":(0,2),"north":(0,1),"south":(0,1),"east":(2,1),"west":(2,1)}
    good=0; used=set(); overlap=0
    for b in boxes:
        assert set(b["faces"])==set(axes)
        assert "rotation" not in b
        for name,f in b["faces"].items():
            u,v,U,V=f["uv"]; assert 0<=u<U<=16 and 0<=v<V<=16
            a,z=axes[name]; lengths=[b["to"][i]-b["from"][i] for i in (a,z)]
            if f.get("rotation",0) in (90,270):lengths.reverse()
            assert [(U-u)*atlas[0]/16,(V-v)*atlas[1]/16]==lengths
            assert m["textures"][f["texture"][1:]]=="f03:block/medium_table"
            pix=[u*4,v*4,U*4,V*4];assert all(int(t)==t for t in pix)
            uv={(x,y) for x in range(int(pix[0]),int(pix[2])) for y in range(int(pix[1]),int(pix[3]))}
            overlap+=len(used&uv);used|=uv;good+=1
    verify("P07_uv",good==e["faces"] and overlap==0,{"faces_1x1":good,"shared_texels":overlap,"unique_texels":len(used)})
    contacts=vol=0
    for a,b in itertools.combinations(boxes,2):
        d=[min(a["to"][i],b["to"][i])-max(a["from"][i],b["from"][i]) for i in range(3)]
        vol+=all(x>0 for x in d)
        contacts+=d.count(0)==1 and all(x>=0 for x in d)
    verify("P08_contact",contacts==e["contacts"] and vol==e["overlap"],{"contacts":contacts,"positive_overlap":vol})
    views=[]
    for x in plan["renders"]:
        q=ROOT/x["path"];assert sha(q)==x["sha256"] and blob(q)==x["blob"] and png(q)==x["size"]
        views.append(x["path"])
    verify("P09_renders",len(views)==e["render_count"],{"verified_png_hash_and_header":len(views),"scope":"not rerender or visual accuracy"})
    verify("P10_unchanged",sha(db)==plan["db_sha256"] and not subprocess.check_output(["git","diff","--name-only"],cwd=ROOT).strip(),{"db_unchanged":True,"tracked_changes":0})
    print("F04_RESULT "+json.dumps({"tests":results,"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
