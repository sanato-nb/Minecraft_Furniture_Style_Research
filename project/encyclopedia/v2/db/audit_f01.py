"""F01 read-only independent comparison, not an import or original asset rerun."""
import csv, hashlib, json, sqlite3, subprocess, tempfile
from collections import Counter
from contextlib import closing
from pathlib import Path
from read_encyclopedia import Reader, markdown

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[2]
BASE="2de470c186cb296c5606674671bf8b901054ce0e"
LOCK="9e9668c814a601ec9fcc7fcbcad3f7fcf27ee497"
def load(path):return json.loads((ROOT/path).read_text(encoding="utf-8"))
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(("blob "+str(len(b))+chr(0)).encode()+b).hexdigest()
def git(*args):return subprocess.check_output(["git","-C",str(REPO),*args])
def exact(ref,path):return git("show",ref+":"+path)
def check(ok,name):
    if not ok:raise AssertionError(name)
def j(s):return json.loads(s) if s is not None else None
def rows(db,query,*args):return db.execute(query,args).fetchall()
def csvrows(b):return list(csv.DictReader(b.decode("utf-8-sig").splitlines()))
def vec(s):return [float(x) for x in s.split("|")]
def conn(path):return sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)
def snap(db,rid):
    return {t:sorted(rows(db,'SELECT * FROM "'+t+'" WHERE revision_id=?',rid),key=repr)
            for (t,) in rows(db,"SELECT name FROM sqlite_master WHERE type='table'")
            if "revision_id" in [r[1] for r in rows(db,'PRAGMA table_info("'+t+'")')]}
def main():
    m=load("results/D05/approved_set_FURNITURE-01.json");a=load("results/D05/approval.json")
    f=load("results/E01/field_mapping.json");answer=load("results/F01/answer_lock.json")
    q=load("results/C05/preregistered_test.json")
    check(blob((ROOT/"results/F01/answer_lock.json").read_bytes())=="3a97277ec4bed4fe64dce3dcfbc9ad1b84170359","answer lock")
    check(git("merge-base","--is-ancestor",BASE,LOCK)==b"","answer ancestry")
    check([x["id"] for x in answer["answers"]]==[x["id"] for x in q["queries"]],"question identities")
    for x,y in zip(answer["answers"],q["queries"]):check([z[0] for z in x["criteria"]]==[z["id"] for z in y["criteria"]],"original criteria")
    check(blob((ROOT/"results/D05/approved_set_FURNITURE-01.json").read_bytes())=="33539fa2f14357aae2f8fb5a0985e3a7258d4589","manifest")
    pins={p["id"]:p for p in m["source_pins"]};raw={}
    for id,p in pins.items():
        b=exact(p["ref"],p["path"]);check(blob(b)==p["git_blob_sha1"] and sha(b)==p["sha256"],"source pin "+id);raw[id]=b
    for p in answer["page_inputs"]:check(blob(exact(p["ref"],p["path"]))==p["blob"],"answer page pin")
    path=ROOT/"data/encyclopedia.sqlite";before=path.read_bytes()
    check(blob(before)==answer["db_blob"] and sha(before)=="a71e0be767e2af643a6823f1582a17634f24fcf8bfa6ff35810ce01e41e5c6bd","exact E06 DB")
    db=conn(path);db.execute("BEGIN")
    check(rows(db,"PRAGMA integrity_check")==[("ok",)] and not rows(db,"PRAGMA foreign_key_check"),"integrity/FK")
    rid,=rows(db,"SELECT revision_id FROM current_revision WHERE scope_id=?",a["scope_id"])[0]
    check(rid=="E05-FURNITURE-01-DICTIONARY-1","current revision")
    rec={r["record_id"]:r for r in m["records"]};ids=set(rec)
    check(ids==set(a["approved_candidate_ids"]+a["necessary_support_ids"]),"approved set")
    check(set(rows(db,"SELECT record_id,status FROM member_disposition WHERE revision_id=?",rid))=={(x,"INCLUDED") for x in ids},"disposition")
    check(set(rows(db,"SELECT record_id FROM approval_member WHERE approval_id=?",a["id"]))=={(x,) for x in ids},"approval membership")
    record_rows={i:(t,s,r,j(p)) for i,t,s,r,p in rows(db,"SELECT record_id,template_id,subject_ref,rights_ref,provenance_json FROM record WHERE revision_id=?",rid)}
    check(record_rows=={i:(r["record_template_id"],r["subject_ref"],r["import_rights_ref"],r["provenance"]) for i,r in rec.items()},"records metadata")
    names=("applicability","research_state","value_status","value","reason","resume_condition","source_presence","review_state")
    definitions={z["field_id"]:z for z in f["fields"]}
    expected={(i,x["field_id"]):tuple(x[k] for k in names)+(definitions[x["field_id"]]["unit"],) for i,r in rec.items() for x in r["field_entries"]}
    actual={(i,k):(ap,rs,vs,j(v),why,res,sp,rv,unit) for i,k,ap,rs,vs,v,why,res,sp,rv,unit in rows(db,"SELECT f.record_id,f.field_id,f.applicability,f.research_state,f.value_status,f.value_json,f.reason,f.resume_condition,f.source_presence,f.review_state,d.unit FROM field_slot f JOIN field_def d USING(schema_id,template_id,field_id) WHERE f.revision_id=?",rid)}
    check(expected==actual,"full slot metadata/units")
    claim_edges={(i,x["field_id"],c) for i,r in rec.items() for x in r["field_entries"] for c in x["claim_refs"]}
    check(claim_edges==set(rows(db,"SELECT record_id,field_id,claim_id FROM field_claim WHERE revision_id=?",rid)),"field claim edges")
    claims={c["id"]:(c["statement"],c["kind"],c["evidence"]) for c in m["claims"]}
    check(claims=={i:(s,k,j(e)) for i,s,k,e in rows(db,"SELECT claim_id,statement,historical_kind,evidence_json FROM claim_detail WHERE revision_id=?",rid)},"claims")
    direct={(l["kind"],l["from"],l["to"]) for l in m["links"]}
    both=direct|{(l["inverse"],l["to"],l["from"]) for l in m["links"]}
    check(direct==set(rows(db,"SELECT kind,from_id,to_id FROM typed_link WHERE revision_id=?",rid)),"forward links")
    check(both==set(rows(db,"SELECT kind,from_id,to_id FROM link_bidirectional WHERE revision_id=?",rid)),"inverse links")
    case_fields=("subject","state","app","model","provider","release_ref","environment_ref","source_refs")
    contexts={x["case_id"]:tuple(x[k] for k in case_fields) for x in m["case_contexts"]}
    check(contexts=={i:(*z[:-1],j(z[-1])) for i,*z in rows(db,"SELECT case_id,subject_ref,state_ref,application_ref,model_ref,provider_ref,release_ref,environment_ref,source_refs_json FROM case_context WHERE revision_id=?",rid)},"contexts")
    check({(x["case_id"],z) for x in m["case_contexts"] for z in x["asset_refs"]}==set(rows(db,"SELECT case_id,asset_ref FROM case_asset WHERE revision_id=?",rid)),"case asset metadata")
    anchors={i:j(z) for i,z in rows(db,"SELECT target_id,anchor_json FROM target WHERE revision_id=? AND target_kind='external'",rid)}
    traced=[]
    for cid,(_,_,ev) in claims.items():
        for e in ev:
            p=pins[e["source"]];key="D03:"+e["source"]+":"+e["location"]+":sha256:"+e["sha256"]
            anchor=anchors[key]
            check(e["sha256"]==p["sha256"] and anchor["path"]==p["path"] and anchor["ref"]==p["ref"] and anchor["blob"]==p["git_blob_sha1"] and anchor["location"]==e["location"],"claim anchor "+key)
            traced.append({"claim":cid,"source":p["id"],"location":e["location"],"ref":p["ref"],"blob":p["git_blob_sha1"],"sha256":p["sha256"]})
    # Recompute the historical report numbers without importing migration/validation code.
    elems=csvrows(raw["elements"]);cs={x["case"]:x for x in csvrows(raw["cases"])}
    groups={k:{int(z["element_index"]):z for z in elems if z["case"]==k} for k in ("S01","S02","S06","S07","V02","S12","S13")}
    for left,right,delta,n in (("S01","S02",[0,0,-9]*2,10),("S06","S07",[0]*6,13)):
        l,r=groups[left],groups[right];check(set(l)==set(r)==set(range(n)),"paired ids")
        for i in l:
            check(l[i]["local_size"]==r[i]["local_size"] and l[i]["faces"]==r[i]["faces"] and all(abs(b-a-d)<1e-8 for a,b,d in zip(vec(l[i]["assembly_bbox"]),vec(r[i]["assembly_bbox"]),delta)),"pair "+left+str(i))
    check(vec(groups["S01"][4]["local_size"])==[12,2,12] and vec(groups["S01"][7]["local_size"])==[8,9,0],"AF parts")
    check(all(vec(groups["S01"][i]["assembly_bbox"])[4]==vec(groups["S01"][4]["assembly_bbox"])[1]==5 for i in range(4)),"AF Y contact")
    check(vec(groups["S06"][12]["local_size"])==[10,2,12],"HC size")
    for k,i,size in (("V02",0,[16,8,16]),("S12",0,[16,2,16]),("S12",1,[4,14,4]),("S13",0,[16,2,16])):check(vec(groups[k][i]["local_size"])==size,"plate size")
    comp={z["finding_id"]:j(z["measurement"]) for z in csvrows(raw["compare"])}
    check(all(not v for v in comp["C02"]["changed_faces"].values()),"AF face summary")
    check(len(comp["C03"]["resource_id"])==len(comp["C03"]["rgba_sha256"])==6 and not comp["C03"]["uv"],"HC face summary")
    check(all(cs[k]["faces_at_density_1x1"]==cs[k]["faces_measured"]=="46" for k in ("S01","S02")),"historical density gap")
    apps={z["case"]:z for z in csvrows(raw["apps"]) if z["case"] in ("S01","S02")}
    check(apps["S01"]["state_sha"]==apps["S02"]["state_sha"] and apps["S01"]["model"]!=apps["S02"]["model"] and apps["S01"]["provider"]!=apps["S02"]["provider"],"state sources")
    for k in contexts:
        env=contexts[k][6]
        check(actual[(env,"environment.game_version")][3]==cs[k]["minecraft"],"MC version "+k)
    # Check previous sealed snapshots against separate Git-stored SQLite bytes.
    historic=[]
    for ref,old in (("dcd39a502bf50c3630a2f7425cce2a790a211660","E03-FURNITURE-01-PILOT-1"),("b67d622623dd2f33d589854a7d7135235a8bb557","E04-FURNITURE-01-CATALOG-1")):
        b=exact(ref,a["destination"])
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"previous.sqlite";p.write_bytes(b)
            with closing(conn(p)) as prev:
                check(snap(prev,old)==snap(db,old),"historical snapshot "+old)
        historic.append({"ref":ref,"revision":old,"blob":blob(b),"unchanged":True})
    # Exercise E06 public reader; verify results against independent raw SQL and approved rows.
    reader=Reader(db);index=reader.index();pages=[p for c in index["chapters"] for p in c["pages"]]
    check(len(index["chapters"])==12 and len(pages)==15,"index")
    seen=set();counts=Counter();page_claims=set()
    for p in pages:
        z=reader.page(p["page_id"]);seen.update(z["records"]);page_claims.update(z["claims"])
        sqlids={x[0] for x in rows(db,"SELECT DISTINCT record_id FROM page_record WHERE revision_id=? AND page_id=?",rid,p["page_id"])}
        check(set(z["records"])==sqlids,"page members")
        check(set(map(tuple,z["links"]))=={v for v in both if v[1] in sqlids or v[2] in sqlids},"page relations")
        for i,r in z["records"].items():
            for k,e in r["fields"].items():
                v=actual[i,k];check((e["status"],e["value"],e["reason"],e["resume"],e["unit"])==(v[2],v[3],v[4],v[5],v[-1]),"page field "+i+"/"+k)
                check(set(e["claims"])=={c for ii,kk,c in claim_edges if ii==i and kk==k},"page claim")
                counts[e["status"]]+=1
        check(markdown(z).startswith("# "+p["title"]),"MD")
    check(seen==ids and page_claims==set(claims),"reader visible set")
    searches=[]
    for keyword in ("의자","쿠션","판재","offset","anchor","__F01_NO_MATCH_54979__"):
        z=reader.search(keyword);got={x["page_id"] for x in z["results"]};expect=set()
        for p in pages:
            pid=p["page_id"]
            texts=list(p.values())+[v for r in rows(db,"SELECT DISTINCT r.record_id,r.template_id,r.subject_ref,f.field_id,f.value_json FROM page_record p JOIN record r USING(revision_id,record_id) JOIN field_slot f USING(revision_id,record_id) WHERE p.revision_id=? AND p.page_id=? AND f.value_status='KNOWN'",rid,pid) for v in r]
            if any(keyword.casefold() in v.casefold() for v in texts):expect.add(pid)
        check(got==expect,"literal search "+keyword);searches.append({"keyword":keyword,"pages":sorted(got)})
    check(not searches[-1]["pages"],"negative search")
    criteria=[]
    for x in answer["answers"]:
        for key,verdict,refs,records,reason in x["criteria"]:
            check(set(refs)<=page_claims and set(records)<=seen,"criterion reader refs "+key)
            criteria.append({"id":key,"verdict":verdict,"claims":refs,"records":records,"reason":reason})
    db.close();check(path.read_bytes()==before,"read-only hash")
    result={"db_blob":blob(before),"db_sha256":sha(before),"revision":rid,"records":len(ids),"slots":len(actual),"states":dict(Counter(x[2] for x in actual.values())),"field_claim_edges":len(claim_edges),"claims":len(claims),"trace_edges":len(traced),"source_pins":len(pins),"links":len(direct),"bidirectional":len(both),"cases":len(contexts),"historic":historic,"page_count":len(pages),"chapters":len(index["chapters"]),"empty_chapters":sum(not c["pages"] for c in index["chapters"]),"reader_records":len(seen),"reader_field_occurrences":dict(counts),"searches":searches,"criterion_counts":dict(Counter(x["verdict"] for x in criteria)),"traces":traced,"criteria":criteria,"recomputed":{"af_pairs":10,"hc_pairs":13,"plate_elements":4,"af_density_1x1_historical_only":46,"af_y_contact":5},"integrity":"ok","fk_violations":0,"canonical_unchanged":True,"limitations":"Source evidence is pinned historical research text/rows, not freshly verified original PNG/JAR or current runtime; answer is same-assistant staged trial. Content sufficiency remains partial."}
    print("F01_RESULT "+json.dumps(result,ensure_ascii=False,separators=(",",":")),flush=True)
if __name__=="__main__":main()
