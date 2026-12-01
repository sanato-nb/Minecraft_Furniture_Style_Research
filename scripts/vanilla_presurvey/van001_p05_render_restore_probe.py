"""Exercise render case, output, and verdict links in a disposable DBD001 SQLite archive."""

import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sqlite3
from zipfile import ZipFile

import van001_preflight as pre
from van001_archive_restore import pack, restore
from van001_p05_cpu_box_audit import TIGHT

SID, TASK, AID = "p05-probe", "synthetic-render", "attempt"
FRAMES = (0, 3, 4)
CODE = "p05-render-restore-v1"
AUDIT_SHA256 = "ca30f64f3091e926f2005eee011870156863d6c3f71abf4f95eb4a5123014850"


def setup(root, data, audit_raw):
    root.mkdir()
    pre.old.initialize(root / "fixture.sqlite")
    with closing(pre.old.open_db(root / "fixture.sqlite", "rw")) as db:
        pre.c.apply_proposal(db, (pre.DBD / "schema_proposal.sql").read_text())
        with pre.old.write_transaction(db):
            plan = pre.enc({"fixture": TIGHT, "frames": FRAMES, "audit_sha256": pre.c.sha(audit_raw)})
            ih = pre.c.sha(plan)
            pre.old.register_release(db, dict(release_key=SID, profile="vanilla", target_id="synthetic",
                                              version="0", minecraft_version="1.21.11", loader="vanilla",
                                              pin_algorithm="SHA256", pin_digest=ih, source=CODE), [])
            pre.old.create_run(db, "p05-restore", SID, "NEW", None)
            plan_id = pre.evidence(db, root, plan, "plan")
            pre.put(db, "research_scope", scope_id=SID, run_id="p05-restore", revision=1,
                    manifest_evidence_id=plan_id, plan_evidence_id=plan_id,
                    manifest_sha256=ih, plan_sha256=ih, lifecycle="DRAFT")
            pre.put(db, "research_task", scope_id=SID, task_id=TASK, task_kind=CODE, ordinal=0,
                    input_sha256=ih, tool_version=CODE, config_json=plan.decode())
            oracle_id = pre.evidence(db, root, audit_raw, "independent-audit")
            for i, record in data.items():
                case_id = record["case_id"]
                pre.put(db, "scope_unit", scope_id=SID, unit_id=f"u{i}", unit_kind="SYNTHETIC", unit_key=case_id,
                        required=1, definition_json=pre.c.canonical(record))
                pre.put(db, "render_case", scope_id=SID, case_id=case_id, unit_id=f"u{i}", analysis_task_id=TASK,
                        planned_object_kind="ASSEMBLY", planned_object_key=case_id, camera_json=pre.c.canonical(
                            {"offset": record["offset"], "clip": [3, 7]}),
                        settings_json=pre.c.canonical({"synthetic": True, "rgba": "RGBA8"}), width=384, height=384)
                pre.put(db, "validation_requirement", scope_id=SID, requirement_id=f"q{i}", unit_id=f"u{i}",
                        task_id=TASK, check_kind="STRICT_RGBA", mandatory=1, expected_json='{"rgba":0}',
                        reference_evidence_id=oracle_id)
            body = pre.enc({"scope_fingerprint": pre.c.scope_fingerprint(db, SID)})
            mid = pre.evidence(db, root, body, "manifest")
            db.execute("UPDATE research_scope SET manifest_evidence_id=?,manifest_sha256=?,lifecycle='LOCKED',"
                       "locked_at=?,approved_by=? WHERE scope_id=?", (mid, pre.c.sha(body), pre.NOW, CODE, SID))
            pre.put(db, "research_attempt", scope_id=SID, task_id=TASK, attempt_id=AID, attempt_no=1,
                    input_sha256=ih, lifecycle="RUNNING", started_at=pre.NOW, environment_json='{"synthetic":true}')


def links(db, root):
    records = pre.c.rows(db, """
        SELECT c.case_id, o.output_id, o.generation_status, v.result_id, v.status,
               v.actual_json, p.content_sha256 AS png_sha, p.locator AS png, e.locator AS review
        FROM render_case c JOIN render_output o USING(scope_id,case_id)
        JOIN validation_result v ON v.scope_id=o.scope_id AND v.render_output_id=o.output_id
        JOIN evidence_item p ON p.evidence_id=o.png_evidence_id
        JOIN evidence_item e ON e.evidence_id=v.evidence_id
        ORDER BY c.unit_id
    """)
    for row in records:
        raw = (root / row["png"]).read_bytes()
        pre.require(pre.c.sha(raw) == row["png_sha"], "PNG linkage checksum")
        pre.require(json.loads((root / row["review"]).read_bytes()) == json.loads(row["actual_json"]),
                    "Validation evidence linkage")
    pre.require(len(records) == pre.c.validate_checkpoint(db, SID, AID, pre.reader(root)), "Result/cursor mismatch")
    return records


def write_frame(root, number, record, raw):
    with closing(pre.old.open_db(root / "fixture.sqlite", "rw")) as db:
        seen = links(db, root)
        pos = len(seen)
        case = record["case_id"]
        checks = record["comparisons"]
        png_sha = pre.c.sha(raw)
        if number < pos:
            pre.require(seen[number]["case_id"] == case and seen[number]["png_sha"] == png_sha
                        and json.loads(seen[number]["actual_json"]) == checks, "Conflicting replay")
            return False
        pre.require(number == pos, "Noncontiguous resume")
        png_id = "png-" + png_sha
        name = f"evidence/{png_id}.png"
        path = root / name
        if path.exists():
            pre.require(path.read_bytes() == raw, "Conflicting PNG file")
        else:
            path.write_bytes(raw)
        with pre.old.write_transaction(db):
            if db.execute("SELECT 1 FROM evidence_item WHERE evidence_id=?", (png_id,)).fetchone() is None:
                pre.put(db, "evidence_item", evidence_id=png_id, content_sha256=png_sha, byte_count=len(raw),
                        locator=name, storage_kind="LOCAL_ARCHIVE", retention_state="VERIFIED_AVAILABLE",
                        verified_at=pre.NOW, rights_state="ALLOWED", origin_kind="DERIVED")
            eid = pre.evidence(db, root, pre.enc(checks), "frame-audit")
            ih = db.execute("SELECT input_sha256 FROM research_attempt WHERE attempt_id=?", (AID,)).fetchone()[0]
            snap = f"snapshot-{number}"
            pre.put(db, "analysis_snapshot", snapshot_id=snap, scope_id=SID, attempt_id=AID, input_sha256=ih,
                    analyzer_version=CODE, config_sha256=ih)
            pre.put(db, "research_object", snapshot_id=snap, object_id=case, object_kind="ASSEMBLY", object_key=case)
            pre.put(db, "render_output", scope_id=SID, output_id=f"o{number}", case_id=case, attempt_id=AID,
                    snapshot_id=snap, object_id=case, generation_status="GENERATED", png_evidence_id=png_id,
                    log_evidence_id=eid, environment_json='{"fixture":"archived Blender 4.0.2 / synthetic"}',
                    reason="SYNTHETIC_RESTORE_PROBE")
            status = "HOLD" if any(k["rgba"] for k in checks.values()) else "PASS"
            pre.put(db, "validation_result", scope_id=SID, result_id=f"r{number}", requirement_id=f"q{number}",
                    attempt_id=AID, render_output_id=f"o{number}", status=status, actual_json=pre.c.canonical(checks),
                    evidence_id=eid, independent_reference=1, reason="Synthetic exact RGBA")
            pre.c.append_checkpoint(db, SID, AID, number+1, eid, pre.reader(root), committed_at=pre.NOW)
        return True


def snapshot(root, transfer):
    transfer.mkdir()
    with closing(pre.old.open_db(root / "fixture.sqlite", "ro")) as db:
        count = len(links(db, root))
        with closing(sqlite3.connect(transfer / "fixture.sqlite")) as dest:
            db.backup(dest)
        manifest = pre.c.backup_manifest(db, pre.reader(root))
    for row in manifest["evidence"]:
        dest = transfer / row["locator"]
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(root / row["locator"], dest)
    (transfer / "manifest.json").write_bytes(pre.enc(dict(cursor=count, manifest=manifest,
                                                          db_sha256=pre.digest(transfer / "fixture.sqlite"))))


def trial(blender_zip, audit_file, output):
    audit_raw = audit_file.read_bytes()
    pre.require(pre.c.sha(audit_raw) == AUDIT_SHA256, "Independent audit digest")
    audit = json.loads(audit_raw)
    pre.require(sha256(blender_zip.read_bytes()).hexdigest() == TIGHT, "Only the pinned synthetic fixture is supported")
    with ZipFile(blender_zip) as z:
        pngs = [z.read(f"{i}_tight.png") for i in FRAMES]
    records = {n: dict(case_id=f"procedural-tight-{i}", offset=audit["cases"][i]["offset"],
                       comparisons=audit["cases"][i]["checks"]["blender"]) for n,i in enumerate(FRAMES)}
    work, transfer, recovered = (output / x for x in ("work", "transfer", "recovered"))
    setup(work, records, audit_raw)
    pre.require(all(write_frame(work, i, records[i], pngs[i]) for i in (0, 1)), "Initial writes")
    snapshot(work, transfer)
    zip_path = output / "snapshot.zip"
    pin = pack(transfer, zip_path)
    restored = restore(zip_path, pin, recovered)
    pre.require(restored["cursor"] == 2 and restored["checkpoints"] == 2, "Restored cursor")
    controls = []
    for kind in ("missing", "altered"):
        bad = output / kind
        with ZipFile(zip_path) as original, ZipFile(bad, "w") as variant:
            witness = next(p for p in original.namelist() if p.endswith(".png"))
            for member in original.namelist():
                if member == witness and kind == "missing":
                    continue
                variant.writestr(member, original.read(member) + (b"x" if member == witness else b""))
        rejected_destination = output / (kind + "-rejected")
        pre.reject(lambda: restore(bad, pre.digest(bad), rejected_destination))
        pre.require(not rejected_destination.exists(), "Invalid archive published")
        controls.append(kind)
    pre.reject(lambda: write_frame(recovered, 0, records[0], pngs[0] + b"x"))
    controls.append("conflicting_resume")
    pre.require(write_frame(recovered, 2, records[2], pngs[2]), "Resume")
    pre.require(not any(write_frame(recovered, i, records[i], pngs[i]) for i in records), "Duplicate write")
    with closing(pre.old.open_db(recovered / "fixture.sqlite", "ro")) as db:
        final = links(db, recovered)
        pre.require(not db.execute("PRAGMA foreign_key_check").fetchall()
                    and db.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "Final integrity")
    pre.require(len(final) == 3, "Output count")
    return {"synthetic_only": True, "restored": restored, "resumed_cursor": len(final), "replay_writes": 0,
            "rows": final, "rejected_controls": controls}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("blender_zip", "audit", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    a.output.mkdir()
    print(json.dumps(trial(a.blender_zip, a.audit, a.output), indent=2))
