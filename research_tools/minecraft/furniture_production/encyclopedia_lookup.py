"""Read-only research lookup for the two extracted furniture encyclopedias."""

import argparse
from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
import sqlite3
import zipfile


MC_EDITION = "Minecraft_Encyclopedia_R10_4J_5G_UX5"
PZ_EDITION = "PZ_Encyclopedia_V3_1_UX5"
R10 = "Minecraft_Encyclopedia_R10_review.sqlite"
INDEX = "MC_ENC_10D_item_index.sqlite"
VISUAL = "visual/Minecraft_09_visual.sqlite"
PZ_DB = "data/encyclopedia.sqlite"
KNOWLEDGE = Path(__file__).with_name("knowledge_cache.json")


def root(workspace, edition, explicit, env_name, marker):
    if explicit or os.getenv(env_name):
        return Path(explicit or os.environ[env_name])
    preferred = workspace / "encyclopedia_data" / edition
    if (preferred / marker).is_file():
        return preferred
    return Path.home() / "Downloads" / edition


@contextmanager
def database(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA query_only=ON")
        yield conn


@contextmanager
def module(root_path, name):
    archives = sorted((root_path / "5g/modules").glob(f"MC_{name}_*.zip"))
    if len(archives) != 1:
        raise ValueError(f"Expected one {name} archive, found {len(archives)}")
    with zipfile.ZipFile(archives[0]) as archive:
        members = [name for name in archive.namelist() if name.endswith(".sqlite")]
        if len(members) != 1:
            raise ValueError(f"Expected one SQLite file in {archives[0].name}")
        with closing(sqlite3.connect(":memory:")) as conn:
            conn.deserialize(archive.read(members[0]))
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA query_only=ON")
            yield conn


def rows(conn, sql, params=()):
    return [dict(row) for row in conn.execute(sql, params)]


def keys(value):
    return [key.strip() for key in (value.split("|") if isinstance(value, str) else value or []) if key.strip()]


def pz_images(conn, root_path, entry_id):
    images = rows(conn, "SELECT * FROM images WHERE entry_id=? ORDER BY id", (entry_id,))
    for image in images:
        asset = image["asset_path"]
        image["local_asset"] = next(
            (str(p) for p in (root_path / "assets" / asset, root_path / asset) if p.is_file()), None
        ) if asset else None
    return images


def pz_entry(conn, root_path, kind, key):
    found = rows(conn, "SELECT * FROM entries WHERE kind=? AND source_key=?", (kind, key))
    for item in found:
        args = (item["id"],)
        item["facts"] = rows(conn, "SELECT * FROM facts WHERE entry_id=? ORDER BY id", args)
        item["images"] = pz_images(conn, root_path, item["id"])
        item["relations"] = rows(conn, "SELECT * FROM relations WHERE from_id=? ORDER BY id", args)
        ids = {record["evidence_id"] for record in item["facts"] + item["images"] + item["relations"]}
        ids.discard(None)
        bind = ",".join("?" for _ in ids)
        item["evidence"] = rows(conn, f"""SELECT e.*, s.label, s.repository, s.revision,
            s.path, s.locator AS source_locator, s.sha256
            FROM evidence e LEFT JOIN sources s ON s.id=e.source_id
            WHERE e.entry_id=? {'OR e.id IN (' + bind + ')' if ids else ''} ORDER BY e.id""",
            (*args, *sorted(ids)))
    return found


def pz_rw(conn, root_path, record, lookup=pz_entry):
    furniture = keys(record.get("candidate_ids"))
    tile_sets = {field: keys(record.get(field)) for field in
                 ("verified_model_tile_ids", "observed_tile_ids", "tile_ids")}
    tiles = list(dict.fromkeys(key for group in tile_sets.values() for key in group))
    entries = {}
    for kind, requested in (("furniture", furniture), ("tile", tiles)):
        entries[kind] = {key: lookup(conn, root_path, kind, key) for key in requested}
    return {"rw": record["tracking_id"], "name": record["name"], "tile_mapping": tile_sets, **entries}


def pz_batch(conn, root_path, registry, ids):
    records = {row["tracking_id"]: row for row in registry["candidates"]}
    summaries = {}

    def lookup(conn, root_path, kind, key):
        if (kind, key) not in summaries:
            entries = rows(conn, """SELECT id, source_key, display_name, original_name, category,
                identity_text, role_or_purpose, status FROM entries WHERE kind=? AND source_key=?""", (kind, key))
            for entry in entries:
                entry["images"] = pz_images(conn, root_path, entry["id"])
                args = (entry["id"],)
                entry["relations"] = rows(conn, """SELECT target_key, relation_type, evidence_id
                    FROM relations WHERE from_id=? AND target_kind='tile' ORDER BY id""", args)
                entry["fact_states"] = rows(conn, """SELECT state, count(*) AS records
                    FROM facts WHERE entry_id=? GROUP BY state""", args)
            summaries[kind, key] = entries
        return summaries[kind, key]

    requested = dict.fromkeys(key.upper() for key in ids)
    return {"edition": PZ_EDITION, "unknown_rw_ids": [key for key in requested if key not in records],
            "furniture": [pz_rw(conn, root_path, records[key], lookup) for key in requested if key in records]}


def knowledge(keys):
    cache = json.loads(KNOWLEDGE.read_text(encoding="utf-8"))
    cards = cache.pop("cards")
    cases, vanilla = cache.pop("cases"), cache.pop("vanilla")
    if not keys:
        return {**cache, "card_index": {name: card["kind"] for name, card in cards.items()}}
    unknown = sorted(set(keys) - cards.keys())
    if unknown:
        raise ValueError("Unknown knowledge card: " + ", ".join(unknown))
    selected = {key: cards[key] for key in keys}
    return {**cache, "cards": selected,
            "cases": {key: cases[key] for card in selected.values() for key in card["cases"]},
            "vanilla": {key: vanilla[key] for card in selected.values() for key in card["vanilla"]}}


def mc_record(conn, key):
    return {"records": rows(conn, "SELECT * FROM candidate WHERE candidate_id=?", (key,)),
            "evidence": rows(conn, "SELECT * FROM evidence WHERE candidate_id=? ORDER BY ledger, locator", (key,))}


def mc_resource(index, research, resource_id):
    items = rows(index, "SELECT * FROM entry WHERE resource_id=? ORDER BY id", (resource_id,))
    for item in items:
        item["links"] = rows(index, "SELECT * FROM entry_record WHERE entry_id=? ORDER BY record_id", (item["id"],))
        item["research"] = {link["record_id"]: mc_record(research, link["record_id"]) for link in item["links"]}
    return items


def visual_rows(conn, sql, params=()):
    result = rows(conn, sql, params)
    for item in result:
        if "detail" in item:
            item["detail"] = json.loads(item["detail"])
    return result


def case(conn, key):
    sample = visual_rows(conn, "SELECT * FROM sample WHERE id=?", (key,))
    applications = visual_rows(conn, "SELECT * FROM application WHERE sample=? ORDER BY id", (key,))
    elements = visual_rows(conn, """SELECT e.* FROM element e JOIN application a ON a.id=e.application
                           WHERE a.sample=? ORDER BY e.id""", (key,))
    faces = visual_rows(conn, """SELECT f.* FROM face f JOIN element e ON e.id=f.element
                        JOIN application a ON a.id=e.application WHERE a.sample=?
                        ORDER BY f.element, f.side""", (key,))
    textures = {key: visual_rows(conn, "SELECT * FROM texture WHERE id=?", (key,))
                for key in sorted({row["texture"] for row in faces if row["texture"]})}
    sample_ids = {record["id"] for record in sample + applications + elements}
    if sample:
        detail = sample[0]["detail"]
        sample_ids.update(detail[field] for field in ("geometry_id", "material_id") if detail.get(field))
    links = []
    images = {}
    for record_id in sorted(sample_ids):
        for link in rows(conn, "SELECT * FROM evidence_link WHERE id=? OR visual_id=?", (record_id, record_id)):
            if link not in links:
                links.append(link)
            for image in visual_rows(conn, "SELECT * FROM image WHERE id IN (?,?)", (link["visual_id"], link["id"])):
                images[image["id"]] = image["detail"]
    return {"sample": sample, "applications": applications, "elements": elements, "faces": faces,
            "textures": textures, "evidence_links": links, "image_references": images}


def guide(conn, method_id):
    args = (method_id,)
    return {
        "method": rows(conn, "SELECT * FROM method WHERE method_id=?", args),
        "type": rows(conn, "SELECT t.* FROM furniture_type t JOIN method m USING(type_id) WHERE m.method_id=?", args),
        "rules": rows(conn, "SELECT r.* FROM production_rule r JOIN method_rule USING(rule_id) WHERE method_id=? ORDER BY rule_id", args),
        "cases": rows(conn, "SELECT s.* FROM sample s JOIN method_sample USING(case_id) WHERE method_id=? ORDER BY case_id", args),
        "case_evidence": rows(conn, "SELECT e.* FROM case_evidence e JOIN method_sample USING(case_id) WHERE method_id=? ORDER BY case_id,module,source_table", args),
        "gates": rows(conn, "SELECT g.*, q.initial_status FROM qa_gate g JOIN method_qa q USING(gate_id) WHERE q.method_id=? ORDER BY g.gate_id", args),
    }


def table(conn, name, column, value, limit):
    tables = [row["name"] for row in rows(conn, "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    if name is None:
        return tables
    if name not in tables:
        raise ValueError(f"Unknown table: {name}")
    quoted = '"' + name.replace('"', '""') + '"'
    columns = [row["name"] for row in rows(conn, f"PRAGMA table_info({quoted})")]
    if column is None:
        return {"columns": columns, "rows": rows(conn, f"SELECT * FROM {quoted} LIMIT ?", (limit,))}
    if column not in columns:
        raise ValueError(f"Unknown filter column: {column}")
    quoted_col = '"' + column.replace('"', '""') + '"'
    return rows(conn, f"SELECT * FROM {quoted} WHERE {quoted_col}=? LIMIT ?", (value, limit))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--mc", type=Path)
    parser.add_argument("--pz", type=Path)
    parser.add_argument("--registry", type=Path)
    parser.add_argument("--out", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("health")
    sub.add_parser("knowledge").add_argument("keys", nargs="*")
    sub.add_parser("pz-batch").add_argument("ids", nargs="+")
    for command in ("pz-rw", "mc-search", "mc-resource", "mc-record", "mc-case", "guide"):
        sub.add_parser(command).add_argument("key")
    entry = sub.add_parser("pz-entry")
    entry.add_argument("kind", choices=("tile", "furniture"))
    entry.add_argument("key")
    raw = sub.add_parser("module")
    raw.add_argument("name", choices=[f"5{letter}" for letter in "ABCDEFG"])
    raw.add_argument("table", nargs="?")
    raw.add_argument("--where", nargs=2, metavar=("COLUMN", "VALUE"), default=(None, None))
    raw.add_argument("--limit", type=int, choices=range(1, 1001), default=50, metavar="1..1000")
    a = parser.parse_args()
    mc = root(a.workspace, MC_EDITION, a.mc, "MC_FURNITURE_ENC_ROOT", R10)
    pz = root(a.workspace, PZ_EDITION, a.pz, "PZ_FURNITURE_ENC_ROOT", PZ_DB)
    command = a.command
    try:
        if command == "health":
            result = {"mc_root": str(mc), "pz_root": str(pz)}
            with database(pz / PZ_DB) as conn:
                result["pz_entries"] = rows(conn, "SELECT kind, count(*) AS records FROM entries GROUP BY kind")
            for file, table_name in ((R10, "candidate"), (INDEX, "entry"), (VISUAL, "sample")):
                with database(mc / file) as conn:
                    result[file] = conn.execute(f"SELECT count(*) FROM {table_name}").fetchone()[0]
            for letter in "ABCDEFG":
                with module(mc, f"5{letter}") as conn:
                    result[f"5{letter}_methods"] = conn.execute("SELECT count(*) FROM method").fetchone()[0]
        elif command == "knowledge":
            result = knowledge(a.keys)
        elif command in ("pz-rw", "pz-batch", "pz-entry"):
            with database(pz / PZ_DB) as conn:
                if command == "pz-entry":
                    result = pz_entry(conn, pz, a.kind, a.key)
                else:
                    registry = json.loads((a.registry or a.workspace / "production_registry.json").read_text(encoding="utf-8-sig"))
                    if command == "pz-batch":
                        result = pz_batch(conn, pz, registry, a.ids)
                    else:
                        record = next((r for r in registry["candidates"] if r["tracking_id"] == a.key.upper()), None)
                        if not record:
                            raise ValueError(f"No RW registry entry: {a.key}")
                        result = pz_rw(conn, pz, record)
        elif command == "mc-search":
            with database(mc / INDEX) as conn:
                result = {"resources": rows(conn, """SELECT * FROM entry WHERE instr(lower(resource_id), lower(?))>0
                    OR instr(lower(categories_json), lower(?))>0 ORDER BY id LIMIT 150""", (a.key, a.key))}
            with database(mc / VISUAL) as conn:
                result["cases"] = visual_rows(conn, """SELECT * FROM sample WHERE
                    instr(lower(json_extract(detail,'$.g.category')), lower(?))>0 OR
                    instr(lower(json_extract(detail,'$.g.state_id')), lower(?))>0 ORDER BY id""", (a.key, a.key))
        elif command == "mc-resource":
            with database(mc / INDEX) as idx, database(mc / R10) as conn:
                result = mc_resource(idx, conn, a.key)
        elif command == "mc-record":
            with database(mc / R10) as conn:
                result = mc_record(conn, a.key)
        elif command == "mc-case":
            with database(mc / VISUAL) as conn:
                result = case(conn, a.key.upper())
            record_ids = {item["id"] for item in result["applications"] + result["elements"]}
            for item in result["sample"]:
                record_ids.update(item["detail"][field] for field in ("geometry_id", "material_id")
                                  if item["detail"].get(field))
            with database(mc / R10) as conn:
                result["research"] = {record_id: mc_record(conn, record_id) for record_id in sorted(record_ids)}
        else:
            with module(mc, "5G" if command == "guide" else a.name) as conn:
                result = guide(conn, a.key.upper()) if command == "guide" else table(conn, a.table, *a.where, a.limit)
        required = {"mc-case": "sample", "mc-record": "records", "guide": "method"}
        if not result or (command in required and not result[required[command]]):
            raise ValueError("No matching rows. Check the key and report any evidence gap.")
        output = json.dumps(result, ensure_ascii=False, indent=2)
        if a.out:
            a.out.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (OSError, ValueError, sqlite3.Error, zipfile.BadZipFile) as error:
        parser.exit(2, f"Lookup unavailable: {error}\n")


if __name__ == "__main__":
    main()
