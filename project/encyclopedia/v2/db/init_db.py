"""Initialize a new, empty dedicated encyclopedia database. Never overwrite."""
import argparse, json, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys=ON")
    if db.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
        raise RuntimeError("foreign keys disabled")
    if sqlite3.sqlite_version_info < (3,38,0):
        raise RuntimeError("SQLite >=3.38 required")
    db.execute("SELECT json_valid('{}')")
    return db
def seed(db, catalog, baseline):
    sid = catalog["schema_id"]
    with db:
        db.execute("INSERT INTO schema_catalog VALUES(?,?,?)",(sid,baseline,"DRAFT"))
        for t in catalog["templates"]:
            db.execute("INSERT INTO template_def VALUES(?,?,?,?)",(sid,t["template_id"],t["key_field"],t["field_record_kind"]))
            db.executemany("INSERT INTO template_endpoint VALUES(?,?,?)",[(sid,t["template_id"],k) for k in t["endpoint_kinds"]])
        for f in catalog["fields"]:
            v=f["storage"]["enum_values"]
            db.execute("INSERT INTO field_def VALUES(?,?,?,?,?,?,?,?)",(sid,f["template_id"],f["field_id"],f["type"],f["storage"]["json_shape"],f["unit"],f["rule"],encode(v) if v is not None else None))
        for l in catalog["link_rules"]:
            db.execute("INSERT INTO link_rule VALUES(?,?,?,?)",(sid,l["id"],l["inverse"],l["cardinality"]))
            db.executemany("INSERT INTO link_endpoint VALUES(?,?,?,?)",[(sid,l["id"],side,k) for side in ("from","to") for k in l[side+"_types"]])
        for p in catalog["page_kinds"]:
            db.execute("INSERT INTO page_kind VALUES(?,?)",(sid,p["kind"]))
            db.executemany("INSERT INTO section_def VALUES(?,?,?,?)",[(sid,p["kind"],z["section_id"],z["ordinal"]) for z in p["sections"]])
        db.execute("UPDATE schema_catalog SET state='LOCKED' WHERE schema_id=?",(sid,))
def initialize(path, schema=None, catalog=None, baseline=None):
    path=Path(path)
    if path.exists(): raise FileExistsError(path)
    schema=Path(schema or ROOT/"results/E01/schema.sql")
    catalog=Path(catalog or ROOT/"results/E01/field_mapping.json")
    import hashlib
    baseline=baseline or hashlib.sha256(schema.read_bytes()+b"\0"+catalog.read_bytes()).hexdigest()
    path.parent.mkdir(parents=True,exist_ok=True)
    db=connect(path)
    try:
        db.executescript(schema.read_text(encoding="utf-8"))
        seed(db,load(catalog),baseline)
        if db.execute("PRAGMA integrity_check").fetchall()!=[("ok",)] or db.execute("PRAGMA foreign_key_check").fetchall():
            raise RuntimeError("initial integrity failed")
    except Exception:
        db.close()
        path.unlink(missing_ok=True)
        raise
    return db
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--db",required=True);p.add_argument("--schema");p.add_argument("--catalog")
    x=p.parse_args();db=initialize(x.db,x.schema,x.catalog);print("EMPTY_DB",sqlite3.sqlite_version,db.execute("SELECT count(*) FROM field_def").fetchone()[0]);db.close()
