"""F02: fixed synthetic update exercise on a private temporary copy only."""
import copy, hashlib, json, platform, shutil, sqlite3, subprocess, tempfile
from pathlib import Path
from contextlib import closing
from init_db import ROOT, connect, encode, load
from validate import TYPES, structured_field, nested_refs, Invalid
from writer import write_scratch
from test_db import fingerprint, C, M, A, BLOB
from read_encyclopedia import Reader, markdown

CANON = ROOT / "data/encyclopedia.sqlite"
PLAN = ROOT / "results/F02/preflight.json"
TABLES = ("member_disposition","target","record","record_role","field_slot","claim_detail","field_claim","typed_link","case_context","case_asset","page","page_section","page_record","denominator","denominator_item")
def check(condition, why):
    if not condition: raise AssertionError(why)
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def gitblob(b): return hashlib.sha1(("blob "+str(len(b))+chr(0)).encode()+b).hexdigest()
def one(db, sql, args=()): return db.execute(sql,args).fetchone()
def count(db,t,r): return one(db,"SELECT count(*) FROM "+t+" WHERE revision_id=?",(r,))[0]
def historical(db, ids):
    return {r:{t:sorted(encode(list(x)) for x in db.execute("SELECT * FROM "+t+" WHERE revision_id=?",(r,))) for t in ("revision",)+TABLES} for r in ids}
def integrity(db):
    check(db.execute("PRAGMA integrity_check").fetchall()==[("ok",)],"integrity")
    check(not db.execute("PRAGMA foreign_key_check").fetchall(),"foreign keys")
def counts(db,r):
    states=dict(db.execute("SELECT value_status,count(*) FROM field_slot WHERE revision_id=? GROUP BY value_status",(r,)))
    return dict(records=count(db,"record",r),slots=count(db,"field_slot",r),known=states.get("KNOWN",0),unknown=states.get("UNKNOWN",0),na=states.get("NOT_APPLICABLE",0),links=count(db,"typed_link",r),directions=count(db,"link_bidirectional",r),pages=count(db,"page",r))
def reject(fn, kind):
    try: fn()
    except kind as exc: return type(exc).__name__+": "+str(exc)
    raise AssertionError("invalid input accepted")
def copy_table(db,t,r,parent,aid):
    cols=[x[1] for x in db.execute("PRAGMA table_info("+t+")")]
    check(cols[0]=="revision_id","copy layout "+t)
    rest=cols[1:]
    select=[("?" if x=="approval_id" else x) for x in rest]
    args=[r]+([aid] if "approval_id" in rest else [])+[parent]
    db.execute("INSERT INTO "+t+"("+",".join(cols)+") SELECT ?,"+",".join(select)+" FROM "+t+" WHERE revision_id=?",args)

def apply_fixture(db, fixture, expected_digest, generation, scratch, inject=False):
    # Never accept a canonical or caller-selected arbitrary database.
    path=Path(one(db,"PRAGMA database_list")[2]).resolve()
    check(path==scratch.resolve() and path.parent.name.startswith("f02-scratch-") and path!=CANON.resolve(),"scratch destination")
    check(hashlib.sha256(encode(fixture).encode()).hexdigest()==expected_digest,"fixture digest mismatch")
    check(fixture["kind"]=="SYNTHETIC_SCRATCH_ONLY" and generation in (1,2),"scope")
    r=fixture["revision_ids"][generation-1]; parent=fixture["parent"] if generation==1 else fixture["revision_ids"][0]
    aid=fixture["approval"]; sid=C["schema_id"]; scope=M["scope_id"]
    pin=gitblob(encode({"fixture":fixture,"generation":generation}).encode())
    old=one(db,"SELECT parent_revision,input_manifest_blob,state FROM revision WHERE revision_id=?",(r,))
    if old:
        check(old==(parent,pin,"SEALED"),"revision conflict")
        check(one(db,"SELECT revision_id FROM current_revision WHERE scope_id=?",(scope,))==(r,),"not current")
        return "IDEMPOTENT"
    check(one(db,"SELECT revision_id FROM current_revision WHERE scope_id=?",(scope,))==(parent,),"parent must be current")
    check(not db.in_transaction,"transaction boundary")
    db.execute("BEGIN IMMEDIATE")
    try:
        if generation==1:
            db.execute("INSERT INTO approval VALUES(?,?,?,?,?,?,?,?)",(aid,scope,pin,pin,"F02 temporary scratch only","none","synthetic_nonproduction",encode({"synthetic":True,"not_user_production_approval":True})))
            db.execute("INSERT INTO approval_member SELECT ?,record_id,'copied approved baseline for scratch' FROM record WHERE revision_id=?",(aid,parent))
            db.executemany("INSERT INTO approval_member VALUES(?,?,?)",[(aid,x["id"],"synthetic fixture only") for x in fixture["records"]])
        db.execute("INSERT INTO revision(revision_id,scope_id,schema_id,approval_id,parent_revision,created_at,input_manifest_blob) VALUES(?,?,?,?,?,?,?)",(r,scope,sid,aid,parent,"2026-12-07",pin))
        for t in TABLES: copy_table(db,t,r,parent,aid)
        if generation==1:
            db.execute("INSERT INTO target VALUES(?,?,?,?)",(r,fixture["anchor"],"external",encode({"synthetic":True,"fixture_digest":expected_digest})))
            for x in fixture["records"]:
                i=x["id"]
                db.execute("INSERT INTO member_disposition VALUES(?,?,?,'INCLUDED',NULL)",(r,aid,i))
                db.execute("INSERT INTO target VALUES(?,?,'record',NULL)",(r,i))
            defs={x["field_id"]:x for x in C["fields"]}
            for x in fixture["records"]:
                i,t,role=x["id"],x["template"],x["role"]
                db.execute("INSERT INTO record(revision_id,schema_id,record_id,template_id,endpoint_kind,subject_ref,rights_ref,provenance_json) VALUES(?,?,?,?,?,?,?,?)",(r,sid,i,t,role,x["subject"],"rights-report-derivatives",encode({"synthetic":True,"fixture_digest":expected_digest,"rights_row_reused_for_schema_test_only":True})))
                db.execute("INSERT INTO record_role VALUES(?,?,?,?,?)",(r,sid,i,t,role))
                fields=[f for f in defs.values() if f["template_id"]==t]
                check(set(x["known"])|set(x.get("na",[])) <= {f["field_id"] for f in fields},"fixture field keys")
                for f in fields:
                    k=f["field_id"]; known=k in x["known"]; na=k in x.get("na",[])
                    v=x["known"].get(k)
                    if known:
                        check(TYPES[f["type"]](v),"logical shape "+k)
                        if f["type"]=="structured":check(structured_field(k,v),"structured "+k)
                        refs=list(nested_refs(v))
                        if f["type"]=="ref":refs.append(v)
                        if f["type"]=="ref_list":refs.extend(v)
                        check(all(one(db,"SELECT 1 FROM target WHERE revision_id=? AND target_id=?",(r,z)) for z in refs),"fixture references")
                    status="KNOWN" if known else "NOT_APPLICABLE" if na else "UNKNOWN"
                    db.execute("INSERT INTO field_slot VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",(r,sid,i,t,k,"APPLICABLE" if known else "NOT_APPLICABLE" if na else "UNDETERMINED","RESEARCHED" if known or na else "NOT_RESEARCHED",status,encode(v) if known else None,None if known else "synthetic N/A" if na else "not supplied by synthetic fixture",None if known or na else "fixture extension required","PRESENT" if known else "NOT_RELEVANT" if na else "NOT_INSPECTED","NOT_REVIEWED"))
            db.execute("INSERT INTO claim_detail VALUES(?,?,?,?,?)",(r,fixture["claim"],"Synthetic test assertion only","SOURCE",encode([{"source":fixture["anchor"],"location":"preflight.json","synthetic":True}])))
            for x in fixture["records"]:
                if x["template"]!="claim":
                    db.executemany("INSERT INTO field_claim VALUES(?,?,?,?)",[(r,x["id"],k,fixture["claim"]) for k in list(x["known"])+x.get("na",[])])
            for k,u,v,uk,vk,_ in fixture["links"]:
                db.execute("INSERT INTO typed_link(revision_id,schema_id,kind,from_id,to_id,from_kind,to_kind) VALUES(?,?,?,?,?,?,?)",(r,sid,k,u,v,uk,vk))
            page=fixture["page"]
            db.execute("INSERT INTO page VALUES(?,?,?,?,?,?)",(r,sid,page,"method","F02 SYNTHETIC scratch method","F02-method"))
            for (sec,) in db.execute("SELECT section_id FROM section_def WHERE schema_id=? AND page_kind='method'",(sid,)).fetchall():
                members={"principle":["F02-method"],"steps":["F02-method"],"evidence":["F02-claim"],"applications":["F02-application","F02-variant"]}.get(sec,[])
                db.execute("INSERT INTO page_section VALUES(?,?,?,?,?,?,?)",(r,page,sid,"method",sec,"BOUNDED" if members else "UNKNOWN","Synthetic fixture; never production"))
                db.executemany("INSERT INTO page_record VALUES(?,?,?,?,?)",[(r,page,sec,i,n) for n,i in enumerate(members)])
            # Preserve actual approved denominator; separate fixture-inclusive metric.
            db.execute("INSERT INTO denominator VALUES(?,?,?)",(r,"F02_SCRATCH","synthetic fixture inclusive; not production"))
            db.execute("INSERT INTO denominator_item SELECT ?, 'F02_SCRATCH',record_id,'INCLUDED',1,1,NULL FROM record WHERE revision_id=?",(r,r))
        else:
            db.execute("UPDATE field_slot SET value_json=? WHERE revision_id=? AND record_id='offset' AND field_id='method.title'",(encode(fixture["revised_title"]),r))
            db.execute("DELETE FROM field_claim WHERE revision_id=? AND record_id='offset' AND field_id='method.title'",(r,))
            db.execute("INSERT INTO field_claim VALUES(?,?,?,?)",(r,"offset","method.title",fixture["claim"]))
            db.execute("UPDATE record SET provenance_json=? WHERE revision_id=? AND record_id='offset'",(encode({"synthetic_revision":True,"original_preserved_in":parent}),r))
        if inject: raise RuntimeError("F02 injected after rows, before seal/publication")
        for k,_,_,_,_,_ in fixture["links"]:
            card=one(db,"SELECT cardinality FROM link_rule WHERE schema_id=? AND kind=?",(sid,k))[0]
            if card in ("N:1","1:N"):
                col="from_id" if card=="N:1" else "to_id"
                check(not db.execute("SELECT "+col+" FROM typed_link WHERE revision_id=? AND kind=? GROUP BY "+col+" HAVING count(*)>1",(r,k)).fetchall(),"cardinality")
        db.execute("UPDATE revision SET state='SEALED' WHERE revision_id=?",(r,))
        integrity(db)
        seq=one(db,"SELECT coalesce(max(sequence),0)+1 FROM publication WHERE scope_id=?",(scope,))[0]
        db.execute("INSERT INTO publication VALUES(?,?,?,?,?)",(scope,seq,r,"2026-12-07",encode({"synthetic":True,"scratch_only":True})))
        db.commit()
    except BaseException:
        db.rollback()
        raise
    return "WRITTEN"

def main():
    f=load(PLAN)
    expected=hashlib.sha256(encode(f).encode()).hexdigest()
    root=ROOT.parents[2]
    rel=PLAN.relative_to(root).as_posix()
    pinned=subprocess.check_output(["git","show","HEAD:"+rel],cwd=root)
    check(pinned==PLAN.read_bytes(),"working fixture differs from committed bytes")
    before=digest(CANON)
    check(before==f["db_sha256"] and gitblob(CANON.read_bytes())==f["db_blob"],"canonical pin")
    results={}
    def receipt(k,**data):
        results[k]={"status":"PASS",**data}
        print("F02_CASE "+encode({"id":k,**results[k]}),flush=True)
    with tempfile.TemporaryDirectory(prefix="f02-scratch-") as td:
        scratch=Path(td)/"copy.sqlite";shutil.copyfile(CANON,scratch)
        with closing(connect(scratch)) as db:
            ids=[x[0] for x in db.execute("SELECT revision_id FROM revision ORDER BY revision_id")]
            original=historical(db,ids); fp0=fingerprint(db); parent=f["parent"]; r1,r2=f["revision_ids"];scope=M["scope_id"]
            integrity(db)
            check(counts(db,parent)==dict(records=162,slots=1664,known=1070,unknown=594,na=0,links=88,directions=176,pages=15),"baseline counts")
            check(len(ids)==3 and one(db,"SELECT revision_id FROM current_revision")==(parent,),"baseline lineage")
            original_page=Reader(db).page("pilot:mod:af-chair")
            receipt("T01_baseline",counts=counts(db,parent),historical_revisions=ids)
            run=lambda n,**kw:apply_fixture(db,f,expected,n,scratch,**kw)
            err=reject(lambda:run(1,inject=True),RuntimeError)
            check("F02 injected" in err and fingerprint(db)==fp0,"atomic rollback first")
            check(run(1)=="WRITTEN","registration")
            exp={k:v for k,v in f["expected"].items() if k not in ("coverage","real_migration")}
            check(counts(db,r1)==exp,"registration counts "+str(counts(db,r1)))
            receipt("T02_registration",counts=counts(db,r1))
            fp1=fingerprint(db)
            check(run(1)=="IDEMPOTENT" and fingerprint(db)==fp1,"duplicate registration")
            receipt("T03_idempotence",fingerprint=fp1)
            first=historical(db,[r1]);err2=reject(lambda:run(2,inject=True),RuntimeError)
            check("F02 injected" in err2 and fingerprint(db)==fp1,"atomic rollback revision")
            check(run(2)=="WRITTEN","revision")
            fp2=fingerprint(db)
            check(run(2)=="IDEMPOTENT" and fingerprint(db)==fp2,"revision idempotence")
            check(historical(db,ids)==original and historical(db,[r1])==first,"historic mutation")
            title=lambda r:json.loads(one(db,"SELECT value_json FROM field_slot WHERE revision_id=? AND record_id='offset' AND field_id='method.title'",(r,))[0])
            check(title(parent)==title(r1)==f["original_title"] and title(r2)==f["revised_title"],"revision title")
            receipt("T04_revision_history",preserved=len(ids)+1,old=title(r1),new=title(r2))
            graph=set(db.execute("SELECT kind,from_id,to_id FROM link_bidirectional WHERE revision_id=?",(r2,)))
            check(all((k,u,v) in graph and (inv,v,u) in graph for k,u,v,_,_,inv in f["links"]),"inverse links")
            check(counts(db,r2)==exp,"revision counts")
            receipt("T05_new_method_variant_links",new_links=3,directed=len(graph),new_method="F02-method",new_variant="F02-variant")
            z=db.execute("SELECT field_id,value_status,value_json,applicability,reason,resume_condition FROM field_slot WHERE revision_id=? AND record_id='F02-method'",(r2,)).fetchall()
            z={x[0]:x[1:] for x in z}
            check(z["method.alternative_refs"][:3]==("NOT_APPLICABLE",None,"NOT_APPLICABLE") and z["method.alternative_refs"][3],"N/A")
            check(z["method.category_refs"][:3]==("UNKNOWN",None,"UNDETERMINED") and z["method.category_refs"][4],"unknown")
            check(one(db,"SELECT value_json FROM field_slot WHERE revision_id=? AND record_id='F02-application' AND field_id='method.application_parameters'",(r2,))[0]=='{"delta":[0,0,0],"unit":"model_unit"}',"known zero")
            receipt("T06_states",known=exp["known"],unknown=exp["unknown"],not_applicable=exp["na"],unknown_sql_null=True,na_sql_null=True)
            cov=lambda metric:one(db,"SELECT numerator,denominator,ratio FROM coverage WHERE revision_id=? AND metric_id=?",(r2,metric))
            check(list(cov("MIGRATION"))==f["expected"]["real_migration"] and list(cov("F02_SCRATCH"))==f["expected"]["coverage"],"denominators")
            receipt("T07_denominators",approved=cov("MIGRATION"),scratch=cov("F02_SCRATCH"))
            receipt("T08_atomic_failure",injections=[err,err2],unchanged_fingerprints=[fp0,fp1])
            bad=copy.deepcopy(f);bad["records"][1]["known"]["method.title"]="tampered"
            reasons=[reject(lambda:apply_fixture(db,bad,expected,2,scratch),AssertionError)]
            m=copy.deepcopy(M);m["records"][0]["record_id"]="F02-unauthorized"
            reasons.append(reject(lambda:write_scratch(db,C,m,A,BLOB),Invalid))
            def illegal(sql,args=()):
                with db:db.execute(sql,args)
            reasons.append(reject(lambda:illegal("INSERT INTO typed_link SELECT * FROM typed_link WHERE revision_id=? LIMIT 1",(r2,)),sqlite3.IntegrityError))
            reasons.append(reject(lambda:illegal("UPDATE field_slot SET value_json='null' WHERE revision_id=? AND record_id='offset' AND field_id='method.title'",(r2,)),sqlite3.IntegrityError))
            reasons.append(reject(lambda:illegal("INSERT INTO approval_member VALUES(?,?,?)",(f["approval"],"unauthorized","tampered")),sqlite3.IntegrityError))
            # Test malformed data in an actual draft, not only sealed guards.
            db.execute("BEGIN IMMEDIATE")
            try:
                draft="F02-NEGATIVE-DRAFT"; pin="0"*40
                db.execute("INSERT INTO revision(revision_id,scope_id,schema_id,approval_id,parent_revision,created_at,input_manifest_blob) VALUES(?,?,?,?,?,?,?)",(draft,scope,C["schema_id"],f["approval"],r2,"2026-12-07",pin))
                for t in TABLES:copy_table(db,t,draft,r2,f["approval"])
                for sql in (
                  "UPDATE field_slot SET value_json='null' WHERE revision_id=? AND record_id='offset' AND field_id='method.title'",
                  "UPDATE field_slot SET value_json='[1,2]' WHERE revision_id=? AND record_id='s01-e0' AND field_id='geometry.local_size'",
                  "UPDATE field_slot SET value_json='\"missing-target\"' WHERE revision_id=? AND record_id='F02-application' AND field_id='method.application_method_ref'"
                ):
                    if "missing-target" in sql:
                        db.execute(sql,(draft,))
                        reasons.append(reject(lambda:db.execute("UPDATE revision SET state='SEALED' WHERE revision_id=?",(draft,)),sqlite3.IntegrityError))
                    else:reasons.append(reject(lambda:db.execute(sql,(draft,)),sqlite3.IntegrityError))
            finally:db.rollback()
            check(fingerprint(db)==fp2,"negative tests changed state")
            receipt("T09_invalid_tamper",rejected=len(reasons),reasons=reasons)
            backup=Path(td)/"backup.sqlite";restored=Path(td)/"restored.sqlite"
            with closing(connect(backup)) as dst:db.backup(dst)
            shutil.copyfile(backup,restored)
            with closing(connect(restored)) as recovered:
                integrity(recovered)
                check(fingerprint(recovered)==fp2 and Reader(recovered).page(f["page"])==Reader(db).page(f["page"]),"restore equality")
                receipt("T10_backup_restore",backup_sha256=digest(backup),restored_sha256=digest(restored),fingerprint=fp2,integrity="ok",foreign_key_violations=0)
            read=Reader(db);page=read.page(f["page"])
            check(len(read.pages)==16 and read.context()["global_knowledge_coverage"]=="UNKNOWN","reader index")
            check(f["page"] in {p["page_id"] for p in read.search("F02 SYNTHETIC")["results"]},"new search")
            check(not read.search("__F02_NO_MATCH_528271__")["results"],"negative search")
            check("F02-method" in page["records"] and "F02-claim" in page["claims"],"new page evidence")
            check("NOT_APPLICABLE" in markdown(page) and "F02 SYNTHETIC" in markdown(page),"markdown")
            check(json.loads(json.dumps(page))["revision"]==r2,"json export")
            check(Reader(db,revision=parent).page("pilot:mod:af-chair")["records"]==original_page["records"],"historical reader")
            receipt("T11_reader_export",current_pages=len(read.pages),historical_pages=len(Reader(db,revision=parent).pages),json=True,markdown=True)
            integrity(db)
    check(digest(CANON)==before,"canonical bytes changed")
    check(set(results)==set(f["tests"]),"test set")
    print("F02_RESULT "+encode({"unit_id":"F02","tests":results,"canonical_sha256":before,"canonical_unchanged":True,"fixture_sha256":expected,"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"scope":f["limits"]}),flush=True)
if __name__=="__main__":main()
