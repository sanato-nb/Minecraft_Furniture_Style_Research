"""Apply the incremental review to a copy of the verified checkpoint."""
import shutil
import sqlite3
import sys
from pathlib import Path


def apply(checkpoint, delta, output):
    checkpoint,delta,output=map(lambda p:Path(p).resolve(),(checkpoint,delta,output))
    if output.exists():
        raise FileExistsError(output)
    temporary=output.with_suffix(output.suffix+".partial")
    with temporary.open("xb") as f, checkpoint.open("rb") as source:
        shutil.copyfileobj(source,f)
    db=sqlite3.connect(temporary,uri=True)
    try:
        db.execute("attach ? as delta",(delta.as_uri()+"?immutable=1",))
        with db:
            db.execute("begin immediate")
            scope = "sid,sec,loc,col,ptr"
            count,=db.execute("select count(*) from delta.new_review").fetchone()
            expected,=db.execute("""
                select count(*) from delta.new_review n
                join address_state a using(sid,sec,loc,col,ptr)
                left join held h using(sid,sec,loc,col,ptr)
                left join member m using(sid,sec,loc,col,ptr)
                left join literal l using(sid,sec,loc,col,ptr)
                left join prior_member p using(sid,sec,loc,col,ptr)
                where a.outcome='domain_definition_unverified' and a.contract=n.contract
                  and a.field=n.field and h.sid is null and m.sid is null and l.sid is null and p.sid is null
            """).fetchone()
            if not count or expected!=count:
                raise ValueError(f"Expected {count} eligible addresses, found {expected}")
            aliased,=db.execute("""
                select count(*) from literal l join delta.decisions n
                on (l.rs,l.re,l.rl,l.rc,l.rp)=(n.sid,n.sec,n.loc,n.col,n.ptr)
            """).fetchone()
            if aliased:
                raise ValueError("A new decision would affect a pre-existing literal group")
            db.execute(f"""create table residual_3d_decision(
                sid integer,sec text,loc text,col integer,ptr text,
                rs integer,re text,rl text,rc integer,rp text,
                outcome text,field text,contract text,raw text,scope text,value text,evidence text,batch text,
                primary key({scope})) without rowid""")
            db.execute("insert into residual_3d_decision select * from delta.new_review")
            changed=db.execute(f"""update address_state as a set outcome=n.outcome
                                   from residual_3d_decision n
                                   where ({','.join('a.'+k for k in scope.split(','))})
                                        =({','.join('n.'+k for k in scope.split(','))})""").rowcount
            assert changed==count
            old_view,=db.execute("select sql from sqlite_master where name='address_representative'").fetchone()
            db.execute(old_view.replace("CREATE VIEW address_representative",
                                       "CREATE VIEW address_representative_before_residual",1))
            db.execute("drop view address_representative")
            db.execute(f"""
                create view address_representative as
                select a.sid,a.sec,a.loc,a.col,a.ptr,a.literal_sid,a.literal_sec,a.literal_loc,a.literal_col,a.literal_ptr,
                    coalesce(n.rs,a.rep_sid) rep_sid,coalesce(n.re,a.rep_sec) rep_sec,
                    coalesce(n.rl,a.rep_loc) rep_loc,coalesce(n.rc,a.rep_col) rep_col,
                    coalesce(n.rp,a.rep_ptr) rep_ptr,a.prior_gid,a.current_id,a.pass,a.cohort,a.contract,a.outcome
                from address_representative_before_residual a left join residual_3d_decision n using({scope})
            """)
            linked,=db.execute("""select count(*) from residual_3d_decision n
                join address_representative a using(sid,sec,loc,col,ptr)
                where (a.rep_sid,a.rep_sec,a.rep_loc,a.rep_col,a.rep_ptr)=(n.rs,n.re,n.rl,n.rc,n.rp)
                  and a.outcome=n.outcome""").fetchone()
            assert linked==changed,(linked,changed)
        db.close()
        temporary.rename(output)
    finally:
        db.close()
        temporary.unlink(missing_ok=True)


if __name__=="__main__":
    apply(*sys.argv[1:])
