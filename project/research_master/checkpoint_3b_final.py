"""Build, apply and verify the append-only final 3-B review increment."""
import argparse
import csv
import gzip
import io
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import apply_3b_increment as inc
from checkpoint_3b_bulk15 import write_json
from organize_3b_bulk12 import encoded, readonly, require, sha
from organize_3b_final import BASE, PENDING, TOTAL, CONTRACTS, verify_baseline

BULK=17
OLD="org3bv"
NEW="org3bw"
inc.STAGES[BULK]=(OLD,NEW,"16")

ADDITIONAL_EVIDENCE=(
    (r"rotate|rotation|axis|geometry|parent|element|bbox|vertex|direction",
     "Pinned declaration and exact provider/element/face ordinal or matching coordinate convention."),
    (r"alpha|rgba|pixel|frame|color|visible|uv|png|texture|seam",
     "Pinned PNG and exact source UV rectangle/frame or archived texture-binding row with matching values."),
    (r"state|rule|condition|variant|alternative|uvlock|weight|model_count",
     "Pinned blockstate rule, exact selector and alternative ordinal under the same state assignment."),
    (r"runtime|engine|render|animation|ingame|verified",
     "Archived observation establishing the stated game version, runtime scope and exact observation value."),
)


def leaf_need(field,pointer,default):
    s=field or pointer or ""
    for pat,reason in ADDITIONAL_EVIDENCE:
        if re.search(pat,s,re.I):
            return default+" "+reason
    return default


def build(base,work,package,out):
    verify_baseline(base)
    package.mkdir(parents=True,exist_ok=True)
    c=readonly(work)
    db=readonly(base)
    source={i:(p,stage,h) for i,p,stage,h in db.execute("select id,path,stage,git_blob from source")}
    fields=dict(db.execute("select stage,count(*) from extraction_research_values group by stage"))
    require(sum(fields.values())==TOTAL,"field population")
    before={(i,s,l,col,p):(v,st) for i,s,l,col,p,v,st in c.execute(
        "select source_id,section,locator,column_index,pointer,value,bulk11_status from pending")}
    require(len(before)==PENDING,"exact baseline catalog")
    ids=set()
    rows=[]
    accepted_stages=Counter()
    source_accepted=Counter()
    by_rule=Counter()
    holds=Counter()
    held_by_stage=Counter()
    hold_source=defaultdict(Counter)
    need_counts=Counter()
    corpus=package/"remaining_addresses.csv.gz"
    with corpus.open("wb") as raw,gzip.GzipFile(filename="",fileobj=raw,mode="wb",mtime=0,compresslevel=9) as z,io.TextIOWrapper(
            z,encoding="utf-8",newline="") as f:
        w=csv.writer(f)
        w.writerow(("source_id","section","locator","column_index","pointer","field","hold_reason","review_details_json","additional_evidence_needed"))
        for r in c.execute("select * from decisions order by source_id,section,locator,column_index,pointer"):
            sid,sec,loc,col,ptr,field,val,status,rule,key,ref,reason,details,need=r
            a=(sid,sec,loc,col,ptr)
            require(before.pop(a,None)==(val,status),("catalog address or value",a))
            if rule:
                ev=json.loads(ref)
                ids.add(sid)
                ids.update(x[0] for x in ev["references"])
                by_rule[rule]+=1
                accepted_stages[source[sid][1]]+=1
                source_accepted[sid,sec]+=1
                rows.append([*a,val,status,rule,json.loads(key),ev])
            else:
                require(bool(reason and details and need),("held reason missing",a))
                holds[reason]+=1
                held_by_stage[source[sid][1]]+=1
                hold_source[sid,sec][reason]+=1
                need_counts[leaf_need(field,ptr,need)]+=1
                w.writerow((*a,field,reason,details,leaf_need(field,ptr,need)))
    require(not before and sum(holds.values())+len(rows)==PENDING,"catalog coverage")
    with (package/"remaining_by_source.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(("source_id","path","stage","section","positions","hold_reasons_json"))
        for (sid,sec),hold in sorted(hold_source.items()):
            writer.writerow((sid,*source[sid][:2],sec,sum(hold.values()),encoded(hold)))
    csv_path=package/"increment.jsonl.gz"
    with csv_path.open("wb") as raw,gzip.GzipFile(filename="",fileobj=raw,mode="wb",mtime=0,compresslevel=9) as z:
        for row in rows:
            z.write((encoded(row)+"\n").encode())
    m={"bulk":BULK,"sqlite_version":sqlite3.sqlite_version,"total":TOTAL,"previous_remaining":PENDING,
       "new":len(rows),"remaining":PENDING-len(rows),"identified":TOTAL-PENDING+len(rows),
       "baseline_bytes":base.stat().st_size,"baseline_sha256":BASE,"delta_sha256":sha(csv_path),
       "source_blobs":{str(i):source[i][2] for i in sorted(ids)},
       "contracts":{r:CONTRACTS[r] for r in sorted(by_rule)}}
    stats={k:{"total":v,"new":accepted_stages[k],"identified":v-held_by_stage[k],"remaining":held_by_stage[k],
              "identification_rate_percent":round((v-held_by_stage[k])*100/v,4)} for k,v in fields.items()}
    passes={}
    errors=[]
    for table in ("review","followup_review","relink_review","frame_review"):
        nam={v[1] for v in c.execute(f"pragma table_info({table})")}
        if not nam:
            continue
        passes[table]={"sources":c.execute(f"select count(*) from {table}").fetchone()[0],
                       "positions_reviewed":c.execute(f"select sum(reviewed) from {table}").fetchone()[0]}
        for i,err in c.execute(f"select source_id,errors from {table} where errors is not null order by source_id"):
            errors.append([table,i,json.loads(err)])
    prior_sources={32,337,454,1992,2047,2316,2627,2737}
    target_previous=c.execute("select count(*) from pending where source_id in (32,337,454,1992,2047,2316,2627,2737)").fetchone()[0]
    recognized=sum(1 for r in rows if r[0] in prior_sources)
    audit={"reviewed":PENDING,"passes":passes,"source_pass_errors":errors,"field_progress":stats,
           "new_by_contract":by_rule,"held_by_reason":holds,
           "held_additional_evidence":need_counts,
           "new_by_source":[[i,*source[i][:2],sec,n] for (i,sec),n in sorted(source_accepted.items())],
           "bulk13_original_archive_found":False,"bulk13_candidate_source_positions_reviewed":target_previous,
           "bulk13_candidate_source_independently_identified":recognized}
    write_json(package/"audit.json",audit)
    print("prepared",len(rows),"from",len(ids),"hashed source ledgers",flush=True)
    m["result_sha256"]=inc.insert_increment(base,out,m,rows)
    m["result_bytes"]=out.stat().st_size
    write_json(package/"increment_manifest.json",m)
    print("applied",m["new"],m["result_sha256"],flush=True)


def verify(base,package,out,manifest,rows):
    report_path=package/"verification.json"
    v=inc.verify(base,out,manifest,rows,report_path)
    with readonly(out) as db:
        remain=set(inc.positions(db,NEW))
    counts=Counter(); requirements=0
    with gzip.open(package/"remaining_addresses.csv.gz","rt",encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            col=r["column_index"]
            k=(int(r["source_id"]),r["section"],r["locator"],int(col) if col else None,None if col else r["pointer"])
            require(k in remain,("residual ledger duplicate or unknown address",k))
            remain.remove(k)
            counts[r["hold_reason"]]+=1
            require(bool(r["review_details_json"] and r["additional_evidence_needed"]),("residual reason or evidence request missing",k))
            requirements+=1
    audit=json.loads((package/"audit.json").read_text())
    require(not remain and counts==audit["held_by_reason"] and requirements==manifest["remaining"],"residual ledger census and reasons")
    v["remaining_addresses_verified"]=requirements
    v["held_with_required_evidence"]=requirements
    v["sqlite_version"]=sqlite3.sqlite_version
    write_json(report_path,v)
    print("all residual ledger addresses, hold reasons and required evidence confirmed",flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("build","apply","verify"))
    p.add_argument("base",type=Path)
    p.add_argument("package",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--work",type=Path)
    a=p.parse_args()
    if a.action=="build":
        if a.work is None:
            p.error("--work is required for build")
        build(a.base,a.work,a.package,a.out)
    else:
        m=json.loads((a.package/"increment_manifest.json").read_text())
        path=a.package/"increment.jsonl.gz"
        require(m["bulk"]==BULK and m["baseline_sha256"]==BASE and sha(path)==m["delta_sha256"],"valid increment and baseline")
        rows=inc.load_delta(path)
        if a.action=="apply":
            print(inc.insert_increment(a.base,a.out,m,rows),flush=True)
        else:
            verify(a.base,a.package,a.out,m,rows)


if __name__=="__main__":
    main()
