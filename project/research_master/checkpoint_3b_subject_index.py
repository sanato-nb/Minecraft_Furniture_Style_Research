"""Package the shared-index decisions with the existing append-only checkpoint workflow."""
import argparse
import json
from collections import Counter
from pathlib import Path

import checkpoint_3b_final as checkpoint
from checkpoint_3b_bulk15 import write_json
from organize_3b_bulk12 import readonly, require, sha
from integrate_3b_index import CONTRACTS
from subject_3b_index import BASE,PENDING,PRIOR,verify_base

BULK=18
NEXT="org3bx"


def init():
    checkpoint.BASE=BASE
    checkpoint.PENDING=PENDING
    checkpoint.BULK=BULK
    checkpoint.OLD=PRIOR
    checkpoint.NEW=NEXT
    checkpoint.CONTRACTS=CONTRACTS
    checkpoint.verify_baseline=verify_base
    checkpoint.inc.STAGES[BULK]=(PRIOR,NEXT,"17")


def validate_index(work):
    with readonly(work) as c:
        def count(sql):
            return c.execute(sql).fetchone()[0]
        require(not c.execute("pragma foreign_key_check").fetchone(),"index foreign keys")
        require(count("select sum(considered) from checkpoint where rule='shared-original'")==PENDING,"address scan")
        require(count("""select count(*) from subject_asset p join subject s on p.subject=s.id
                where p.version<>s.version or p.namespace<>s.namespace""")==0,"asset version and scope")
        require(count("""select count(*) from subject_edge e join subject a on a.id=e.subject join subject b on b.id=e.related
                where (a.version,a.namespace)<>(b.version,b.namespace)""")==0,"edge version and scope")
        require(count("""select count(*) from (select 1 from target_field
                group by source_id,section,locator,column_index,pointer having count(distinct subject)>1)""")==0,"target subject collision")
        require(count("""select count(*) from decisions d where d.contract is not null and not exists (
          select 1 from target_field t where
          (t.source_id,t.section,t.locator,t.column_index,t.pointer)=(d.source_id,d.section,d.locator,coalesce(d.column_index,-1),coalesce(d.pointer,'')))""")==0,
          "accepted relation lacks its indexed address")
        require(count("""select count(*) from decisions d join target_field t on
           (t.source_id,t.section,t.locator,t.column_index,t.pointer)=(d.source_id,d.section,d.locator,coalesce(d.column_index,-1),coalesce(d.pointer,''))
           join competing_observation o using(subject,predicate) where d.contract is not null""")==0,"accepted relation has competing observations")
        errors=dict(c.execute("select source_id,errors_json from review_error"))
        return errors


def build(base,work,package,out):
    errors=validate_index(work)
    require(not errors,("indexed rule errors",errors))
    checkpoint.build(base,work,package,out)
    a=json.loads((package/"audit.json").read_text())
    with readonly(work) as c:
        a["passes"]={k:{"sources":n,"positions_reviewed":p} for k,n,p in c.execute(
            "select rule,count(*),sum(considered) from checkpoint group by rule")}
        a["unresolved_conflicting_keys"]=c.execute("select count(*) from competing_observation").fetchone()[0]
        a["baseline_f3_residual"]=c.execute("select count(*) from pending where source_id=1992").fetchone()[0]
        a["resolved_f3_residual"]=c.execute("select count(contract) from decisions where source_id=1992").fetchone()[0]
        a["source_pass_errors"]=errors
    receipt=package/"bulk13_archive_reconciliation.json"
    if receipt.exists():
        a["bulk13_original_archive_found"]=True
        a["bulk13_archive_reconciliation"]=json.loads(receipt.read_text())
    write_json(package/"audit.json",a)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("build","apply","verify"))
    p.add_argument("base",type=Path)
    p.add_argument("package",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--work",type=Path)
    a=p.parse_args()
    init()
    if a.action=="build":
        if not a.work:p.error("--work required")
        build(a.base,a.work,a.package,a.out)
    else:
        m=json.loads((a.package/"increment_manifest.json").read_text())
        f=a.package/"increment.jsonl.gz"
        require(m["bulk"]==BULK and m["baseline_sha256"]==BASE and sha(f)==m["delta_sha256"],"baseline and delta")
        rows=checkpoint.inc.load_delta(f)
        if a.action=="apply":
            print(checkpoint.inc.insert_increment(a.base,a.out,m,rows),flush=True)
        else:
            checkpoint.verify(a.base,a.package,a.out,m,rows)

if __name__=="__main__":
    main()
