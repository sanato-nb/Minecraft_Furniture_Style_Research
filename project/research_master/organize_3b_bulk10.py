"""Apply exact correspondences between already-recorded research ledgers."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import shutil
import sqlite3
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

BASE_SHA = "8d646666a58d69eb11991f60ed6f30ba8e12b2ae6699949d3aa9d0905396650f"
BASE_HEAD = "abcd087dc056fcacd02fb3ef6c8da506a946f0dc"
TOTAL, PREVIOUS, REMAINING = 3815547, 3155615, 659932
CONTRACTS = {
    "B_GEOMETRY_LEDGER": "Stage B effective geometry ledger, same model, provider and full pinned chain.",
    "B_CHAIN_LENGTH": "Two recorded B research rows agree and depth is the number of parent links.",
    "G_MODEL_COUNTS": "G static model counts corroborated by pinned B geometry, elements and C scope.",
    "D_PRIOR_C_COUNTS": "D crosswalk explicitly names the pinned C final scope and agrees per model.",
    "C_SLOT_CROSSWALK": "D explicitly cites the C binding blob, model and uniquely matching slot.",
    "G_PRIOR_D_APPLY": "G original apply matches D by pinned blockstate, rule and option with explicit key flags.",
}
INSERT_SQL = """
BEGIN IMMEDIATE;
CREATE TABLE org3bp_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3bp_tabular(
 source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,
 contract TEXT NOT NULL REFERENCES org3bp_contract,
 subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),
 status TEXT NOT NULL CHECK(status='BULK10_RELATION'),
 evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),
 PRIMARY KEY(source_id,section,locator,column_index),
 FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular
) WITHOUT ROWID;
CREATE VIEW org3bp_provisional AS
 SELECT p.*,coalesce(t.status,p.bulk9_status) bulk10_status,
 coalesce(t.contract,p.bulk9_contract) bulk10_contract,
 coalesce(t.subject_key,p.bulk9_subject_key) bulk10_subject_key
 FROM org3bo_provisional p LEFT JOIN org3bp_tabular t USING(source_id,section,locator,column_index);
"""

GEOM_FIELDS = {
    "leaf_parent_ref_raw": ("leaf_parent_raw",),
    "leaf_own_element_declarations": ("leaf_own_elements",),
    "effective_element_instances": ("effective_elements",),
    "effective_face_declaration_refs": ("effective_source_face_refs", "source_face_refs"),
    "effective_cullface_declaration_refs": ("cullface_declared_face_refs", "source_cullface_refs"),
    "zero_thickness_elements": ("flat_elements", "effective_flat_element_instances",
                                "source_flat_elements", "flat_element_instances"),
    "rotated_elements": ("effective_rotated_element_instances", "source_rotated_elements",
                         "rotated_element_instances"),
    "outside_0_16_elements": (),
    "inverted_elements": (),
    "raw_bbox_min": ("bbox_pre_rotation_min",),
    "raw_bbox_max": ("bbox_pre_rotation_max",),
    "parent_chain_depth": ("parent_depth",),
    "parent_chain_paths": ("parent_chain_source_paths",),
}
C_FIELDS = {
    "C_applied_faces": (),
    "C_explicit_uv_faces": ("C_explicit_UV_faces",),
    "C_implicit_uv_key_absent_faces": ("C_no_UV_key_faces",),
    "C_bound_png_face_refs": ("C_png_bound_faces",),
    "C_template_unbound_face_refs": ("C_template_unbound_faces",),
    "C_binding_rows": ("C_texture_slot_rows", "C_existing_slot_rows"),
}
B_MODELS = (1366, 1393, 1408, 1421, 1435, 1452, 1466, 1480, 1494, 1509)
B_ELEMENTS = (1386, 1387, 1388)
C_SLOTS = (1522, 1534, 1547, 1560, 1583)
D_SLOTS = (1604, 1632, 1659, 1675, 1708, 1739, 1770)
D_RULES = (1596, 1622, 1654, 1669, 1703, 1734, 1765)
G_RULES = (2217, 2231, 2244, 2256)


def require(ok, context):
    if not ok:
        raise ValueError(context)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def json_text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def readonly(path):
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    conn.execute("PRAGMA cache_size=-100000")
    return conn


def first(row, *fields):
    return next((row[field] for field in fields if field in row), None)


def sequence(value):
    return json.loads(value) if value.startswith("[") else value.split(";") if value else []


def raw_json(value):
    # Canonical serialization preserves the distinction between true and 1.
    return json_text(json.loads(value))


def geometry_key(row):
    return row["full_source_path"], row["git_blob_sha"]


def model_chain(row):
    paths = sequence(first(row, "parent_chain_paths", "parent_chain_source_paths"))
    hashes = sequence(first(row, "parent_chain_shas", "parent_chain_git_shas",
                            "parent_chain_SHA", "parent_chain_git_blob_shas"))
    return list(zip(paths, hashes, strict=True))


def provider(row):
    return (
        first(row, "geometry_provider_path", "effective_geometry_source_path"),
        first(row, "geometry_provider_sha", "geometry_provider_SHA", "effective_geometry_source_sha"),
    )


def rule_key(row, g=False):
    return (
        row["blockstate_path"], row["sha"] if g else row["blockstate_sha"],
        first(row, "kind", "rule_type", "structure"), row["rule_index"],
        first(row, "alternative_index", "option_index", "choice_index"),
        row["model_ref"], row["model_path"],
    )


class Evidence:
    def __init__(self, conn):
        self.conn = conn
        self.sources = dict((sid, (path, blob)) for sid, path, blob in
                            conn.execute("SELECT id,path,git_blob FROM source"))
        self.tree = set(conn.execute(
            "SELECT a.path,a.blob FROM org3b_vanilla_asset a JOIN org3bf_vanilla_tree t "
            "ON t.asset_id=a.id WHERE t.status='EXACT_REPOSITORY_BLOB'"
        ))
        self.checked = {}
        self.reviewed = {}
        self.rejected = Counter()
        self.new = {}

    @cache
    def table(self, sid):
        path, git_sha = self.sources[sid]
        codec, content = self.conn.execute(
            "SELECT codec,body FROM source_body WHERE source_id=?", (sid,)
        ).fetchone()
        require(codec in ("raw", "gzip", "identity", "none"), (sid, codec))
        if codec == "gzip":
            content = gzip.decompress(content)
        digest = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
        require(digest == git_sha, (sid, "Git blob mismatch"))
        reader = csv.reader(io.StringIO(content.decode("utf-8-sig")))
        fields = next(reader)
        saved_fields, = self.conn.execute(
            "SELECT fields FROM extraction_section WHERE source_id=? AND section='table'", (sid,)
        ).fetchone()
        require(fields == json.loads(saved_fields) and len(fields) == len(set(fields)), (sid, fields))
        rows = {}
        source = self.conn.execute(
            "SELECT locator,payload FROM source_record WHERE source_id=? AND section='table'", (sid,)
        )
        for locator, payload in source:
            rows[locator] = json.loads(payload)
        count = 0
        for count, raw in enumerate(reader, start=1):
            require(rows.get(str(count)) == raw and len(raw) == len(fields), (sid, count))
        require(count == len(rows), (sid, count, len(rows)))
        self.checked[sid] = [path, git_sha]
        return {loc: dict(zip(fields, raw)) for loc, raw in rows.items()}

    def index(self, ids, key):
        index = defaultdict(list)
        for sid in ids:
            for loc, row in self.table(sid).items():
                index[key(row)].append((sid, loc, row))
        return index

    def pending(self, sid):
        sql = ("SELECT locator,column_index,field,value FROM org3bo_pending "
               "WHERE source_id=? AND section='table' ORDER BY locator,column_index")
        rows = self.conn.execute(sql, (sid,)).fetchall()
        self.reviewed[sid] = len(rows)
        table = self.table(sid)
        for loc, col, name, value in rows:
            row = table[loc]
            require(row[name] == value, (sid, loc, col, name))
            yield loc, col, name, value, row

    def add(self, sid, loc, col, contract, subject, references, field):
        address = (sid, "table", loc, col)
        require(address not in self.new, ("duplicate", address))
        evidence = {"field": field, "references": [list(ref[:2]) for ref in references]}
        self.new[address] = (contract, json_text(subject), "BULK10_RELATION", json_text(evidence))

    def geometry(self):
        census = self.index((1394,), geometry_key)
        previous = self.index(B_MODELS, geometry_key)
        for sid in (*B_MODELS, 1394):
            for loc, col, field, value, row in self.pending(sid):
                k = geometry_key(row)
                candidates = census[k] if sid != 1394 else previous[k]
                match = []
                if field not in GEOM_FIELDS and not any(field in a for a in GEOM_FIELDS.values()):
                    continue
                chain = model_chain(row)
                if not chain or chain[0] != k or not all(x in self.tree for x in chain):
                    self.rejected["B_unpinned_chain"] += 1
                    continue
                if provider(row) != ("", "") and provider(row) not in chain:
                    self.rejected["B_provider_not_in_chain"] += 1
                    continue
                for ref in candidates:
                    other = ref[2]
                    if model_chain(other) != chain or provider(other) != provider(row):
                        continue
                    canonical = next(n for n, aliases in GEOM_FIELDS.items()
                                     if field == n or field in aliases)
                    comparison = first(other, canonical, *GEOM_FIELDS[canonical])
                    if comparison is None:
                        continue
                    if canonical == "parent_chain_paths":
                        agrees = sequence(value) == sequence(comparison)
                    elif canonical == "parent_chain_depth":
                        agrees = value == comparison == str(len(chain) - 1)
                    elif canonical in ("raw_bbox_min", "raw_bbox_max") and value and comparison:
                        agrees = json.loads(value) == json.loads(comparison)
                    else:
                        agrees = bool(value) and value == comparison
                    if agrees:
                        match.append(ref)
                if not match or (sid != 1394 and len(candidates) != 1):
                    self.rejected["B_no_exact_correspondence"] += 1
                    continue
                code = "B_CHAIN_LENGTH" if canonical == "parent_chain_depth" else "B_GEOMETRY_LEDGER"
                self.add(sid, loc, col, code, [*k, *provider(row), canonical], match, field)

    def model_counts(self):
        scoped = self.index((1572,), lambda row: (row["source_path"], row["git_blob_sha"]))
        geometry = self.index((1394,), geometry_key)
        elements = self.index(B_ELEMENTS, lambda row: (row["leaf_path"], row["leaf_sha"]))
        for sid in (2087, 2136):
            for loc, col, field, value, row in self.pending(sid):
                k = (row["source_path"], first(row, "source_git_sha", "source_git_sha_expected"))
                if k not in self.tree or len(geometry[k]) != 1 or len(scoped[k]) != 1:
                    continue
                geo, scope = geometry[k][0], scoped[k][0]
                if provider(geo[2]) != (row["geometry_provider_path"], row["geometry_provider_sha"]):
                    continue
                chain = model_chain(geo[2])
                if not chain or chain[0] != k or not all(item in self.tree for item in chain):
                    continue
                if any((x[2]["provider_path"], x[2]["provider_sha"]) != provider(geo[2])
                       for x in elements[k]):
                    continue
                faces = [face for x in elements[k] for face in json.loads(x[2]["raw_faces"]).values()]
                if (str(len(elements[k])), str(len(faces))) != (
                    geo[2]["effective_element_instances"], geo[2]["effective_face_declaration_refs"]
                ):
                    continue
                explicit = sum("uv" in face for face in faces)
                expected = {
                    "applied_elements": len(elements[k]), "applied_faces": len(faces),
                    "face_UV_explicit": explicit, "face_UV_implicit": len(faces) - explicit,
                    "C_PNG_bound": scope[2]["C_bound_png_face_refs"],
                    "C_PNG_bound_faces": scope[2]["C_bound_png_face_refs"],
                    "C_template_unbound_faces": scope[2]["C_template_unbound_face_refs"],
                }
                if field in expected and value == str(expected[field]):
                    self.add(sid, loc, col, "G_MODEL_COUNTS", [*k, field],
                             [geo, scope, *elements[k]], field)

    def c_counts(self):
        sid_scope = 1572
        path, blob = self.sources[sid_scope]
        scoped = self.index((sid_scope,), lambda r: (r["source_path"], r["git_blob_sha"]))
        aliases = {field: name for name, fs in C_FIELDS.items() for field in (name, *fs)}
        for sid in (1593, 1614, 1639, 1665, 1685, 1716, 1747):
            for loc, col, field, value, row in self.pending(sid):
                if field not in aliases:
                    continue
                declared_path = first(row, "C_original_2390_scope_file", "C_scope_source_path")
                declared_sha = first(row, "C_original_scope_blob_sha", "C_scope_sha")
                k = row["model_path"], row["model_git_sha"]
                if (declared_sha != blob or declared_path not in (None, path)
                    or k not in self.tree or len(scoped[k]) != 1):
                    self.rejected["D_C_scope_mismatch"] += 1
                    continue
                ref = scoped[k][0]
                if value != ref[2][aliases[field]]:
                    self.rejected["D_C_count_mismatch"] += 1
                    continue
                self.add(sid, loc, col, "D_PRIOR_C_COUNTS", [*k, aliases[field]], [ref], field)

    def slots(self):
        links = self.index(D_SLOTS, lambda r: (
            first(r, "C_binding_file", "C_slot_evidence_path"),
            first(r, "C_binding_blob_sha", "C_slot_evidence_sha", "C_slot_evidence_git_sha"),
            r["model_path"], first(r, "model_source_git_sha", "model_git_sha"),
            first(r, "texture_slot", "slot"),
        ))
        names = {
            "raw_value": ("C_raw_value", "source_slot_value", "raw_value"),
            "slot_chain": ("C_slot_chain", "slot_chain"),
            "resolved_texture": ("C_resolved_texture", "resolved_texture"),
            "status": ("C_binding_status", "binding_status"),
            "defining_source_path": ("C_defining_model_source", "defining_model_path"),
        }
        for sid in C_SLOTS:
            for loc, col, field, value, row in self.pending(sid):
                identity = row["leaf_path"], row["leaf_sha"]
                key = (*self.sources[sid], *identity, row["slot"])
                if identity not in self.tree or not links[key]:
                    continue
                if field not in ("slot", "slot_chain", "raw_value"):
                    continue
                if sum(1 for r in self.table(sid).values()
                       if (r["leaf_path"], r["leaf_sha"], r["slot"]) == (*identity, row["slot"])) != 1:
                    continue
                candidates = []
                for ref in links[key]:
                    other = ref[2]
                    if any(first(other, *keys) not in (None, row[k]) for k, keys in names.items()):
                        continue
                    if field == "slot" or first(other, *names[field]) == value:
                        candidates.append(ref)
                if candidates:
                    self.add(sid, loc, col, "C_SLOT_CROSSWALK",
                             [*identity, row["slot"], field], candidates, field)

    def rules(self):
        links = self.index(D_RULES, rule_key)
        for sid in G_RULES:
            for loc, col, field, value, row in self.pending(sid):
                if field not in ("raw_apply_json", "uvlock_key_present"):
                    continue
                k = rule_key(row, g=True)
                if k[:2] not in self.tree:
                    continue
                candidates = []
                for ref in links[k]:
                    other = ref[2]
                    if k[2] == "variants":
                        cond = json_text(other["variant_key"])
                    elif k[2] == "multipart":
                        raw = first(other, "multipart_when", "multipart_when_json")
                        cond = raw_json(raw) if raw else "null"
                    else:
                        continue
                    if cond != raw_json(row["condition_json"]):
                        continue
                    if row["alternative_count"] != first(other, "alternative_count",
                                                         "choice_count", "options_in_rule"):
                        continue
                    apply = first(other, "raw_apply", "original_apply")
                    if raw_json(apply) != raw_json(row["raw_apply_json"]):
                        continue
                    parsed = json.loads(apply)
                    if not isinstance(parsed, dict) or parsed.get("model") != row["model_ref"]:
                        continue
                    if any(row[f"{name}_key_present"].lower() != other[f"{name}_explicit"].lower()
                           or other[f"{name}_explicit"].lower() != str(name in parsed).lower()
                           for name in ("x", "y", "uvlock", "weight")):
                        continue
                    candidates.append(ref)
                if candidates:
                    self.add(sid, loc, col, "G_PRIOR_D_APPLY", [*k, field], candidates, field)
                else:
                    self.rejected["G_rule_without_agreeing_D"] += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    require(sha(args.baseline) == BASE_SHA, "Unexpected bulk9 database SHA-256")
    require(not args.output.exists(), f"Output already exists: {args.output}")
    with readonly(args.baseline) as baseline:
        evidence = Evidence(baseline)
        for compare in (evidence.geometry, evidence.model_counts, evidence.c_counts,
                        evidence.slots, evidence.rules):
            before = len(evidence.new)
            compare()
            print(compare.__name__, len(evidence.new) - before, flush=True)
        n = len(evidence.new)
        require(0 < n <= REMAINING, n)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        temporary = args.output.with_suffix(".partial.sqlite")
        require(not temporary.exists(), f"Temporary output already exists: {temporary}")
        shutil.copyfile(args.baseline, temporary)
        with sqlite3.connect(temporary) as out:
            out.execute("PRAGMA foreign_keys=ON")
            out.executescript(INSERT_SQL)
            old_view, = baseline.execute(
                "SELECT sql FROM sqlite_schema WHERE name='org3bo_pending'"
            ).fetchone()
            match = re.search(r"NOT IN (\(.*\))$", old_view)
            require(match is not None, old_view)
            excluded = match.group(1)[:-1] + ",'BULK10_RELATION')"
            out.execute("CREATE VIEW org3bp_pending AS SELECT * FROM org3bp_provisional "
                        f"WHERE bulk10_status NOT IN {excluded}")
            out.executemany("INSERT INTO org3bp_contract VALUES (?,?)", sorted(CONTRACTS.items()))
            out.executemany("INSERT INTO org3bp_tabular VALUES (?,?,?,?,?,?,?,?)",
                            ((*k, *evidence.new[k]) for k in sorted(evidence.new)))
        temporary.replace(args.output)
    by_source = Counter((k[0], row[0]) for k, row in evidence.new.items())
    audit = {
        "baseline_commit": BASE_HEAD, "baseline_sha256": BASE_SHA,
        "database_sha256": sha(args.output), "database_bytes": args.output.stat().st_size,
        "total_positions": TOTAL, "previous_identified": PREVIOUS, "new_positions": n,
        "identified_positions": PREVIOUS + n, "remaining_positions": REMAINING - n,
        "new_by_source": [[sid, evidence.sources[sid][0], contract, count]
                          for (sid, contract), count in sorted(by_source.items())],
        "reviewed_pending_by_source": evidence.reviewed,
        "source_body_git_blob_checks": evidence.checked, "rejections": evidence.rejected,
        "scope": "Recorded address identity only. No new research values or runtime verification.",
    }
    args.output.with_name("organize_3b_bulk10_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    main()
