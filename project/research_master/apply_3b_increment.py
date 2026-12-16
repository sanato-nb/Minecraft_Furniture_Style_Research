"""Apply and independently verify an append-only 3-B identification increment."""
import argparse
import csv
import gzip
import hashlib
import json
import shutil
import sqlite3
from collections import Counter
from pathlib import Path

from organize_3b_bulk12 import Evidence, encoded, readonly, require, sha
from verify_3b_bulk12 import check_pages

TOTAL = 3815547
STAGES = {13: ("org3br", "org3bs", "12"), 14: ("org3bs", "org3bt", "13")}


def inventory(conn, prefix):
    return conn.execute(
        f"select source_id,section,locator,column_index,pointer,value,bulk11_status "
        f"from {prefix}_pending")


def address(row):
    return tuple(row[:5])


def positions(conn, prefix):
    rows = {}
    for row in inventory(conn, prefix):
        k = address(row)
        require(k not in rows, ("duplicate baseline", k))
        rows[k] = tuple(row[5:])
    return rows


def load_delta(gzip_path):
    with gzip.open(gzip_path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def status_view_sql(prior, new, old_version, bulk):
    pending = f"""
    CREATE VIEW {new}_pending AS SELECT p.* FROM {prior}_pending p
    WHERE NOT EXISTS (SELECT 1 FROM {new}_tabular n WHERE (n.source_id,n.section,n.locator,n.column_index)
       =(p.source_id,p.section,p.locator,p.column_index))
      AND NOT EXISTS (SELECT 1 FROM {new}_json n WHERE (n.source_id,n.section,n.locator,n.pointer)
       =(p.source_id,p.section,p.locator,p.pointer));
    """
    return pending + f"""
    CREATE VIEW {new}_provisional AS
    SELECT p.*,coalesce(t.status,j.status,p.bulk{old_version}_status) bulk{bulk}_status,
      coalesce(t.contract,j.contract,p.bulk{old_version}_contract) bulk{bulk}_contract,
      coalesce(t.subject_key,j.subject_key,p.bulk{old_version}_subject_key) bulk{bulk}_subject_key
    FROM {prior}_provisional p
    LEFT JOIN {new}_tabular t USING(source_id,section,locator,column_index)
    LEFT JOIN {new}_json j ON (j.source_id,j.section,j.locator,j.pointer)=(p.source_id,p.section,p.locator,p.pointer);
    """


def insert_increment(base, out, manifest, rows):
    bulk = manifest["bulk"]
    prior, new, old_version = STAGES[bulk]
    require(not out.exists(), "output database already exists")
    require(sqlite3.sqlite_version == manifest["sqlite_version"], "SQLite version")
    require(sha(base) == manifest["baseline_sha256"], "baseline SHA-256")
    table_rows, json_rows = [], []
    contracts = manifest["contracts"]
    with readonly(base) as a:
        pending = positions(a, prior)
        require(len(pending) == manifest["previous_remaining"], "baseline pending count")
        evidence = Evidence(base)
        for sid, blob in manifest["source_blobs"].items():
            # Recheck the archived evidence, including the original compressed bytes.
            require(evidence.info[int(sid)][1] == blob, ("evidence source pin", sid))
            evidence.raw(int(sid))
        for line in rows:
            k = address(line)
            require(pending.pop(k, None) == tuple(line[5:7]), ("prior address or value mismatch", k))
            source, section, locator, column, pointer = k
            found = json_rows if pointer is not None else table_rows
            found.append((source, section, locator, column if pointer is None else pointer,
                          line[7], encoded(line[8]), f"BULK{bulk}_RELATION", encoded(line[9])))
        require(len(pending) == manifest["remaining"], "remaining count")
    require(len(rows) == manifest["new"] and len(rows) > 0, "increment count")
    partial = out.with_suffix(".partial.sqlite")
    require(not partial.exists(), "partial DB already exists")
    shutil.copyfile(base, partial)
    db = sqlite3.connect(partial)
    try:
        db.execute("pragma foreign_keys=on")
        db.executescript(f"""BEGIN IMMEDIATE;
          CREATE TABLE {new}_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
          CREATE TABLE {new}_tabular(
             source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,
             contract TEXT NOT NULL REFERENCES {new}_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),
             status TEXT NOT NULL CHECK(status='BULK{bulk}_RELATION'),evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),
             PRIMARY KEY(source_id,section,locator,column_index),
             FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular
          ) WITHOUT ROWID;
          CREATE TABLE {new}_json(
             source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,
             contract TEXT NOT NULL REFERENCES {new}_contract,subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),
             status TEXT NOT NULL CHECK(status='BULK{bulk}_RELATION'),evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),
             PRIMARY KEY(source_id,section,locator,pointer),
             FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json
          ) WITHOUT ROWID;
        """ + status_view_sql(prior, new, old_version, bulk))
        db.executemany(f"insert into {new}_contract values(?,?)", sorted(contracts.items()))
        for name, batch in (("tabular", table_rows), ("json", json_rows)):
            db.executemany(f"insert into {new}_{name} values(?,?,?,?,?,?,?,?)", sorted(batch))
        db.commit()
    finally:
        db.close()
    digest = sha(partial)
    if manifest.get("result_sha256"):
        require(digest == manifest["result_sha256"], "result SHA-256")
    partial.rename(out)
    return digest


def verify(base, out, manifest, rows, destination):
    prior, new, _ = STAGES[manifest["bulk"]]
    require(sha(base) == manifest["baseline_sha256"] and sha(out) == manifest["result_sha256"], "verify hashes")
    report = {"complete": False}
    def save():
        tmp = destination.with_suffix(".tmp")
        tmp.write_text(json.dumps(report, indent=2) + "\n")
        tmp.replace(destination)
    with readonly(base) as a, readonly(out) as b:
        b.execute("pragma temp_store=file")
        b.execute("pragma cache_size=-200000")
        require(b.execute("pragma integrity_check").fetchall() == [("ok",)], "full integrity_check failed")
        report["integrity_check"] = "ok"
        save()
        print("full integrity_check ok", flush=True)
        require(not b.execute("pragma foreign_key_check").fetchone(), "full foreign_key_check failed")
        report["foreign_key_violations"] = 0
        save()
        print("full foreign_key_check ok", flush=True)
        query = "select name,type,rootpage,sql from sqlite_schema"
        schema = {(n,t,r,s) for n,t,r,s in a.execute(query)}
        require(schema.issubset(set(b.execute(query))), "prior schema changed")
        report["schema_objects_preserved"] = len(schema)
        report["pages"] = check_pages(a,b,base,out)
        save()
        before = positions(a, prior)
        actual = {
            (sid,sec,loc,col,pointer): (rule,key,ref)
            for sid, sec,loc,col,pointer,rule,key,ref in b.execute(
                f"select source_id,section,locator,column_index,null,contract,subject_key,evidence_json from {new}_tabular "
                f"union all select source_id,section,locator,null,pointer,contract,subject_key,evidence_json from {new}_json")}
        tested = set()
        sources = dict(b.execute("select id,format from source"))
        record_cache = {}
        for line in rows:
            k = address(line)
            require(k not in tested and before.pop(k, None) == tuple(line[5:7]), ("duplicate or invalid address", k))
            require(actual.get(k) == (line[7],encoded(line[8]),encoded(line[9])), ("new relation mismatch", k))
            sid,section,locator,column,pointer=k
            if pointer is not None:
                value=b.execute("select scalar_json from extraction_json where (source_id,section,locator,pointer)=(?,?,?,?)",
                                (sid,section,locator,pointer)).fetchone()
                require(value==(line[5],), ("post-application JSON value",k))
            else:
                record_key=(sid,section,locator)
                if record_key not in record_cache:
                    payload,=b.execute("select payload from source_record where (source_id,section,locator)=(?,?,?)",record_key).fetchone()
                    record_cache[record_key]=json.loads(payload)
                value=record_cache[record_key][column]
                if sources[sid]=="SQLITE":
                    value=value[1]
                require(value==line[5], ("post-application table value",k))
            tested.add(k)
        require(len(actual)==len(tested)==manifest["new"], "new address total")
        after = positions(b, new)
        require(after == before and len(after)==manifest["remaining"], "remaining partition")
        universe,=b.execute("select count(*) from extraction_research_values").fetchone()
        require(universe==TOTAL and universe-len(after)==manifest["identified"], "global totals")
        with destination.with_name("remaining_by_source.csv").open(newline="", encoding="utf-8") as f:
            csv_counts={(int(r["source_id"]),r["section"]):int(r["positions"]) for r in csv.DictReader(f)}
        require(csv_counts==Counter((r[0],r[1]) for r in after), "remaining CSV counts")
        report.update(complete=True, duplicate_new=0, overlap_previous=0, remaining=len(after),
                      identified=manifest["identified"], universe=universe, remaining_csv_verified=True, database_sha256=manifest["result_sha256"],
                      before_after_values_verified=len(tested), new_relations_verified=len(tested))
        save()
        print("addresses, relations and remaining totals ok", flush=True)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("apply","verify"))
    p.add_argument("base",type=Path)
    p.add_argument("package",type=Path)
    p.add_argument("database",type=Path)
    args=p.parse_args()
    manifest=json.loads((args.package/"increment_manifest.json").read_text())
    delta=args.package/"increment.jsonl.gz"
    require(sha(delta)==manifest["delta_sha256"], "increment SHA-256")
    rows=load_delta(delta)
    if args.action=="apply":
        print(insert_increment(args.base,args.database,manifest,rows),flush=True)
    else:
        verify(args.base,args.database,manifest,rows,args.package/"verification.json")


if __name__=="__main__":
    main()
