"""Exercise interrupted publication and recovery on the existing synthetic SQLite fixture."""
import argparse
from contextlib import closing
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import van001_archive_restore as archive
import van001_preflight as pre


def killed():
    signal.raise_signal(signal.SIGKILL)


def child(root, stage, pin):
    dbfile = root / "db/fixture.sqlite"
    if stage in ("before_commit", "after_commit", "replay"):
        with closing(pre.old.open_db(dbfile, "rw")) as db:
            if stage == "before_commit":
                real_evidence = pre.evidence

                def stop_after_file(*args):
                    real_evidence(*args)
                    killed()

                with patch.object(pre, "evidence", stop_after_file):
                    pre.write_one(db, root / "db", 1, pre.EXPECTED[1])
            else:
                i = 1 if stage == "after_commit" else 0
                expected = stage == "after_commit"
                pre.require(pre.write_one(db, root / "db", i, pre.EXPECTED[i]) is expected, "retry result")
                killed()
    if stage == "pack_write":
        real_write = archive.ZipFile.writestr

        def stop_mid_zip(z, *args, **kwargs):
            real_write(z, *args, **kwargs)
            killed()

        with patch.object(archive.ZipFile, "writestr", stop_mid_zip):
            archive.pack(root / "snapshot", root / "crashed.zip")
    if stage == "pack_publish":
        real_audit = archive.audit

        def stop_after_audit(path, expected):
            real_audit(path, expected)
            killed()

        with patch.object(archive, "audit", stop_after_audit):
            archive.pack(root / "snapshot", root / "crashed.zip")
    if stage == "restore":
        real_copy = shutil.copyfileobj

        def stop_after_extract(source, out):
            real_copy(source, out)
            killed()

        with patch.object(shutil, "copyfileobj", stop_after_extract):
            archive.restore(root / "baseline.zip", pin, root / "crashed-restore")
    if stage == "restore_publish":
        with patch.object(Path, "rename", lambda *_: killed()):
            archive.restore(root / "baseline.zip", pin, root / "abandoned-reservation")
    raise AssertionError("crash point not reached")


def run(root):
    database = root / "db"
    pre.initialize(database)

    def crash(stage, pin=""):
        task = subprocess.run([sys.executable, __file__, str(root), "--stage", stage, "--pin", pin],
                              check=False)
        pre.require(task.returncode == -signal.SIGKILL, "expected SIGKILL at " + stage)

    def cursor(expect):
        with closing(pre.old.open_db(database / "fixture.sqlite", "rw")) as db:
            pre.require(pre.verify(db, database) == expect, "crash cursor")
            pre.require(db.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and
                        not db.execute("PRAGMA foreign_key_check").fetchall(), "crash SQLite integrity")
            return pre.c.logical_db_digest(db)

    with closing(pre.old.open_db(database / "fixture.sqlite", "rw")) as db:
        pre.require(pre.write_one(db, database, 0, pre.EXPECTED[0]), "first record")
    baseline = cursor(1)
    pre.snapshot(database, root / "snapshot")
    pin = archive.pack(root / "snapshot", root / "baseline.zip")
    crash("before_commit")
    pre.require(cursor(1) == baseline, "transaction rollback")
    with closing(pre.old.open_db(database / "fixture.sqlite", "rw")) as db:
        pre.require(pre.quarantine(db, database) == 1, "one orphan")
        pre.require(pre.verify(db, database) == 1, "quarantine touched committed evidence")
    orphan = next((database / "quarantine").iterdir())
    pre.require(pre.c.sha(orphan.read_bytes()) in orphan.name, "quarantined orphan hash")
    crash("after_commit")
    after = cursor(2)
    crash("replay")
    pre.require(cursor(2) == after, "duplicate replay changed SQLite")
    crash("pack_write")
    crash("pack_publish")
    pre.require(not (root / "crashed.zip").exists(), "interrupted ZIP published")
    crash("restore", pin)
    pre.require(not (root / "crashed-restore").exists(), "interrupted restore published")
    crash("restore_publish", pin)
    reserved = root / "abandoned-reservation"
    pre.require(reserved.is_dir() and not any(reserved.iterdir()), "partial restore reservation")
    pre.reject(lambda: archive.restore(root / "baseline.zip", pin, reserved))
    truncated = root / "truncated.zip"
    truncated.write_bytes((root / "baseline.zip").read_bytes()[:-1])
    pre.reject(lambda: archive.restore(truncated, pin, root / "invalid-restore"))
    pre.require(not (root / "invalid-restore").exists(), "truncated checkpoint published")
    restored = root / "recovered"
    pre.require(archive.restore(root / "baseline.zip", pin, restored)["cursor"] == 1, "restored cursor")
    with closing(pre.old.open_db(restored / "fixture.sqlite", "rw")) as db:
        pre.require(pre.c.logical_db_digest(db) == baseline, "restored logical tables")
        pre.require(pre.write_one(db, restored, 1, pre.EXPECTED[1]), "restored resume")
        pre.require(pre.c.logical_db_digest(db) == after, "resumed logical tables")
    return dict(fixture="synthetic", killed_stages=["before_commit","after_commit","replay","pack_write","pack_publish","restore","restore_publish"],
                verified_cursor=[1,2], logical_tables=len(after["tables"]), duplicates=0, quarantined=1,
                truncated_rejected=True, empty_reservation_rejected=True, original_media_transferred=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path)
    parser.add_argument("--stage")
    parser.add_argument("--pin")
    args = parser.parse_args()
    if args.stage:
        child(args.root, args.stage, args.pin)
    else:
        with TemporaryDirectory(prefix="van001-crash-") as temp:
            print(pre.c.canonical(run(Path(temp))))
