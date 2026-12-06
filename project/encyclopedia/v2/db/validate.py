"""Fail-closed validation for the E01 catalog and approved input packages."""
import datetime, math, re
from pathlib import PurePosixPath
from collections import Counter
from init_db import encode

class Invalid(ValueError): pass
def require(ok,msg):
    if not ok: raise Invalid(msg)
def text(x): return isinstance(x,str) and bool(x.strip())
def number(x): return type(x) in (int,float) and math.isfinite(x)
def array(x,fn): return isinstance(x,list) and all(fn(v) for v in x)
def vector(x,n): return array(x,number) and len(x)==n
def string_array(x): return array(x,text)
def safe_ref(x):
    return text(x) and not re.search(r"(^/|^[A-Za-z]:|://|\\\\|[\x00-\x1f])",x) and ".." not in PurePosixPath(x).parts
def digest(x):
    return isinstance(x,dict) and text(x.get("kind")) and x.get("algorithm") in {"sha256","sha1","git-blob-sha1","sha512"} and isinstance(x.get("digest"),str) and bool(re.fullmatch("[0-9a-f]{"+str({"sha256":64,"sha1":40,"git-blob-sha1":40,"sha512":128}[x["algorithm"]])+"}",x["digest"]))
def date(x):
    try:return text(x) and datetime.datetime.fromisoformat(x.replace("Z","+00:00")).utcoffset() is not None
    except (ValueError,AttributeError):return False
def fields(x,keys):
    return isinstance(x,dict) and all(k in x for k in keys.split())
def step(x):return fields(x,"step_id action input_refs expected_output conditions check_refs") and all(text(x[k]) for k in ("step_id","action","expected_output")) and all(string_array(x[k]) for k in ("input_refs","conditions","check_refs"))
def condition(x):return fields(x,"condition scope claim_refs status reason") and all(text(x[k]) for k in ("condition","scope","status","reason")) and string_array(x["claim_refs"])
def parameter(x):return fields(x,"parameter_id type unit value_or_range basis_refs status scope") and all(text(x[k]) for k in ("parameter_id","type","status","scope")) and string_array(x["basis_refs"]) and (x["value_or_range"] is not None or x["status"]=="UNKNOWN")
def metric(x):return fields(x,"metric_id value unit definition subject_ref context_ref claim_refs status") and all(text(x[k]) for k in ("metric_id","definition","subject_ref","context_ref","status")) and string_array(x["claim_refs"]) and (number(x["value"]) or x["value"] is None)
def typed(x):return fields(x,"type value unit scope basis_refs status") and all(text(x[k]) for k in ("type","scope","status")) and string_array(x["basis_refs"]) and (x["value"] is not None or x["status"]=="UNKNOWN")
def box(x):return fields(x,"min max frame context") and vector(x["min"],3) and vector(x["max"],3) and all(a<=b for a,b in zip(x["min"],x["max"])) and text(x["frame"]) and text(x["context"])
TYPES={"id":text,"ref":text,"text":lambda x:isinstance(x,str),"enum":text,"enum_open":text,"safe_ref":safe_ref,"datetime":date,"integer":lambda x:type(x)is int,"number":number,"boolean":lambda x:type(x)is bool,"digest_ref":digest,"structured":lambda x:isinstance(x,(dict,list)),"vector2":lambda x:vector(x,2),"vector3":lambda x:vector(x,3),"rect2":lambda x:vector(x,4),"vector3_list":lambda x:array(x,lambda v:vector(v,3)),"box_list":lambda x:array(x,box),"axis_list":lambda x:string_array(x) and len(set(x))==len(x) and set(x)<={"x","y","z"},"ref_list":string_array,"text_list":string_array,"ordered_steps":lambda x:array(x,step) and len({v["step_id"] for v in x})==len(x),"condition_list":lambda x:array(x,condition),"parameter_list":lambda x:array(x,parameter),"metric_list":lambda x:array(x,metric),"typed_value":typed}
ALWAYS={"required","required_key","required_ref","required_key_for_rights","required_for_rights","required_for_member","required_for_frame","required_for_element","required_for_bounds","required_for_face","required_for_application","required_key_for_application","required_for_execution","required_key_for_approval","required_for_approval"}
OPTIONAL={"nullable","nonnegative_nullable","positive_nullable","derived"}
def obligation(rule,v):
    """Return required predicate, or None when prerequisite itself is unknown."""
    def any_known(*keys):return any(v.get(k) is not None for k in keys)
    def eq(k,vs):return None if v.get(k) is None else v[k] in vs
    predicates={
      "required_if_known":lambda:any_known("evidence.value_status","connection.relation_kind") and v.get("evidence.value_status","KNOWN")=="KNOWN",
      "required_if_calculated_or_observed":lambda:eq("evidence.evidence_kind",{"CALCULATED","OBSERVED"}),
      "required_if_unknown_or_na":lambda:eq("evidence.value_status",{"UNKNOWN","NOT_APPLICABLE"}),
      "required_if_hold":lambda:eq("evidence.certainty",{"HOLD"}),
      "required_if_allowed_or_denied":lambda:eq("evidence.rights_status",{"ALLOWED","DENIED"}),
      "required_if_coordinates_known":lambda:any_known("geometry.local_size","geometry.raw_from","geometry.raw_to","assembly.assembly_frame_ref","connection.contact_geometry","placement.anchor","placement.pivot","placement.occupied_cells"),
      "required_if_bounds_known":lambda:any_known("geometry.bounds_min","geometry.bounds_max"),
      "required_if_count_known":lambda:any_known("geometry.face_count","geometry.element_count"),
      "required_if_role_known":lambda:any_known("part.role"),
      "required_if_uv_known":lambda:any_known("uv.uv_declared","uv.uv_resolved","uv.density_axes"),
      "required_if_observed":lambda:any_known("function.observed_behavior","render.output_asset_refs"),
      "required_if_supported":lambda:eq("method.knowledge_status",{"BOUNDED","REVIEWED"}) if "method.knowledge_status" in v else eq("synthesis.synthesis_status",{"BOUNDED","REVIEWED"}) if "synthesis.synthesis_status" in v else None,
      "required_if_unresolved":lambda:eq("render.generation_status",{"FAILED","UNSUPPORTED","NOT_RUN"}) if "render.generation_status" in v else eq("validation.verdict",{"HOLD","PARTIAL"}),
      "required_if_applicable":lambda:None,
      "required_if_executed":lambda:eq("validation.executed",{True}),
      "required_if_not_pass":lambda:eq("validation.verdict",{"NOT_STARTED","PARTIAL","HOLD","FAIL","N/A"}),
      "required_if_claimed":lambda:eq("validation.verdict",{"PASS","PARTIAL","FAIL"}),
      "required_if_counts_known":lambda:any_known("validation.scope_total","validation.attempted","validation.passed"),
      "required_if_artifacts_exist":lambda:None,
      "required_if_multiple_cases":lambda:len(v.get("synthesis.case_refs") or [])>1}
    if rule in ALWAYS:return True
    if rule in OPTIONAL:return False
    if rule not in predicates:raise Invalid("unimplemented rule "+rule)
    return predicates[rule]()
def values(r):return {f["field_id"]:f["value"] for f in r["field_entries"] if f["value_status"]=="KNOWN"}
def nested_refs(x):
    if isinstance(x,list):
        for z in x:yield from nested_refs(z)
    elif isinstance(x,dict):
        for k,v in x.items():
            if k.endswith("_refs") and isinstance(v,list):
                yield from v
            elif k in {"subject_ref","context_ref","frame_ref"} and isinstance(v,str):yield v
            else:yield from nested_refs(v)
def structured_field(key,x):
    # Known shapes in the first approved research batch. Future subtypes are
    # rejected until their field-specific contracts are versioned and tested.
    if key=="geometry.axis_convention":
        return fields(x,"order y") and x["order"]==["x","y","z"] and x["y"]=="height"
    if key=="geometry.unit_scale":
        return fields(x,"model_units_per_block") and number(x["model_units_per_block"]) and x["model_units_per_block"]>0
    if key=="state.properties":
        return isinstance(x,dict) and bool(x) and all(text(k) and (text(z) or type(z) in (int,bool)) for k,z in x.items())
    if key=="reference.resolution_context":
        return fields(x,"case model_path provider_path") and text(x["case"]) and safe_ref(x["model_path"]) and safe_ref(x["provider_path"])
    if key=="method.application_parameters":
        if fields(x,"delta unit"):return vector(x["delta"],3) and text(x["unit"])
        if fields(x,"changed_faces uv_changed"):return type(x["changed_faces"]) is int and x["changed_faces"]>=0 and type(x["uv_changed"]) is bool
        if fields(x,"unit width depth thickness y_start"):return text(x["unit"]) and all(number(x[k]) and x[k]>0 for k in ("width","depth","thickness")) and number(x["y_start"])
        return False
    raise Invalid("unimplemented structured subtype "+key)
def roles_for(r):
    k=r["record_template_id"]
    if k=="furniture":return "vanilla" if r["record_id"]=="v02" else "mod-furniture"
    if k=="method":return "method"
    return None
def validate_package(catalog, manifest, approval):
    sid=catalog["schema_id"]; fs={f["field_id"]:f for f in catalog["fields"]}; ts={t["template_id"]:t for t in catalog["templates"]}
    require(len(fs)==342 and len(ts)==36,"catalog completeness")
    require(set(f["type"] for f in fs.values())==set(TYPES),"unimplemented type")
    for f in fs.values():obligation(f["rule"],{})
    ids=approval["approved_candidate_ids"]+approval["necessary_support_ids"]
    rs={r["record_id"]:r for r in manifest["records"]};cs={c["id"]:c for c in manifest["claims"]}
    ex={e["id"]:e for e in manifest["external_refs"]}
    require(len(ids)==len(set(ids))==len(rs)==len(manifest["records"]) and set(ids)==set(rs),"approval exact set")
    require(manifest["approval_ref"]==approval["id"] and manifest["scope_id"]==approval["scope_id"] and manifest["candidate_pin"]==approval["candidate_pin"],"approval binding")
    require(approval["destination"]=="project/encyclopedia/v2/data/encyclopedia.sqlite" and approval["views"]=="project/encyclopedia/v2/data/views/","destination")
    require(manifest["counts"]["migrated"]==0,"unexpected prior migration")
    targets=set(rs)|set(ex)|{manifest["scope_id"]}
    required_gaps=[]; roles={}; counts=Counter()
    for rid,r in rs.items():
        require(r["scope_ref"]==manifest["scope_id"] and r["revision_ref"]==manifest["revision"],"scope/revision "+rid)
        require(r["subject_ref"] in targets,"subject "+rid)
        t=ts[r["record_template_id"]];v=values(r)
        roles[rid]=roles_for(r) or t["field_record_kind"]
        require(roles[rid] in t["endpoint_kinds"],"role "+rid)
        actual={f["field_id"] for f in r["field_entries"]};expected={f["field_id"] for f in fs.values() if f["template_id"]==t["template_id"]}
        require(actual==expected and len(actual)==len(r["field_entries"]),"field completeness "+rid)
        if t["key_field"]!="@record_id":require(v.get(t["key_field"])==rid,"record key "+rid)
        require(r["import_rights_ref"] in rs and rs[r["import_rights_ref"]]["record_template_id"]=="rights","rights target")
        rv=values(rs[r["import_rights_ref"]]);require(rv.get("evidence.rights_status")=="ALLOWED" and rv.get("evidence.allowed_action")=="canonical_import_of_factual_derived_rows" and approval["id"] in rv.get("evidence.rights_basis",[]),"scoped rights")
        for f in r["field_entries"]:
            key=f["field_id"];d=fs[key];x=f["value"];status=f["value_status"];counts[status]+=1
            require(set(f["claim_refs"])<=set(cs),"claim ref "+rid+"/"+key)
            pred=obligation(d["rule"],v)
            if status!="KNOWN":
                require(status in {"UNKNOWN","NOT_APPLICABLE"} and x is None and text(f["reason"]),"unknown disposition")
                if status=="UNKNOWN":require(text(f["resume_condition"]),"unknown resume")
                if status=="NOT_APPLICABLE":require(f["applicability"]=="NOT_APPLICABLE" and f["claim_refs"],"N/A evidence")
                if pred is not False:required_gaps.append({"id":rid,"field":key,"predicate":pred,"reason":f["reason"]})
                continue
            require(x is not None and f["applicability"]=="APPLICABLE" and TYPES[d["type"]](x),"type "+rid+"/"+key)
            if d["type"]=="structured":require(structured_field(key,x),"structured "+rid+"/"+key)
            enum=d["storage"]["enum_values"];require(enum is None or x in enum,"enum "+key)
            if d["rule"]=="nonnegative_nullable":require(x>=0,"negative "+key)
            if d["rule"]=="positive_nullable":require(x>0,"nonpositive "+key)
            if d["type"] in {"ref","ref_list"}:require(set(x if isinstance(x,list) else [x])<=targets,"ref "+rid+"/"+key)
            require(all(z in targets for z in nested_refs(x)),"nested ref "+rid+"/"+key)
            require(r["record_template_id"] in {"claim","rights"} or key=="source.rights_ref" or bool(f["claim_refs"]),"missing claim "+rid+"/"+key)
            encode(x)
        if r["record_template_id"]=="asset":
            require(v.get("source.access_status")=="HISTORICAL_METADATA_ONLY" and safe_ref(v.get("source.source_path")),"asset payload forbidden")
        if r["record_template_id"]=="claim":require(rid in cs,"missing claim detail")
        if r["record_template_id"]=="validation":require(v.get("validation.verdict")!="PASS","E02 does not authorize new validation PASS")
    require(set(cs)=={rid for rid,r in rs.items() if r["record_template_id"]=="claim"},"claim bijection")
    rules={l["id"]:l for l in catalog["link_rules"]};keys=set();left=Counter();right=Counter()
    for l in manifest["links"]:
        k,u,v=l["kind"],l["from"],l["to"];rule=rules[k]
        require((k,u,v) not in keys and roles[u] in rule["from_types"] and roles[v] in rule["to_types"] and l["inverse"]==rule["inverse"],"typed link")
        keys.add((k,u,v));left[k,u]+=1;right[k,v]+=1
        if rule["cardinality"]=="N:1":require(left[k,u]==1,"N:1 cardinality")
        if rule["cardinality"]=="1:N":require(right[k,v]==1,"1:N cardinality")
    case_templates={"subject":"furniture","state":"state","app":"state-application","model":"model","provider":"model","release_ref":"release","environment_ref":"environment"}
    for c in manifest["case_contexts"]:
        require(all(rs[c[k]]["record_template_id"]==v for k,v in case_templates.items()),"case role")
        require(all(rs[z]["record_template_id"]=="asset" for z in c["asset_refs"]) and set(c["source_refs"])<=targets,"case assets")
    return {"required_gaps":required_gaps,"counts":dict(counts),"roles":roles,"targets":len(targets)}
