"""Restore the Bulk18 residual review tables alongside the existing portable graph."""
import argparse
import csv
import gzip
import sqlite3
from pathlib import Path

from checkpoint_3b_final import leaf_need
from organize_3b_bulk12 import readonly, require
from resolve_3b_retained import PENDING, verify_base


def seed(base, index, csv_path):
    verify_base(base)
    with gzip.open(csv_path,"rt",encoding="utf-8",newline="") as f:
        residual={}
        for r in csv.DictReader(f):
            col=r["column_index"]
            key=(int(r["source_id"]),r["section"],r["locator"],int(col) if col else None,None if col else r["pointer"])
            require(key not in residual,("duplicate previous residual",key))
            extra = leaf_need(r["field"],r["pointer"],"")
            need = r["additional_evidence_needed"]
            if extra:
                require(need.endswith(extra),("prior field evidence suffix",key))
                need = need[:-len(extra)]
            residual[key]=(r["hold_reason"],r["review_details_json"],need)
    require(len(residual)==PENDING,"Bulk18 residual count")
    with sqlite3.connect(index) as c,readonly(base) as db:
        require(not c.execute("select 1 from sqlite_schema where name in ('pending','decisions')").fetchone(),
                "the index already contains review tables")
        c.execute("""create table pending(source_id integer, section text, locator text, column_index integer,
                    pointer text, field text, value, bulk11_status)""")
        c.execute("""create table decisions(source_id integer,section text,locator text,column_index integer,pointer text,
                    field text,value,bulk11_status,contract text,subject_key text,evidence text,hold text,details text,need text)""")
        seen=0
        for r in db.execute("""select source_id,section,locator,column_index,pointer,field,value,bulk11_status
                               from org3bx_pending"""):
            require(r[:5] in residual,("previous residual address",r[:5]))
            c.execute("insert into pending values(?,?,?,?,?,?,?,?)",r)
            c.execute("insert into decisions values(?,?,?,?,?,?,?,?,null,null,null,?,?,?)",(*r,*residual.pop(r[:5])))
            seen+=1
        require(seen==PENDING and not residual,"exact previous residual address partition")
        c.execute("create index decision_source on decisions(source_id,section,locator)")
        c.execute("create index pending_by_ledger on pending(source_id,section,locator)")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ("baseline","index","prior_residual"):
        cli.add_argument(arg,type=Path)
    args=cli.parse_args()
    seed(args.baseline,args.index,args.prior_residual)
