"""Regenerate the locked scope and plan ledgers from the pinned official JAR.

Output can contain source declarations. Run in isolated scratch storage.
"""
import argparse
from contextlib import chdir
from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile
from unittest.mock import patch
from zipfile import ZipFile

from mcfr.research_engine import asset_digest
import van001_plan_census as plan
import van001_scope as scope

JAR = "1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd"
SCOPE = "f062658c88c404393befbe3cb7a796f6fb94a0f0"
PLAN = "0a6fa978c55678680e84cceeb7fc70ba18a84521"
require = scope.check



def rebuild(jar_path, out):
    root = Path.cwd()
    scope_lock = (root / plan.DIR / "SCOPE_LOCK_V1.json").read_bytes()
    plan_lock = (root / plan.DIR / "EXECUTION_PLAN_V1.json").read_bytes()
    require(asset_digest(scope_lock, "GIT_BLOB_SHA1") == SCOPE and
            asset_digest(plan_lock, "GIT_BLOB_SHA1") == PLAN, "locked contracts")
    locked = json.loads(plan_lock)
    require(asset_digest(Path(plan.__file__).read_bytes(), "GIT_BLOB_SHA1") == locked["census_code_blob"],
            "locked census code")
    require(sha256(jar_path.read_bytes()).hexdigest() == JAR, "official JAR digest")
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="van001-ledger-source-") as tmp, ZipFile(jar_path) as jar:
        workspace = Path(tmp)
        files = {}
        for item in jar.infolist():
            if item.is_dir() or not item.filename.startswith("assets/"):
                continue
            path = item.filename
            require(path not in files and all(x not in ("", ".", "..") for x in path.split("/")),
                    "duplicate or invalid asset member")
            raw = jar.read(item)
            files[path] = (asset_digest(raw, "GIT_BLOB_SHA1"), len(raw), "100644")
            dest = workspace / plan.PREFIX / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        require(len(files) == 10308, "official asset denominator")
        for pin in json.loads(scope_lock)["source_pins"]:
            path = Path(pin["path"])
            require(asset_digest((root / path).read_bytes(), "GIT_BLOB_SHA1") == pin["git_blob"],
                    "locked source dependency "+str(path))
            dest = workspace / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / path, dest)
        (workspace / plan.DIR / "SCOPE_LOCK_V1.json").write_bytes(scope_lock)

        def official_tree(pin):
            require(pin in (scope.PIN, "HEAD"), "unexpected source tree request")
            return files

        with chdir(workspace), patch.object(scope, "tree", official_tree), patch.object(plan, "tree", official_tree):
            scope.main(out / "scope")
            plan.main(out / "plan")
    require(json.loads((out / "scope/summary.json").read_bytes()) == json.loads(scope_lock)["census"]["summary"],
            "rebuilt scope summary digest contract")
    require(json.loads((out / "plan/summary.json").read_bytes()) == locked["census"]["summary"],
            "rebuilt plan summary digest contract")
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jar", required=True, type=Path)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    rebuild(args.jar, args.out)
