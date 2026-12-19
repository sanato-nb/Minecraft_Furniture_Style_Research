"""Build a private Bulk13 recovery increment or a Bulk14 checkpoint from audited matches."""
import argparse
import csv
import gzip
import json
import sqlite3
from collections import Counter
from pathlib import Path

from apply_3b_increment import TOTAL, insert_increment, readonly, require, sha
from organize_3b_bulk12 import Evidence, encoded
from prepare_3b_bulk14 import BASE12, BULK13_SOURCES, CONTRACTS


SOURCE_IDS = {"native_mod_database", "native_rule_database", "native", "retained_query",
              "capture_manifest", "projection_rule"}
SOURCE_ID_LISTS = {"native_revision_sources", "same_git_blob_sources"}
ROW_REFS = {"archived_options", "source_apply", "texture_tally", "F3_style", "F_C_texture",
            "F_companion", "F3_frame_pair", "B_element", "source_definition", "direct_png_record",
            "retained_rectangle", "historical_geometry", "retained_engine_row", "R007", "R012",
            "R011_rotation", "R014_context", "retained_state_face", "B_effective_geometry",
            "shelf_face", "shelf_state", "archived_endpoint_pair", "D_or_G_correspondence",
            "C_final", "F_frame_counterpart"}
ROW_REF_LISTS = {"first_frame_refs", "C_face", "rotated_face_projections", "rotated_models",
                 "R011_source_door_faces", "R009_state_face_projections", "historical_pixel_records",
                 "retained_source_chain"}


def verify_evidence_blobs(base, rows, previously_checked):
    """Rehash every target and referenced ledger, including matches read from prior scans."""
    source_ids = set()
    for row in rows:
        source_ids.add(row[0])
        for field, ref in row[9].items():
            if field in SOURCE_IDS:
                source_ids.add(ref)
            elif field in SOURCE_ID_LISTS:
                source_ids.update(ref)
            elif field in ROW_REFS:
                source_ids.add(ref[0])
            elif field in ROW_REF_LISTS:
                source_ids.update(item[0] for item in ref)
            else:
                require(field in {"native_key", "rules"}, ("unknown evidence reference", field))
    evidence = Evidence(base)
    try:
        for sid in sorted(source_ids):
            evidence.raw(sid)
        return {str(sid): evidence.info[sid][1] for sid in sorted(source_ids | set(map(int, previously_checked)))}
    finally:
        evidence.conn.close()


def build(work, base, destination, output, bulk):
    cache=sqlite3.connect(work/"work.sqlite")
    require(cache.execute("select sum(n),count(error) from reviewed").fetchone()==(440259,0), "review cache incomplete")
    source_scope="in" if bulk==13 else "not in"
    placeholders=",".join("?" for _ in BULK13_SOURCES)
    rows=[json.loads(line) for line, in cache.execute(
        f"select line from candidates where source_id {source_scope} ({placeholders}) "
        "order by source_id,section,locator,address", sorted(BULK13_SOURCES))]
    require(bool(rows), "no qualifying addresses")
    # A recovered subset remains attributable to the eight audited candidate sources.
    # Bulk14 reserves every remaining address from those eight, pending the original ZIP.
    prior_number=440259
    seen=set()
    if bulk==14:
        prev=json.loads((destination.parent/"bulk13"/"increment_manifest.json").read_text())
        require(sha(base)==prev["result_sha256"],"Bulk13 recovery base")
        prior_number=prev["remaining"]
        with gzip.open(destination.parent/"bulk13"/"increment.jsonl.gz","rt",encoding="utf-8") as gz:
            seen={tuple(json.loads(line)[:5]) for line in gz}
    else:
        require(sha(base)==BASE12,"Bulk12 base")
    require(seen.isdisjoint(tuple(r[:5]) for r in rows),"overlap with previous increment")
    destination.mkdir(exist_ok=True)
    delta=destination/"increment.jsonl.gz"
    with delta.open("xb") as raw, gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0,compresslevel=9) as compressed:
        for r in rows:
            compressed.write((encoded(r)+"\n").encode())
    checked=verify_evidence_blobs(base,rows,json.loads((work/"evidence_blobs.json").read_text()))
    by_contract=Counter(r[7] for r in rows)
    manifest={"bulk":bulk,"baseline_sha256":sha(base),"sqlite_version":sqlite3.sqlite_version,
              "previous_remaining":prior_number,"new":len(rows),"remaining":prior_number-len(rows),
              "identified":TOTAL-prior_number+len(rows),"total":TOTAL,"delta_sha256":sha(delta),
              "source_blobs":checked,"contracts":{r:CONTRACTS[r] for r in sorted(by_contract)},
              "status":"INDEPENDENT_RECOVERY_FROM_AUDITED_SOURCES_ORIGINAL_ARCHIVE_UNAVAILABLE" if bulk==13
                       else "BULK14_CHECKPOINT_ON_INDEPENDENTLY_RECOVERED_BULK13",
              "original_bulk13_delta_sha256":"aee1f2fdd3b0c9e7c73cad03e3ec964c280e068e2c3a67f7949300623aa4ee7d"}
    manifest["result_sha256"]=insert_increment(base,output,manifest,rows)
    manifest["result_bytes"]=output.stat().st_size
    (destination/"increment_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")

    base_db=readonly(base)
    sources={i:(path,stage) for i,path,stage in base_db.execute("select id,path,stage from source")}
    counts=Counter((r[0],r[1]) for r in rows)
    new_stages=Counter(sources[r[0]][1] for r in rows)
    old=Counter((k[0],k[1]) for k in seen)
    held=Counter()
    stage_review=Counter()
    hold_per_source={}
    for sid,count,raw,error in cache.execute("select * from reviewed order by source_id"):
        stage_review[sources[sid][1]]+=count
        if bulk==14 and sid not in BULK13_SOURCES:
            hold=json.loads(raw)
            held.update(hold)
            if hold:
                hold_per_source[sid]=hold
    if bulk==14:
        for sid,_,_,_,_ in seen:
            stage_review[sources[sid][1]]-=1
        reserved=sum(n for sid,n in cache.execute(
            f"select source_id,n from reviewed where source_id in ({placeholders})",sorted(BULK13_SOURCES))) - len(seen)
        held["Bulk13 original candidate archive unavailable; preserve residual candidate-source addresses"]+=reserved
    else:
        held["remaining after independently corroborated Bulk13 subset"]=manifest["remaining"]
    require(sum(held.values())==manifest["remaining"], "hold census")
    with (destination/"remaining_by_source.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(("source_id","path","stage","section","positions","hold_reason"))
        total=0
        for sid,sec,n in cache.execute("select source_id,section,count(*) from pending group by 1,2 order by 1,2"):
            n-=counts[sid,sec]+old[sid,sec]
            require(n>=0,(sid,sec))
            total+=n
            if n:
                reason="original_bulk13_candidate_archive_unavailable" if sid in BULK13_SOURCES else "no_correlated_evidence_for_exact_value"
                writer.writerow((sid,*sources[sid],sec,n,reason))
        require(total==manifest["remaining"],"remaining CSV")
    audit={**{k:manifest[k] for k in ("bulk","total","identified","remaining","new","status","result_sha256","baseline_sha256")},
           "reviewed_baseline_positions":sum(stage_review.values()),"new_by_stage":dict(new_stages),"reviewed_by_stage":dict(stage_review),
           "new_by_contract":dict(by_contract),"held_by_reason":dict(held),"held_by_source":hold_per_source,
           "new_by_source":[[sid,*sources[sid],sec,n] for (sid,sec),n in sorted(counts.items())],
           "original_bulk13_candidate_count":21445,"original_bulk13_zip_verified":False}
    (destination/"audit.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n")
    print("applied",bulk,manifest["new"],manifest["result_sha256"],flush=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("bulk",type=int,choices=(13,14))
    cli.add_argument("work",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("package",type=Path)
    cli.add_argument("database",type=Path)
    a=cli.parse_args()
    build(a.work,a.base,a.package,a.database,a.bulk)
