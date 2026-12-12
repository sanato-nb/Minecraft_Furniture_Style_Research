"""E06 read-only acceptance on the actual published SQLite."""

from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import unittest

from init_db import ROOT, encode, load
from read_encyclopedia import Reader

DB = ROOT / "data/encyclopedia.sqlite"
SCRIPT = Path(__file__).with_name("read_encyclopedia.py")
E04 = "E04-FURNITURE-01-CATALOG-1"
E05 = "E05-FURNITURE-01-DICTIONARY-1"


class ReadAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = load(ROOT / "results/E06/preflight.json")["fixtures"]
        cls.digest = hashlib.sha256(DB.read_bytes()).hexdigest()

    @classmethod
    def tearDownClass(cls):
        if hashlib.sha256(DB.read_bytes()).hexdigest() != cls.digest:
            raise AssertionError("Published SQLite bytes changed")

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], check=False,
                              capture_output=True, encoding="utf-8")

    def source(self):
        return closing(sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True))

    def test_input_integrity_and_index(self):
        receipt = load(ROOT / "results/F01/R08/execution.json")
        self.assertEqual(self.digest, receipt["output_db_sha256"])
        run = self.cli("index")
        self.assertEqual(run.returncode, 0, run.stderr)
        index = json.loads(run.stdout)
        self.assertEqual(len(index["chapters"]), self.fixture["chapters"])
        self.assertEqual(index["global_knowledge_coverage"], "UNKNOWN")
        coverage = next(x for x in index["coverage"] if x["metric"] == "MIGRATION")
        self.assertEqual([coverage["numerator"], coverage["denominator"]],
                         self.fixture["approved_batch_migration"])
        with self.source() as sql:
            self.assertEqual(sql.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(sql.execute("PRAGMA foreign_key_check").fetchall(), [])
            expected_pages = sql.execute("SELECT page_id FROM current_page").fetchall()
            unknown = sql.execute("SELECT count(*) FROM current_field WHERE value_status='UNKNOWN'").fetchone()[0]
            self.assertEqual(unknown, receipt["after"]["UNKNOWN"])
        pages = [p["page_id"] for c in index["chapters"] for p in c["pages"]]
        self.assertCountEqual(pages, [p[0] for p in expected_pages])
        self.assertEqual(len(pages), receipt["after"]["page"])
        for chapter in index["chapters"]:
            run = self.cli("index", "--chapter", chapter["id"])
            self.assertEqual(json.loads(run.stdout)["chapters"], [chapter])
            self.assertEqual(chapter["status"], "AVAILABLE" if chapter["pages"] else "NO_PUBLISHED_PAGES")

    def test_all_current_exports_against_sql(self):
        with self.source() as sql:
            revision = sql.execute("SELECT revision_id FROM current_revision").fetchone()[0]
            for (page_id,) in sql.execute("SELECT page_id FROM current_page ORDER BY page_id"):
                with self.subTest(page=page_id):
                    self.check_page(sql, revision, page_id, ())

    def test_all_equivalent_e04_exports(self):
        with self.source() as sql:
            ids = [i for (i,) in sql.execute("SELECT page_id FROM page WHERE revision_id=?", (E04,))]
            self.assertEqual(len(ids), self.fixture["equivalent_e04_pages"])
            reader = Reader(sql, revision=E05)
            for page_id in ids:
                with self.subTest(page=page_id):
                    previous = self.check_page(sql, E04, page_id, ("--revision", E04))
                    current = reader.page(page_id)
                    self.assertFalse(previous["current"])
                    for key in ("sections", "records", "claims", "links", "cases"):
                        self.assertEqual(previous[key], json.loads(json.dumps(current[key])))

    def check_page(self, sql, revision, page_id, args):
        run = self.cli(*args, "page", page_id)
        self.assertEqual(run.returncode, 0, run.stderr)
        data = json.loads(run.stdout)
        self.assertEqual(data["revision"], revision)
        sections = dict((s["section"], (s["status"], s["reason"])) for s in data["sections"])
        self.assertEqual(sections, {key: (status, why) for key, status, why in sql.execute(
            "SELECT section_id,disposition,explanation FROM page_section WHERE revision_id=? AND page_id=?",
            (revision, page_id),
        )})
        membership = sql.execute("SELECT section_id,record_id FROM page_record WHERE revision_id=? AND page_id=?",
                                 (revision, page_id)).fetchall()
        self.assertCountEqual(membership, [(s["section"], i) for s in data["sections"] for i in s["records"]])
        self.assertEqual(set(data["records"]), {i for _, i in membership})
        for record, item in data["records"].items():
            self.assertEqual((item["template"], item["subject"], item["rights"]), sql.execute(
                "SELECT template_id,subject_ref,rights_ref FROM record WHERE revision_id=? AND record_id=?",
                (revision, record),
            ).fetchone())
            self.assertEqual(item["provenance"], json.loads(sql.execute(
                "SELECT provenance_json FROM record WHERE revision_id=? AND record_id=?", (revision, record),
            ).fetchone()[0]))
            rows = sql.execute("""
                SELECT f.field_id,f.value_status,f.value_json,f.reason,f.resume_condition,d.unit,
                       f.applicability,f.research_state,f.source_presence,f.review_state
                FROM field_slot f JOIN field_def d USING(schema_id,template_id,field_id)
                WHERE f.revision_id=? AND f.record_id=?
            """, (revision, record)).fetchall()
            self.assertEqual(set(item["fields"]), {f[0] for f in rows})
            keys = ("status", "value", "reason", "resume", "unit", "applicability", "research_state",
                    "source_presence", "review_state")
            for field, status, value, *details in rows:
                exported = item["fields"][field]
                self.assertEqual([exported[k] for k in keys],
                                 [status, json.loads(value) if value is not None else None, *details])
                claims = [x[0] for x in sql.execute("""
                    SELECT claim_id FROM field_claim WHERE revision_id=? AND record_id=? AND field_id=?
                    ORDER BY claim_id
                """, (revision, record, field))]
                self.assertEqual(exported["claims"], claims)
                self.assertTrue(set(claims) <= data["claims"].keys())
        for claim, row in data["claims"].items():
            statement, kind, evidence = sql.execute("""
                SELECT statement,historical_kind,evidence_json FROM claim_detail WHERE revision_id=? AND claim_id=?
            """, (revision, claim)).fetchone()
            self.assertEqual(row, dict(statement=statement, historical_kind=kind, evidence=json.loads(evidence)))
        ids = data["records"]
        self.assertCountEqual(data["links"], [list(r) for r in sql.execute("""
            SELECT DISTINCT kind,from_id,to_id FROM link_bidirectional WHERE revision_id=?
        """, (revision,)) if r[1] in ids or r[2] in ids])
        contexts = sql.execute("""
            SELECT case_id,subject_ref,state_ref,application_ref,model_ref,provider_ref,
                   release_ref,environment_ref,source_refs_json
            FROM case_context WHERE revision_id=? ORDER BY case_id
        """, (revision,)).fetchall()
        keys = ("case", "subject", "state", "application", "model", "provider", "release", "environment", "sources")
        self.assertEqual(data["cases"], [
            dict(zip(keys, [*row[:-1], json.loads(row[-1])])) for row in contexts
            if set(row[1:-1]).intersection(ids)
        ])
        md = self.cli(*args, "--format", "md", "page", page_id)
        self.assertEqual(md.returncode, 0, md.stderr)
        self.assertIn(data["title"], md.stdout)
        self.assertIn(revision, md.stdout)
        for section in data["sections"]:
            self.assertIn(f"## {section['section']} · {section['status']}", md.stdout)
        for record, item in data["records"].items():
            self.assertIn(f"### {record} · {item['template']}", md.stdout)
            for field, z in item["fields"].items():
                value = encode(z["value"]) if z["status"] == "KNOWN" else z["reason"]
                self.assertIn(f"`{field}` · {z['status']} · {value}", md.stdout)
                if z["status"] != "KNOWN":
                    self.assertIsNone(z["value"])
                    self.assertIn(z["reason"], md.stdout)
        return data

    def test_search_and_filters(self):
        for query, expected in self.fixture["current_queries"].items():
            run = self.cli("search", query)
            self.assertEqual(run.returncode, 0, run.stderr)
            pages = json.loads(run.stdout)["results"]
            self.assertIn(expected, {p["page_id"] for p in pages})
        run = self.cli("search", "Another Furniture", "--chapter", "01")
        self.assertEqual(json.loads(run.stdout)["results"], [])
        for query in (self.fixture["negative_query"], "%_' OR 1=1 --"):
            self.assertEqual(json.loads(self.cli("search", query).stdout)["results"], [])
        result = self.cli("--format", "md", "search", "쿠션")
        self.assertIn("catalog:mod:hc-chair", result.stdout)

    def test_invalid_inputs_do_not_fall_back(self):
        for args in (("search", " "), ("page", "missing"), ("--revision", "missing", "index"),
                     ("--scope", "missing", "index"), ("--db", str(DB / "missing"), "index")):
            run = self.cli(*args)
            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertEqual(run.stdout, "")


if __name__ == "__main__":
    unittest.main()
