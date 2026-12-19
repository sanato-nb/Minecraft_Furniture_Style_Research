"""E02 executable acceptance and regression tests; all data stays in temp dirs."""
import copy, hashlib, json, sqlite3, tempfile, unittest, subprocess
from pathlib import Path
from init_db import ROOT,load,initialize,connect,encode
from validate import validate_package, Invalid, TYPES, obligation, structured_field
from writer import write_scratch
from query import subject,links,search
C=load(ROOT/"results/E01/field_mapping.json")
M=load(ROOT/"results/D05/approved_set_FURNITURE-01.json")
A=load(ROOT/"results/D05/approval.json")
BLOB="33539fa2f14357aae2f8fb5a0985e3a7258d4589"
def fingerprint(db):
    rows={}
    for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        rows[t]=sorted(encode(list(x)) for x in db.execute('SELECT * FROM "'+t+'"'))
    return hashlib.sha256(encode(rows).encode()).hexdigest()
class DatabaseTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"scratch.sqlite";self.db=initialize(self.path)
    def tearDown(self):self.db.close();self.tmp.cleanup()
    def write(self,**kw):return write_scratch(self.db,C,M,A,BLOB,**kw)
    def test_T01_empty_schema(self):
        self.assertEqual(self.db.execute("SELECT count(*) FROM field_def").fetchone()[0],342)
        self.assertEqual(self.db.execute("SELECT count(*) FROM template_def").fetchone()[0],36)
        self.assertEqual(self.db.execute("SELECT count(*) FROM record").fetchone()[0],0)
        self.assertTrue(TYPES["integer"](0));self.assertFalse(TYPES["integer"](False));self.assertTrue(TYPES["boolean"](False));self.assertTrue(TYPES["ref_list"]([]))
        self.assertRaises(FileExistsError,initialize,self.path)
    def test_T02_invalid_package(self):
        for change in ("unapproved","dangling","enum","vector","claim","nested"):
            m=copy.deepcopy(M)
            if change=="unapproved":m["records"][0]["record_id"]="not-approved"
            elif change=="dangling":m["links"][0]["to"]="missing"
            elif change=="enum":next(f for r in m["records"] for f in r["field_entries"] if f["field_id"]=="assembly.association_status")["value"]="BOGUS"
            elif change=="vector":next(f for r in m["records"] for f in r["field_entries"] if f["field_id"]=="geometry.local_size" and f["value_status"]=="KNOWN")["value"]=[0,0]
            elif change=="claim":next(f for r in m["records"] for f in r["field_entries"] if f["field_id"]=="geometry.local_size" and f["value_status"]=="KNOWN")["claim_refs"]=[]
            else:next(f for r in m["records"] for f in r["field_entries"] if f["field_id"]=="method.steps")["value"]=[{"step_id":"bad"}]
            with self.subTest(change=change),self.assertRaises((Invalid,KeyError)):validate_package(C,m,A)
            with self.assertRaises(Invalid):write_scratch(self.db,C,m,A,BLOB)
        self.assertEqual(self.db.execute("SELECT count(*) FROM record").fetchone()[0],0)
    def test_T03_sql_guards(self):
        self.write()
        for sql,args in [("UPDATE field_slot SET value_json='0' WHERE revision_id=?",("E02-SCRATCH-1",)),("DELETE FROM claim_detail WHERE revision_id=?",("E02-SCRATCH-1",)),("UPDATE schema_catalog SET state='DRAFT'",()),("INSERT INTO approval_member VALUES(?,?,?)",(A["id"],"bad","extra"))]:
            before=fingerprint(self.db)
            with self.assertRaises(sqlite3.IntegrityError):
                with self.db:self.db.execute(sql,args)
            self.assertEqual(fingerprint(self.db),before)
    def test_T04_links(self):
        self.write()
        self.assertEqual(self.db.execute("SELECT count(*) FROM typed_link").fetchone()[0],88)
        self.assertEqual(self.db.execute("SELECT count(*) FROM link_bidirectional").fetchone()[0],176)
        self.assertTrue(any(x[0]=="method_applications" for x in links(self.db,"E02-SCRATCH-1","offset")))
    def test_T05_revision(self):
        self.write(publish=True);self.write(revision_id="E02-SCRATCH-2",publish=True)
        self.assertEqual(self.db.execute("SELECT revision_id FROM current_revision").fetchone()[0],"E02-SCRATCH-2")
        self.assertEqual(self.db.execute("SELECT count(*) FROM revision WHERE state='SEALED'").fetchone()[0],2)
        self.assertEqual(self.db.execute("SELECT count(*) FROM record").fetchone()[0],324)
    def test_T06_backup_restore_idempotent(self):
        self.write();before=fingerprint(self.db);self.assertTrue(self.write()["idempotent"]);self.assertEqual(fingerprint(self.db),before)
        with self.assertRaises(sqlite3.IntegrityError):
            with self.db:
                self.db.execute("INSERT INTO scope VALUES('rollback-test','temp')")
                self.db.execute("INSERT INTO scope VALUES('rollback-test','duplicate')")
        self.assertEqual(fingerprint(self.db),before)
        backup=connect(Path(self.tmp.name)/"backup.sqlite");self.db.backup(backup);backup.close()
        restored=connect(Path(self.tmp.name)/"restore.sqlite");src=connect(Path(self.tmp.name)/"backup.sqlite");src.backup(restored);src.close()
        self.assertEqual(fingerprint(restored),before);self.assertEqual(restored.execute("PRAGMA integrity_check").fetchall(),[("ok",)]);self.assertEqual(restored.execute("PRAGMA foreign_key_check").fetchall(),[]);restored.close()
    def test_T07_search_denominator(self):
        self.write();self.assertEqual(search(self.db,"의자"),[])
        self.assertEqual(self.db.execute("SELECT numerator,denominator,ratio FROM coverage").fetchone(),(0,162,0.0))
        with self.assertRaises(Invalid):self.write(revision_id="partial",selected={"v02"})
        self.write(revision_id="partial-ok",selected={"rights-report-derivatives"})
        self.assertEqual(self.db.execute("SELECT count(*) FROM record WHERE revision_id='partial-ok'").fetchone()[0],1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM member_disposition WHERE revision_id='partial-ok' AND status='NOT_ATTEMPTED'").fetchone()[0],161)
        self.write(revision_id="published",publish=True);self.assertTrue(search(self.db,"의자"))
        self.assertTrue(subject(self.db,"published","af-chair"))
    def test_T08_roundtrip(self):
        r=self.write()
        expected={(x["record_id"],f["field_id"]):(f["value_status"],encode(f["value"]) if f["value_status"]=="KNOWN" else None,f["reason"],f["resume_condition"],f["review_state"]) for x in M["records"] for f in x["field_entries"]}
        actual={(a,b):(c,d,e,f,g) for a,b,c,d,e,f,g in self.db.execute("SELECT record_id,field_id,value_status,value_json,reason,resume_condition,review_state FROM field_slot")}
        self.assertEqual(expected,actual);self.assertEqual(len(actual),1664)
        self.assertEqual(r["counts"],{"KNOWN":1070,"UNKNOWN":594})
        self.assertEqual(self.db.execute("SELECT count(*) FROM record").fetchone()[0],162)
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(),[])
        print("E02_ROUNDTRIP",encode({"records":162,"slots":1664,"links":88,"counts":r["counts"],"required_gaps":r["required_gaps"],"fingerprint":fingerprint(self.db)}),flush=True)
    def test_T09_roles(self):
        self.assertEqual(self.db.execute("SELECT count(DISTINCT endpoint_kind) FROM link_endpoint WHERE endpoint_kind NOT IN(SELECT endpoint_kind FROM template_endpoint)").fetchone()[0],0)
        self.write();self.assertEqual(self.db.execute("SELECT endpoint_kind FROM record_role WHERE record_id='offset'").fetchone()[0],"method")
        self.assertEqual(self.db.execute("SELECT count(*) FROM template_endpoint WHERE template_id='knowledge' AND endpoint_kind='method-category'").fetchone()[0],1)
    def test_T10_approval_and_structured(self):
        raw=(ROOT/"results/D05/approved_set_FURNITURE-01.json").read_bytes()
        self.assertEqual(hashlib.sha1(("blob "+str(len(raw))+chr(0)).encode()+raw).hexdigest(),BLOB)
        m=copy.deepcopy(M)
        f=next(f for r in m["records"] for f in r["field_entries"] if f["field_id"]=="geometry.local_size" and f["value_status"]=="KNOWN")
        f["value"]=[1,2,3]
        with self.assertRaises(Invalid):write_scratch(self.db,C,m,A,BLOB)
        self.assertFalse(structured_field("geometry.unit_scale",{"model_units_per_block":0}))
        with self.assertRaises(Invalid):structured_field("render.render_settings",{})
        for rule in {f["rule"] for f in C["fields"]}:obligation(rule,{})
        with self.assertRaises(Invalid):obligation("unimplemented",{})
    def test_T11_direct_sql_draft_guards_and_page(self):
        self.write()
        old="E02-SCRATCH-1"; new="draft-fixture"; sid=C["schema_id"]
        with self.db:
            self.db.execute("INSERT INTO revision(revision_id,scope_id,schema_id,approval_id,parent_revision,created_at,input_manifest_blob) VALUES(?,?,?,?,?,?,?)",(new,M["scope_id"],sid,A["id"],old,"2026-12-06",BLOB))
            for tab in ("member_disposition","target","record","record_role","field_slot","claim_detail","field_claim","typed_link","case_context","case_asset","denominator","denominator_item"):
                columns=[x[1] for x in self.db.execute("PRAGMA table_info("+tab+")")]
                self.assertEqual(columns[0],"revision_id")
                rest=",".join(columns[1:])
                self.db.execute("INSERT INTO "+tab+" SELECT ?,"+rest+" FROM "+tab+" WHERE revision_id=?",(new,old))
        def rejects(sql,args):
            self.db.execute("SAVEPOINT neg")
            try:
                with self.assertRaises(sqlite3.IntegrityError):self.db.execute(sql,args)
            finally:
                self.db.execute("ROLLBACK TO neg");self.db.execute("RELEASE neg")
        rejects("INSERT INTO typed_link(revision_id,schema_id,kind,from_id,to_id,from_kind,to_kind) SELECT revision_id,schema_id,kind,from_id,to_id,from_kind,to_kind FROM typed_link WHERE revision_id=? LIMIT 1",(new,))
        rejects("INSERT INTO record_role VALUES(?,?,?,?,?)",(new,sid,"offset","method","vanilla"))
        rejects("UPDATE field_slot SET value_json='[1,2]' WHERE revision_id=? AND record_id='s01-e0' AND field_id='geometry.local_size'",(new,))
        rejects("INSERT INTO target VALUES(?,?,?,?)",("no-such-revision","missing","record",None))
        # Check each seal gate independently against a previously valid draft.
        for sql in (
            "DELETE FROM field_slot WHERE revision_id=? AND record_id='s01-e0' AND field_id='geometry.raw_from'",
            "UPDATE field_slot SET value_json='\"wrong\"' WHERE revision_id=? AND record_id='s01-e0' AND field_id='geometry.element_id'",
            "DELETE FROM field_claim WHERE revision_id=? AND record_id='s01-e0' AND field_id='geometry.local_size'",
            "UPDATE field_slot SET value_json='\"UNKNOWN\"' WHERE revision_id=? AND record_id='rights-report-derivatives' AND field_id='evidence.rights_status'"
        ):
            self.db.execute("SAVEPOINT neg")
            try:
                self.db.execute(sql,(new,))
                with self.assertRaises(sqlite3.IntegrityError):self.db.execute("UPDATE revision SET state='SEALED' WHERE revision_id=?",(new,))
            finally:
                self.db.execute("ROLLBACK TO neg");self.db.execute("RELEASE neg")
        # Explicit alternate endpoint role, not a duplicate record.
        self.db.execute("INSERT INTO record_role VALUES(?,?,?,?,?)",(new,sid,"offset","method","method-record"))
        self.db.execute("INSERT INTO page VALUES(?,?,?,?,?,?)",(new,sid,"fixture-page","vanilla","scratch page fixture","v02"))
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute("UPDATE revision SET state='SEALED' WHERE revision_id=?",(new,))
        for (sec,) in self.db.execute("SELECT section_id FROM section_def WHERE schema_id=? AND page_kind='vanilla'",(sid,)).fetchall():
            self.db.execute("INSERT INTO page_section VALUES(?,?,?,?,?,?,?)",(new,"fixture-page",sid,"vanilla",sec,"BOUNDED","synthetic section fixture only"))
        self.db.execute("INSERT INTO page_record VALUES(?,?,?,?,?)",(new,"fixture-page","identity","v02",0))
        self.db.execute("UPDATE revision SET state='SEALED' WHERE revision_id=?",(new,))
        self.db.execute("INSERT INTO publication VALUES(?,?,?,?,?)",(M["scope_id"],1,new,"2026-12-06",'{"scratch_only":true}'))
        self.db.commit()
        self.assertEqual(self.db.execute("SELECT page_id FROM current_page").fetchall(),[("fixture-page",)])
        self.assertEqual(self.db.execute("SELECT count(*) FROM record_role WHERE revision_id=? AND record_id='offset'",(new,)).fetchone()[0],2)
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(),[])
    def test_T12_logical_type_shapes(self):
        # Shape tests are synthetic, not semantic verification of new research.
        valid={"id":"id","ref":"id","text":"text","enum":"a","enum_open":"a","safe_ref":"a/b.json","datetime":"2026-12-06T00:00:00Z","integer":0,"number":0.5,"boolean":False,"digest_ref":{"algorithm":"sha256","digest":"0"*64,"kind":"fixture"},"structured":{"x":0},"vector2":[0,0],"vector3":[0,0,0],"rect2":[0,0,0,0],"vector3_list":[[0,0,0]],"box_list":[{"min":[0,0,0],"max":[0,0,0],"frame":"f","context":"c"}],"axis_list":["x","z"],"ref_list":[],"text_list":[],"ordered_steps":[{"step_id":"1","action":"a","input_refs":[],"expected_output":"b","conditions":[],"check_refs":[]}],"condition_list":[{"condition":"a","scope":"s","claim_refs":[],"status":"BOUNDED","reason":"fixture"}],"parameter_list":[{"parameter_id":"p","type":"number","unit":"u","value_or_range":0,"basis_refs":[],"status":"KNOWN","scope":"s"}],"metric_list":[{"metric_id":"m","value":0,"unit":"u","definition":"d","subject_ref":"s","context_ref":"c","claim_refs":[],"status":"KNOWN"}],"typed_value":{"type":"number","value":0,"unit":"u","scope":"s","basis_refs":[],"status":"KNOWN"}}
        self.assertEqual(set(valid),set(TYPES))
        for k,x in valid.items():
            with self.subTest(kind=k):self.assertTrue(TYPES[k](x));self.assertFalse(TYPES[k](None))
        self.assertFalse(TYPES["number"](float("nan")))
        self.assertFalse(TYPES["safe_ref"]("../private"))
        self.assertFalse(TYPES["digest_ref"]({"algorithm":"sha256","digest":"bad","kind":"fixture"}))
        self.assertFalse(TYPES["axis_list"](["x","x"]))
if __name__=="__main__":unittest.main()
