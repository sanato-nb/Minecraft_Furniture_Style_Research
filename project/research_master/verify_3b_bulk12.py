"""Verify the complete SQLite database, previous pages and exact address partition."""
import argparse
import csv
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from organize_3b_bulk12 import BASE_SHA, PENDING, PREVIOUS, TOTAL, readonly, require, sha


def check_pages(left, right, before, after):
    schemas = []
    for db in (left, right):
        require(db.execute("pragma freelist_count").fetchone() == (0,), "freelist")
        require(db.execute("pragma auto_vacuum").fetchone() == (0,), "auto vacuum")
        schemas.append({p for p, in db.execute("select pageno from dbstat where name='sqlite_schema'")})
    page_size, = left.execute("pragma page_size").fetchone()
    total_pages, = left.execute("pragma page_count").fetchone()
    require(right.execute("pragma page_size").fetchone() == (page_size,), "page size")
    require(all(p > total_pages or p in schemas[0] for p in schemas[1]), "schema page moved into old data")
    require(after.stat().st_size > before.stat().st_size, "database did not append")
    checked = 0
    with before.open("rb") as baseline, after.open("rb") as result:
        start = 1
        while original := baseline.read(page_size * 4096):
            candidate = result.read(len(original))
            require(len(original) == len(candidate) and len(original) % page_size == 0, "page allocation")
            count = len(original) // page_size
            if original != candidate:
                for i in range(count):
                    p = start + i
                    span = slice(i * page_size, (i + 1) * page_size)
                    if p not in schemas[0]:
                        require(original[span] == candidate[span], ("historical page change", p))
            checked += count - sum(p in schemas[0] for p in range(start, start + count))
            start += count
    require(start == total_pages + 1 and checked == total_pages - len(schemas[0]), "page totals")
    return {"identical_existing_non_schema_pages": checked, "old_schema_tree_pages": len(schemas[0]),
            "page_size": page_size, "modified_existing_data_pages": 0}


def get_address(connection, view):
    query = (f"select source_id,section,locator,column_index,pointer from {view}")
    return connection.execute(query)


def verify(before, folder, checks):
    after = folder / "minecraft_research_master.sqlite"
    record = json.loads((folder / "organize_3b_bulk12_audit.json").read_text())
    result = folder / "verification_3b_bulk12.json"
    require(sha(before) == BASE_SHA and sha(after) == record["database_sha256"], "database checksums")
    a, b = (readonly(p) for p in (before, after))
    b.execute("pragma temp_store=file")
    b.execute("pragma cache_size=-200000")
    receipt = {"baseline_sha256": BASE_SHA, "database_sha256": record["database_sha256"],
               "complete": False, "verification_sqlite_version": sqlite3.sqlite_version}
    if result.exists():
        old = json.loads(result.read_text())
        require(old["baseline_sha256"] == receipt["baseline_sha256"] and
                old["database_sha256"] == receipt["database_sha256"], "verification checkpoint")
        receipt = old

    def save():
        temp = result.with_suffix(".tmp")
        temp.write_text(json.dumps(receipt, indent=2) + "\n")
        temp.replace(result)

    if "integrity" in checks and "integrity_check" not in receipt:
        value = b.execute("pragma integrity_check").fetchall()
        require(value == [("ok",)], ("full SQLite integrity_check", value[:10]))
        receipt["integrity_check"] = "ok"
        save()
        print("full SQLite integrity_check: ok", flush=True)
    if "foreign" in checks and "foreign_key_violations" not in receipt:
        errors = b.execute("pragma foreign_key_check").fetchmany(20)
        require(not errors, ("SQLite foreign_key_check", errors))
        receipt["foreign_key_violations"] = 0
        save()
        print("full SQLite foreign_key_check: ok", flush=True)
    if "preservation" in checks and "page_preservation" not in receipt:
        query = "select name,type,rootpage,sql from sqlite_schema order by name"
        old = {r[0]: r[1:] for r in a.execute(query)}
        new = {r[0]: r[1:] for r in b.execute(query)}
        require(all(new.get(n) == s for n, s in old.items()), "existing schema")
        receipt["page_preservation"] = check_pages(a, b, before, after)
        receipt["existing_schema_objects_preserved"] = len(old)
        receipt["existing_tables_preserved"] = sum(v[0] == "table" for v in old.values())
        save()
        print("existing schema and pages: ok", flush=True)
    if "addresses" in checks and "addresses" not in receipt:
        before_set = set(get_address(a, "org3bq_pending"))
        require(len(before_set) == PENDING, ("baseline pending set", len(before_set)))
        reviewed_total = a.execute("select count(*) from org3bq_provisional").fetchone()[0]
        require(reviewed_total == TOTAL == PREVIOUS + PENDING, ("whole population", reviewed_total))
        tab = """select source_id,section,locator,column_index,null from org3br_tabular
                 union all select source_id,section,locator,null,pointer from org3br_json"""
        insertions = list(b.execute(tab))
        keys = set(insertions)
        require(len(keys) == len(insertions) == record["new_identified"], "new address duplicates or audit mismatch")
        require(keys <= before_set, ("overlap with existing identifications", len(keys - before_set)))
        remaining = before_set - keys
        actual = set()
        for key in get_address(b, "org3br_pending"):
            require(key not in actual, ("duplicate remaining", key))
            actual.add(key)
        require(remaining == actual and len(actual) == record["remaining"], "remaining address partition")
        sources = dict(a.execute("select id,path from source"))
        rows = Counter((sources[sid], sec) for sid, sec, _, _, _ in actual)
        with (folder / "remaining_by_source.csv").open(newline="") as stream:
            report = {(r["path"], r["section"]): int(r["positions"]) for r in csv.DictReader(stream)}
        require(rows == report, "remaining CSV counts")
        receipt["addresses"] = {"population": TOTAL, "previously_identified": PREVIOUS,
                                "new_unique": len(keys), "new_duplicate": 0, "overlap_previous": 0,
                                "remaining": len(actual), "remaining_csv_verified": True}
        save()
        print("whole population, addresses and remaining CSV: ok", flush=True)
    receipt["complete"] = all(k in receipt for k in (
        "integrity_check", "foreign_key_violations", "page_preservation", "addresses"))
    save()
    print("complete:", receipt["complete"], flush=True)


if __name__ == "__main__":
    opts = argparse.ArgumentParser(description=__doc__)
    opts.add_argument("baseline", type=Path)
    opts.add_argument("output", type=Path)
    opts.add_argument("--checks", nargs="+", choices=("integrity", "foreign", "preservation", "addresses"),
                      default=("integrity", "foreign", "preservation", "addresses"))
    args = opts.parse_args()
    verify(args.baseline, args.output, args.checks)
