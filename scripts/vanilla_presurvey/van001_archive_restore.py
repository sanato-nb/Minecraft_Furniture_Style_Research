"""Local, caller-authorized restore of a VAN-001 checkpoint archive.

The expected SHA-256 must come from a trusted catalog outside the ZIP.
This command does not grant rights, manage access, or publish anything.
"""

import argparse
from contextlib import closing
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from van001_retention_audit import audit, logical, req


def pack(snapshot, output):
    required = {"manifest.json", "fixture.sqlite"}
    files = sorted(p for p in snapshot.rglob("*") if not p.is_dir())
    req(all(p.is_file() and not p.is_symlink() for p in files), "Nonregular snapshot file")
    req(not any(p.is_symlink() for p in snapshot.rglob("*")), "Snapshot link")
    req(required <= {str(p.relative_to(snapshot)) for p in files}, "Checkpoint files")
    payload = BytesIO()
    with ZipFile(payload, "w", compression=ZIP_DEFLATED) as archive:
        for file in files:
            archive.writestr(file.relative_to(snapshot).as_posix(), file.read_bytes())
    body = payload.getvalue()
    expected = sha256(body).hexdigest()
    # Validate before publishing the file under the requested name.
    with TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp) / "checkpoint.zip"
        archive.write_bytes(body)
        audit(archive, expected)
        os.link(archive, output)
    return expected


def restore(archive, expected, target):
    req(not target.exists() and not target.is_symlink(), "Restore target exists")
    # Keep a local immutable copy across audit and extraction.
    with TemporaryDirectory(dir=target.parent) as tmp:
        root = Path(tmp)
        source = root / "archive.zip"
        shutil.copyfile(archive, source)
        result = audit(source, expected)
        stage = root / "snapshot"
        stage.mkdir()
        with ZipFile(source) as verified:
            for name in verified.namelist():
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with verified.open(name) as original, path.open("xb") as restored:
                    shutil.copyfileobj(original, restored)
        with closing(sqlite3.connect((stage / "fixture.sqlite").as_uri() + "?mode=ro", uri=True)) as db:
            with closing(sqlite3.connect(root / "backup.sqlite")) as clone:
                db.backup(clone)
                req(logical(db) == logical(clone), "SQLite backup logical identity")
                req(clone.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
                    and not clone.execute("PRAGMA foreign_key_check").fetchall(), "SQLite backup integrity")
        # mkdir reserves a fresh target and refuses any existing file, directory, or symlink.
        target.mkdir()
        try:
            stage.rename(target)
        except Exception:
            target.rmdir()
            raise
    return {"archive_sha256": expected, "cursor": result["cursor"], "checkpoints": result["checkpoints"],
            "logical_sha256": result["logical_sha256"], "evidence": result["evidence"],
            "retention": result["retention"]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest="mode", required=True)
    make = modes.add_parser("pack")
    make.add_argument("snapshot", type=Path)
    make.add_argument("output", type=Path)
    recover = modes.add_parser("restore")
    recover.add_argument("archive", type=Path)
    recover.add_argument("target", type=Path)
    recover.add_argument("--sha256", required=True)
    args = cli.parse_args()
    if args.mode == "pack":
        print(pack(args.snapshot.resolve(), args.output))
    else:
        print(json.dumps(restore(args.archive, args.sha256, args.target.absolute()), indent=2))
