"""Reconcile the two historical Bulk13 candidate sets with the exact Bulk17 database."""
import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

from checkpoint_3b_bulk15 import write_json
from organize_3b_bulk12 import encoded, require, sha
from subject_3b_index import SharedEvidence, SubjectIndex, verify_base

FIELD = "F3_visual_vs_geometry_interpretation"
SOURCE = 1992
GEOMETRY, TEXTURES, STYLE, FRAMES = 2013, 2018, 2021, 1993
CONTRACT = "INDEX_F3_ARCHIVED_INTERPRETATION"


def original_key(row):
    return tuple(row.get(k) for k in ("source_id", "section", "locator", "column_index", "pointer"))


def unique(rows, address):
    result = {}
    for row in rows:
        key = address(row)
        require(key not in result, ("duplicate historical candidate address", key))
        result[key] = row
    return result


def reconcile(archive, diff_path, recovered):
    diff = json.loads(diff_path.read_text())
    require(sha(archive) == diff["original_zip_sha256"], "original ZIP checksum")
    with ZipFile(archive) as z:
        require(z.testzip() is None, "archive CRC")
        checksums = dict(line.split("  ", 1)[::-1] for line in z.read("SHA256SUMS.txt").decode().splitlines())
        require(set(checksums) | {"SHA256SUMS.txt"} == set(z.namelist()), "complete archive checksum list")
        for name, expected in checksums.items():
            require(hashlib.sha256(z.read(name)).hexdigest() == expected, name)
        original = unique(map(json.loads, z.read("bulk13_candidate_delta.jsonl").splitlines()), original_key)
        preflight = json.loads(z.read("bulk13_candidate_preflight.json"))
        audit = json.loads(z.read("bulk13_candidate_audit.json"))
        require(preflight["candidate_addresses"] == audit["candidate_count"] == len(original), "archived candidate totals")
    manifest = json.loads(recovered.with_name("increment_manifest.json").read_text())
    require(sha(recovered) == manifest["delta_sha256"], "independent recovery delta checksum")
    with gzip.open(recovered, "rt", encoding="utf-8") as stream:
        recovery = unique(map(json.loads, stream), lambda row: tuple(row[:5]))
    shared = original.keys() & recovery.keys()
    mismatches = [key for key in shared if original[key]["value"] != recovery[key][5]]
    only = original.keys() - recovery.keys()
    rec_only = recovery.keys() - original.keys()
    require(not mismatches and not diff["shared_value_mismatches"], "matched archived research values")
    require(unique(diff["original_only"], original_key) == {k: original[k] for k in only}, "original-only records")
    require(unique(diff["recovered_only"], lambda r: tuple(r[:5])) == {k: recovery[k] for k in rec_only}, "recovery-only records")
    counts = dict(original_count=len(original), recovered_count=len(recovery), shared_count=len(shared),
                  shared_value_mismatch_count=len(mismatches), original_only_count=len(only), recovered_only_count=len(rec_only))
    require(all(diff[k] == n for k, n in counts.items()), "recomputed archive population")
    require(all(k[0] == SOURCE for k in only | rec_only), "difference source")
    return original, recovery, only, rec_only, counts | {
        "original_zip_sha256": sha(archive), "difference_json_sha256": sha(diff_path),
        "independent_recovery_delta_sha256": sha(recovered), "original_zip_members_checksummed": len(checksums),
    }


def keyed(rows, fields):
    result = defaultdict(list)
    for loc, row in rows.items():
        result[tuple(row[f] for f in fields)].append((loc, row))
    return result


class Interpretation:
    def __init__(self, index):
        self.idx = index
        self.e = index.e
        fields = ("model_path", "model_sha")
        self.rows = {sid: keyed(self.e.table(sid)[1], fields) for sid in (GEOMETRY, TEXTURES, STYLE)}
        self.frames = keyed(self.e.table(FRAMES)[1], ("original_PNG_path", "original_PNG_git_sha", "first_frame_RGBA_SHA256"))

    def checked(self, row, candidate):
        value = row[FIELD]
        value_digest = hashlib.sha256(value.encode()).hexdigest()
        scope = row["F3_visual_vs_geometry_type"]
        p = self.idx.vanilla_asset(row["model_path"], row["model_sha"])
        matches = [self.rows[sid][row["model_path"], row["model_sha"]] for sid in (GEOMETRY, TEXTURES, STYLE)]
        if not p or any(len(group) != 1 for group in matches):
            return None, "Unique pinned model and matching F geometry, texture and F3 style rows."
        (gl, g), (tl, t), (sl, s) = (group[0] for group in matches)
        refs = [(GEOMETRY, gl), (TEXTURES, tl), (STYLE, sl)]
        if (s["F3_visual_type"], s["F3_explicit_unresolved"], s["E_exception"]) != (
                scope, row["F3_explicit_unresolved"], row["E_exception"]):
            return None, "Consistent F3 interpretation category, unresolved condition and renderer exception."
        if (row["F3_claim_level"], row["F3_source_visual_status"], row["F3_style_scope_accepted"],
            s["F3_actual_game_renderer"], s["F3_semantic_identity_certified"], s["F3_source_observed"]) != (
                "SOURCE_PIXEL_FIRST_FRAME_AND_STATIC_MODEL_ONLY", "FIRST_FRAME_PNG_VISUAL_LINK_VERIFIED",
                "true", "UNVERIFIED", "NO", "YES_8_CONTACT_SHEETS_ALL_PNG"):
            return None, "Explicit F3 first-frame static scope and screening status."
        linked = json.loads(row["PNG_path_sha_firstframe_json"])
        bound = {(p["path"], p["sha"]) for p in json.loads(t["F_original_PNG_paths_sha_json"])}
        if not linked or len(linked) != int(s["F3_linked_PNG_count"]):
            return None, "Complete first-frame PNG links in the retained F3 style scope."
        alphas = []
        for png in linked:
            key = png["path"], png["sha"], png["first_frame_sha256"]
            framed = self.frames[key]
            if (len(framed) != 1 or not self.idx.vanilla_asset(*key[:2]) or key[:2] not in bound):
                return None, "Unique pinned source PNG binding and matching first-frame digest."
            fl, f = framed[0]
            if (not f["visual_contact_status"].startswith("FIRST_FRAME_DIRECTLY_DISPLAYED")
                or float(f["first_frame_alpha_coverage"]) != float(png["alpha"])
                or str(png["contact_sheet"]) not in re.split(r"[|,; ]+", s["F3_contact_sheet_ids"])):
                return None, "Matching archived first-frame alpha, screening status and contact-sheet assignment."
            alphas.append(float(f["first_frame_alpha_coverage"]))
            refs.append((FRAMES, fl))
        roles = [("leaf", p)]
        if scope == "E_PARTICLE_SOURCE_PNG_NOT_RENDERER":
            ok = (row["E_exception"],row["F3_explicit_unresolved"],value_digest) == ("true","E_RENDERER_NOT_VERIFIED",
                  "6821a66ee520d32d4bb2fb99caa265c251ac171a28265b96c6159bafb366a0e5")
        else:
            geometry = self.idx.x.geometry(p[2:])
            provider_path = row["geometry_provider_path"]
            archived_sha = row["geometry_provider_sha"]
            if not geometry or not geometry[2]:
                return None, "Independently pinned parent chain and geometry provider."
            discovered_path, discovered_sha = geometry[2][0]
            q = self.idx.vanilla_asset(discovered_path, discovered_sha)
            if (not q or discovered_path != provider_path or (archived_sha and discovered_sha != archived_sha)
                or any(r["geometry_provider_path"] != provider_path or
                       r["geometry_provider_sha"] not in ("", discovered_sha) for r in (g,s))):
                return None, "Same inherited geometry provider and blob in the source chain and both retained ledgers."
            if not archived_sha:
                archived_chain=json.loads(s["parent_chain_json"])
                actual_chain=[pin for pin,_,_ in geometry[1]]
                if len(archived_chain)>len(actual_chain) or any(
                    old["path"]!=path or old.get("sha") not in (None,"",blob)
                    for old,(path,blob) in zip(archived_chain,actual_chain)
                ) or not any(old["path"]==discovered_path for old in archived_chain):
                    return None, "Pinned provider and explicit archived path for each recorded ancestor."
            roles.append(("provider",q))
            refs.extend(tuple(r) for r in geometry[3]["source_definitions"])
            refs.append(tuple(geometry[3]["B_effective_geometry"]))
            elements = geometry[2][2]["elements"]
            if str(len(elements)) != row["element_count"] or str(len(elements)) != g["element_count"]:
                return None, "Complete element count in the provider and geometry ledger."
            if scope == "SOURCE_PIXEL_DETAIL_ON_FULL_CUBOID":
                shape = (len(elements) == 1 and elements[0]["from"] == [0,0,0]
                         and elements[0]["to"] == [16,16,16] and not elements[0].get("rotation"))
                ok = shape and ((all(a == 1 for a in alphas) and value_digest ==
                    "0b9f47aec9376197355d3ccb85b1b5c0af875287ef7f4118eb19012c00c12030") or
                    (any(a < 1 for a in alphas) and value_digest ==
                    "141a4eda387d02695481768b6cf5f201a4902bd58d09580af2a66a785af1155e"))
            elif scope == "SOURCE_THIN_PLANE_WITH_PNG_SILHOUETTE":
                shape = any(min(abs(a-b) for a,b in zip(el["from"],el["to"])) <= 1 for el in elements)
                ok = shape and int(g["zero_elements"]) + int(g["thin_elements"]) > 0 and (
                    (any(a < 1 for a in alphas) and value_digest ==
                     "c817b9949119fb83ecd82ab0ced3d7397e56a33c5608c553e839cb00b978272b") or
                    (all(a == 1 for a in alphas) and value_digest ==
                     "b81c2af4a20b3fed6cd299e7b7881b6c177e0dbd816623f71e6486f4688c388a"))
            elif scope == "SOURCE_MULTI_CUBOIDS_WITH_PIXEL_SURFACE":
                ok = len(elements) > 1 and value_digest == (
                    "8371d0ebe436eb185041037df3580e0d7880e2b850669a259425f44a92735b03")
            elif scope == "SOURCE_BOUNDED_CUBOIDS_WITH_TEXTURE":
                data=geometry[0]
                recorded_extent=all(json.loads(r[f"{bound}_json"])==data[bound]
                                    for bound in ("bbox_min","bbox_max") for r in (g,s))
                recorded_extent=recorded_extent and all(
                    int(r["outside_elements"])==data["outside_bounds_elements"] for r in (g,s))
                ok = recorded_extent and all(
                    all(a<=b for a,b in zip(el["from"],el["to"])) for el in elements) and value_digest == (
                    "fce6d0f45f180efa08c33b6eaec64dcde8309344bc853a49a2983c78df420a94")
            else:
                ok = False
        if not ok:
            return None, "Geometry limits, PNG alpha, or exact archived interpretation scope need independent corroboration."
        if candidate and candidate["subject_key"] != ["F3-model-record", list(p[2:]), [row["geometry_provider_path"], row["geometry_provider_sha"]], FIELD]:
            return None, "Exact original candidate model, inherited provider and predicate."
        for sid, *_ in refs:
            self.e.raw(sid)
        node = self.idx.node("model_first_frame", "f3_archived_static_interpretation", roles, (scope,))
        return (node, value, sorted(set(refs))), None


def run(base, index_path, archive, diff, recovered, out):
    verify_base(base)
    original, recovery, only, rec_only, report = reconcile(archive, diff, recovered)
    e = SharedEvidence(base)
    idx = SubjectIndex(e, index_path)
    c = idx.c
    fields, rows = e.table(SOURCE)
    current = {(SOURCE, sec, loc, col, ptr): (field,value,status,contract)
               for sec,loc,col,ptr,field,value,status,contract in e.conn.execute("""
        select section,locator,column_index,pointer,field,value,bulk17_status,bulk17_contract
        from org3bw_provisional where source_id=?""", (SOURCE,))}
    pending = {tuple(row) for row in c.execute("select source_id,section,locator,column_index,pointer from pending where source_id=?", (SOURCE,))}
    classifier = Interpretation(idx)
    history = Counter()
    outcomes = Counter()
    audits = []
    def verify_interpretation(key, candidate):
        sid, sec, loc, col, _ = key
        hit, need = classifier.checked(rows[loc],candidate)
        if hit:
            node, verified, refs = hit
            idx.observed(node, {FIELD: verified}, refs)
            idx.target(node, key, FIELD)
            subject = c.execute("select kind,version,namespace,scope,canonical_key from subject where id=?", (node,)).fetchone()
            contract_key = [*subject[:4], json.loads(subject[4]), FIELD]
            c.execute("""update decisions set contract=?,subject_key=?,evidence=?,hold=null,details=null,need=null
                where (source_id,section,locator,column_index)=(?,?,?,?)""",
                (CONTRACT,encoded(contract_key),encoded({"references":refs}),sid,sec,loc,col))
            return "corroborated_static_interpretation", None
        c.execute("""update decisions set hold=?,details=?,need=?
           where (source_id,section,locator,column_index)=(?,?,?,?) and contract is null""",
           ("BULK13_CANDIDATE_NEEDS_CORROBORATION" if candidate else "NO_BULK13_CANDIDATE_PROOF",
            encoded({"original_member":candidate is not None,"criterion":need}),
            need,sid,sec,loc,col))
        return "held_independent_corroboration_needed", need

    other_f3 = Counter()
    with c:
        for key in sorted(only | rec_only):
            sid, sec, loc, col, ptr = key
            field, value, status, old_rule = current[key]
            in_original = key in only
            candidate = original[key] if in_original else None
            expect = candidate["value"] if in_original else recovery[key][5]
            require(sec == "table" and fields[col] == field and rows[loc][field] == value == expect,
                    ("the archived value and both Bulk17 representations must agree", key))
            archive_group = "original_only" if in_original else "recovered_only"
            state = "held_in_bulk17" if key in pending else "identified_in_bulk17"
            history[archive_group+"_"+state] += 1
            action = "prior_identification_preserved"
            need = ""
            if key in pending and in_original and field == FIELD:
                action, need = verify_interpretation(key,candidate)
            elif key in pending:
                action = "held_existing_reason_preserved"
            outcomes[action] += 1
            audits.append((*key,field,archive_group,state,status,old_rule,action,need or ""))
        for key in sorted(pending-(only|rec_only)):
            field,value,status,old_rule = current[key]
            if field != FIELD:
                continue
            require(rows[key[2]][field]==value,"additional retained F3 value")
            action, need = verify_interpretation(key,original.get(key))
            other_f3[action] += 1
            audits.append((*key,field,"outside_symmetric_difference","held_in_bulk17",status,old_rule,action,need or ""))
        unresolved = list(c.execute("""select source_id,section,locator,column_index,pointer,details from decisions
                              where hold='ORIGINAL_BULK13_CANDIDATE_UNAVAILABLE'"""))
        for sid,sec,loc,col,ptr,details in unresolved:
            key = sid,sec,loc,col,ptr
            data = json.loads(details)
            data["original_candidate_membership"] = key in original
            c.execute("""update decisions set hold=?,details=?,need=?
                          where source_id=? and section=? and locator=? and column_index is ? and pointer is ?""",
                      ("BULK13_CANDIDATE_NEEDS_CORROBORATION" if key in original else "NO_BULK13_CANDIDATE_PROOF",
                       encoded(data), "Find a matching retained address, source identifier and value under the original scope.",
                       *key))
        c.execute("insert or replace into checkpoint values(?,?,?,?)", ("bulk13-archive-diff",SOURCE,e.info[SOURCE][1],len(only | rec_only)))
    report.update(baseline_value_mismatches=0, differences_verified=len(only | rec_only), additional_f3_review=dict(other_f3), prior_status=dict(history),
                  disposition=dict(outcomes), former_missing_archive_holds_reclassified=c.execute(
                      "select count(*) from decisions where hold='NO_BULK13_CANDIDATE_PROOF' "
                      "and json_extract(details,'$.original_candidate_membership') is not null").fetchone()[0])
    out.mkdir(parents=True,exist_ok=True)
    write_json(out/"bulk13_archive_reconciliation.json",report)
    with (out/"bulk13_address_reconciliation.csv").open("w",newline="",encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("source_id","section","locator","column_index","pointer","field","archive_group","bulk17_state",
                    "bulk17_status","bulk17_contract","disposition","needed_evidence"))
        w.writerows(audits)
    print(json.dumps(report,ensure_ascii=False),flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("base","index","archive","diff","recovered","out"):
        p.add_argument(n,type=Path)
    a = p.parse_args()
    run(a.base,a.index,a.archive,a.diff,a.recovered,a.out)
