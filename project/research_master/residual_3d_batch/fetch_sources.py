"""Populate the shared cache from Git-pinned sources with bounded concurrency."""
import argparse
import csv
import hashlib
import io
import json
import sqlite3
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from review_3d_residual import git_blob

BASE="https://raw.githubusercontent.com/"
REPO="sanato-nb/Minecraft_Furniture_Style_Research/"
REV="9575d24af9f6e15aadb568cd7ce0d88a47bdd2bc"

def fetch(task):
    url,path,pin=task
    if path.is_file():
        return "cached"
    for _ in range(2):
        try:
            with urllib.request.urlopen(url, timeout=18) as src:
                data=src.read(64*1024*1024+1)
            digest=git_blob(data) if len(pin)==40 else hashlib.sha256(data).hexdigest()
            if digest!=pin:
                return "pin_mismatch"
            tmp=path.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(path)
            return "fetched"
        except OSError as e:
            reason=getattr(e,"code",type(e).__name__)
            if reason in (403,404):
                break
    return str(reason)

def tasks(args):
    db=sqlite3.connect(args.before.resolve().as_uri()+"?mode=ro",uri=True)
    for sid,path,pin in db.execute("""
        select a.sid,s.path,s.blob from address_state a join source_registry s using(sid)
        where outcome='domain_definition_unverified' and s.format in ('TABLE','JSON','JSONL')
        group by a.sid order by count(*) desc
    """):
        yield BASE+REPO+REV+"/"+urllib.parse.quote(path),args.blobs/str(sid),pin
    for index in args.blobs.iterdir():
        if not index.is_file() or not index.name.isdecimal():
            continue
        path=db.execute("select path from source_registry where sid=?",(int(index.name),)).fetchone()
        if not path or not path[0].endswith(".csv") or not any(x in path[0] for x in ("FIRST_FRAME_PIXEL_AUDIT","픽셀측정")):
            continue
        for row in csv.DictReader(io.StringIO(index.read_text(encoding="utf-8-sig"))):
            png=row.get("path")
            pin=row.get("source_git_sha")
            if png and pin and png.startswith("1.21.11/assets/minecraft/textures/"):
                yield BASE+"InventivetalentDev/minecraft-assets/"+urllib.parse.quote(png),args.assets/pin,pin
            url=row.get("source_url","").replace("https://github.com/InventivetalentDev/minecraft-assets/blob/",
                                                BASE+"InventivetalentDev/minecraft-assets/")
            pin=row.get("sha256")
            if pin and url.startswith(BASE+"InventivetalentDev/minecraft-assets/"):
                yield url,args.assets/pin,pin

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("before","blobs","assets"):
        p.add_argument(name,type=Path)
    p.add_argument("--pins",type=Path,help="Additional dependencies from the shipped source manifest")
    args=p.parse_args()
    available={path:(url,path,pin) for url,path,pin in tasks(args)}
    if args.pins:
        for entry in json.loads(args.pins.read_text())["sources"]:
            path=args.blobs/str(entry["sid"])
            available[path]=(BASE+REPO+REV+"/"+urllib.parse.quote(entry["path"]),path,entry["blob"])
    with ThreadPoolExecutor(max_workers=24) as pool:
        for item,result in zip(available,pool.map(fetch,available.values()),strict=True):
            print(item.name,result,flush=True)
