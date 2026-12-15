"""Identify retained research addresses using exact prior evidence on Bulk11."""
import argparse
import csv
from decimal import Decimal
import gzip
import hashlib
import io
import json
import lzma
import re
import shutil
import sqlite3
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

BASE_SHA = "f3e8eb0a90dc54b7c23dbe06273e8d49e50b5b2343ef478534793c70a9ede2e9"
BASE_HEAD = "aa62e2b35b6f30020bdd4a3fdbc8d575b7f97614"
TOTAL, PREVIOUS, PENDING = 3815547, 3227006, 588541
CONTRACTS = {
    "PINNED_DECLARATION": "Exact archived declaration in a second source, fixed path and Git blob.",
    "PINNED_FACE": "Exact archived element face or texture binding, with the leaf, provider, element and face retained.",
    "STYLE_REPLAY": "Existing static source-geometry record and archived style replay match by pinned asset and queue row.",
    "LEDGER_LINEAGE": "Exact field counterpart in separate archives of the same series, with fixed asset identity and matching row context.",
    "LEDGER_PROJECTION": "Exact keyed record in a separate retained representation of the same research result.",
    "STATIC_STATE": "Exact state model option from retained state rules, with original distinction between declared and absent fields.",
    "MOD_FACE": "Existing mod SQLite face and slot identities and retained face evidence agree.",
    "RUNTIME_LOG": "Exact keyed field in a retained run, corroborated by a separate retained projection or run manifest.",
}
SQL = """
CREATE TABLE org3br_contract(code TEXT PRIMARY KEY,basis TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE org3br_tabular(
 source_id INTEGER,section TEXT,locator TEXT,column_index INTEGER,
 contract TEXT NOT NULL REFERENCES org3br_contract,
 subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),
 status TEXT NOT NULL CHECK(status='BULK12_RELATION'),
 evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),
 PRIMARY KEY(source_id,section,locator,column_index),
 FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular
) WITHOUT ROWID;
CREATE TABLE org3br_json(
 source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,
 contract TEXT NOT NULL REFERENCES org3br_contract,
 subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),
 status TEXT NOT NULL CHECK(status='BULK12_RELATION'),
 evidence_json TEXT NOT NULL CHECK(json_valid(evidence_json)),
 PRIMARY KEY(source_id,section,locator,pointer),
 FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json
) WITHOUT ROWID;
CREATE VIEW org3br_provisional AS
 SELECT p.*,coalesce(t.status,j.status,p.bulk11_status) bulk12_status,
 coalesce(t.contract,j.contract,p.bulk11_contract) bulk12_contract,
 coalesce(t.subject_key,j.subject_key,p.bulk11_subject_key) bulk12_subject_key
 FROM org3bq_provisional p
 LEFT JOIN org3br_tabular t USING(source_id,section,locator,column_index)
 LEFT JOIN org3br_json j ON (j.source_id,j.section,j.locator,j.pointer)=(p.source_id,p.section,p.locator,p.pointer);
CREATE VIEW org3br_pending AS
 SELECT p.*,'NO_VALIDATED_BULK12_EVIDENCE' AS bulk12_hold_reason FROM org3bq_pending p
 WHERE NOT EXISTS (SELECT 1 FROM org3br_tabular t WHERE (t.source_id,t.section,t.locator,t.column_index)=
   (p.source_id,p.section,p.locator,p.column_index))
 AND NOT EXISTS (SELECT 1 FROM org3br_json j WHERE (j.source_id,j.section,j.locator,j.pointer)=
   (p.source_id,p.section,p.locator,p.pointer));
"""


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def readonly(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    db.execute("pragma cache_size=-131072")
    return db


def pointer_tokens(pointer):
    require(pointer.startswith("/"), pointer)
    return [token.replace("~1", "/").replace("~0", "~") for token in pointer[1:].split("/")]


def raw_scalar(value):
    if value is None:
        return ""
    if type(value) is bool:
        return str(value).lower()
    if isinstance(value, (dict, list)):
        return encoded(value)
    return str(value)


def row_index(rows, key):
    out = defaultdict(list)
    for ref, row in rows:
        k = key(row)
        if k is not None:
            out[k].append((ref, row))
    return out


def one(index, key):
    candidates = index.get(key, ())
    return candidates[0] if len(candidates) == 1 else None


def subset(row, fields):
    return tuple(row.get(field) for field in fields)


class Evidence:
    def __init__(self, base):
        self.conn = readonly(base)
        self.info = {i: (p, h, stage, format_) for i, p, h, stage, format_ in
                     self.conn.execute("select id,path,git_blob,stage,format from source")}
        self.by_path = {a[0]: i for i, a in self.info.items()}
        self.by_blob = defaultdict(list)
        for i, a in self.info.items():
            self.by_blob[a[1]].append(i)
        self.pins = set(self.conn.execute(
            "select a.path,a.blob from org3b_vanilla_asset a join org3bf_vanilla_tree t on t.asset_id=a.id "
            "where t.status='EXACT_REPOSITORY_BLOB'"))
        self.checked = set()

    @lru_cache(maxsize=12)
    def raw(self, sid):
        codec, content = self.conn.execute("select codec,body from source_body where source_id=?", (sid,)).fetchone()
        require(codec in ("gzip", "raw", "none", "identity"), (sid, codec))
        if codec == "gzip":
            content = gzip.decompress(content)
        digest = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
        require(digest == self.info[sid][1], (sid, "Git blob mismatch"))
        self.checked.add(sid)
        return content

    def decoded(self, sid):
        content = self.raw(sid)
        path = self.info[sid][0]
        if path.endswith(".xz"):
            return lzma.decompress(content)
        if path.endswith(".gz"):
            return gzip.decompress(content)
        return content

    @lru_cache(maxsize=36)
    def table(self, sid):
        path = self.info[sid][0].removesuffix(".xz").removesuffix(".gz")
        reader = csv.reader(io.StringIO(self.decoded(sid).decode("utf-8-sig"), newline=""),
                            delimiter="\t" if path.endswith(".tsv") else ",")
        fields = next(reader)
        saved, = self.conn.execute(
            "select fields from extraction_section where source_id=? and section='table'", (sid,)).fetchone()
        require(fields == json.loads(saved) and len(fields) == len(set(fields)), (sid, "header mismatch"))
        rows = {int(l): json.loads(p) for l, p in self.conn.execute(
            "select locator,payload from source_record where source_id=? and section='table'", (sid,))}
        count = 0
        for count, row in enumerate(reader, 1):
            require(rows.get(count) == row and len(row) == len(fields), (sid, count, "row mismatch"))
        require(count == len(rows), (sid, count, len(rows)))
        return fields, {str(loc): dict(zip(fields, row, strict=True)) for loc, row in rows.items()}

    @lru_cache(maxsize=8)
    def jsonl(self, sid):
        raw = self.decoded(sid).decode("utf-8-sig")
        rows = {str(i): json.loads(line) for i, line in enumerate(raw.splitlines(), 1) if line.strip()}
        saved = dict(self.conn.execute("select locator,payload from source_record "
                                       "where source_id=? and section='jsonl'", (sid,)))
        require(set(rows) == set(saved), (sid, "JSONL locators"))
        require(all(encoded(rows[k]) == encoded(json.loads(v)) for k, v in saved.items()), (sid, "JSONL rows"))
        return rows

    @lru_cache(maxsize=14)
    def obj(self, sid):
        value = json.loads(self.decoded(sid))
        saved, = self.conn.execute(
            "select payload from source_record where source_id=? and section='json' and locator=''", (sid,)).fetchone()
        require(encoded(value) == encoded(json.loads(saved)), (sid, "JSON mismatch"))
        return value

    def rows(self, sources):
        for sid in sources:
            for loc, row in self.table(sid)[1].items():
                yield (sid, loc), row

    def select(self, predicate):
        return [sid for sid, info in self.info.items() if predicate(info[0], info[3])]

    def pinned(self, path, blob):
        return (path, blob) in self.pins


MODEL_KEYS = (
    ("model_path", "model_sha"), ("model_path", "model_git_sha"),
    ("source_path", "source_sha"), ("full_source_path", "original_git_blob_sha"),
    ("model_path", "source_model_sha"), ("full_source_path", "git_blob_sha"),
    ("source_path", "source_git_blob_sha"), ("source_path", "git_blob_sha"),
    ("source_path", "source_git_sha"), ("path", "sha"), ("leaf_path", "leaf_sha"),
    ("png_path", "png_sha"),
)


def asset_key(e, row):
    for columns in MODEL_KEYS:
        key = subset(row, columns)
        if e.pinned(*key):
            return key
    return None


def style_key(row):
    return subset(row, ("model_path", "model_sha", "F_queue_index"))


STYLE_GEOMETRY = {
    "parent_chain_json", "geometry_provider_path", "geometry_provider_sha",
    "element_count", "face_count", "UV_explicit", "UV_key_absent", "bbox_min_json",
    "bbox_max_json", "bbox_extent_json", "axis_thickness_json", "zero_elements",
    "thin_elements", "rotated_elements", "inverted_elements", "outside_elements",
    "tags", "primary_archetype",
}


def style_refs(e):
    refs = defaultdict(list)
    for sid in (1999, 2000):
        obj = e.obj(sid)
        if obj["schema"] != "F_ENTRY6_SOURCE_GEOMETRY_BATCH/v1":
            raise ValueError((sid, "style schema"))
        for ordinal, model in enumerate(obj["styles"]):
            refs[style_key(model)].append(((sid, ordinal), model))
    return refs


def same_style(e, a, b):
    key = style_key(a)
    if key != style_key(b) or not e.pinned(*key[:2]):
        return False
    if not all(raw_scalar(b.get(field)) == a.get(field) for field in
               ("geometry_provider_path", "geometry_provider_sha", "parent_chain_json",
                "element_count", "face_count")):
        return False
    chain = json.loads(a["parent_chain_json"])
    provider = subset(a, ("geometry_provider_path", "geometry_provider_sha"))
    chain_keys = [subset(node, ("path", "sha")) for node in chain]
    return (bool(chain_keys) and chain_keys[0] == key[:2] and provider in chain_keys
            and all(e.pinned(*item) for item in chain_keys))


def report_family(path):
    name = Path(path).name
    if re.fullmatch(r"\d+_P1_544_EVIDENCE_LEDGER\.csv", name):
        return "historical-P1-544"
    if re.fullmatch(r"\d+_SOURCE_REVIEW_LEDGER_544\.csv", name):
        return "historical-review-544"
    if "/phase_1-2-F/entry6/" in path and name.startswith("STYLE_OBSERVATIONS"):
        return "F-entry6-style"
    if "/phase_1-2-F/" in path and name in {
        "F_ALL_2390_SCOPE_CROSSWALK.csv", "F_ALL_2390_STYLE_SOURCE_COMPLETE.csv",
    }:
        return "F-2390-closeout"
    return None


def lineage_field(field):
    if re.match(r"v\d+_", field):
        return bool(re.search(r"(sha|path|source|element|geometry|png|state|face|bbox|uv|texture|"
                              r"reused_content_blob|matching_ref|matching_source)", field, re.I))
    return field in {"evidence_rounds", "evidence_rounds_count", "v5_to_v34_matching_ref_count",
                     "v5_to_v34_matching_source_paths", "sha_linked_in_selected_evidence"}


INVALID = {"not_assessed", "not_reassessed", "not_claimed", "not_assessed_or_not_claimed", ""}


def retained_value(value):
    return bool(value) and value not in INVALID and not value.startswith(("not_rechecked", "not_reassessed"))


def lineage_index(e):
    groups = defaultdict(dict)
    for sid, loc_info in e.info.items():
        group = report_family(loc_info[0])
        if group is None:
            continue
        try:
            rows = e.table(sid)[1]
        except (UnicodeError, csv.Error, AttributeError, ValueError, TypeError) as err:
            print("lineage source deferred", sid, repr(err), flush=True)
            continue
        for loc, row in rows.items():
            key = asset_key(e, row)
            if key is not None:
                groups[group].setdefault(key, defaultdict(list))[sid].append((loc, row))
    return groups


def lineage_match(e, groups, sid, loc, field, row):
    family = report_family(e.info[sid][0])
    value = row[field]
    key = asset_key(e, row)
    if not family or not key or not lineage_field(field) or not retained_value(value):
        return None
    copies = groups[family].get(key, {})
    refs = []
    for other, matches in copies.items():
        if len(matches) != 1 or e.info[other][1] == e.info[sid][1]:
            continue
        other_loc, copy = matches[0]
        if copy.get(field) != value:
            continue
        # Include stable identity and require at least three other recorded, non-placeholder
        # provenance fields from that named round to match in the same pinned model row.
        match = re.match(r"(v\d+_)", field)
        if match:
            prefix = match[1]
            same_round = [f for f in row if f != field and f.startswith(prefix)
                          and lineage_field(f) and retained_value(row[f]) and copy.get(f) == row[f]]
            conflicts = [f for f in row if f != field and f.startswith(prefix)
                         and lineage_field(f) and f in copy and copy[f] != row[f]]
            if len(same_round) < 3 or conflicts:
                continue
        else:
            siblings = ("evidence_rounds", "evidence_rounds_count", "v5_to_v34_matching_ref_count",
                        "v5_to_v34_matching_source_paths", "sha_linked_in_selected_evidence")
            if any(copy.get(f) != row.get(f) for f in siblings):
                continue
        refs.append([other, other_loc])
    if not refs:
        return None
    return "LEDGER_LINEAGE", [family, *key, field], {"matching_archived_rows": refs[:2]}


def original_index(e):
    index = defaultdict(list)
    for row_num, row in enumerate(e.obj(1397)["source_records"]):
        key = (row["path"], row["sha"])
        if e.pinned(*key):
            index[key].append(((1397, row_num), row["source"]))
    return index


def original_records(obj, index):
    found = {}

    def visit(value, tokens):
        if isinstance(value, dict):
            for path_fields in (("path", "sha"), ("source_path", "source_sha"),
                                ("model_path", "model_sha"), ("path", "git_blob"),
                                ("path", "expected_git_sha"), ("path", "expected_sha"),
                                ("full_source_path", "git_blob_sha"), ("source_path", "git_blob_sha")):
                key = subset(value, path_fields)
                if not all(isinstance(part, str) for part in key):
                    continue
                proof = one(index, key)
                if not proof:
                    continue
                for field in ("source", "original_json", "original_JSON", "raw_json", "json", "source_json",
                              "full_source_JSON", "content_json", "content", "original", "full_json", "raw", "data"):
                    if isinstance(value.get(field), dict) and encoded(value[field]) == encoded(proof[1]):
                        found[(*tokens, field)] = (key, proof[0])
                for report_field, declaration_field in (("elements", "elements"), ("textures", "textures"),
                                                         ("own_texture_defs", "textures")):
                    if report_field in value and declaration_field in proof[1]:
                        if encoded(value[report_field]) == encoded(proof[1][declaration_field]):
                            found[(*tokens, report_field)] = (key, proof[0])
                    report = value.get("analysis")
                    if isinstance(report, dict) and report_field in report and declaration_field in proof[1]:
                        if encoded(report[report_field]) == encoded(proof[1][declaration_field]):
                            found[(*tokens, "analysis", report_field)] = (key, proof[0])
                break
            for name, child in value.items():
                if isinstance(child, (dict, list)):
                    visit(child, (*tokens, name))
        elif isinstance(value, list):
            for index_, child in enumerate(value):
                if isinstance(child, (dict, list)):
                    visit(child, (*tokens, str(index_)))

    visit(obj, ())
    return found


def exact_alias(row, other, mapping, field):
    target = mapping.get(field)
    return target is not None and target in other and row[field] == other[target]


def model_path(ref):
    if ref.startswith("minecraft:block/"):
        ref = ref.removeprefix("minecraft:block/")
    if not re.fullmatch(r"[a-z0-9_/-]+", ref):
        return ""
    return "1.21.11/assets/minecraft/models/block/" + ref + ".json"


def state_path(name):
    if not re.fullmatch(r"[a-z0-9_]+", name):
        return ""
    return "1.21.11/assets/minecraft/blockstates/" + name + ".json"


C_FIELDS = {
    "C_applied_faces": "C_applied_faces", "C_applied_face_refs_prior": "C_applied_faces",
    "C_prior_face_rows": "C_applied_faces", "C_prior_face_count": "C_applied_faces",
    "C_applied_faces_existing_per_model": "C_applied_faces",
    "C_applied_faces_preexisting": "C_applied_faces",
    "C_explicit_UV_faces": "C_explicit_uv_faces", "C_explicit_UV_faces_prior": "C_explicit_uv_faces",
    "C_no_UV_key_faces": "C_implicit_uv_key_absent_faces",
    "C_implicit_UV_key_absent_faces_prior": "C_implicit_uv_key_absent_faces",
    "C_bound_face_count_existing_per_model": "C_bound_png_face_refs",
    "C_png_bound_preexisting": "C_bound_png_face_refs",
    "C_png_bound_faces": "C_bound_png_face_refs", "C_face_png_bound_refs_prior": "C_bound_png_face_refs",
    "C_unbound_face_count_existing_per_model": "C_template_unbound_face_refs",
    "C_template_unbound_preexisting": "C_template_unbound_face_refs",
    "C_template_unbound_faces": "C_template_unbound_face_refs",
    "C_unbound_template_faces_prior": "C_template_unbound_face_refs",
    "C_texture_slot_rows": "C_binding_rows", "C_existing_slot_rows": "C_binding_rows",
    "C_prior_binding_rows": "C_binding_rows",
}
F_FEATURES = {
    "raw_parent_ref": "source_parent", "B_effective_geometry_status": "geometry_status",
    "B_geometry_provider_path": "geometry_provider", "B_geometry_provider_sha": "provider_git_sha",
    "applied_element_count": "applied_elements", "applied_face_refs_from_B": "B_element_face_sum",
    "C_applied_face_refs_prior": "C_prior_face_count",
    "zero_thickness_element_count": "zero_thickness_elements", "thin_element_count_le_1": "thin_le_1_elements",
    "rotated_element_count": "rotated_elements", "inverted_element_count": "inverted_elements",
    "outside_0_16_element_count": "outside_bounds_elements", "bbox_min": "bbox_min", "bbox_max": "bbox_max",
    "bbox_extent": "bbox_extent", "geometry_tags": "geometry_tags", "primary_geometry_archetype": "primary_archetype",
}


class Vanilla:
    def __init__(self, e):
        self.e = e
        self.original = original_index(e)
        self.style = style_refs(e)
        self.jsonl_copies = {}
        for sid in range(1623, 1630):
            rows = e.jsonl(sid)
            for loc, row in rows.items():
                key = subset(row, ("blockstate_path", "blockstate_sha", "state_id"))
                if e.pinned(*key[:2]):
                    self.jsonl_copies.setdefault(key, {}).setdefault(sid, []).append(((sid, loc), row))
        self.styles = row_index(e.rows((2020,)), style_key)
        self.lineage = lineage_index(e)
        self.features = row_index(e.rows((1858,)), lambda r: asset_key(e, r))
        self.final_styles = row_index(e.rows((1835, 1837)), lambda r: asset_key(e, r))
        self.rotated_faces = row_index(e.rows((1191,)), lambda r: (
            r["blockstate"], r["state_id"].split("|", 1)[-1], r["model_ref"], r["source_face"]))
        self.c_scope = row_index(e.rows((1572,)), lambda r: asset_key(e, r))
        self.b_elements = row_index(e.rows((1386, 1387, 1388)), self.element_key)
        self.shards = row_index(e.rows((682,)), self.uv_key)
        self.uv_r012 = row_index(e.rows((683,)), self.uv_key)
        self.vertex_context = row_index(e.rows((698,)), lambda r: subset(
            r, ("texture_id", "property", "variant_index", "local_face")))
        self.faces = row_index(e.rows((1191,)), self.rotation_key)
        self.state_by_id = row_index(e.rows((1194,)), lambda r: r["state_id"])
        self.endpoints = row_index(e.rows((1239,)), self.transition_key)
        self.pins_by_path = defaultdict(set)
        for path, sha_ in e.pins:
            self.pins_by_path[path].add(sha_)
        self.rules = defaultdict(list)
        for ref, row in e.rows((1596, 1622, 1654, 1669, 1703, 1734, 1765)):
            path = row.get("blockstate_path")
            sha_ = row.get("blockstate_sha")
            model = row.get("model_path")
            kind = next((row[k] for k in ("rule_type", "kind", "structure") if k in row), None)
            choice = next((row[k] for k in ("choice_index", "option_index", "alternative_index") if k in row), None)
            key = (path, sha_, row.get("rule_index"), choice, model)
            if None not in key and e.pinned(path, sha_) and len(self.pins_by_path[model]) == 1:
                self.rules[key].append((ref, kind, row))
        self.png = row_index(e.rows((1545, 1558, 1571, 1581)), lambda r: (
            r.get("png_path"), r.get("png_sha"), r.get("rgba_sha256")))
        self.g_rules = row_index(e.rows((2217, 2231, 2244, 2256)), lambda r: (
            r["blockstate_path"], r["sha"], r["rule_index"], r["alternative_index"], r["model_path"]))
        self.f_tables = {}
        for entry in range(2, 7):
            paths = e.select(lambda p, kind: kind == "TABLE" and f"/phase_1-2-F/entry{entry}/" in p
                             and Path(p).name in ("F_GEOMETRY_FEATURES.csv", "STYLE_OBSERVATIONS.csv"))
            if len(paths) == 2:
                for sid, other in (paths, paths[::-1]):
                    self.f_tables[sid] = row_index(e.rows((other,)), style_key)
        self.variants = defaultdict(list)
        for key, entries in self.rules.items():
            for ref, kind, row in entries:
                if kind == "variants" and row.get("variant_key") is not None:
                    self.variants[(key[0], row["variant_key"], key[-1])].append((ref, key, row))

    @staticmethod
    def element_key(r):
        return subset(r, ("leaf_path", "leaf_sha", "element_index"))

    @staticmethod
    def uv_key(r):
        return subset(r, ("texture_id", "property", "variant_index", "model", "local_face"))

    @staticmethod
    def rotation_key(r):
        return subset(r, ("state_id", "model_index", "model_ref"))

    @staticmethod
    def transition_key(r):
        keys = ("family", "wood", "changed_property", "from_value", "to_value",
                "facing", "half", "hinge", "side_chain", "from_models", "to_models")
        return subset(r, keys)

    def row_proofs(self, sid, loc, row):
        e = self.e
        findings = {}
        key = asset_key(e, row)
        if sid in (2020, 2021):
            m = one(self.style, style_key(row))
            if m and same_style(e, row, m[1]):
                for field in STYLE_GEOMETRY & row.keys():
                    if field in m[1] and raw_scalar(m[1][field]) == row[field]:
                        findings[field] = ("STYLE_REPLAY", [*style_key(row), field],
                                           {"replay": m[0]})
        if sid == 1878 and key:
            m = one(self.features, key)
            if m:
                ref, original = m
                provider = subset(row, ("B_geometry_provider_path", "B_geometry_provider_sha"))
                if e.pinned(*provider) and provider == subset(original, ("geometry_provider", "provider_git_sha")):
                    for field in F_FEATURES.keys() & row.keys():
                        if exact_alias(row, original, F_FEATURES, field):
                            findings[field] = ("STYLE_REPLAY", [*key, *provider, field], {"F_geometry": ref})
        if key and "/phase_1-2-" in e.info[sid][0] and sid != 1572:
            c = one(self.c_scope, key)
            if c and c[1]["C_model_source_checked"] == "true":
                for field in C_FIELDS.keys() & row.keys():
                    if exact_alias(row, c[1], C_FIELDS, field):
                        findings[field] = ("LEDGER_PROJECTION", [*key, field], {"C_scope": c[0]})
        if sid in self.f_tables:
            m = one(self.f_tables[sid], style_key(row))
            if m and same_style(e, row, m[1]):
                for field in STYLE_GEOMETRY & row.keys() & m[1].keys():
                    if row[field] == m[1][field]:
                        findings[field] = ("STYLE_REPLAY", [*style_key(row), field], {"F_pair": m[0]})
        if key and "rgba_sha256" in row and row["rgba_sha256"]:
            pkey = (*key, row["rgba_sha256"])
            for field in ("mode", "unique_alpha_values"):
                candidates = [(ref, p) for ref, p in self.png.get(pkey, ())
                              if e.info[ref[0]][1] != e.info[sid][1]]
                if candidates and field in row and all(p.get(field) == row[field]
                       and subset(p, ("width", "height", "opaque_pixels", "transparent_pixels",
                                      "partial_alpha_pixels")) ==
                       subset(row, ("width", "height", "opaque_pixels", "transparent_pixels",
                                    "partial_alpha_pixels")) for _, p in candidates):
                    findings[field] = ("LEDGER_PROJECTION", ["PNG-RGBA", *pkey, field],
                                       {"C_PNG_rows": [r for r, _ in candidates]})
        if sid in (1386, 1387, 1388, 1390, 1391, 1508):
            original = one(self.original, subset(row, ("provider_path", "provider_sha")))
            if original and e.pinned(*subset(row, ("leaf_path", "leaf_sha"))):
                ref, definition = original
                idx = int(row["element_index"])
                elements = definition.get("elements", [])
                if (0 <= idx < len(elements) and
                        encoded(elements[idx].get("faces", {})) == encoded(json.loads(row["raw_faces"]))):
                    findings["raw_faces"] = ("PINNED_FACE", [
                        *subset(row, ("leaf_path", "leaf_sha", "provider_path", "provider_sha")), idx, "faces"],
                        {"cache": ref})
        if sid in (2138, 2139, 2140, 2141):
            self.g_face(row, findings, key)
        if sid in (1596, 1622, 1654, 1669, 1703, 1734, 1765):
            self.raw_apply(row, findings)
        if sid in (1599, 1600, 1601, 1602, 1631, 1673):
            self.state_links(row, findings)
        if sid in (682, 683):
            self.uv(sid, row, findings)
        if sid in (1835, 1837) and key:
            other = [(ref, record) for ref, record in self.final_styles.get(key, ()) if ref[0] != sid]
            if len(other) == 1:
                ref, record = other[0]
                source_id = e.by_path.get(row["source_entry_file"])
                source_key = (row["F_entry"], row["F_queue_index"], row["source_entry_file"],
                              row["geometry_provider_path"], row["geometry_provider_sha"])
                if source_id and source_key == subset(record, ("F_entry", "F_queue_index", "source_entry_file",
                                                               "geometry_provider_path", "geometry_provider_sha")):
                    style = self.style_entry(source_id).get(key)
                    if style and style[1].get("F_queue_index") == row["F_queue_index"]:
                        # Both closeouts must point to the same existing F entry and its exact tally.
                        for field, aliases in {
                            "D_source_option_count": ("D_original_rule_choices", "D_original_rule_choice_count_F"),
                            "F_PNG_first_frame_observed": ("F_PNG_first_frame_observed", "F_original_PNG_visual_observed"),
                        }.items():
                            if row[field] == record[field] and any(style[1].get(a) == row[field] for a in aliases):
                                findings[field] = ("LEDGER_PROJECTION", [*key, *source_key, field],
                                                   {"parallel_closeout": ref, "source_style": [source_id, style[0]]})
        if sid == 1217:
            self.trapdoor(row, findings)
        if sid == 696:
            self.vertex(row, findings)
        if sid == 1193:
            self.rotated(row, findings)
        if sid == 1246:
            self.transition(row, findings)
        return findings

    def g_face(self, row, findings, key):
        if not key:
            return
        provider = subset(row, ("provider_path", "provider_sha"))
        m = one(self.b_elements, (*key, row["element_index"]))
        if not m or not self.e.pinned(*provider) or subset(m[1], ("provider_path", "provider_sha")) != provider:
            return
        face = json.loads(m[1]["raw_faces"]).get(row["face_direction"])
        if not face or encoded(face) != encoded(json.loads(row["face_raw_json"])):
            return
        vals = {"face_raw_json": encoded(face), "face_texture_original": face.get("texture")}
        for raw_key, prefix in (("uv", "UV"), ("cullface", "cullface"), ("tintindex", "tintindex")):
            vals[prefix + "_key_explicit"] = raw_scalar(raw_key in face)
            dest = prefix + ("_original_json" if raw_key == "uv" else "_value")
            if raw_key in face:
                vals[dest] = raw_scalar(face[raw_key])
        for field, value in vals.items():
            current = row.get(field)
            if field in ("face_raw_json", "UV_original_json") and current:
                current = encoded(json.loads(current))
            if value is not None and current == value:
                findings[field] = ("PINNED_FACE", [*key, *provider, row["element_index"], row["face_direction"], field],
                                   {"B_element": m[0]})

    def raw_apply(self, row, findings):
        e = self.e
        choice = next((row[k] for k in ("choice_index", "option_index", "alternative_index") if k in row), None)
        key = (row.get("blockstate_path"), row.get("blockstate_sha"), row.get("rule_index"),
               choice, row.get("model_path"))
        field = next((k for k in ("raw_apply", "original_apply") if k in row), None)
        if field is None or not e.pinned(*key[:2]):
            return
        apply = json.loads(row[field])
        matches = self.g_rules.get(key, ())
        kind = next((row[k] for k in ("rule_type", "kind", "structure") if k in row), None)
        if not matches or apply.get("model") != row.get("model_ref"):
            return
        refs = []
        for ref, m in matches:
            condition = row.get("variant_key", "") if kind == "variants" else json.loads(
                row.get("multipart_when_json") or row.get("multipart_when") or "null")
            count = next((row[k] for k in ("choice_count", "options_in_rule", "alternative_count") if k in row), None)
            if (kind == m["kind"] and encoded(condition) == encoded(json.loads(m["condition_json"]))
                    and count == m["alternative_count"] and encoded(apply) == encoded(json.loads(m["raw_apply_json"]))):
                refs.append(ref)
        if refs:
            findings[field] = ("STATIC_STATE", [*key, kind, field], {"G_original_options": refs})

    def state_links(self, row, findings):
        path = row.get("blockstate_source_path") or row.get("blockstate_path") or state_path(row.get("block", ""))
        blob = row.get("blockstate_source_sha") or row.get("blockstate_git_sha")
        if blob is None:
            blobs = self.pins_by_path[path]
            if len(blobs) != 1:
                return
            blob, = blobs
        model = row.get("model_path")
        model_sha = row.get("model_git_sha")
        if not self.e.pinned(model, model_sha):
            return
        key = (path, blob, row.get("source_rule_index", row.get("rule_index")),
               row.get("alternative_index", row.get("choice_index")), model)
        candidates = self.rules.get(key, ())
        match = [(ref, candidate) for ref, _, candidate in candidates
                 if row.get("model_ref") == candidate.get("model_ref")]
        for field in row.keys() & {
            "x_explicit", "y_explicit", "uvlock_explicit", "weight_explicit",
            "x_value", "y_value", "uvlock_value", "weight_value", "x", "y", "uvlock", "weight",
            "alternative_count", "choice_count",
        }:
            source_fields = (field, field.removesuffix("_value"),
                             "choice_count" if field == "alternative_count" else field)
            values = [(r, next((a[f] for f in source_fields if f in a), None)) for r, a in match]
            if values and all(v == row[field] for _, v in values):
                findings[field] = ("STATIC_STATE", [*key, model_sha, field],
                                   {"source_rules": [r for r, _ in values]})

    def uv(self, sid, row, findings):
        if sid != 683:
            return
        key = self.uv_key(row)
        m = one(self.shards, key)
        path = model_path(row["model"])
        hashes = self.pins_by_path[path]
        if not m or row != m[1] or len(hashes) != 1:
            return
        (blob,) = hashes
        proof = self.variants.get((state_path(row["texture_id"]), row["property"], path), ())
        if not proof:
            return
        for field in row:
            if field.startswith(("R007_", "R012_")) or field in {
                "source_uv_rectangle", "world_direction_changed", "UV_corner_coordinates_changed"
            }:
                findings[field] = ("LEDGER_PROJECTION", ["R012-UV", path, blob, *key, field],
                                   {"archived_corrections": m[0], "state_rules": [r for r, _, _ in proof]})

    @lru_cache(maxsize=10)
    def style_entry(self, sid):
        rows = row_index(self.e.rows((sid,)), lambda r: asset_key(self.e, r))
        return {key: (v[0][0][1], v[0][1]) for key, v in rows.items() if len(v) == 1}

    def trapdoor(self, row, findings):
        name = row["wood"] + "_trapdoor"
        key = (name, row["key"], row["variant_model"], row["local_face"])
        proof = one(self.rotated_faces, key)
        state = state_path(name)
        model = model_path(row["variant_model"])
        provider = model_path(row["model_template"])
        require(row["runtime_verified"] == "false", ("unexpected trapdoor runtime claim", key))
        if not (proof and self.e.pinned(state, row["source_blockstate_sha"]) and
                self.e.pinned(model, row["leaf_sha"]) and self.e.pinned(provider, row["template_sha"])):
            return
        ref, prior = proof
        if row["model_template"] != prior["template"]:
            return
        aliases = {"rotation_x": "block_x_rotation", "rotation_y": "block_y_rotation",
                   "world_normal": "world_face_normal", "world_cullface": "world_cullface",
                   "local_face": "source_face", "UV_rotation": "source_uv_rotation"}
        for field, alias in aliases.items():
            if row[field] == prior[alias]:
                findings[field] = ("LEDGER_PROJECTION", ["trapdoor-static", state, row["source_blockstate_sha"],
                                                        model, row["leaf_sha"], provider, row["template_sha"], *key, field],
                                   {"R006_oriented_face": ref})

    def vertex(self, row, findings):
        key = subset(row, ("texture_id", "property", "variant_index", "source_model", "local_face"))
        ref = one(self.uv_r012, key)
        context = one(self.vertex_context, (*key[:3], key[-1]))
        model = model_path(row["source_model"])
        hashes = self.pins_by_path[model]
        if not ref or not context or len(hashes) != 1:
            return
        peer = ref[1]
        if row["world_face"] != peer["R012_world_face"] or context[1].get("world_face", peer["R012_world_face"]) != row["world_face"]:
            return
        permutation = peer["R012_world_vertex_to_source_vertex_mapping"].split(":")
        idx = int(row["canonical_world_vertex_index"])
        if sorted(permutation) != ["0", "1", "2", "3"] or not 0 <= idx < 4:
            return
        if permutation[idx] != row["source_local_vertex_index"]:
            return
        for field in ("local_face", "world_face", "canonical_world_vertex_index"):
            findings[field] = ("LEDGER_PROJECTION", ["R014-vertex", model, next(iter(hashes)), *key,
                                                    row["source_local_vertex_index"], field],
                               {"R012_uv": ref[0], "R014_context": context[0]})

    def assembly_jsonl(self, sid, row, tokens):
        key = subset(row, ("blockstate_path", "blockstate_sha", "state_id"))
        matches = [hits[0][0] for sid_, hits in self.jsonl_copies.get(key, {}).items()
                   if sid != sid_ and len(hits) == 1 and encoded(row) == encoded(hits[0][1])]
        if not matches:
            return None
        if len(tokens) == 1 and tokens[0] in ("structure", "model_option_count"):
            return "STATIC_STATE", [*key, tokens[0]], {"assembly_archive_counterpart": matches}
        if len(tokens) == 5 and tokens[0] == "simultaneous_model_groups" and tokens[2] == "alternatives":
            option = get_json_value(row, tokens[:-1])
            model = subset(option, ("model_path", "model_git_sha"))
            fields = {"x_explicit", "y_explicit", "uvlock_explicit", "weight_explicit", "x", "y", "uvlock", "weight",
                      "choice_count", "alternative_not_simultaneous"}
            if self.e.pinned(*model) and tokens[-1] in fields:
                return "STATIC_STATE", [*key, *model, option["rule_index"], option["choice_index"], tokens[-1]], {
                    "assembly_archive_counterpart": matches}
        return None

    def rotated(self, row, findings):
        key = self.rotation_key(row)
        path = model_path(row["model_ref"])
        state = state_path(row["blockstate"])
        state_row = one(self.state_by_id, row["state_id"])
        if not self.e.pinned(path, row["model_source_sha"]) or not state_row or len(self.pins_by_path[state]) != 1:
            return
        matches = self.faces.get(key, ())
        if not matches or any(any(m[k] != row[k] for k in ("template", "block_x_rotation", "block_y_rotation",
                                                            "blockstate", "kind")) for _, m in matches):
            return
        if state_row[1]["properties"] != row["properties"]:
            return
        support = {"state": state_row[0], "archived_faces": [ref for ref, _ in matches]}
        bounds = {}
        for axis in "xyz":
            for name, combine in (("min", min), ("max", max)):
                field = f"world_{axis}_{name}"
                if Decimal(row[field]) == combine(Decimal(m[field]) for _, m in matches):
                    bounds[field] = row[field]
        face_ids = {subset(m, ("element_index", "source_face")) for _, m in matches}
        if len(face_ids) == len(matches) == int(row["projected_faces"]):
            bounds["projected_faces"] = row["projected_faces"]
        for field in ("block_x_rotation", "block_y_rotation", "template", "properties", *bounds):
            findings[field] = ("LEDGER_PROJECTION", [state, next(iter(self.pins_by_path[state])),
                                                    path, row["model_source_sha"], *key, field], support)

    def transition(self, row, findings):
        key = self.transition_key(row)
        m = one(self.endpoints, key)
        if not m:
            return
        blob = row["source_blockstate_sha"]
        pinned_states = [p for p, h in self.e.pins if h == blob and "/blockstates/" in p]
        if len(pinned_states) != 1:
            return
        field_map = {angle + "_rotation_changed": "source_static_" + angle + "_rotation_changed"
                     for angle in ("x", "y", "z")}
        for field in field_map:
            if exact_alias(row, m[1], field_map, field):
                findings[field] = ("LEDGER_PROJECTION", ["static-transition", pinned_states[0], blob, *key, field],
                                   {"endpoint_geometry": m[0]})

    def json_proofs(self, sid, obj):
        exact = {path: ref for path, ref in original_records(obj, self.original).items() if ref[1][0] != sid}
        if sid not in (1999, 2000):
            return exact, {}
        styles = {}
        for pos, row in enumerate(obj["styles"]):
            m = one(self.styles, style_key(row))
            if m and same_style(self.e, m[1], row):
                styles[str(pos)] = m
        return exact, styles


MOD_RGBA = {
    348: range(356, 360),
    363: range(371, 376),
    388: range(389, 395),
}
MOD_RGBA_KEYS = ("leaf", "leaf_sha", "element_index", "face", "png_name", "png_sha")


def face_uv(value):
    from fractions import Fraction
    return tuple(Fraction(x) for x in value.split("|")) if value else ()


class Mods:
    def __init__(self, e, work):
        self.e = e
        self.db = self.open_saved(192, work)
        self.comparison = self.open_saved(528, work)
        self.uv_db = {sid: self.open_saved(sid, work) for sid in (435, 488)}
        self.face_match_columns = ("rule_index", "option_index", "element_index", "direction", "slot", "resource_id",
                                   "uv", "uv_rotation", "rgba_sha256")
        compare_rows = self.comparison.execute("select case_id," + ",".join(self.face_match_columns) + " from face")
        self.compared = Counter(tuple(raw_scalar(v) for v in row) for row in compare_rows)
        self.compared_csv = row_index(e.rows((501,)), lambda row: (row["case"], *subset(row, self.face_match_columns)))
        self.uv_matches = {}
        uv_query = ("select case_id,rule_index,option_index,element_index,direction,texture_id,uv,status,"
                    "frames,density_u,density_v,frame0_rgba_sha256 from comparison_face")
        for sid, db in self.uv_db.items():
            self.uv_matches[sid] = Counter(tuple(raw_scalar(v) for v in row) for row in db.execute(uv_query))
        self.model = {r[0]: r[1:] for r in self.db.execute("select model_key,source_id,resource_id,sha from model")}
        self.model_by_name = defaultdict(list)
        for k, (mod, name, blob) in self.model.items():
            self.model_by_name[(mod, name, blob)].append(k)
        self.model_by_sha = defaultdict(list)
        for k, (mod, name, blob) in self.model.items():
            self.model_by_sha[(mod, blob)].append(k)
        self.templates = set(e.select(lambda p, kind: kind == "TABLE" and "/v20/" in p and
                                     ("template_face_source_batch_" in p or "69_templates_1362_original_faces" in p)))
        self.modpins = dict(self.db.execute("select id,pin from source"))
        self.geom = dict(self.db.execute("select model_key,provider_key from geometry"))
        self.face = {r[:3]: r[3:] for r in self.db.execute(
            "select provider_key,cast(element_index as text),direction,slot,uv,uv_rotation from face")}
        self.slot = {r[:2]: r[2] for r in self.db.execute("select model_key,slot,texture_id from model_slot")}
        self.texture = {r[0]: r[1:] for r in self.db.execute("select id,resource_id,sha from texture")}
        self.matches = {}
        for primary, split in MOD_RGBA.items():
            # The retained split can differ in column order or include unrelated records.
            group = row_index(e.rows((primary,)), lambda r: subset(r, MOD_RGBA_KEYS))
            self.matches[primary] = row_index(e.rows(split), lambda r: subset(r, MOD_RGBA_KEYS))
            for sid in split:
                self.matches[sid] = group
        self.log = {}
        for sid, version, summary in ((538, "1.21.1", 548), (539, "1.21.11", 548),
                                      (542, "1.21.1", 544), (543, "1.21.11", 544)):
            expected = e.obj(summary)["captures"][version]
            raw = e.decoded(sid)
            names, rows = e.table(sid)
            require(names == ["kind", "case", "key", "value"], (sid, names))
            require(hashlib.sha256(raw).hexdigest() == expected["sha256"], (sid, "runtime sha"))
            require(expected["rows"] in (len(rows), len(rows) + 1), (sid, "runtime count"))
            frequencies = Counter(subset(r, ("kind", "case", "key")) for r in rows.values())
            self.log[sid] = (version, summary, expected["sha256"], frequencies)

    def open_saved(self, sid, folder):
        filename = folder / f"evidence-{sid}.sqlite"
        payload = self.e.decoded(sid)
        if filename.exists():
            with filename.open("rb") as stream:
                require(hashlib.file_digest(stream, "sha256").digest() == hashlib.sha256(payload).digest(),
                        (sid, "local evidence mismatch"))
        else:
            filename.write_bytes(payload)
        return readonly(filename)

    def scoped_mod_face(self, row):
        leaf, leaf_sha, element, direction = subset(row, ("leaf", "leaf_sha", "element_index", "face"))
        model_id = "another_furniture:block/" + leaf
        candidates = self.model_by_name.get(("AF", model_id, leaf_sha), ())
        if len(candidates) != 1:
            return None
        model, = candidates
        provider = self.geom.get(model)
        if provider not in self.model:
            return None
        mod, provider_resource, provider_sha = self.model[provider]
        source_sha = row.get("parent_sha") or row.get("parent_template_sha")
        declared_parent = row.get("parent") or row.get("parent_template")
        if (mod != "AF" or source_sha != provider_sha or
                provider_resource not in {"another_furniture:block/" + declared_parent,
                                          "another_furniture:block/template/" + declared_parent}):
            return None
        face = self.face.get((provider, element, direction))
        if face is None or row.get("raw_slot") != face[0]:
            return None
        tx = self.slot.get((model, face[0]))
        if tx is None and face[0].startswith("#"):
            tx = self.slot.get((model, face[0][1:]))
        resource, txsha = self.texture.get(tx, (None, None))
        if resource != (row.get("png_name") or row.get("resolved_texture")):
            return None
        if row.get("png_sha", txsha) != txsha:
            return None
        uv = next((row[k] for k in ("original_uv", "uv_raw", "source_uv", "uv") if k in row), None)
        rotation = next((row[k] for k in ("face_uv_rotation", "original_uv_rotation") if k in row), None)
        if uv is None or rotation is None or face_uv(uv) != face_uv(face[1]) or rotation != str(face[2]):
            return None
        return (self.modpins["AF"], model, leaf_sha, provider, provider_sha, element, direction, tx, txsha)

    def row_proofs(self, sid, loc, row):
        findings = {}
        if sid == 501:
            key = (row["case"], *subset(row, self.face_match_columns))
            if row["rgba_sha256"] and row["resource_id"] and self.compared[key] == 1:
                findings["direction"] = ("LEDGER_PROJECTION", ["1-5-static-comparison-face", *key[:5]],
                                         {"comparison_database": 528})
        if sid in self.log:
            version, summary, capture_sha, frequencies = self.log[sid]
            key = subset(row, ("kind", "case", "key"))
            if frequencies[key] == 1 and all(key):
                findings["value"] = ("RUNTIME_LOG", [version, capture_sha, *key],
                                     {"manifest": summary, "capture_record": loc})
        if sid in self.matches:
            keys = subset(row, MOD_RGBA_KEYS)
            counterpart = one(self.matches[sid], keys)
            subject = self.scoped_mod_face(row)
            if counterpart and subject:
                ref, match = counterpart
                evidence_fields = {
                    "parent", "face", "uv_zero_area", "uv_reversed", "original_uv", "uv_raw", "source_uv",
                    "face_uv_rotation", "raw_slot", "pixel_x0", "pixel_x1", "pixel_y0", "pixel_y1",
                    "integer_pixel_uv", "inside_png_bounds", "uv_integer_aligned", "uv_inside_png",
                    "pixel_integer_aligned", "png_bounds_valid", "rect_texels", "visible_texels",
                    "transparent_texels", "partial_alpha_texels", "visible_rgba_colors",
                    "mean_visible_r", "mean_visible_g", "mean_visible_b",
                }
                for field in evidence_fields & row.keys() & match.keys():
                    if row[field] == match[field]:
                        findings[field] = ("MOD_FACE", [*subject, field], {"mod_database": 192, "parallel_ledger": ref})
        if sid in (350, 368):
            subject = self.scoped_mod_face(row)
            if subject:
                for field in ("face", "raw_slot", "parent_template", "original_uv", "uv",
                              "face_uv_rotation", "original_uv_rotation", "resolved_texture"):
                    if field in row:
                        findings[field] = ("MOD_FACE", [*subject, field], {"mod_database": 192})
        if sid in self.templates:
            candidates = self.model_by_sha[("AF", row["template_sha"])]
            definitions = [k for k in candidates if self.model[k][1] in {
                "another_furniture:block/" + row["template"],
                "another_furniture:block/template/" + row["template"],
            }]
            if len(definitions) == 1:
                model, = definitions
                key = (model, row["element_index"], row["face"])
                face = self.face.get(key)
                if face and row["face_texture_ref"] == face[0] and face_uv(row["uv"]) == face_uv(face[1]):
                    findings["face"] = ("MOD_FACE", [self.modpins["AF"], row["template_sha"], *key],
                                        {"mod_database": 192})
        if sid == 442:
            m, elm, direction = subset(row, ("model_key", "element_index", "direction"))
            provider = self.geom.get(m)
            model = self.model.get(m)
            parent = self.model.get(provider)
            f = self.face.get((provider, elm, direction))
            if model and parent and f and (model[1], model[2]) == subset(row, ("model_ref", "model_sha")):
                if (parent[1], parent[2]) == subset(row, ("parent_ref", "parent_sha")):
                    if f[0] == row["texture_slot"] and face_uv(f[1]) == face_uv(row["uv"]):
                        findings["direction"] = (
                            "MOD_FACE", [self.modpins[model[0]], m, model[2], provider, parent[2], elm, direction],
                            {"mod_database": 192})
        return findings

    def embedded(self, sid, section, row, field):
        if field != "direction":
            return None
        if sid == 528 and section == "table:face":
            key = (row["case_id"], *subset(row, self.face_match_columns))
            if row["rgba_sha256"] and row["resource_id"] and self.compared[key] == 1:
                ref = one(self.compared_csv, key)
                if ref:
                    return ("LEDGER_PROJECTION", ["1-5-static-comparison-face", *key[:5]],
                            {"comparison_database": sid, "paired_face_ledger": ref[0]})
        if sid in (435, 488) and section == "table:comparison_face":
            other = 435 if sid == 488 else 488
            key = subset(row, ("case_id", "rule_index", "option_index", "element_index", "direction",
                               "texture_id", "uv", "status", "frames", "density_u", "density_v", "frame0_rgba_sha256"))
            if row["frame0_rgba_sha256"] and all(self.uv_matches[k][key] == 1 for k in (sid, other)):
                return ("LEDGER_PROJECTION", ["1-4-comparison-face", *key[:7]],
                        {"exact_native_database_pair": [435, 488]})
        return None


def checkpoint_pending(base, checkpoint):
    cache = sqlite3.connect(checkpoint, uri=True)
    cache.execute("pragma temp_store=file")
    cache.execute("create table if not exists metadata(key text primary key,value text)")
    prev = cache.execute("select value from metadata where key='base_sha'").fetchone()
    if prev:
        require(prev == (BASE_SHA,), "pending checkpoint from a different baseline")
    else:
        exists = cache.execute("select 1 from sqlite_schema where name='pending'").fetchone()
        if not exists:
            cache.execute("attach database ? as original", (base.resolve().as_uri() + "?mode=ro&immutable=1",))
            cache.executescript("""
                create table pending as select source_id,section,locator,column_index,field,pointer,value,bulk11_status
                from original.org3bq_pending;
                create index pending_source on pending(source_id,section,locator);
            """)
        require(cache.execute("select count(*) from pending").fetchone() == (PENDING,), "pending denominator")
        cache.execute("insert into metadata values('base_sha',?)", (BASE_SHA,))
        cache.commit()
    return cache


def get_json_value(obj, tokens):
    for token in tokens:
        obj = obj[int(token)] if isinstance(obj, list) else obj[token]
    return obj


def check_json(sid, pointers, obj, prepared):
    exact, styles = prepared
    tok = pointer_tokens(pointers[0])
    if not exact and not styles:
        return None
    for i in range(len(tok) - 1, 0, -1):
        m = exact.get(tuple(tok[:i]))
        if m:
            key, ref = m
            require(encoded(get_json_value(obj, tok)) == encoded(json.loads(pointers[1])), (sid, tok))
            return "PINNED_DECLARATION", [*key, tok[i:]], {"archived_source": ref}
    if len(tok) == 3 and tok[0] == "styles" and tok[2] in STYLE_GEOMETRY:
        m = styles.get(tok[1])
        if m:
            original = get_json_value(obj, tok)
            require(encoded(original) == encoded(json.loads(pointers[1])), (sid, tok))
            if raw_scalar(original) == m[1].get(tok[2]):
                return "STYLE_REPLAY", [*style_key(m[1]), tok[2]], {"F_style_row": m[0]}
    return None


def stage_one(e, vanilla, mods, sid, pending):
    path, _, stage, format_ = e.info[sid]
    rejects = Counter()
    new = []
    recently = None
    proofs = {}
    data = None
    embedded = {}
    if format_ == "TABLE":
        fields, data = e.table(sid)
    elif format_ == "JSON" and path.endswith(".jsonl"):
        data = e.jsonl(sid)
    elif format_ == "JSON":
        data = e.obj(sid)
        prepared = vanilla.json_proofs(sid, data)
    for section, loc, col, field, pointer, value, _ in pending:
        finding = None
        if data is not None and section == "table":
            row = data[loc]
            require(fields[col] == field and row[field] == value, (sid, loc, field, "address mismatch"))
            if recently != loc:
                proofs = (vanilla.row_proofs(sid, loc, row) if stage in ("1-1", "1-2")
                          else mods.row_proofs(sid, loc, row))
                recently = loc
            finding = proofs.get(field)
            if finding is None and stage == "1-2" and report_family(path):
                finding = lineage_match(e, vanilla.lineage, sid, loc, field, row)
        elif format_ == "SQLITE" and section in {"table:face", "table:comparison_face"} and sid in (435, 488, 528):
            if section not in embedded:
                stored_fields, = e.conn.execute(
                    "select fields from extraction_section where source_id=? and section=?", (sid, section)).fetchone()
                names = json.loads(stored_fields)
                records = {
                    l: dict(zip(names, (v for _, v in json.loads(p)), strict=True))
                    for l, p in e.conn.execute("select locator,payload from source_record where source_id=? and section=?",
                                               (sid, section))
                }
                embedded[section] = names, records
            names, records = embedded[section]
            row = records[loc]
            require(names[col] == field and row[field] == value, (sid, loc, field))
            finding = mods.embedded(sid, section, row, field)
        elif section == "jsonl" and pointer and data is not None:
            tokens = pointer_tokens(pointer)
            require(encoded(get_json_value(data[loc], tokens)) == encoded(json.loads(value)), (sid, loc, pointer))
            finding = vanilla.assembly_jsonl(sid, data[loc], tokens)
        elif format_ == "JSON" and section == "json" and pointer:
            finding = check_json(sid, (pointer, value), data, prepared)
        if finding:
            contract, subject, evidence = finding
            address = (sid, section, loc, pointer if pointer is not None else col)
            require(address[-1] is not None, address)
            new.append((pointer is not None, (*address, contract, encoded(subject), "BULK12_RELATION", encoded(evidence))))
        else:
            if section.startswith("table:"):
                reason = "embedded_table_no_validated_crosswalk"
            elif section in ("json", "jsonl"):
                reason = "json_no_pinned_matching_record_for_pointer"
            else:
                reason = "field_no_corroborated_subject_or_value"
            rejects[reason] += 1
    return new, rejects


def review(base, work):
    require(sha(base) == BASE_SHA, "Bulk11 checksum")
    work.mkdir(exist_ok=True)
    cache = checkpoint_pending(base, work / "pending.sqlite")
    cache.executescript("""
        create table if not exists found_tabular(source_id,section,locator,position,contract,subject_key,status,evidence_json,
            primary key(source_id,section,locator,position)) without rowid;
        create table if not exists found_json(source_id,section,locator,position,contract,subject_key,status,evidence_json,
            primary key(source_id,section,locator,position)) without rowid;
        create table if not exists review(source_id integer primary key,examined integer,reasons text,error text);
    """)
    e = Evidence(base)
    vanilla = Vanilla(e)
    mods = Mods(e, work)
    todo = list(cache.execute(
        "select p.source_id,count(*) from pending p left join review r using(source_id) "
        "where r.source_id is null group by p.source_id order by count(*) desc,p.source_id"))
    for ordinal, (sid, n) in enumerate(todo, 1):
        pending = cache.execute(
            "select section,locator,column_index,field,pointer,value,bulk11_status from pending where source_id=? "
            "order by section,locator,column_index,pointer", (sid,))
        try:
            new, hold = stage_one(e, vanilla, mods, sid, pending)
        except (ValueError, AttributeError, IndexError, KeyError, TypeError, ArithmeticError, csv.Error, sqlite3.Error) as err:
            with cache:
                cache.execute("insert into review values(?,?,?,?)", (sid, 0, "{}", repr(err)))
            print("source deferred", sid, repr(err), flush=True)
            continue
        require(len(new) + sum(hold.values()) == n, (sid, n))
        with cache:
            for is_json, table in ((False, "found_tabular"), (True, "found_json")):
                cache.executemany(f"insert into {table} values(?,?,?,?,?,?,?,?)",
                                  (record for flag, record in new if flag == is_json))
            cache.execute("insert into review values(?,?,?,null)", (sid, n, encoded(hold)))
        if len(new) or ordinal % 50 == 0:
            print("source", ordinal, "/", len(todo), sid, e.info[sid][2], "reviewed", n, "identified", len(new),
                  flush=True)
    receipt = work / "checked_sources.json"
    earlier = json.loads(receipt.read_text()) if receipt.exists() else []
    receipt.write_text(encoded(sorted(e.checked | set(earlier))) + "\n")
    return cache, e


def publish(base, work, output):
    cache, e = review(base, work)
    output.mkdir(exist_ok=True)
    db = output / "minecraft_research_master.sqlite"
    require(not db.exists(), "output already exists")
    tabular = "found_tabular"
    json_table = "found_json"
    new = sum(cache.execute(f"select count(*) from {t}").fetchone()[0] for t in (tabular, json_table))
    require(new > 0, "no corroborated addresses")
    temp = db.with_suffix(".partial.sqlite")
    require(not temp.exists(), "partial database already exists")
    shutil.copyfile(base, temp)
    with sqlite3.connect(temp) as out:
        out.execute("pragma foreign_keys=on")
        out.executescript("BEGIN IMMEDIATE;" + SQL)
        out.executemany("insert into org3br_contract values(?,?)", CONTRACTS.items())
        for target, source in (("org3br_tabular", tabular), ("org3br_json", json_table)):
            out.executemany(f"insert into {target} values(?,?,?,?,?,?,?,?)",
                            cache.execute(f"select * from {source} order by source_id,section,locator,position"))
    out.close()
    temp.replace(db)
    digest = sha(db)
    cache.executescript("""
      create temp view learned as
        select source_id,section,locator,position,null pointer,contract from found_tabular
        union all select source_id,section,locator,null,position,contract from found_json;
    """)
    counts = Counter()
    by_stage = Counter()
    by_source = Counter()
    for sid, section, contract, n in cache.execute(
            "select source_id,section,contract,count(*) from learned group by 1,2,3"):
        counts[contract] += n
        by_stage[e.info[sid][2]] += n
        by_source[(sid, section)] += n
    stage_review = Counter()
    errors = []
    reasons = Counter()
    reason_by_source = {}
    for sid, num, reject, error in cache.execute("select * from review order by source_id"):
        stage_review[e.info[sid][2]] += num
        decision = json.loads(reject)
        reasons.update(decision)
        if decision:
            reason_by_source[sid] = decision
        if error:
            errors.append([sid, e.info[sid][0], error])
    reviewed = sum(stage_review.values())
    require(sum(counts.values()) == new and sum(reasons.values()) == reviewed - new, "review totals")
    with (output / "remaining_by_source.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("path", "section", "positions", "hold_reason"))
        for sid, sec, n in cache.execute(
                "select source_id,section,count(*) from pending group by source_id,section order by count(*) desc,source_id,section"):
            remaining = n - by_source[(sid, sec)]
            require(remaining >= 0, (sid, sec))
            if remaining:
                writer.writerow((e.info[sid][0], sec, remaining, "SOURCE_ERROR" if
                                 any(sid == item[0] for item in errors) else "NO_VALIDATED_BULK12_EVIDENCE"))
    audit = {
        "baseline_head": BASE_HEAD, "baseline_sha256": BASE_SHA, "database_sha256": digest,
        "database_bytes": db.stat().st_size, "sqlite_version": sqlite3.sqlite_version,
        "total": TOTAL, "previous_identified": PREVIOUS, "previous_pending": PENDING,
        "reviewed": reviewed, "new_identified": new, "identified": PREVIOUS + new, "remaining": PENDING - new,
        "new_by_contract": dict(counts), "new_by_stage": dict(by_stage), "reviewed_by_stage": dict(stage_review),
        "new_by_source": [[sid, e.info[sid][0], sec, n] for (sid, sec), n in sorted(by_source.items())],
        "hold_categories": dict(reasons), "hold_categories_by_source": reason_by_source, "failed_sources": errors,
        "sources_with_git_blob_verified": json.loads((work / "checked_sources.json").read_text()),
    }
    (output / "organize_3b_bulk12_audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("published locally", reviewed, new, digest, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--review-only", action="store_true")
    args = parser.parse_args()
    if args.review_only:
        review(args.baseline, args.work)
    else:
        publish(args.baseline, args.work, args.output)


if __name__ == "__main__":
    main()
