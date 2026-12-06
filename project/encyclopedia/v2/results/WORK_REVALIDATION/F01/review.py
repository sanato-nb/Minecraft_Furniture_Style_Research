"""Record the published read path and independently match cited source bytes."""
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
import json
import sqlite3
import sys
from urllib.request import urlopen
from urllib.parse import quote

from read_encyclopedia import Reader

root = Path.cwd()
repo = root.parents[2]
database = root / "data/encyclopedia.sqlite"
before = sha256(database.read_bytes()).hexdigest()
with sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True) as db:
    reader = Reader(db)
    chapters = []
    for chapter in reader.index()["chapters"]:
        pages = [reader.page(page["page_id"]) for page in chapter["pages"]]
        chapters.append({
            "id": chapter["id"],
            "title": chapter["title"],
            "pages": {p["page_id"]: dict(Counter(s["status"] for s in p["sections"])) for p in pages},
        })
    queries = ["의자", "목재", "패딩", "접합", "UV", "테이블", "책상", "anchor", "피벗",
               "Medium Table", "zz_impossible_923", "UNKNOWN", "wood grain", "texel density", "facing", "collision"]
    searches = {q: [{"page": h["page_id"], "title_hit": h["page_metadata_match"],
                    "fields": h["matched_fields"]} for h in reader.search(q)["results"]] for q in queries}
    pins = {p["id"]: p for p in json.loads((root / "results/D05/approved_set_FURNITURE-01.json").read_bytes())["source_pins"]}
    ids = ("AF-PARTS", "AF-DELTA", "AF-FACES", "AF-STATE", "HC-CUSHION", "STYLE-GUIDANCE",
           "UV-RULE", "V02-S13", "VERSION-CONTEXT")
    traces = []
    for claim in ids:
        evidence, = db.execute("SELECT evidence_json FROM claim_detail WHERE revision_id=? AND claim_id=?",
                               (reader.revision, claim)).fetchone()
        for item in json.loads(evidence):
            pin = pins[item["source"]]
            key = f'D03:{item["source"]}:{item["location"]}:sha256:{item["sha256"]}'
            anchor = db.execute("SELECT anchor_json FROM target WHERE revision_id=? AND target_id=?",
                                (reader.revision, key)).fetchone()
            path = repo / pin["path"]
            contents = path.read_bytes() if path.is_file() else b""
            if sha256(contents).hexdigest() != pin["sha256"]:
                base = "https://raw.githubusercontent.com/sanato-nb/Minecraft_Furniture_Style_Research"
                with urlopen(f'{base}/{pin["ref"]}/{quote(pin["path"])}', timeout=15) as response:
                    contents = response.read()
            git_blob = sha1(f"blob {len(contents)}\0".encode() + contents).hexdigest()
            traces.append({"claim": claim, **item, "path": pin["path"], "pinned_ref": pin["ref"],
                           "blob": git_blob, "anchor_present": bool(anchor),
                           "matches": sha256(contents).hexdigest() == pin["sha256"] == item["sha256"]
                           and git_blob == pin["git_blob_sha1"]})
    integrity = db.execute("PRAGMA integrity_check").fetchall()
    fk = db.execute("PRAGMA foreign_key_check").fetchall()
    counts = dict(db.execute("SELECT value_status,count(*) FROM field_slot WHERE revision_id=? GROUP BY value_status",
                             (reader.revision,)))
assert integrity == [("ok",)] and not fk
assert all(t["matches"] and t["anchor_present"] for t in traces)
assert not searches["zz_impossible_923"]
assert before == sha256(database.read_bytes()).hexdigest()
print(json.dumps({"revision": reader.revision, "database_sha256": before,
                  "environment": {"python": sys.version.split()[0], "sqlite": sqlite3.sqlite_version},
                  "slots": counts, "chapters": chapters, "searches": searches, "traces": traces,
                  "integrity": "ok", "fk_violations": len(fk)}, ensure_ascii=False, indent=2))
