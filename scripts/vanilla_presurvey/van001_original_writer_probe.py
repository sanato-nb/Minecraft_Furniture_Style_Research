"""Restricted VAN-001 preflight. Only summary metadata may leave the temp root."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

import van001_model_domain as model
import van001_preflight as pre
import van001_render_domain as render
import van001_state_domain as state
from van001_archive_restore import pack, restore
from van001_queue_writer import register_queue_positions
from van001_research_render_writer import ORIGINAL_SCOPE, normalized_digest, write

C, put, require = pre.c, pre.put, pre.require
SID, TASK, AID = ORIGINAL_SCOPE, "PREFLIGHT-ORIGINAL-RENDER", "original-writer-v1"
JAR_URL = "https://piston-data.mojang.com/v1/objects/ba2df812c2d12e0219c489c4cd9a5e1f0760f5bd/client.jar"
PINS = dict(
    jar="1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd",
    scope="f062658c88c404393befbe3cb7a796f6fb94a0f0",
    plan="0a6fa978c55678680e84cceeb7fc70ba18a84521",
    scope_zip="6dfdeffb90490f1a017d661574303c716f3a067730bb91d937d669e75a7725a1",
    plan_zip="fae6175034520837ca7bc4d939a0f12c6660eb48d25687267b25c29bf0a50108",
    previous_zip="a4a7c263489fe8f22e36f56171c4b9f4ece0f4a5df6501834297810c8ddf6894",
    manifest="sha256:09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6",
    config="sha256:8f441826c6dc85cc1d89810aa50909d353fd0359314b55c73fd73ad22138928d",
    archive_sha256="2ed8f2b077fb4fbca6940ed613bd09d3bb5b1f96eca5c2d906aa130dd6d88024",
    runtime_lock="fe50c306359bb3d58a3d453b7572b0c774ce4c1b46e7d31656e96ef279b07592",
)
FOREIGN_IDS = {
    "model_definition": ("object_id", "provider_id"), "model_element": ("object_id", "model_id"),
    "model_face": ("object_id", "element_id"), "geometry_instance": ("object_id", "assembly_id", "element_id"),
    "face_binding": ("object_id", "instance_id", "element_id", "face_id", "texture_id", "frame_id"),
    "model_slot": ("model_id", "texture_id"), "reference_edge": ("edge_id", "from_object_id"),
}


def fingerprint(value):
    return C.sha(pre.enc(value))


def validate_admission(admission, runtime):
    approval = json.loads((pre.D / "APPROVALS_V1.json").read_bytes())
    require(admission == {"pins": PINS, "approval": approval, "media_transfer": False},
            "original preflight approval fingerprint")
    require(approval["scope"] == "VAN-001" and approval["production_11B_authorized"] is False and
            approval["scope_git_blob"] == PINS["scope"] and approval["plan_git_blob"] == PINS["plan"] and
            all(approval["decisions"][key]["decision"] == "APPROVED" for key in ("A1", "A4")),
            "A1/A4 original preflight approval")
    require(C.git_blob(pre.SCOPE.read_bytes()) == PINS["scope"] and C.git_blob(pre.PLAN.read_bytes()) == PINS["plan"],
            "locked scope or plan")
    if runtime.get("backend") == "bmr-webgl":
        evaluation = pre.D / "RENDER_BACKEND_EVALUATION_PLAN.json"
        require(pre.digest(evaluation) == runtime["evaluation_plan_sha256"] ==
                "810e484535001d9771b6d09317723d291b8b8a2e4ead09f25d116c88802247da", "specialist trial lock")
        require(runtime["dependency_lock_sha256"] ==
                "b578273877c4c6b006b07396e75739e6ebcd169f04557a68ce7e0576cd0317ba"
                and runtime["renderer_module_sha256"] ==
                "78993bc1987038e45af1b170d9bd806123a2188cdfc57fad0177906458eafb1a"
                and runtime["bundled_sha256"] ==
                "9b023a8b21c40f2ce6daea9739c858359c90994bf48289895b6f87e2630e1ce1"
                and runtime["three_module_sha256"] ==
                "ec3ddc3897ec75288b5502057456c471c2eb7d6e7cf36140d0a5224e94a1984b"
                and runtime["browser_binary_sha256"] ==
                "bf7d8699042e0e1768ee136c19cf666371f74a39c8b6cfb246d15b3aa18c30ce"
                and runtime["browser"] == "147.0.7727.0" and runtime["node"] == "v24.22.3"
                and "SwiftShader" in runtime["gpu"] and not runtime["blocked_external_requests"],
                "specialist runtime pins")
        return
    baseline = approval["decisions"]["A1"]
    require(all(runtime[key] == PINS[key] == baseline["runtime_lock_sha256" if key == "runtime_lock" else key]
                for key in ("manifest", "config", "archive_sha256", "runtime_lock")), "approved runtime")
    require(runtime["blender"] == "4.0.2" and runtime["engine"] == "BLENDER_EEVEE" and
            "llvmpipe" in runtime["glx"]["OpenGL renderer string"] and
            all(runtime["actions"].get(key) for key in ("GITHUB_RUN_ID", "GITHUB_JOB", "GITHUB_RUN_ATTEMPT", "GITHUB_SHA")),
            "live original render environment")


def queue_positions(args, slots, selected):
    if args.previous:
        require(pre.digest(args.previous) == PINS["previous_zip"], "prior render archive pin")
        with ZipFile(args.previous) as z:
            previous = json.loads(z.read("summary.json"))
    else:
        report = (pre.D / "PREFLIGHT_11A_ORIGINAL_WRITER_REVIEW.json").read_bytes()
        require(C.git_blob(report) == "de542c73a56494b99f2d78b65f7306e109f95087", "prior writer report pin")
        previous = json.loads(report)["original"]
    ids = {s["case_id"] for s in selected}
    require(set(previous["registered_cases"]) == ids and len(ids) == 7, "seven case lock")
    if args.scope:
        with ZipFile(args.scope) as z:
            source = list(map(json.loads,z.open("source_scope.jsonl")))
    else:
        source = list(map(json.loads,(args.scope_dir / "source_scope.jsonl").read_bytes().splitlines()))
    if args.plan:
        require(pre.digest(args.plan) == PINS["plan_zip"], "plan archive pin")
        with ZipFile(args.plan) as z:
            queue = list(map(json.loads,z.open("batch_queue.jsonl")))
            models = list(map(json.loads,z.open("model_candidates.jsonl")))
    else:
        from van001_queue_writer import checked_rows
        pinned = json.loads(pre.PLAN.read_bytes())["census"]["summary"]["ledgers"]
        queue = checked_rows(args.plan_dir / "batch_queue.jsonl", pinned["batch_queue"])
        models = checked_rows(args.plan_dir / "model_candidates.jsonl", pinned["model_candidates"])
    locked = json.loads(pre.PLAN.read_bytes())
    _,_,units = register_queue_positions(source,slots,queue,models,locked)
    result = {cid:{key:units["RENDER",cid][key] for key in ("batch","ordinal","global_ordinal")}
              for cid in ids}
    return result, previous


def restricted_evidence(db, root, value, role):
    eid = pre.evidence(db, root, pre.enc(value), role)
    db.execute("UPDATE evidence_item SET rights_state='UNKNOWN' WHERE evidence_id=?", (eid,))
    return eid


def normalize(db, snap, eid, item, pins, read, attempt):
    slot, prepared = item["slot"], item["prepared"]
    cid, path = slot["case_id"], slot["path"]
    objects = prepared.get("objects") or [dict(
        instance=0, path=path, x=0, y=0, uvlock=False, weight=1, rule=None, option=None)]
    is_state = slot["group"] != "MODEL"
    is_multipart = slot["group"] == "MULTIPART_ASSEMBLY"
    source_state = json.loads(read(path)) if is_state else None
    if is_state:
        def state_object(oid, kind, pointer):
            put(db, "research_object", snapshot_id=snap, object_id=oid, object_kind=kind,
                object_key=path + "#" + pointer + ":" + oid, asset_release=SID, asset_path=path, json_pointer=pointer)
        state_object("state", "STATE", "")
        put(db, "state_definition", snapshot_id=snap, object_id="state",
            state_form="MULTIPART" if "multipart" in source_state else "VARIANTS",
            raw_properties_json=C.canonical({k:v for k,v in source_state.items() if k not in ("variants", "multipart")}))
        if is_multipart:
            state_object("assembly", "ASSEMBLY", "/multipart")
    source_pins = dict(prepared["pins"])
    stored_faces = 0
    for option in objects:
        index, target = option["instance"], option["path"]
        model_q = {"source": model.pin(pins[target]), "unit": {"unit_id": f"{cid}:{index}"}}
        model_q["model_inputs"] = model.model_inputs(model_q, pins)
        source_pins.update(model_q["model_inputs"])
        # Derive the provider facts from a separate read of the official JAR.
        chain = {}
        p = target
        while p is not None:
            require(p not in chain, "independent model cycle")
            doc = json.loads(read(p))
            chain[p] = doc
            p = model.resource(doc["parent"], "models", ".json") if "parent" in doc else None
        provider = next((p for p, doc in chain.items() if "elements" in doc), None)
        require(provider is not None and provider == option.get("provider", provider), "normalized provider")
        elements = chain[provider]["elements"]
        facts = [provider, len(elements), sum(len(e["faces"]) for e in elements),
                 sum("uv" in f for e in elements for f in e["faces"].values())]
        proof = fingerprint(facts)
        model_q["typed_records"] = [dict(kind="MODEL_PROVIDER", id=target, expected_sha256=proof,
            actual_sha256=proof, status="PASS", sources={"1.21.11/"+p:pins[p]["git_blob"] for p in chain})]
        data = model.build(db, SID, attempt, model_q, eid, analysis_identity=(item["analysis_identity"], item["analysis_identity"]))
        prefix = f"m{index}:"
        for row in data["research_object"]:
            row.update(snapshot_id=snap, object_id=prefix+row["object_id"], object_key=row["object_key"]+":"+prefix)
            put(db, "research_object", **row)
        for table in ("model_definition", "texture_definition", "model_slot", "model_element", "model_face", "reference_edge"):
            for row in data[table]:
                row["snapshot_id"] = snap
                for key in FOREIGN_IDS.get(table, ("object_id",)):
                    if row.get(key) is not None:
                        row[key] = prefix+row[key]
                put(db, table, **row)

        application = None
        if is_state:
            ri, oi = option["rule"], option["option"]
            variant = "variants" in source_state
            if variant:
                selector, choice = list(source_state["variants"].items())[ri]
                pointer = "/variants/"+selector.replace("~", "~0").replace("/", "~1")
            else:
                rule = source_state["multipart"][ri]
                selector, choice = rule.get("when", {}), rule["apply"]
                pointer = f"/multipart/{ri}/apply"
            if isinstance(choice, list):
                choice, pointer = choice[oi], pointer+f"/{oi}"
            else:
                require(oi == 0, "single state option index")
            transform = {name:choice.get(name, default) for name, default in
                         (("x",0),("y",0),("uvlock",False),("weight",1))}
            require(all(option[k] == v for k,v in transform.items()) and
                    model.resource(choice["model"], "models", ".json") == target, "state source values")
            put(db, "state_rule", snapshot_id=snap, state_id="state", rule_ordinal=ri,
                rule_form="VARIANT" if variant else "MULTIPART", condition_json=C.canonical(selector))
            put(db, "state_option", snapshot_id=snap, state_id="state", rule_ordinal=ri, option_ordinal=oi,
                model_raw=choice["model"], model_id=prefix+"model", resolution="RESOLVED",
                x_rotation=transform["x"], y_rotation=transform["y"], uvlock=int(transform["uvlock"]), weight=transform["weight"])
            application = f"application:{ri}:{oi}"
            state_object(application, "APPLICATION", pointer)
            put(db, "state_application", snapshot_id=snap, object_id=application, state_id="state",
                rule_ordinal=ri, option_ordinal=oi, assignment_json=C.canonical(slot["key"] if is_multipart else None),
                selection_context="assembly" if is_multipart else "LOCKED_DECLARED_OPTION",
                transform_json=C.canonical(dict(**transform, assembly_order=index)),
                selection_status="SELECTED" if is_multipart else "UNRESOLVED")

        faces = {(v["element"], v["face"]):v for v in prepared.get("faces", []) if v["instance"] == index}
        texture_ids = {r["asset_path"]:r["object_id"] for r in data["research_object"] if r["object_kind"] == "TEXTURE"}
        for texture in sorted({v["texture"] for v in faces.values()}):
            material = prepared["materials"][texture]
            x, y, w, h = material["frame_rect"]
            ordinal = material["first_playback_index"]
            tid = texture_ids[texture]
            oid = tid + f":frame:{ordinal}"
            put(db, "research_object", snapshot_id=snap, object_id=oid, object_kind="FRAME",
                object_key=texture + f"#/pixel-frame/{ordinal}:" + prefix, asset_release=SID,
                asset_path=texture, json_pointer=f"/pixel-frame/{ordinal}")
            put(db, "texture_frame", snapshot_id=snap, object_id=oid, texture_id=tid, frame_ordinal=ordinal,
                x=x, y=y, width=w, height=h, rgba_sha256=material["rgba_sha256"])

        for row in data["geometry_instance"]:
            ordinal = row["instance_ordinal"]
            vertices = {name:face["vertices"] for (i,name),face in faces.items() if i == ordinal}
            transform = json.loads(row["transform_json"])
            transform.update(state_rotation=[option["x"],option["y"]], uvlock=option["uvlock"],
                             rendered_vertices=vertices, rendered_vertex_coordinates="BLENDER_BLOCK_CENTERED")
            row.update(transform_json=C.canonical(transform))
            row["snapshot_id"] = snap
            for key in FOREIGN_IDS["geometry_instance"]:
                row[key] = prefix+row[key]
            if is_state:
                row.update(assembly_id=application, assembly_kind="APPLICATION")
            put(db, "geometry_instance", **row)
        for row in data["face_binding"]:
            ordinal, direction = row["object_id"].split(":")[1:]
            face = faces.get((int(ordinal), direction))
            row["snapshot_id"] = snap
            for key in FOREIGN_IDS["face_binding"]:
                if row.get(key) is not None:
                    row[key] = prefix+row[key]
            if face is not None:
                tid = texture_ids[face["texture"]]
                require(tid == row["texture_id"], "normalized face texture declaration")
                row.update(frame_id=tid+f":frame:{prepared['materials'][face['texture']]['first_playback_index']}",
                    context_key="ORIGINAL_PREFLIGHT", transformed_uv_json=C.canonical(face["uv"]),
                    transform_method="BLENDER_BOTTOM_LEFT_INDEPENDENT_REFERENCE_CHECKED")
                stored_faces += 1
            put(db, "face_binding", **row)
        if not is_multipart:
            item["normalized_primary"] = application if is_state else prefix+"model"
    if is_multipart:
        item["normalized_primary"] = "assembly"
    require(stored_faces == len(prepared.get("faces", [])), "normalized face coverage")
    require(all(source_pins[p] == model.pin(pins[p]) for p in source_pins), "original source pins")
    item.update(normalized_snapshot=snap, normalized_sha256=normalized_digest(db, snap), source_pins=source_pins)


# Only identity metadata may be returned. Never serialize source or evidence bodies.
_RETENTION_ROLES = {
    "original-admission": ("ALLOWED", "METADATA_REVIEW"),
    "original-runtime": ("ALLOWED", "METADATA_REVIEW"),
    "original-source-pins": ("ALLOWED", "SOURCE_PIN_METADATA_REVIEW"),
    "original-scope": ("ALLOWED", "METADATA_REVIEW"),
    "original-oracle": ("UNKNOWN", "DERIVED_WITNESS_REVIEW"),
    "original-attempt-plan": ("UNKNOWN", "MIXED_PLAN_REGENERATE_OR_REVIEW"),
    "queue-render-review": ("UNKNOWN", "DERIVED_RESULT_REVIEW"),
    "render-png": ("UNKNOWN", "REGENERATE_OR_RIGHTS_REVIEW"),
}


def _retention_role(eid, digest, rights):
    role, sep, suffix = eid.rpartition("-")
    require(sep and suffix == digest and role in _RETENTION_ROLES, "unclassified evidence identity")
    expected, handling = _RETENTION_ROLES[role]
    require(rights == expected, "unexpected original rights label")
    return role, handling


def retention_inventory(db, root, cursor):
    before = C.logical_db_digest(db)
    reader = pre.reader(root)
    rows = []
    for ev in db.execute("SELECT * FROM evidence_item ORDER BY evidence_id"):
        ev = dict(ev)
        role, handling = _retention_role(ev["evidence_id"], ev["content_sha256"], ev["rights_state"])
        C.require_evidence(db, ev["evidence_id"], reader)
        raw = reader(ev)
        require(len(raw) == ev["byte_count"] and C.sha(raw) == ev["content_sha256"], "retention evidence bytes")
        require(ev["origin_kind"] == "DERIVED", "unexpected evidence origin")
        require((raw.startswith(b"\x89PNG\r\n\x1a\n")) == (role == "render-png"), "evidence media type")
        if role != "render-png":
            json.loads(raw)
        rows.append(dict(evidence_id=ev["evidence_id"], role=role, handling_candidate=handling,
                         sha256=ev["content_sha256"], bytes=ev["byte_count"], rights=ev["rights_state"],
                         origin=ev["origin_kind"], transfer_authorized=False))
    provenance = [dict(p) for p in db.execute(
        "SELECT provenance_id,evidence_id,rights_state FROM release_provenance ORDER BY provenance_id")]
    require(len(provenance) == 1 and provenance[0]["rights_state"] == "RESTRICTED", "original provenance drift")
    require(provenance[0]["evidence_id"] in {r["evidence_id"] for r in rows}, "missing provenance evidence")
    counts = {}
    for row in rows:
        role = row["role"]
        counts[role] = counts.get(role, 0) + 1
    require(all(counts.get(role) == 1 for role in
                ("original-admission", "original-runtime", "original-source-pins", "original-scope", "original-attempt-plan"))
            and counts.get("original-oracle") == 6 and counts.get("queue-render-review") == cursor,
            "original evidence denominator")
    outputs = [dict(v) for v in db.execute(
        "SELECT case_id,generation_status,png_evidence_id,log_evidence_id FROM render_output ORDER BY case_id")]
    checkpoints = [dict(v) for v in db.execute(
        "SELECT next_position,result_evidence_id,result_sha256 FROM task_checkpoint ORDER BY next_position")]
    require(len(outputs) == len(checkpoints) == cursor, "retention cursor")
    require([v["next_position"] for v in checkpoints] == list(range(1, cursor+1)), "retention checkpoint continuity")
    byid = {row["evidence_id"]: row for row in rows}
    require(all(byid[x["result_evidence_id"]]["sha256"] == x["result_sha256"] for x in checkpoints),
            "retention checkpoint evidence identity")
    png_ids = {v["png_evidence_id"] for v in outputs if v["png_evidence_id"] is not None}
    require(png_ids == {row["evidence_id"] for row in rows if row["role"] == "render-png"},
            "unlinked PNG evidence")
    require(all(v["log_evidence_id"] in byid and byid[v["log_evidence_id"]]["role"] == "queue-render-review"
                for v in outputs), "unlinked result evidence")
    if cursor == 7:
        require(counts.get("render-png") == 6 and len(rows) == 24, "final original evidence denominator")
    controls = []
    digest = "0"*64
    for name, eid, rights in (
        ("unknown_role", "unclassified-"+digest, "ALLOWED"),
        ("wrong_identity", "render-png-"+"1"*64, "UNKNOWN"),
        ("rights_promotion", "render-png-"+digest, "ALLOWED"),
    ):
        try:
            _retention_role(eid, digest, rights)
        except ValueError:
            controls.append(name)
        else:
            raise ValueError("accepted retention control "+name)
    require(C.logical_db_digest(db) == before, "retention inventory changed database")
    return dict(cursor=cursor, evidence=rows, roles=counts, provenance=provenance, outputs=outputs,
                checkpoints=checkpoints, logical_tables=len(before["tables"]), logical_sha256=fingerprint(before),
                controls=controls, rights_labels_changed=False, media_transferred=False,
                mixed_checkpoint_transfer_authorized=False,
                status="HOLD_MIXED_RIGHTS_REVIEW", metadata_only=True)


def run(root, pins, selected, queue, previous, prepared, frames, renders, runtime, read, output):
    approval = json.loads((pre.D / "APPROVALS_V1.json").read_bytes())
    admission = dict(pins=PINS, approval=approval, media_transfer=False)
    validate_admission(admission, runtime)
    require(set(renders) == set(previous["renders"]) == set(frames), "locked generated cases")
    specialist = runtime.get("backend") == "bmr-webgl"
    attempt = "original-writer-bmr-webgl-v1" if specialist else AID
    comparisons = {}
    for cid, result in renders.items():
        prior = previous["renders"][cid]
        comparisons[cid] = {k:result[k] == prior[k] for k in
                            ("png_sha256", "rgba_sha256", "expected_rgba_sha256", "disposition")}
        if specialist:
            require(comparisons[cid]["expected_rgba_sha256"] and result["interior_errors"] == 0
                    and result["disposition"] in ("PASS_EXACT","PASS_BOUNDED"), "specialist oracle disagreement "+cid)
        else:
            require(all(comparisons[cid].values()), "prior original PNG/RGBA/decision drift: "+cid)
    hold = next(item for item in selected if item["case_id"] not in renders)
    require(len(selected) == 7 and len(renders) == 6 and
            prepared[hold["case_id"]]["reason"] == previous["registered_cases"][hold["case_id"]]["status"],
            "original writer denominator or prior hold drift")
    require(not root.exists(), "isolated writer directory already exists")
    root.mkdir()
    store = root/"source"
    store.mkdir()
    path = store/"fixture.sqlite"
    pre.old.initialize(path)
    locked_plan = json.loads(pre.PLAN.read_bytes())
    code_files = sorted(Path(__file__).parent.glob("van001_*.py"))
    code = {p.name:pre.digest(p) for p in code_files}
    if specialist:
        code.update(runtime["adapter_code_sha256"])
    code.update(schema=pre.digest(pre.DBD/"schema_proposal.sql"), contract=pre.digest(pre.DBD/"design_contract.py"))
    identity = {key:fingerprint(v) for key,v in dict(input_sha256=[PINS,queue],
        settings_sha256=dict(camera=locked_plan["camera"], render=runtime["settings"]), code_sha256=code,
        environment_sha256=runtime).items()}
    identity["config_sha256"] = identity["settings_sha256"]
    items = []
    with closing(pre.old.open_db(path, "rw")) as db:
        C.apply_proposal(db, (pre.DBD/"schema_proposal.sql").read_text())
        with pre.old.write_transaction(db):
            db.execute("PRAGMA defer_foreign_keys=ON")
            # Files referenced by reusable model analysis may extend beyond the selected face set.
            needed = {}
            for record in prepared.values():
                needed.update(record["pins"])
                for option in record.get("objects", []):
                    p = option["path"]
                    needed.update(model.model_inputs({"source":{"path":p}}, pins))
            for slot in selected:
                p = slot["path"]
                if prepared[slot["case_id"]]["status"] == "HOLD":
                    needed.update(model.model_inputs({"source":{"path":p}}, pins))
            assets = []
            for p,pin in sorted(needed.items()):
                kind = ("model" if "/models/" in p else "blockstate" if "/blockstates/" in p
                        else "texture_sidecar" if p.endswith(".mcmeta") else "texture")
                assets.append(dict(source_path=p, kind=kind, resource_id=p, hash_algorithm="SHA256",
                                   digest=pin["sha256"], byte_count=pin["bytes"]))
            pre.old.register_release(db, dict(release_key=SID, profile="vanilla", target_id="VAN-001",
                version="1.21.11", minecraft_version="1.21.11", loader="vanilla",
                pin_algorithm="SHA256", pin_digest=PINS["jar"], source=JAR_URL), assets)
            ad = pre.evidence(db, store, pre.enc(admission), "original-admission")
            env = pre.evidence(db, store, pre.enc(runtime), "original-runtime")
            src = pre.evidence(db, store, pre.enc(needed), "original-source-pins")
            put(db, "release_provenance", provenance_id="official-original", release_key=SID,
                evidence_id=src, origin_url=JAR_URL, acquired_at=pre.NOW, rights_state="RESTRICTED",
                notes="Official read-only preflight. Original and mixed database stay in temporary storage.")
            for p,pin in sorted(needed.items()):
                model.read(pin)
                for algorithm,k in (("SHA256","sha256"),("GIT_BLOB_SHA1","git_blob")):
                    put(db, "asset_hash", release_key=SID, source_path=p, algorithm=algorithm,
                        digest=pin[k], byte_count=pin["bytes"], evidence_id=src)
            pre.old.create_run(db, SID, SID, "NEW", None)
            put(db, "research_scope", scope_id=SID, run_id=SID, revision=1, manifest_evidence_id=ad,
                plan_evidence_id=ad, manifest_sha256=fingerprint(admission), plan_sha256=fingerprint(admission), lifecycle="DRAFT")
            seed = fingerprint(identity)
            for slot in sorted(selected, key=lambda s:queue[s["case_id"]]["global_ordinal"]):
                cid = slot["case_id"]
                q = queue[cid]
                uid = f"{q['batch']}:{q['ordinal']:04d}"
                item = dict(slot=slot, queue=q, unit_id=uid, requirement_id=uid, prepared=prepared[cid],
                            analysis_identity=identity["settings_sha256"])
                items.append(item)
                if cid in frames:
                    metrics = renders[cid]
                    witness = dict(**metrics, identity=identity, case_id=cid,
                        input_sha256=fingerprint(prepared[cid]), actual_rgba_sha256=metrics["rgba_sha256"],
                        mismatches=metrics["rgba_errors"], interior_mismatches=metrics["interior_errors"],
                        source_sha256={p:v["sha256"] for p,v in prepared[cid]["pins"].items()})
                    item.update(frame=frames[cid], oracle_evidence=restricted_evidence(db, store, witness, "original-oracle"))
                put(db, "scope_unit", scope_id=SID, unit_id=uid, unit_kind="RENDER", unit_key=cid, required=1,
                    definition_json=C.canonical(dict(slot=slot, queue=q)))
                put(db, "render_case", **render.case_row(SID, dict(key=cid, source_path=slot["path"], unit_id=uid,
                    batch=TASK), slot, locked_plan))
                put(db, "validation_requirement", scope_id=SID, requirement_id=uid, unit_id=uid, task_id=TASK,
                    check_kind="RGBA_OR_EXPLICIT_HOLD", mandatory=1,
                    expected_json=C.canonical({"prior":previous["renders"].get(cid), "hold":prepared[cid].get("reason")}),
                    reference_evidence_id=item.get("oracle_evidence", src))
            for item in items:
                snap = fingerprint([attempt,item["slot"]["case_id"],"normalized"])
                put(db, "analysis_snapshot", snapshot_id=snap, scope_id=SID, attempt_id=attempt, input_sha256=seed,
                    analyzer_version="original-preflight-normalized-v1", config_sha256=identity["settings_sha256"])
                normalize(db, snap, src, item, pins, read, attempt)
            plan = dict(mode="ORIGINAL_PREFLIGHT", synthetic_only=False, transfer_authorized=False, identity=identity,
                        approval_evidence_id=ad, environment_evidence_id=env, rows=items)
            sealed = restricted_evidence(db, store, plan, "original-attempt-plan")
            pinned = fingerprint(plan)
            put(db, "research_task", scope_id=SID, task_id=TASK, task_kind="RENDER", ordinal=0,
                input_sha256=pinned, tool_version=attempt, config_json=C.canonical(identity))
            manifest = dict(scope_fingerprint=C.scope_fingerprint(db, SID))
            mid = pre.evidence(db, store, pre.enc(manifest), "original-scope")
            db.execute("UPDATE research_scope SET manifest_evidence_id=?,manifest_sha256=?,"
                       "plan_evidence_id=?,plan_sha256=?,lifecycle='LOCKED',locked_at=?,approved_by=? WHERE scope_id=?",
                       (mid,fingerprint(manifest),sealed,pinned,pre.NOW,"A4",SID))
            put(db, "research_attempt", scope_id=SID, task_id=TASK, attempt_id=attempt, attempt_no=1,
                input_sha256=pinned, lifecycle="RUNNING", environment_json=C.canonical(dict(identity=identity)), started_at=pre.NOW)
            C.require_evidence(db, sealed, pre.reader(store))

        def image(i):
            cid = items[i]["slot"]["case_id"]
            return (output/(cid+".png")).read_bytes() if cid in frames else None
        def append(i, **kwargs):
            return write(db, store, SID, attempt, plan, i, image(i), **kwargs)
        require(append(0), "first actual write")
        snapshot = root/"checkpoint"
        snapshot.mkdir()
        with closing(sqlite3.connect(snapshot/"fixture.sqlite")) as clone:
            db.backup(clone)
        reader = pre.reader(store)
        backup = C.backup_manifest(db, reader)
        for ev in backup["evidence"]:
            dest = snapshot/ev["locator"]
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(reader(ev))
        (snapshot/"manifest.json").write_bytes(pre.enc(dict(cursor=1, manifest=backup,
            db_sha256=pre.digest(snapshot/"fixture.sqlite"))))
        baseline = C.logical_db_digest(db)
        checkpoint_inventory = retention_inventory(db, store, 1)
    archive = root/"checkpoint.zip"
    pin = pack(snapshot, archive)
    recovered = root/"recovered"
    restored = restore(archive, pin, recovered)
    require(restored["cursor"] == 1 and not restored["retention"]["transfer_authorized"], "isolated restore")
    with closing(pre.old.open_db(recovered/"fixture.sqlite", "rw")) as db:
        require(C.logical_db_digest(db) == baseline, "restored normalized data")
        require(retention_inventory(db, recovered, 1) == checkpoint_inventory, "restored retention inventory drift")
        require(not write(db, recovered, SID, attempt, plan, 0, image(0)), "duplicate checkpoint write")
        controls = negative_controls(db, recovered, plan, image, attempt)
        for i in range(1,len(items)):
            require(write(db, recovered, SID, attempt, plan, i, image(i)), "restored write")
        for i in range(len(items)):
            require(not write(db, recovered, SID, attempt, plan, i, image(i)), "duplicate final write")
        cursor = C.validate_checkpoint(db, SID, attempt, pre.reader(recovered))
        require(cursor == 7 and db.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and
                not db.execute("PRAGMA foreign_key_check").fetchall(), "final SQLite integrity/FKs")
        final = C.logical_db_digest(db)
        final_inventory = retention_inventory(db, recovered, 7)
        require(all(v in final_inventory["evidence"] for v in checkpoint_inventory["evidence"]),
                "checkpoint evidence lost or relabeled")
        results = [dict(case_id=item["slot"]["case_id"], **item["queue"], **dict(C.one(db,
            """SELECT generation_status,v.status,v.reason FROM render_output r JOIN validation_result v
            ON v.render_output_id=r.output_id AND v.scope_id=r.scope_id WHERE r.case_id=? AND r.scope_id=?""",
            (item["slot"]["case_id"], SID)))) for item in items]
        # These normalized tables carry declarations and bindings. Exclude
        # per-attempt environment/evidence logs and SQLite file layout.
        structural_tables = ("asset","asset_hash","model_definition","model_element","model_face","model_slot",
                             "texture_definition","texture_frame","state_definition","state_rule","state_option",
                             "state_application","geometry_instance","face_binding")
        structural_sha256 = fingerprint({table:final["tables"][table] for table in structural_tables})
        summary = dict(mode=plan["mode"], backend=runtime.get("backend","blender-eevee"), attempt_id=attempt, results=results, prior_output_matches=comparisons, controls=controls,
            restored_cursor=1, resumed_cursor=cursor, duplicate_writes=0, archive_sha256=pin,
            integrity="ok", foreign_key_violations=0, logical_tables=len(final["tables"]),
            logical_sha256=fingerprint(final), structural_sha256=structural_sha256,
            identity=identity, code=code,
            normalized_counts={table:final["tables"][table]["rows"] for table in
                ("asset","asset_hash","model_definition","model_element","model_face","texture_frame",
                 "state_definition","state_option","state_application","geometry_instance","face_binding","task_checkpoint")},
            evidence_rights=dict(db.execute("SELECT rights_state,count(*) FROM evidence_item GROUP BY rights_state")),
            retention_inventory=dict(checkpoint=checkpoint_inventory, final=final_inventory,
                checkpoint_readback_match=True, original_rows_preserved=True,
                independent_job_restore=False, archive_transfer_authorized=False),
            transfer_authorized=False, independent_job_restore=False)
    return summary


def negative_controls(db, root, plan, image, attempt):
    items = plan["rows"]
    i = next(i for i,item in enumerate(items) if item.get("frame"))
    state_item = next(i for i,item in enumerate(items) if item["slot"]["group"] == "STATE_OPTION")
    row = items[i]
    snap = row["normalized_snapshot"]
    initial = C.logical_db_digest(db)
    files = sorted(p.name for p in (root/"evidence").iterdir())
    controls = []

    def expect(name, error, call):
        try:
            call()
        except ValueError as exc:
            require(error in str(exc), f"wrong rejection for {name}: {exc}")
        else:
            raise ValueError("accepted negative control "+name)
        require(C.logical_db_digest(db) == initial and
                sorted(p.name for p in (root/"evidence").iterdir()) == files, "control left DB/file changes")
        controls.append(name)

    def write_at(pos, data):
        return write(db, root, SID, attempt, plan, pos, data)

    def tamper_file(eid, pos):
        ev = C.one(db, "SELECT locator FROM evidence_item WHERE evidence_id=?", (eid,))
        p = root/ev["locator"]
        raw = p.read_bytes()
        try:
            p.write_bytes(raw+b" ")
            write_at(pos,image(pos))
        finally:
            p.write_bytes(raw)

    def tamper_row(table, column, value, where, arg, pos):
        original = db.execute(f"SELECT rowid,{column} FROM {table} WHERE {where}=? ORDER BY rowid LIMIT 1",
                              (arg,)).fetchone()
        with pre.old.write_transaction(db):
            db.execute(f"UPDATE {table} SET {column}=? WHERE rowid=?", (value, original[0]))
        try:
            write_at(pos,image(pos))
        finally:
            with pre.old.write_transaction(db):
                db.execute(f"UPDATE {table} SET {column}=? WHERE rowid=?", (original[1],original[0]))

    state_snap = items[state_item]["normalized_snapshot"]
    locked = C.one(db, "SELECT uvlock FROM state_option WHERE snapshot_id=?", (state_snap,))["uvlock"]
    original_pin = next(iter(row["source_pins"]))
    expect("asset_sha", "asset pin mismatch", lambda: tamper_row("asset","digest","0"*64,"source_path",original_pin,i))
    expect("geometry_coordinate", "normalized rows changed",
           lambda: tamper_row("model_element","from_x",99,"snapshot_id",snap,i))
    expect("binding_uv", "normalized rows changed",
           lambda: tamper_row("face_binding","transformed_uv_json","[]","snapshot_id",snap,i))
    expect("texture_frame", "normalized rows changed",
           lambda: tamper_row("texture_frame","rgba_sha256","0"*64,"snapshot_id",snap,i))
    expect("state_uvlock", "normalized rows changed",
           lambda: tamper_row("state_option","uvlock",1-locked,"snapshot_id",state_snap,state_item))
    expect("environment_evidence", "evidence", lambda: tamper_file(plan["environment_evidence_id"],i))
    expect("approval_evidence", "evidence", lambda: tamper_file(plan["approval_evidence_id"],i))
    expect("independent_evidence", "evidence", lambda: tamper_file(row["oracle_evidence"],i))
    expect("missing_png", "frame identity", lambda: write_at(i,None))
    expect("changed_png", "render PNG digest", lambda: write_at(i,image(i)+b"x"))
    expect("checkpoint_gap", "checkpoint gap", lambda: write_at(2,image(2)))
    expect("rollback", "injected rollback", lambda: write(db,root,SID,attempt,plan,1,image(1),inject=True))
    expect("production_mode", "research activation", lambda: write(db,root,SID,attempt,
           dict(plan,mode="PRODUCTION_RESEARCH"),i,image(i)))
    return controls
