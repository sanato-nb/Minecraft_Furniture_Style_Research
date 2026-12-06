"""E03 exact approved pilot. Never imports raw assets; runs only on approved path."""
import argparse, hashlib, json, subprocess, sqlite3
from pathlib import Path
from init_db import ROOT,load,encode,connect
from validate import require
from writer import _write
from pilot_read import create_pages, export_readback, fingerprint
REPO=ROOT.parents[2]
PLAN_BLOB="60d26d0b3cd05e6b937713423104e2d10c2b900d"
SCHEMA_BLOB="b362bf12fff3c8581ca1021c079abb9016890d01"
def sha256(b):return hashlib.sha256(b).hexdigest()
def gitblob(b):return hashlib.sha1(("blob "+str(len(b))+chr(0)).encode()+b).hexdigest()
def git(*args):return subprocess.check_output(["git","-C",str(REPO),*args])
def verify(plan):
    require(gitblob((ROOT/"results/E03/pilot_plan.json").read_bytes())==PLAN_BLOB,"plan pin")
    require(gitblob((ROOT/"results/E01/schema.sql").read_bytes())==SCHEMA_BLOB,"schema pin")
    checks=[]
    for pin in plan["input_pins"]+plan["source_pins"]+plan["external_pins"]:
        b=git("show",pin["ref"]+":"+pin["path"])
        require(gitblob(b)==pin["blob"],"historical blob "+pin["path"])
        if "sha256" in pin:require(sha256(b)==pin["sha256"],"source SHA256 "+pin["path"])
        if pin in plan["input_pins"]:require(gitblob((REPO/pin["path"]).read_bytes())==pin["blob"],"working input changed "+pin["path"])
        checks.append({"path":pin["path"],"ref":pin["ref"],"blob":gitblob(b),"sha256":sha256(b)})
    return checks
def main():
    p=argparse.ArgumentParser();p.add_argument("--execute",action="store_true",required=True);args=p.parse_args()
    plan=load(ROOT/"results/E03/pilot_plan.json");checks=verify(plan)
    m=load(ROOT/"results/D05/approved_set_FURNITURE-01.json");a=load(ROOT/"results/D05/approval.json");c=load(ROOT/"results/E01/field_mapping.json")
    require(plan["scope_id"]==m["scope_id"]==a["scope_id"] and plan["approval_ref"]==a["id"] and plan["destination"]==a["destination"] and plan["views"]==a["views"],"approval scope")
    require(set(plan["selected_ids"])|set(plan["not_attempted_ids"])==set(a["approved_candidate_ids"]+a["necessary_support_ids"]) and not(set(plan["selected_ids"])&set(plan["not_attempted_ids"])),"partition")
    pins={(x["path"],x["ref"]):x for x in plan["source_pins"]+plan["external_pins"]}
    anchors=[]
    for e in m["external_refs"]:
        ref="26f817610b2b068e4f655f4e55eecc3934fe847c" if e["ref"]=="same_atomic_commit" else e["ref"]
        z=pins[e["path"],ref]
        require(not e.get("blob") or e["blob"]==z["blob"],"anchor changed")
        anchors.append({**e,"ref":ref,"blob":z["blob"],"verification":"exact_git_blob"})
    path=REPO/plan["destination"]
    require(path.resolve()==(ROOT/"data/encyclopedia.sqlite").resolve() and path.is_file(),"destination")
    db=connect(path)
    prior=db.execute("SELECT count(*) FROM revision").fetchone()[0]
    if prior==0:require(sha256(path.read_bytes())==plan["initial_db"]["sha256"],"empty initial DB changed")
    else:require(prior==1 and db.execute("SELECT revision_id FROM current_revision").fetchone()==(plan["revision"],),"unexpected current revision")
    def run():
        return _write(db,c,m,a,"33539fa2f14357aae2f8fb5a0985e3a7258d4589",plan["revision"],True,plan["selected_ids"],plan,anchors,create_pages)
    result=run();before=fingerprint(db)
    require(run()["idempotent"] and fingerprint(db)==before,"idempotence")
    receipt=export_readback(db,plan,c,m)
    require(db.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not db.execute("PRAGMA foreign_key_check").fetchall(),"integrity")
    db.close()
    receipt.update({"unit_id":"E03","plan_blob":PLAN_BLOB,"verified_pins":checks,"idempotence":True,"first_run_idempotent":result["idempotent"],"logical_fingerprint":before,"database_sha256":sha256(path.read_bytes()),"database_blob":gitblob(path.read_bytes()),"database_bytes":path.stat().st_size,"sqlite":sqlite3.sqlite_version})
    out=ROOT/"results/E03/query_receipt.json";out.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("E03_RECEIPT "+encode({k:v for k,v in receipt.items() if k not in {"verified_pins","query_rows","page_details"}}))
if __name__=="__main__":main()
