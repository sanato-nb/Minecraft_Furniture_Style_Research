"""Validate and optionally apply a sixth-pass checkpoint to the Fifth DB."""
import argparse
import hashlib
import json
import shutil
import sqlite3
from pathlib import Path

from review_3d_residual import canonical,readonly
from review_batch import BASE_COUNTS,BASE_RELATIONS,BASE_TOTAL

def verify(before,delta,destination=None):
    db=sqlite3.connect(readonly(before),uri=True)
    db.execute("attach ? as delta",(readonly(delta),))
    total=db.execute("select count(*) from delta.new_review").fetchone()[0]
    eligible=db.execute("""
        select count(*) from delta.new_review n
        join address_state a using(sid,sec,loc,col,ptr)
        left join held h using(sid,sec,loc,col,ptr)
        left join residual_3d_decision r using(sid,sec,loc,col,ptr)
        left join literal l using(sid,sec,loc,col,ptr)
        left join prior_member p using(sid,sec,loc,col,ptr)
        left join member m using(sid,sec,loc,col,ptr)
        where a.outcome='domain_definition_unverified' and a.contract=n.contract and a.field is n.field
          and h.sid is null and r.sid is null and (
             n.outcome='verified_existing_literal_scope' and l.sid is not null or
             n.outcome!='verified_existing_literal_scope' and l.sid is null and p.sid is null and m.sid is null)
    """).fetchone()[0]
    if not total or total!=eligible:
        raise ValueError(f"Delta eligibility mismatch: {total=} {eligible=}")
    if db.execute("""
        select count(*) from delta.decisions d
        left join delta.decisions v on (v.sid,v.sec,v.loc,v.col,v.ptr)=(d.rs,d.re,d.rl,d.rc,d.rp)
        left join address_representative base using(sid,sec,loc,col,ptr)
        where (d.outcome='verified_existing_literal_scope' and (
          base.sid is null or (d.rs,d.re,d.rl,d.rc,d.rp)!=(base.rep_sid,base.rep_sec,base.rep_loc,base.rep_col,base.rep_ptr)))
         or (d.outcome!='verified_existing_literal_scope' and
           (v.sid is null or (v.rs,v.re,v.rl,v.rc,v.rp)!=(v.sid,v.sec,v.loc,v.col,v.ptr)))
    """).fetchone()[0]:
        raise ValueError("Nonterminal representative or incorrect literal redirect")
    for sec,raw,digest in db.execute("""select n.sec,n.raw,a.raw_hash
            from delta.new_review n join address_state a using(sid,sec,loc,col,ptr)"""):
        rep=canonical(raw) if sec in {"json","jsonl"} else raw
        if hashlib.sha256(rep.encode()).digest()!=digest:
            raise ValueError("Raw value hash mismatch")
    remaining=db.execute("select count(*) from delta.remaining").fetchone()[0]
    if total+remaining!=sum(BASE_COUNTS.values()) or db.execute("""
        select count(*) from delta.queue q
        left join delta.decisions d using(sid,sec,loc,col,ptr)
        left join delta.remaining r using(sid,sec,loc,col,ptr)
        where (d.sid is null)=(r.sid is null)
    """).fetchone()[0]:
        raise ValueError("Invalid residual partition")
    if db.execute("pragma delta.integrity_check").fetchall()!=[("ok",)] or db.execute("pragma delta.foreign_key_check").fetchone():
        raise ValueError("Delta integrity failed")
    reductions=db.execute("select count(*) from delta.decisions where outcome='equivalent_proved'").fetchone()[0]
    retained=db.execute("select count(*) from delta.decisions where outcome='verified_existing_literal_scope'").fetchone()[0]
    by_stage=dict(db.execute("select stage,count(*) from delta.decisions join delta.queue using(sid,sec,loc,col,ptr) group by stage"))
    audit={"before":BASE_TOTAL,"new":total,"cumulative":BASE_TOTAL+total,"remaining":remaining,
           "population":BASE_TOTAL+sum(BASE_COUNTS.values()),"duplicate_reductions":reductions,
           "logical_relationships":BASE_RELATIONS-reductions,"retained_literal":retained,
           "held_in_new":0,"previous_confirmed_overlap":0,
           "stages":{k:{"new":by_stage.get(k,0),"remaining":v-by_stage.get(k,0)} for k,v in BASE_COUNTS.items()},
           "rules":dict(db.execute("select substr(batch,1,instr(batch||'/','/')-1),count(*) from delta.new_review group by 1")),
           "remaining_reasons":dict(db.execute("select reason,count(*) from delta.remaining group by reason")),
           "delta_integrity":"ok"}
    db.close()
    if destination:
        apply(before,delta,destination,total)
        audit["applied_representatives_verified"]=total
    return audit

def apply(before,delta,destination,total):
    if destination.exists():
        raise FileExistsError(destination)
    temp=destination.with_suffix(".partial.sqlite")
    if temp.exists():
        raise FileExistsError(temp)
    shutil.copyfile(before,temp)
    try:
        with sqlite3.connect(temp,uri=True) as db:
            db.execute("attach ? as delta",(readonly(delta),))
            db.execute("insert into residual_3d_decision select * from delta.new_review")
            n=db.execute("""update address_state as a set outcome=d.outcome from delta.decisions d
                where (a.sid,a.sec,a.loc,a.col,a.ptr)=(d.sid,d.sec,d.loc,d.col,d.ptr)""").rowcount
            matches=db.execute("""select count(*) from delta.decisions d
              join address_representative v using(sid,sec,loc,col,ptr)
              where v.outcome=d.outcome and (v.rep_sid,v.rep_sec,v.rep_loc,v.rep_col,v.rep_ptr)=(d.rs,d.re,d.rl,d.rc,d.rp)""").fetchone()[0]
            if n!=total or matches!=total:
                raise ValueError(f"Applying checkpoint did not reproduce all certified addresses: {n=} {matches=}")
        temp.rename(destination)
    finally:
        temp.unlink(missing_ok=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before",type=Path)
    p.add_argument("delta",type=Path)
    p.add_argument("--destination",type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),ensure_ascii=False,indent=2))
