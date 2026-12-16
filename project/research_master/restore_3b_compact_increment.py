"""Restore a checksummed 3-B increment JSONL from a column-compressed transport."""
import argparse
import gzip
import hashlib
import json
import lzma
from pathlib import Path


def restore(package, output):
    manifest = json.loads((package/"increment_manifest.json").read_text())
    file = package/"increment_columns.json.xz"
    checks = dict(line.split("  ", 1)[::-1] for line in (package/"SHA256SUMS.txt").read_text().splitlines())
    for name in (file.name, "increment_manifest.json"):
        if hashlib.sha256((package/name).read_bytes()).hexdigest() != checks[name]:
            raise ValueError(f"{name} checksum mismatch")
    with lzma.open(file, "rt", encoding="utf-8") as stream:
        columns = json.load(stream)
    if len(columns) != 10 or any(len(c) != manifest["new"] for c in columns):
        raise ValueError("Unexpected increment position count or row layout")
    with output.open("xb") as binary:
        with gzip.GzipFile(filename="", fileobj=binary, mode="wb", mtime=0, compresslevel=9) as packed:
            for row in zip(*columns,strict=True):
                text = json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
                packed.write((text+"\n").encode())
    if hashlib.sha256(output.read_bytes()).hexdigest() != manifest["delta_sha256"]:
        raise ValueError("Reconstructed increment checksum mismatch")


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("package",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    restore(args.package,args.output)
