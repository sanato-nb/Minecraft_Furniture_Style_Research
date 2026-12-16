"""Build, restore and verify a private Bulk15 increment against the exact Bulk14 database."""
import argparse
import csv
import gzip
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import apply_3b_increment as prior
from organize_3b_bulk12 import encoded, readonly, require, sha
from organize_3b_bulk15 import BASE, CONTRACTS, PENDING, TOTAL

prior.STAGES[15]=("org3bt","org3bu","14")


def write_json(path,obj):
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    temp.replace(path)


def rows_from_cache(cache):
    for row in cache.execute("""select source_id,section,locator,column_index,pointer,value,bulk11_status,
                              rule,subject,evidence from decision where rule is not null order by 1,2,3,4,5"""):
        yield [*row[:8],json.loads(row[8]),json.loads(row[9])]


def build(work,base,package,out):
    require(sha(base)==BASE,"Bulk14 baseline hash")
    package.mkdir(parents=True,exist_ok=True)
    with readonly(base) as db, readonly(work) as cache:
        # Prove the checkpoint's full census, not just each row that will be applied.
        before=prior.positions(db,"org3bt")
        scanned={}
        for r in cache.execute("select source_id,section,locator,column_index,pointer,value,bulk11_status from decision"):
            k=tuple(r[:5])
            require(k not in scanned,("duplicate scanned address",k))
            scanned[k]=tuple(r[5:])
        require(before==scanned and len(before)==PENDING,"complete exact baseline address and value census")
        del before,scanned
        sources={sid:(path,stage) for sid,path,stage in db.execute("select id,path,stage from source")}
        reviewed={stage:n for stage,n in (("1-1",79079),("1-2",194286),("1-3",38159),("1-4",5545),("1-5",1143))}
        actual=Counter()
        for sid,n in cache.execute("select source_id,seen from reviewed"):
            actual[sources[sid][1]]+=n
        require(actual==reviewed,"reviewed by field")
        rows=list(rows_from_cache(cache))
        stages=Counter(sources[r[0]][1] for r in rows)
        by_contract=Counter(r[7] for r in rows)
        by_source=Counter((r[0],r[1]) for r in rows)
        private_errors=[[sid,sources[sid][0],json.loads(e)] for sid,e in cache.execute(
            "select source_id,error from reviewed where error is not null order by source_id")]
        delta=package/"increment.jsonl.gz"
        with delta.open("wb") as raw, gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0) as z:
            for r in rows:
                z.write((encoded(r)+"\n").encode())
        checked=json.loads(work.with_suffix(".sources.json").read_text())
        # Recheck the actual archived source blobs cited in the accepted evidence during apply.
        accepted=set(r[0] for r in rows)
        for r in rows:
            for kind,ref in r[9].items():
                if kind in {"archive_rows","source_definitions","edge_pairs"}:
                    accepted.update(rr[0] for rr in ref)
                elif kind.endswith("_corroborating_texel"):
                    accepted.add(ref[0][0])
                else:
                    accepted.add(ref[0])
        require(all(str(i) in checked for i in accepted),"accepted evidence blob was not checked")
        manifest={"bulk":15,"total":TOTAL,"previous_remaining":PENDING,"new":len(rows),
                  "remaining":PENDING-len(rows),"identified":TOTAL-PENDING+len(rows),
                  "sqlite_version":sqlite3.sqlite_version,"baseline_sha256":BASE,
                  "baseline_bytes":base.stat().st_size,"delta_sha256":sha(delta),
                  "source_blobs":{str(i):checked[str(i)] for i in sorted(accepted)},
                  "contracts":{r:CONTRACTS[r] for r in sorted(by_contract)}}
        holds=Counter()
        held_by_source=defaultdict(Counter)
        for sid,sec,reason,n in cache.execute("select source_id,section,hold,count(*) from decision where hold is not null group by 1,2,3"):
            holds[reason]+=n
            held_by_source[sid,sec][reason]+=n
        require(sum(holds.values())==manifest["remaining"],"hold census")
        with (package/"remaining_by_source.csv").open("w",encoding="utf-8",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(("source_id","path","stage","section","positions","hold_reasons_json"))
            for (sid,sec),c in sorted(held_by_source.items()):
                writer.writerow((sid,*sources[sid],sec,sum(c.values()),encoded(c)))
        with (package/"remaining_addresses.csv.gz").open("wb") as raw, gzip.GzipFile(
                filename="",mode="wb",fileobj=raw,mtime=0) as gz:
            import io
            with io.TextIOWrapper(gz,encoding="utf-8",newline="") as f:
                writer=csv.writer(f)
                writer.writerow(("source_id","section","locator","column_index","pointer","hold_reason"))
                writer.writerows(cache.execute("select source_id,section,locator,column_index,pointer,hold from decision "
                                               "where hold is not null order by 1,2,3,4,5"))
        reserved={32,337,454,1992,2047,2316,2627,2737}
        audit={"reviewed":PENDING,"reviewed_sources":cache.execute("select count(*) from reviewed").fetchone()[0],
               "reviewed_by_field":reviewed,"new_by_field":stages,
               "remaining_by_field":{k:n-stages[k] for k,n in reviewed.items()},
               "new_by_contract":by_contract,"held_by_reason":holds,
               "bulk13_candidate_source_reviewed":sum(n for sid,n in cache.execute("select source_id,seen from reviewed") if sid in reserved),
               "bulk13_candidate_source_independently_resolved":sum(1 for r in rows if r[0] in reserved),
               "original_bulk13_candidate_zip_verified":False,
               "source_rule_errors":private_errors,
               "new_by_source":[[sid,*sources[sid],sec,n] for (sid,sec),n in sorted(by_source.items())],
               "address_census_exact":True}
        write_json(package/"audit.json",audit)
    print("census and evidence prepared",len(rows),flush=True)
    manifest["result_sha256"]=prior.insert_increment(base,out,manifest,rows)
    manifest["result_bytes"]=out.stat().st_size
    write_json(package/"increment_manifest.json",manifest)
    print("increment applied",manifest["new"],manifest["result_sha256"],flush=True)


def verify_residual_ledger(db_path,package,manifest):
    with readonly(db_path) as db:
        addresses=set(prior.positions(db,"org3bu"))
    reasons=Counter()
    ledger=package/"remaining_addresses.csv.gz"
    with gzip.open(ledger,"rt",encoding="utf-8",newline="") as stream:
        for row in csv.DictReader(stream):
            col=row["column_index"]
            k=(int(row["source_id"]),row["section"],row["locator"],int(col) if col else None,row["pointer"] or None)
            require(k in addresses,("unexpected or repeated residual address",k))
            addresses.remove(k)
            reasons[row["hold_reason"]]+=1
    audit=json.loads((package/"audit.json").read_text())
    require(not addresses and sum(reasons.values())==manifest["remaining"] and reasons==audit["held_by_reason"],
            "address-level residual ledger and hold counts")
    return sum(reasons.values())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("build","apply","verify"))
    p.add_argument("base",type=Path)
    p.add_argument("package",type=Path)
    p.add_argument("database",type=Path)
    p.add_argument("--work",type=Path)
    a=p.parse_args()
    if a.action=="build":
        if a.work is None:
            p.error("--work required for build")
        build(a.work,a.base,a.package,a.database)
        return
    m=json.loads((a.package/"increment_manifest.json").read_text())
    delta=a.package/"increment.jsonl.gz"
    require(m["bulk"]==15 and m["baseline_sha256"]==BASE and sha(delta)==m["delta_sha256"],"checkpoint manifest and delta")
    rows=prior.load_delta(delta)
    if a.action=="apply":
        print(prior.insert_increment(a.base,a.database,m,rows),flush=True)
    else:
        report_path=a.package/"verification.json"
        report=prior.verify(a.base,a.database,m,rows,report_path)
        report["remaining_address_csv_verified"]=verify_residual_ledger(a.database,a.package,m)
        report["sqlite_version"]=sqlite3.sqlite_version
        write_json(report_path,report)
        print("all residual CSV addresses and hold counts match",flush=True)


if __name__=="__main__":
    main()
