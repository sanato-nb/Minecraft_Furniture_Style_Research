"""Transactional scoped writer: scratch, E03 pilot and E04 same-approval revision."""
from pathlib import Path
from init_db import encode, ROOT, load
from validate import validate_package, require, nested_refs

def write_scratch(db,catalog,manifest,approval,manifest_blob,revision_id="E02-SCRATCH-1",publish=False,selected=None):
    return _write(db,catalog,manifest,approval,manifest_blob,revision_id,publish,selected)

def _write(db,catalog,manifest,approval,manifest_blob,revision_id,publish,selected,canonical_plan=None,anchors=None,page_builder=None):
    require(manifest==load(ROOT/"results/D05/approved_set_FURNITURE-01.json") and approval==load(ROOT/"results/D05/approval.json"),"input differs from approved package")
    require(manifest_blob=="33539fa2f14357aae2f8fb5a0985e3a7258d4589","input manifest pin")
    result=validate_package(catalog,manifest,approval)
    sid=catalog["schema_id"];scope=manifest["scope_id"];aid=approval["id"];rid=revision_id
    rs={r["record_id"]:r for r in manifest["records"]}
    included=set(rs) if selected is None else set(selected)
    require(included<=set(rs),"unapproved selection")
    # E02 only. E03 must implement dependency-closed pilot and destination gate.
    fs={f["field_id"]:f for f in catalog["fields"]}
    def dependencies(r):
        out={r["subject_ref"],r["import_rights_ref"]}
        for f in r["field_entries"]:
            out.update(f["claim_refs"])
            if f["value_status"]=="KNOWN":
                if fs[f["field_id"]]["type"]=="ref":out.add(f["value"])
                if fs[f["field_id"]]["type"]=="ref_list":out.update(f["value"])
                out.update(nested_refs(f["value"]))
        out.update(l["to"] for l in manifest["links"] if l["from"]==r["record_id"])
        for c in manifest["case_contexts"]:
            if c["subject"]==r["record_id"]:
                out.update(c[k] for k in ("state","app","model","provider","release_ref","environment_ref"))
                out.update(c["asset_refs"])
        return out & set(rs)
    require(all(dependencies(rs[x])<=included for x in included),"subset not dependency closed")
    path=db.execute("PRAGMA database_list").fetchone()[2]
    if canonical_plan is None:
        require(not path or Path(path).resolve()!= (ROOT/"data/encyclopedia.sqlite").resolve(),"E02 scratch only")
    else:
        require(Path(path).resolve()==(ROOT/"data/encyclopedia.sqlite").resolve() and rid==canonical_plan["revision"] and included==set(canonical_plan["selected_ids"]) and publish and anchors is not None and page_builder is not None,"canonical pilot gate")
    old=db.execute("SELECT input_manifest_blob,state FROM revision WHERE revision_id=?",(rid,)).fetchone()
    if old:
        require(old==(manifest_blob,"SEALED"),"revision identity conflict")
        require({x[0] for x in db.execute("SELECT record_id FROM record WHERE revision_id=?",(rid,))}==included,"revision selection conflict")
        return {"idempotent":True,**result}
    with db:
        if not db.execute("SELECT 1 FROM scope WHERE scope_id=?",(scope,)).fetchone():
            db.execute("INSERT INTO scope VALUES(?,?)",(scope,"approved report-derived scope; canonical pilot" if canonical_plan else "approved report-derived scope; scratch only"))
        if not db.execute("SELECT 1 FROM approval WHERE approval_id=?",(aid,)).fetchone():
            db.execute("INSERT INTO approval VALUES(?,?,?,?,?,?,?,?)",(aid,scope,approval["candidate_pin"]["blob"],manifest_blob,approval["destination"],approval["views"],approval["allowed_action"],encode(approval)))
            db.executemany("INSERT INTO approval_member VALUES(?,?,?)",[(aid,x,origin) for origin,k in (("approved_r2","approved_candidate_ids"),("necessary_support","necessary_support_ids")) for x in approval[k]])
        parent=canonical_plan.get("parent_revision") if canonical_plan else None
        if parent:
            require(db.execute("SELECT revision_id FROM current_revision WHERE scope_id=?",(scope,)).fetchone()==(parent,),"parent must be current")
        db.execute("INSERT INTO revision(revision_id,scope_id,schema_id,approval_id,parent_revision,created_at,input_manifest_blob) VALUES(?,?,?,?,?,?,?)",(rid,scope,sid,aid,parent,"2026-12-06",manifest_blob))
        for r in manifest["records"]:
            x=r["record_id"];db.execute("INSERT INTO member_disposition VALUES(?,?,?,?,?)",(rid,aid,x,"INCLUDED" if x in included else "NOT_ATTEMPTED",None if x in included else "not attempted in frozen E03 pilot" if canonical_plan else "outside scratch subset"))
            if x in included:db.execute("INSERT INTO target VALUES(?,?,?,?)",(rid,x,"record",None))
        db.execute("INSERT INTO target VALUES(?,?,?,?)",(rid,scope,"scope",encode({"scope_id":scope})))
        for e in (anchors if canonical_plan else manifest["external_refs"]):db.execute("INSERT INTO target VALUES(?,?,?,?)",(rid,e["id"],"external",encode(e)))
        for r in manifest["records"]:
            x=r["record_id"];t=r["record_template_id"];role=result["roles"][x]
            if x not in included:continue
            db.execute("INSERT INTO record(revision_id,schema_id,record_id,template_id,endpoint_kind,subject_ref,rights_ref,provenance_json) VALUES(?,?,?,?,?,?,?,?)",(rid,sid,x,t,role,r["subject_ref"],r["import_rights_ref"],encode(r["provenance"])))
            db.execute("INSERT INTO record_role VALUES(?,?,?,?,?)",(rid,sid,x,t,role))
            for f in r["field_entries"]:
                db.execute("INSERT INTO field_slot VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",(rid,sid,x,t,f["field_id"],f["applicability"],f["research_state"],f["value_status"],encode(f["value"]) if f["value_status"]=="KNOWN" else None,f["reason"],f["resume_condition"],f["source_presence"],f["review_state"]))
        for c in manifest["claims"]:
            if c["id"] not in included:continue
            db.execute("INSERT INTO claim_detail VALUES(?,?,?,?,?)",(rid,c["id"],c["statement"],c["kind"],encode(c["evidence"])))
        for r in manifest["records"]:
            if r["record_id"] not in included:continue
            for f in r["field_entries"]:
                db.executemany("INSERT INTO field_claim VALUES(?,?,?,?)",[(rid,r["record_id"],f["field_id"],z) for z in f["claim_refs"]])
        for l in manifest["links"]:
            if l["from"] not in included:continue
            db.execute("INSERT INTO typed_link(revision_id,schema_id,kind,from_id,to_id,from_kind,to_kind) VALUES(?,?,?,?,?,?,?)",(rid,sid,l["kind"],l["from"],l["to"],result["roles"][l["from"]],result["roles"][l["to"]]))
        for c in manifest["case_contexts"]:
            if c["subject"] not in included:continue
            db.execute("INSERT INTO case_context VALUES(?,?,?,?,?,?,?,?,?,?)",(rid,c["case_id"],c["subject"],c["state"],c["app"],c["model"],c["provider"],c["release_ref"],c["environment_ref"],encode(c["source_refs"])))
            db.executemany("INSERT INTO case_asset VALUES(?,?,?)",[(rid,c["case_id"],x) for x in c["asset_refs"]])
        if canonical_plan:
            page_builder(db,catalog,canonical_plan,rid)
        db.execute("INSERT INTO denominator VALUES(?,?,?)",(rid,"MIGRATION","approved record denominator; canonical pilot" if canonical_plan else "E02 scratch; not canonical migration"))
        db.executemany("INSERT INTO denominator_item VALUES(?,?,?,?,?,?,?)",[(rid,"MIGRATION",x,"INCLUDED" if canonical_plan and x in included else "NOT_ATTEMPTED",1,int(bool(canonical_plan and x in included)),None if canonical_plan and x in included else "outside pilot" if canonical_plan else "E02 scratch only") for x in rs])
        db.execute("UPDATE revision SET state='SEALED' WHERE revision_id=?",(rid,))
        require(not db.execute("PRAGMA foreign_key_check").fetchall(),"foreign key check")
        if publish:
            seq=db.execute("SELECT coalesce(max(sequence),0)+1 FROM publication WHERE scope_id=?",(scope,)).fetchone()[0]
            db.execute("INSERT INTO publication VALUES(?,?,?,?,?)",(scope,seq,rid,"2026-12-06",encode({"scratch_only":not bool(canonical_plan),"pilot_plan":canonical_plan["revision"] if canonical_plan else None,"bounded":True})))
    return {"idempotent":False,**result}
