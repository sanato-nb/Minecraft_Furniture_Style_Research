"""Isolated adapter for registered VAN-001 render queue units and normalized DBD001 rows.

The caller supplies the attempt's ordered, sealed plan and the independent oracle
evidence. No scope registration, source discovery, or production database opening.
"""
import json
from pathlib import Path

import van001_preflight as pre
import van001_render_domain as rd
from van001_render_input_bridge import digest

C = pre.c
req = pre.require
ORIGINAL_SCOPE = "VAN-001-original-preflight"
NORMALIZED = (
    "analysis_snapshot", "research_object", "model_definition", "model_slot",
    "model_element", "model_face", "texture_definition", "texture_frame",
    "state_definition", "state_rule", "state_option", "state_application",
    "reference_edge", "geometry_instance", "face_binding",
)


def normalized_digest(db, snap):
    return digest({table: [dict(r) for r in db.execute(
        f"SELECT * FROM {table} WHERE snapshot_id=? ORDER BY rowid", (snap,)
    )] for table in NORMALIZED})


def verify_asset_pins(db, scope, pins):
    for path, pin in pins.items():
        asset = C.one(db, "SELECT digest,byte_count,hash_algorithm FROM asset WHERE release_key=? AND source_path=?",
                      (scope, path))
        name = {"GIT_BLOB_SHA1": "git_blob", "SHA256": "sha256"}.get(asset["hash_algorithm"])
        req(name and (asset["digest"], asset["byte_count"]) == (pin[name], pin["bytes"]), "asset pin mismatch")
        if scope == ORIGINAL_SCOPE:
            hashes = dict(db.execute("SELECT algorithm,digest FROM asset_hash WHERE release_key=? AND source_path=?",
                                     (scope, path)).fetchall())
            req(hashes == {"GIT_BLOB_SHA1": pin["git_blob"], "SHA256": pin["sha256"]}, "original asset hash mismatch")


def original_targets(db, scope, slot, item):
    snap = item["normalized_snapshot"]
    req(normalized_digest(db, snap) == item["normalized_sha256"], "normalized rows changed")
    a = C.one(db, "SELECT * FROM analysis_snapshot WHERE snapshot_id=? AND scope_id=?", (snap, scope))
    req(a["analyzer_version"] == "original-preflight-normalized-v1", "original analysis snapshot")
    rows = C.rows(db, "SELECT object_id, object_kind, asset_path FROM research_object WHERE snapshot_id=?", (snap,))
    kind = {"MODEL": "MODEL", "STATE_OPTION": "APPLICATION", "MULTIPART_ASSEMBLY": "ASSEMBLY"}[slot["group"]]
    primary = [r for r in rows if r["object_id"] == item["normalized_primary"]]
    req(len(primary) == 1 and (primary[0]["object_kind"], primary[0]["asset_path"]) == (kind, slot["path"]),
        "normalized primary target")
    return {(snap, r["object_id"]) for r in rows}



def normalized_targets(db, scope, prepared, snapshots):
    """Resolve existing analysis objects by snapshot, source and declaration."""
    targets = set()

    def find(kind, path, pointer):
        snap = snapshots[path]
        row = C.one(db, """
            SELECT o.object_id FROM research_object AS o
            JOIN analysis_snapshot AS a USING(snapshot_id)
            WHERE a.scope_id=? AND o.snapshot_id=? AND o.asset_path=?
            AND o.object_kind=? AND o.json_pointer=?
        """,(scope,snap,path,kind,pointer))
        ref = (snap,row["object_id"])
        targets.add(ref)
        return ref

    verify_asset_pins(db, scope, prepared["pins"])
    instances = {row["instance"]:row for row in prepared["objects"]}
    for row in instances.values():
        find("MODEL",row["path"],"")
        find("MODEL",row["provider"],"")
    for face in prepared["faces"]:
        path = instances[face["instance"]]["provider"]
        pointer = "/elements/"+str(face["element"])
        find("ELEMENT",path,pointer)
        find("FACE",path,pointer+"/faces/"+face["face"])
    for path,row in prepared["materials"].items():
        snap,tid = find("TEXTURE",path,"")
        index = row.get("first_playback_index",0)
        frame = C.one(db,"SELECT * FROM texture_frame WHERE snapshot_id=? AND texture_id=? AND frame_ordinal=?",
                      (snap,tid,index))
        req([frame["width"],frame["height"]]==row["size"] and frame["rgba_sha256"]==row["rgba_sha256"],
            "normalized texture frame mismatch")
        targets.add((snap,frame["object_id"]))
    return targets


def primary_target(db,scope,slot,prepared,snapshots,targets):
    path = slot["path"]
    snap = snapshots[path]
    base = """
        SELECT o.object_id FROM research_object o JOIN analysis_snapshot a USING(snapshot_id)
        WHERE a.scope_id=? AND o.snapshot_id=? AND o.asset_path=?
    """
    if slot["group"]=="MODEL":
        oid = C.one(db,base+" AND o.object_kind='MODEL' AND o.json_pointer=''",(scope,snap,path))["object_id"]
    else:
        state = C.one(db,base+" AND o.object_kind='STATE' AND o.json_pointer=''",(scope,snap,path))["object_id"]
        targets.add((snap,state))
        by_rule = {}
        for option in prepared["objects"]:
            rule,index = option["rule"],option["option"]
            assignment = slot["key"] if slot["group"]=="MULTIPART_ASSEMBLY" else None
            item = C.one(db,"""SELECT app.object_id, app.selection_context
                FROM state_application app JOIN state_option opt
                USING(snapshot_id,state_id,rule_ordinal,option_ordinal)
                JOIN research_object m ON (m.snapshot_id,m.object_id)=(opt.snapshot_id,opt.model_id)
                WHERE app.snapshot_id=? AND app.state_id=? AND app.rule_ordinal=? AND app.option_ordinal=?
                AND app.assignment_json=? AND opt.uvlock=? AND opt.x_rotation=? AND opt.y_rotation=? AND opt.weight=?
                AND m.asset_path=?""",
                (snap,state,rule,index,C.canonical(assignment),int(option["uvlock"]),option["x"],option["y"],
                 option["weight"],option["path"]))
            targets.add((snap,item["object_id"]))
            by_rule[rule] = item
        req(bool(by_rule),"normalized state applications")
        if slot["group"]=="STATE_OPTION":
            rule,index = slot["key"]
            req(len(by_rule)==1 and prepared["objects"][0]["option"]==index,"state option identity")
            oid = by_rule[rule]["object_id"]
        else:
            req(set(by_rule)==set(slot["matched_rules"]) and all(r["option"]==0 for r in prepared["objects"]),"assembly options")
            contexts = {v["selection_context"] for v in by_rule.values()}
            req(len(contexts)==1,"assembly context")
            oid = C.one(db,base+" AND o.object_id=? AND o.object_kind='ASSEMBLY'",
                        (scope,snap,path,next(iter(contexts))))["object_id"]
    targets.add((snap,oid))
    return snap,oid


def write(db,root,scope,attempt,plan,ordinal,raw,*,inject=False):
    """Commit one verified queue position. A byte-identical retry is a no-op."""
    mode = plan.get("mode", "SYNTHETIC_TEST")
    original = mode == "ORIGINAL_PREFLIGHT"
    req(original or (mode == "SYNTHETIC_TEST" and plan.get("synthetic_only") is True),
        "research activation not approved")
    if original:
        req(scope == ORIGINAL_SCOPE and plan.get("synthetic_only") is False
            and plan.get("transfer_authorized") is False
            and Path(db.execute("PRAGMA database_list").fetchone()[2]) == root.resolve() / "fixture.sqlite",
            "isolated original preflight database required")
    config = plan["identity"]
    for name in ("input_sha256","settings_sha256","code_sha256","environment_sha256"):
        req(isinstance(config.get(name),str) and len(config[name])==64 and
            all(c in "0123456789abcdef" for c in config[name]),"missing identity "+name)
    rows = plan["rows"]
    req(0<=ordinal<len(rows),"ordinal")
    item = rows[ordinal]
    slot,prepared = item["slot"],item["prepared"]
    cid = digest([slot[k] for k in ("group","path","key","view")])
    req(cid==slot["case_id"]==prepared["case_id"] and not item.get("negative"),"slot or diagnostic identity")
    payload = dict(identity=config,record=item)
    before = set()
    with pre.old.write_transaction(db):
        release = C.one(db,"SELECT target_id FROM release WHERE release_key=?",(scope,))
        req(release["target_id"]==("VAN-001" if original else "synthetic"),"isolated release required")
        at = C.one(db,"SELECT * FROM research_attempt WHERE scope_id=? AND attempt_id=?",(scope,attempt))
        req(at["input_sha256"]==digest(plan) and at["lifecycle"]=="RUNNING","attempt plan drift")
        case = C.one(db,"SELECT * FROM render_case WHERE scope_id=? AND case_id=?",(scope,cid))
        req(case["analysis_task_id"]==at["task_id"] and case["planned_object_key"]==rd.key(slot) and
            case["unit_id"]==item["unit_id"] and json.loads(case["camera_json"])["view"]==slot["view"] and
            (case["width"],case["height"])==(256,256),"registered render case drift")
        rule = C.one(db,"SELECT * FROM validation_requirement WHERE scope_id=? AND requirement_id=?",
                     (scope,item["requirement_id"]))
        req((rule["unit_id"],rule["task_id"])==(case["unit_id"],at["task_id"]),"verification requirement drift")
        reader = pre.reader(root)
        if "environment_evidence_id" in plan:
            env_id=plan["environment_evidence_id"]
            C.require_evidence(db,env_id,reader)
            environment=C.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(env_id,))
            req(digest(json.loads(reader(environment)))==config["environment_sha256"],"environment evidence digest")
        if original:
            req("environment_evidence_id" in plan and "approval_evidence_id" in plan, "original admission evidence")
            C.require_evidence(db, plan["approval_evidence_id"], reader)
            approval = C.one(db, "SELECT * FROM evidence_item WHERE evidence_id=?", (plan["approval_evidence_id"],))
            from van001_original_writer_probe import validate_admission
            validate_admission(json.loads(reader(approval)), json.loads(reader(environment)))
            verify_asset_pins(db, scope, item["source_pins"])
            targets = original_targets(db, scope, slot, item)
        position = C.validate_checkpoint(db,scope,attempt,reader)
        frame = item.get("frame")
        evidence = item.get("oracle_evidence")
        check = None
        if frame is not None:
            req(raw is not None and prepared["status"]=="READY_BOUNDED_INPUT_ONLY" and frame["case_id"]==cid,
                "frame identity")
            metrics = rd.validate_png(raw,frame)
            if evidence is not None:
                req(rule["reference_evidence_id"]==evidence,"independent oracle not registered")
                C.require_evidence(db,evidence,reader)
                ev = C.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(evidence,))
                check=json.loads(reader(ev))
                req(check["case_id"]==cid and check["input_sha256"]==digest(prepared)
                    and check["identity"]==config and check["png_sha256"]==frame["png_sha256"]
                    and check["actual_rgba_sha256"]==metrics["rgba_sha256"],"oracle binding")
                if "source_sha256" in check:
                    req(check["source_sha256"]=={p:v["sha256"] for p,v in prepared["pins"].items()},
                        "oracle source pin drift")
                full,internal=check["mismatches"],check["interior_mismatches"]
                req(type(full)==type(internal)==int and 0<=internal<=full<=65536,"oracle count")
                expect=check["expected_rgba_sha256"]
                req(isinstance(expect,str) and len(expect)==64 and all(v in "0123456789abcdef" for v in expect) and (full==0)==(expect==metrics["rgba_sha256"]),"oracle RGBA agreement")
        else:
            req(raw is None and evidence is None and prepared["status"]=="HOLD" and prepared["reason"],
                "unsupported record payload")
        if original and frame is not None:
            req(check is not None and check["pixels"] == 65536 and
                0 <= check["alpha_errors"] <= full and check["interior_pixels"] > 0 and
                check["boundary_errors"] == full-internal, "original oracle metrics")
            disposition = "FAIL" if internal else "HOLD" if check["ties"] else "PASS_BOUNDED" if full else "PASS_EXACT"
            req(check["disposition"] == disposition, "original oracle disposition")
        if ordinal<position:
            saved=C.one(db,"SELECT * FROM task_checkpoint WHERE scope_id=? AND attempt_id=? AND next_position=?",
                        (scope,attempt,ordinal+1))
            req(saved["result_sha256"]==digest(payload),"conflicting replay")
            prior=C.one(db,"SELECT * FROM render_output WHERE scope_id=? AND case_id=? AND attempt_id=?",
                        (scope,cid,attempt))
            if frame is not None:
                C.require_evidence(db,prior["png_evidence_id"],reader)
                ev=C.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(prior["png_evidence_id"],))
                req(reader(ev)==raw,"stored PNG mismatch")
            return False
        req(ordinal==position,"checkpoint gap")
        store = root/"evidence"
        before = set(store.iterdir()) if store.exists() else set()
        try:
            pngid=snap=oid=None
            review=pre.evidence(db,root,pre.enc(payload),"queue-render-review")
            if original:
                db.execute("UPDATE evidence_item SET rights_state='UNKNOWN' WHERE evidence_id=?", (review,))
            if frame is not None and not original:
                targets=normalized_targets(db,scope,prepared,item["snapshots"])
                primary_target(db,scope,slot,prepared,item["snapshots"],targets)
                snap=digest([attempt,cid,"render"])
                oid="render-object"
                pre.put(db,"analysis_snapshot",snapshot_id=snap,scope_id=scope,attempt_id=attempt,
                        input_sha256=at["input_sha256"],analyzer_version="research-render-writer",
                        config_sha256=config["settings_sha256"])
                pre.put(db,"research_object",snapshot_id=snap,object_id=oid,
                        object_kind=case["planned_object_kind"],object_key=case["planned_object_key"],
                        asset_release=scope,asset_path=slot["path"],json_pointer="")
            if frame is not None:
                pngid=rd.png_evidence(db,root,raw)
                if original:
                    # The output FK uses the registered object key and kind.
                    snap=digest([attempt,cid,"render"])
                    oid="render-object"
                    pre.put(db,"analysis_snapshot",snapshot_id=snap,scope_id=scope,attempt_id=attempt,
                            input_sha256=at["input_sha256"],analyzer_version="research-render-writer",
                            config_sha256=config["settings_sha256"])
                    pre.put(db,"research_object",snapshot_id=snap,object_id=oid,
                            object_kind=case["planned_object_kind"],object_key=case["planned_object_key"],
                            asset_release=scope,asset_path=slot["path"],json_pointer="")
                if original:
                    pre.put(db,"object_evidence",snapshot_id=item["normalized_snapshot"],
                            object_id=item["normalized_primary"],evidence_id=pngid,evidence_class="OBSERVED",
                            locator_detail=C.canonical({"case_id":cid,"attempt":attempt}))
                pre.put(db,"object_evidence",snapshot_id=snap,object_id=oid,evidence_id=pngid,
                        evidence_class="OBSERVED",locator_detail=C.canonical({"case_id":cid,"attempt":attempt}))
            if frame is not None or original:
                for ts,to in sorted(targets):
                    pre.put(db,"object_evidence",snapshot_id=ts,object_id=to,evidence_id=review,
                            evidence_class="CALCULATED",locator_detail=C.canonical({"case_id":cid,"attempt":attempt}))
            generation="GENERATED" if frame is not None else "NOT_GENERATED"
            status="HOLD" if check is None else "FAIL" if internal else "PARTIAL" if full else "PASS"
            reason=(prepared["reason"] if frame is None else "NO_INDEPENDENT_ORACLE" if check is None
                    else "INDEPENDENT_RGBA")
            if original and frame is not None:
                status = {"PASS_EXACT":"PASS", "PASS_BOUNDED":"PARTIAL", "FAIL":"FAIL", "HOLD":"HOLD"}[disposition]
                reason = disposition
            uid=digest([attempt,cid])
            pre.put(db,"render_output",scope_id=scope,output_id=uid,case_id=cid,attempt_id=attempt,
                    snapshot_id=snap,object_id=oid,generation_status=generation,png_evidence_id=pngid,
                    log_evidence_id=review,environment_json=C.canonical(config),reason=reason)
            pre.put(db,"validation_result",scope_id=scope,result_id=uid,requirement_id=item["requirement_id"],
                    attempt_id=attempt,render_output_id=uid,status=status,actual_json=C.canonical(payload),
                    evidence_id=review,independent_reference=int(check is not None),reason=reason)
            if inject:
                raise ValueError("injected rollback")
            C.append_checkpoint(db,scope,attempt,ordinal+1,review,reader,committed_at=pre.NOW)
        except Exception:
            for leaf in set(store.iterdir())-before if store.exists() else ():
                leaf.unlink()
            raise
        return True
