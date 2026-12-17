"""Copy only the pinned evidence bytes needed by the queue into its cache."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import tarfile
import zipfile
from collections import Counter,defaultdict
from pathlib import Path
from review_3d_residual import git_blob

def main(args):
    wanted=defaultdict(dict)
    with gzip.open(args.blobs/"445","rt",newline="") as inp:
        for row in csv.DictReader(inp):
            wanted[row["source_id"]][row["pinned_path"]]=row["computed_sha"]
    with gzip.open(args.blobs/"149","rt",newline="") as inp:
        for row in csv.DictReader(inp):
            wanted[row["mod"]][row["path"]]=row["source_hash"]
    for path in args.blobs.iterdir():
        if not path.name.isdecimal() or path.stat().st_size>1_000_000:
            continue
        try:
            payload=json.loads(path.read_bytes())
        except (ValueError,UnicodeError):
            continue
        if not isinstance(payload,dict) or not str(payload.get("schema","")).startswith("A02_ORIGINAL_STATE_V"):
            continue
        for row in payload.get("rows",[]):
            ref,sha=row.get("source_path"),row.get("original_computed_git_sha")
            if ref and sha and "/assets/another_furniture/" in ref:
                wanted["AF"][ref]=sha
    with gzip.open(args.blobs/"164","rt",newline="") as inp:
        for row in csv.DictReader(inp):
            if row.get("source_path") and row.get("source_sha"):
                wanted[row["mod"]][row["source_path"]]=row["source_sha"]
    # Mod state source metadata also lives in the connection rule ledger.
    with (args.blobs/"151").open(newline="") as inp:
        for row in csv.DictReader(inp):
            wanted[row["mod"]][row["source_path"]]=row["source_sha"]
    def save(source,path,body):
        pin=wanted[source][path]
        digest=git_blob(body) if len(pin)==40 else hashlib.sha256(body).hexdigest()
        if digest!=pin:
            return "pin_mismatch"
        (args.assets/pin).write_bytes(body)
        return "cached"
    for source,name in (("AF","af.tar.gz"),("HC","hc.tar.gz")):
        p=args.archives/name
        if not p.is_file():
            continue
        counts=Counter()
        with tarfile.open(p,"r:gz") as archive:
            for member in archive:
                path=member.name.partition("/")[2]
                if member.isfile() and path in wanted[source]:
                    counts[save(source,path,archive.extractfile(member).read())]+=1
        print(source,dict(counts))
    for source,name,checksum in (("MACAW","macaw.jar","e55d7a78b878043af82875cb8738941b0bba1a3c77652dea3d75a434dbba1a0e"),):
        p=args.archives/name
        if not p.is_file():
            continue
        if hashlib.sha256(p.read_bytes()).hexdigest()!=checksum:
            raise ValueError(f"{name} archive checksum differs")
        counts=Counter()
        with zipfile.ZipFile(p) as archive:
            for path in set(archive.namelist()) & wanted[source].keys():
                counts[save(source,path,archive.read(path))]+=1
        print(source,dict(counts))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("archives","blobs","assets"):
        p.add_argument(name,type=Path)
    main(p.parse_args())
