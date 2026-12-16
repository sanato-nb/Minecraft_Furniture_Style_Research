"""Package and verify the Bulk19 append-only retained-evidence increment."""
import argparse
import csv
import gzip
import io
import json
from collections import Counter
from pathlib import Path

import checkpoint_3b_final as checkpoint
from checkpoint_3b_bulk15 import write_json
from organize_3b_bulk12 import readonly, require, sha
from resolve_3b_retained import BASE, CONTRACTS, PENDING, verify_base

BULK = 19
OLD = "org3bx"
NEW = "org3by"


def configure():
    checkpoint.BASE = BASE
    checkpoint.PENDING = PENDING
    checkpoint.BULK = BULK
    checkpoint.OLD = OLD
    checkpoint.NEW = NEW
    checkpoint.CONTRACTS = CONTRACTS
    checkpoint.verify_baseline = verify_base
    checkpoint.inc.STAGES[BULK] = OLD,NEW,"18"


def prepare_index(index):
    with readonly(index) as checked:
        require(checked.execute("pragma integrity_check").fetchall()==[("ok",)],"index integrity")
        require(not checked.execute("pragma foreign_key_check").fetchone(),"index foreign keys")
    import sqlite3
    with sqlite3.connect(index) as c:
        # The retained graph stays intact. The review tables become the current baseline's address partition.
        if c.execute("select count(*) from pending").fetchone()[0]==PENDING:
            return
        c.execute("""delete from decisions where contract is not null and
            contract not in ('RETAINED_MODEL_DECLARATION','RETAINED_STATE_PROJECTION',
            'RETAINED_OBSERVATION_SCOPE','RETAINED_MOD_PROVIDER')""")
        c.execute("delete from pending")
        c.execute("""insert into pending select source_id,section,locator,column_index,pointer,field,value,bulk11_status
                        from decisions""")
        require(c.execute("select count(*) from pending").fetchone()[0]==PENDING,"pending count")


def disposition(row):
    sid,sec,loc,col,pointer,field,value,hold,*_=row
    scalar=value.strip('"') if isinstance(value,str) else value
    field=field or pointer or ""
    if hold=="AGGREGATE_OR_DOCUMENT_METADATA_WITHOUT_SUBJECT":
        return "no_individual_subject_or_value","group_or_document_scope"
    if hold=="UNSPECIFIED_OR_INCOMPLETE_RESEARCH_VALUE":
        if scalar in ("not_declared","not declared","NOT_APPLICABLE") or (
            scalar=="null" and ("slot_rule_uvlock_declared" in field or "rotation_json" in field)):
            return "no_individual_subject_or_value","explicitly_undeclared_or_not_applicable"
        if scalar and scalar.startswith("not_rechecked_"):
            return "additional_source_or_research","historical_check_not_repeated"
        if scalar in ("null",None):
            return "additional_source_or_research","stored_null_semantics_unconfirmed"
        return "additional_source_or_research","historically_unobserved_or_incomplete"
    return "additional_source_or_research",hold


def write_review(index,package):
    counts,facts,scopes = Counter(),Counter(),Counter()
    with readonly(index) as c:
        reasons=dict(c.execute("select hold,count(*) from decisions where hold is not null group by 1"))
        verified = c.execute("select count(*) from decisions where contract is not null").fetchone()[0]
        q = """select d.source_id,d.section,d.locator,d.column_index,d.pointer,d.field,d.value,d.hold,
             coalesce(r.disposition,'outside_selected_new_correspondences')
             from decisions d left join retained_outcome r
             on d.source_id=r.source_id and d.section=r.section and d.locator=r.locator
             and d.column_index is r.column_index and d.pointer is r.pointer where d.hold is not null
             order by d.source_id,d.section,d.locator,d.column_index,d.pointer"""
        with (package/"remaining_completion_classes.csv.gz").open("wb") as raw,gzip.GzipFile(
                filename="",fileobj=raw,mode="wb",mtime=0,compresslevel=9) as z,io.TextIOWrapper(z,encoding="utf-8",newline="") as f:
            w=csv.writer(f)
            w.writerow(("source_id","section","locator","column_index","pointer","field","prior_hold","completion_class","detail","new_recheck"))
            for row in c.execute(q):
                category,detail=disposition(row)
                counts[category]+=1
                facts[detail]+=1
                scopes[row[-1]]+=1
                w.writerow((*row[:6],row[7],category,detail,row[-1]))
        per_source = [dict(source_id=s,reviewed=n,accepted=a) for s,n,a in c.execute(
            """select source_id,count(*),sum(disposition='accepted') from retained_outcome group by 1 order by 1""")]
        pass_outcomes=dict(c.execute("select disposition,count(*) from retained_outcome group by 1"))
        require(sum(counts.values())+verified==PENDING and sum(reasons.values())==sum(counts.values()),"verified and held partition")
        require(not c.execute("""select 1 from decisions d join target_field t
            on (t.source_id,t.section,t.locator,t.column_index,t.pointer)=
               (d.source_id,d.section,d.locator,coalesce(d.column_index,-1),coalesce(d.pointer,''))
            join (select subject,predicate from observation group by 1,2 having count(distinct value)>1) a
            using(subject,predicate) where d.contract is not null limit 1""").fetchone(),"no accepted observation conflict")
        require(c.execute("select count(*) from target_field").fetchone()[0]>=verified,"accepted graph target population")
        require(c.execute("""select count(*) from decisions d
            where d.contract is not null and (select count(distinct subject) from target_field t
            where (t.source_id,t.section,t.locator,t.column_index,t.pointer)=
               (d.source_id,d.section,d.locator,coalesce(d.column_index,-1),coalesce(d.pointer,'')))!=1""").fetchone()==(0,),
                "existing and new scopes agree at accepted addresses")
    write_json(package/"completion_classification.json",{"resolved":verified,
        "confirmed_resolvable_unprocessed":0,"held_classes":dict(counts),"class_details":dict(facts),
        "held_targeted_status":dict(scopes),"old_reason_remaining":reasons,"targeted_outcomes":pass_outcomes,
        "targeted_sources":per_source,"existing_evidence_exhaustion_confirmed":False})


def check_classification(index,package,verification):
    with readonly(index) as c:
        rows={(sid,sec,loc,col,ptr):disposition(r)[0] for r in c.execute(
            """select source_id,section,locator,column_index,pointer,field,value,hold
            from decisions where hold is not null""") for sid,sec,loc,col,ptr,*_ in (r,)}
    seen=0
    with gzip.open(package/"remaining_completion_classes.csv.gz","rt",encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            col=r["column_index"]
            key=int(r["source_id"]),r["section"],r["locator"],int(col) if col else None,None if col else r["pointer"]
            require(rows.pop(key,None)==r["completion_class"],("classification address or scope",key))
            seen+=1
    require(not rows and seen==verification["remaining"],"complete release of residual classification")
    verification["completion_classification_verified"]=seen
    write_json(package/"verification.json",verification)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("build","apply","verify"))
    p.add_argument("base",type=Path)
    p.add_argument("package",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--work",type=Path)
    a=p.parse_args()
    configure()
    if a.action=="build":
        require(a.work is not None,"--work required")
        verify_base(a.base)
        prepare_index(a.work)
        a.package.mkdir(parents=True,exist_ok=True)
        write_review(a.work,a.package)
        checkpoint.build(a.base,a.work,a.package,a.out)
        return
    m=json.loads((a.package/"increment_manifest.json").read_text())
    path=a.package/"increment.jsonl.gz"
    require(m["bulk"]==BULK and m["baseline_sha256"]==BASE and sha(path)==m["delta_sha256"],"baseline and delta")
    rows=checkpoint.inc.load_delta(path)
    if a.action=="apply":
        print(checkpoint.inc.insert_increment(a.base,a.out,m,rows),flush=True)
    else:
        checkpoint.verify(a.base,a.package,a.out,m,rows)
        if a.work:
            check_classification(a.work,a.package,json.loads((a.package/"verification.json").read_text()))

if __name__=="__main__":
    main()
