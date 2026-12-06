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
if __name__=="__main__":unittest.main()
