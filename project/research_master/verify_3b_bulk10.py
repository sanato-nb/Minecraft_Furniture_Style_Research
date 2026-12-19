"""Independently verify the bulk10 address set, SQLite preservation and integrity."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from organize_3b_bulk10 import BASE_SHA, PREVIOUS, REMAINING, TOTAL, readonly, require, sha


def source_counts(conn, view):
    return {(path, section): count for path, section, count in conn.execute(
        f"SELECT path,section,count(*) FROM {view} GROUP BY path,section"
    )}


def old_schema_pages(conn):
    return set(page for page, in conn.execute(
        "SELECT pageno FROM dbstat WHERE name='sqlite_schema'"
    ))


def compare_preserved_pages(before, after, old, new):
    schema_sql = "SELECT type,name,tbl_name,rootpage,sql FROM sqlite_schema"
    schema = set(old.execute(schema_sql))
    require(schema <= set(new.execute(schema_sql)), "Missing or modified prior SQLite schema")
    size, = old.execute("PRAGMA page_size").fetchone()
    pages, = old.execute("PRAGMA page_count").fetchone()
    for connection in (old, new):
        require(connection.execute("PRAGMA page_size").fetchone() == (size,), "Page size")
        require(connection.execute("PRAGMA auto_vacuum").fetchone() == (0,), "Auto-vacuum")
        require(connection.execute("PRAGMA freelist_count").fetchone() == (0,), "Freelist")
    excluded = old_schema_pages(old)
    require(all(page > pages or page in excluded for page in old_schema_pages(new)),
            "New schema overlaps old content")
    require(all(root == 0 or root not in excluded for _, _, _, root, _ in schema),
            "Prior table or index overlaps SQLite schema")
    with before.open("rb") as baseline, after.open("rb") as result:
        for start in range(1, pages + 1, 256):
            blocks = min(256, pages - start + 1)
            a, b = baseline.read(size * blocks), result.read(size * blocks)
            if a == b:
                continue
            for offset in range(blocks):
                page = start + offset
                if page in excluded:
                    continue
                lo = offset * size
                require(a[lo:lo + size] == b[lo:lo + size], ("old page differs", page))
    return {"old_schema_objects_unchanged": len(schema),
            "old_non_schema_pages_byte_identical": pages - len(excluded),
            "old_schema_pages_excluded": len(excluded), "page_size": size}


def address_check(before, after, old, new):
    prior_status = Counter()
    stages = Counter()
    matched_sources = Counter()
    contracts = Counter()
    addresses = hashlib.sha256()
    ledger_decrements = Counter()
    for sid, path in new.execute(
        "SELECT DISTINCT t.source_id,s.path FROM org3bp_tabular t "
        "JOIN source s ON s.id=t.source_id ORDER BY t.source_id"
    ):
        pending_sql = ("SELECT section,locator,column_index,pointer,stage,{} "
                       "FROM {} WHERE source_id=?")
        prior = {}
        for section, locator, col, ptr, stage, status in old.execute(
            pending_sql.format("bulk9_status", "org3bo_pending"), (sid,)
        ):
            address = (section, locator, col, ptr)
            require(address not in prior, (sid, address))
            prior[address] = (stage, status)
        hits = set()
        for section, locator, col, contract, status in new.execute(
            "SELECT section,locator,column_index,contract,status FROM org3bp_tabular "
            "WHERE source_id=? ORDER BY section,locator,column_index", (sid,)
        ):
            address = (section, locator, col, None)
            require(address in prior and address not in hits, (sid, address))
            require(status == "BULK10_RELATION", (sid, address, status))
            hits.add(address)
            stage, earlier = prior[address]
            addresses.update((json.dumps([sid, *address], separators=(",", ":")) + "\n").encode())
            stages[stage] += 1
            prior_status[earlier] += 1
            ledger_decrements[path, section] += 1
            contracts[contract] += 1
        post_values = new.execute(
            pending_sql.format("bulk10_status", "org3bp_pending"), (sid,)
        )
        post = {(section, loc, col, ptr): (stage, status)
                for section, loc, col, ptr, stage, status in post_values}
        require(post == {k: v for k, v in prior.items() if k not in hits}, (sid, "pending delta"))
        matched_sources[sid] = len(hits)
    count = sum(stages.values())
    require(new.execute("SELECT count(*) FROM org3bp_tabular").fetchone() == (count,), count)
    return ({"distinct_new_addresses": count, "overlap_previously_identified": 0,
             "duplicates": 0, "sorted_addresses_sha256": addresses.hexdigest(),
             "by_stage": stages, "by_source_id": matched_sources, "by_contract": contracts,
             "previous_status": prior_status}, ledger_decrements)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("result", type=Path)
    parser.add_argument("prior_ledger", type=Path)
    args = parser.parse_args()
    folder = args.result.parent
    audit = json.loads((folder / "organize_3b_bulk10_audit.json").read_text())
    require(sha(args.baseline) == BASE_SHA, "Wrong baseline")
    require(sha(args.result) == audit["database_sha256"], "Wrong result digest")
    with args.prior_ledger.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    previous = {(r["path"], r["section"]): int(r["positions"]) for r in rows}
    require(len(previous) == len(rows) and sum(previous.values()) == REMAINING, "Prior ledger")
    with readonly(args.baseline) as old, readonly(args.result) as new:
        checks, deltas = address_check(args.baseline, args.result, old, new)
        require(checks["distinct_new_addresses"] == audit["new_positions"], "Count differs")
        print("Address audit passed:", checks["distinct_new_addresses"], flush=True)
        require(previous == source_counts(old, "org3bo_pending"), "Prior ledger differs from SQLite")
        after = source_counts(new, "org3bp_pending")
        require(all(previous[k] >= n for k, n in deltas.items()), "Unexpected decrement")
        require(after == dict(Counter(previous) - deltas), "Global ledger differs")
        pending = sum(after.values())
        require(TOTAL - pending == PREVIOUS + checks["distinct_new_addresses"], "Global count")
        print("Remaining ledger verified:", pending, flush=True)
        preserved = compare_preserved_pages(args.baseline, args.result, old, new)
        print(preserved, flush=True)
        require(new.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "Integrity")
        print("Whole-database integrity_check ok", flush=True)
        errors = new.execute("PRAGMA foreign_key_check")
        require(errors.fetchone() is None, "Foreign-key check")
        print("Whole-database foreign_key_check ok", flush=True)
    report = dict(checks=checks, preservation=preserved, integrity_check="ok",
                  foreign_key_violations=0, baseline_sha256=BASE_SHA,
                  baseline_ledger_sha256=sha(args.prior_ledger), baseline_groups=len(previous),
                  result_groups=len(after), result_sha256=audit["database_sha256"],
                  total=TOTAL, identified=TOTAL - pending, pending=pending)
    with (folder / "remaining_by_source.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["path", "section", "positions"])
        writer.writerows((path, section, n) for (path, section), n in
                         sorted(after.items(), key=lambda item: (-item[1], *item[0])))
    (folder / "verification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
