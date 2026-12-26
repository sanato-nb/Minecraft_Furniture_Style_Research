"""Manual read-only research commands. No scheduled, AI, or network operations."""
from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

# Verified common-source blobs from the encyclopedia work tree (91eb3223).
PINS = {
    "src/mcfr/__init__.py": "bbf0ed3317b86ffdc42a19569a8305f7363ababb",
    "src/mcfr/cross_research.py": "fc05b37a6939471dd1d6de23a3850939f352d6b4",
    "src/mcfr/foundation.py": "41e766926daeec0aa71c626b7b26a16823a47985",
    "src/mcfr/research_db.py": "abb538572540bcd93928f05615e879d6446a9e97",
    "src/mcfr/research_engine.py": "39f4a8466fae3753da3172cf6f6a371b2bc0300f",
    "src/mcfr/source_jobs.py": "d42589520e6637700233ac3b6d770130a1ee6ae3",
    "src/mcfr/visual_check.py": "5406f31a840684bb3c2746fb0d56aef9df758f20"
}


def verify_source_root(root: Path) -> None:
    for name, expected in PINS.items():
        path = root / name
        body = path.read_bytes()
        digest = hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()
        if digest != expected:
            raise ValueError(f"Unexpected source blob: {name}; use the pinned source tree")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-root", type=Path, default=Path(__file__).resolve().parents[2] / "archive" / "legacy",
                   help="Local legacy source root containing the pinned src/mcfr package")
    commands = p.add_subparsers(dest="command", required=True)
    vis = commands.add_parser("visual", help="Compare two local PNG files")
    vis.add_argument("reference", type=Path)
    vis.add_argument("candidate", type=Path)
    vis.add_argument("--reference-sha256")
    for name in ("db-summary", "plan", "execution-show", "compare", "scan-status", "source-verify"):
        sub = commands.add_parser(name)
        sub.add_argument("--db", type=Path, required=True, help="Existing MCFR operational SQLite database (read-only)")
        if name in {"plan", "execution-show", "source-verify"}:
            sub.add_argument("run_id")
        if name in {"plan", "execution-show"}:
            sub.add_argument("--details", action="store_true")
        if name == "compare":
            sub.add_argument("left_execution")
            sub.add_argument("right_execution")
        if name == "scan-status":
            sub.add_argument("job_id")
        if name == "source-verify":
            sub.add_argument("--source", type=Path, required=True, help="Local source directory or pinned ZIP/JAR")
    args = p.parse_args(argv)
    try:
        root = args.source_root.resolve()
        verify_source_root(root)
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(root / "src"))
        if args.command == "visual":
            from mcfr import visual_check
            result = visual_check.compare(args.reference, args.candidate, reference_sha256=args.reference_sha256)
        else:
            from mcfr import research_db as catalog, research_engine as engine, cross_research, source_jobs
            with closing(catalog.open_db(args.db, "ro")) as db:
                minimum = 1 if args.command == "db-summary" else (3 if args.command == "scan-status" else 2)
                catalog.require_schema(db, minimum=minimum)
                db.execute("PRAGMA query_only = ON")
                # Preserve one snapshot for all SELECTs in the operation.
                db.execute("BEGIN")
                if args.command == "db-summary":
                    result = catalog.summary(db)
                elif args.command == "plan":
                    result = engine.plan_run(db, args.run_id)
                    if not args.details:
                        result.pop("selected")
                        result.pop("removed")
                elif args.command == "execution-show":
                    result = engine.read_executions(db, args.run_id, details=args.details)
                elif args.command == "compare":
                    result = cross_research.compare(db, args.left_execution, args.right_execution)
                elif args.command == "scan-status":
                    result = source_jobs.status(db, args.job_id)
                elif args.command == "source-verify":
                    result = engine.verify_source(engine.plan_run(db, args.run_id), args.source)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return int(args.command == "source-verify" and result["status"] != "PASS")
    except (ValueError, OSError, sqlite3.Error, ImportError, RuntimeError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
