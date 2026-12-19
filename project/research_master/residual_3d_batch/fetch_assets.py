"""Fetch canonical assets named by the existing pinned research ledgers."""
import argparse
import csv
import gzip
import io
import json
import lzma
import sqlite3
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from fetch_sources import BASE,fetch,tasks
from more_rules import pins,walk

def run(args):
    db=sqlite3.connect(args.before.resolve().as_uri()+"?mode=ro",uri=True)
    queue={}
    for url,p,pin in tasks(args):
        if p.parent==args.assets:
            queue[p]=(url,p,pin)
    for sid,path,section in db.execute("""
        select a.sid,s.path,a.sec from address_state a join source_registry s using(sid)
        where a.outcome='domain_definition_unverified'
        group by 1,3 order by count(*) desc
    """):
        f=args.blobs/str(sid)
        if not f.is_file() or section not in {"table","json","jsonl"}:
            continue
        raw=f.read_bytes()
        if path.endswith(".xz"):
            raw=lzma.decompress(raw)
        if path.endswith(".gz"):
            raw=gzip.decompress(raw)
        if section=="table":
            rows=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),delimiter="\t" if ".tsv" in path else ",")
        elif section=="jsonl":
            rows=map(json.loads,raw.splitlines())
        else:
            rows=(r for _,r in walk(json.loads(raw)) if isinstance(r,dict))
        for row in rows:
            if not row:
                continue
            matches=pins(row)
            if section=="table" and "FIRST_FRAME" in path and row.get("original_PNG_path"):
                matches=[(row["original_PNG_path"],row["original_PNG_git_sha"])]
            if section=="table" and not any(z in path for z in ("RULES","FACE","ELEMENT","GEOMETRY","FIRST_FRAME")):
                continue
            for name,sha in matches:
                if name.startswith("1.21.11/assets/minecraft/"):
                    p=args.assets/sha
                    queue[p]=(BASE+"InventivetalentDev/minecraft-assets/"+quote(name),p,sha)
    print("assets",len(queue),flush=True)
    # Fetch textures and blockstates before the larger model archive.
    work=sorted(queue.values(),key=lambda item:("/models/" in item[0],item[0]))
    with ThreadPoolExecutor(max_workers=40) as pool:
        counts=Counter()
        for i,status in enumerate(pool.map(fetch,work),1):
            counts[status]+=1
            if i%100==0:
                print(i,dict(counts),flush=True)
    print(dict(counts),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("before","blobs","assets"):
        p.add_argument(name,type=Path)
    run(p.parse_args())
