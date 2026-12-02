"""Match historical VAN-001 source ledgers to the pinned census and client bytes."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
SCOPE_LOCK = ROOT / "project/research_scope/vanilla/VAN001/SCOPE_LOCK_V1.json"
KINDS = {
    "BLOCK_MODEL_JSON": "model_block",
    "BLOCKSTATE_JSON": "blockstate",
    "BLOCK_TEXTURE_PNG": "png_block",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def git_blob(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def audit(jar_path, census_path):
    lock = json.loads(SCOPE_LOCK.read_bytes())
    release = lock["source"]
    pinned_census = lock["census"]["summary"]
    raw_census = census_path.read_bytes()
    census_sha = hashlib.sha256(raw_census).hexdigest()
    require(census_sha == pinned_census["source"]["sha256"], "Unpinned census")
    census = [json.loads(line) for line in raw_census.splitlines()]
    require(len(census) == pinned_census["source"]["rows"], "Incomplete census")
    core = {row["path"]: row for row in census if row["disposition"] == "CORE"}
    require(len(core) == lock["scope_rules"]["counts"]["core"], "Unexpected core count")

    pins = {row["path"]: row["git_blob"] for row in lock["source_pins"]}
    ledgers = lock["scope_rules"]["core_source_ledgers"]
    historical = {}
    for ledger, sidecar in zip(ledgers, (False, True), strict=True):
        raw = (ROOT / ledger).read_bytes()
        require(git_blob(raw) == pins[ledger], f"Unpinned legacy ledger: {ledger}")
        for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
            kind = "mcmeta_block" if sidecar else KINDS[row["type"]]
            path = row["mcmeta_path"] if sidecar else row["path"]
            version, separator, member = path.partition("/")
            require(separator and version == release["version"], f"Wrong release: {path}")
            require(member not in historical, f"Duplicate legacy row: {member}")
            if not sidecar:
                require(row["source_sha_match"] == "True", f"Unverified legacy row: {path}")
            historical[member] = (kind, row["git_sha"] if sidecar else row["sha"], int(row["bytes"]))
    require(historical.keys() == core.keys(), "Legacy and census core coverage differs")

    raw_jar = jar_path.read_bytes()
    jar_sha = hashlib.sha256(raw_jar).hexdigest()
    require(len(raw_jar) == release["official_client_size"], "Unexpected JAR size")
    require(hashlib.sha1(raw_jar).hexdigest() == release["official_client_sha1"], "Unpinned JAR SHA-1")
    require(jar_sha == release["official_client_sha256"], "Unpinned JAR SHA-256")
    verified = Counter()
    with ZipFile(io.BytesIO(raw_jar)) as jar:
        for member, (kind, blob, size) in historical.items():
            asset = jar.read(member)
            row = core[member]
            require(row["kind"] == kind, f"Kind mismatch: {member}")
            require(len(asset) == size == row["bytes"], f"Size mismatch: {member}")
            require(git_blob(asset) == blob == row["git_blob"], f"Git blob mismatch: {member}")
            require(hashlib.sha256(asset).hexdigest() == row["sha256"], f"SHA-256 mismatch: {member}")
            verified[kind] += 1
    require(verified == pinned_census["core_counts"], "Unexpected per-kind counts")
    return {
        "release": release["version"],
        "source_reference_git_commit": release["git_pin"],
        "client_jar_sha256": jar_sha,
        "census_sha256": census_sha,
        "historical_ledger_git_blobs": {ledger: pins[ledger] for ledger in ledgers},
        "checked": len(historical),
        "matched": verified.total(),
        "kinds": dict(verified),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--census", type=Path, required=True)
    arguments = parser.parse_args()
    print(json.dumps(audit(arguments.jar, arguments.census), indent=2, sort_keys=True))
