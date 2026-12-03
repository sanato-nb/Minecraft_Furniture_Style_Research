"""Restricted VAN-001 specialist backend probe. The public output is metadata only."""
import argparse
from collections import Counter
from hashlib import sha256
import io
import json

import os
from pathlib import Path
from types import SimpleNamespace
import subprocess
import tempfile
from zipfile import ZipFile

from PIL import Image
import png

import van001_original_preflight as original
from van001_render_bridge_audit import expected
from van001_render_input_bridge import camera, digest as case_digest, prepare
from van001_render_cutout_frame import material_loader
from van001_original_writer_probe import queue_positions, run as write_probe

ROOT = Path(__file__).resolve().parent
PLAN = Path("project/research_scope/vanilla/VAN001/RENDER_BACKEND_EVALUATION_PLAN.json")
PLAN_SHA256 = "810e484535001d9771b6d09317723d291b8b8a2e4ead09f25d116c88802247da"
CHECKABLE = {"ZERO_AREA", "MEAN_MIP0"}


def digest(data):
    return sha256(data).hexdigest()


def mc(point, scale=1):
    x, y, z = point
    return [x*scale, z*scale, -y*scale]


def models(slot, read):
    path = slot["path"]
    if slot["group"] == "MODEL":
        refs = [{"model":"minecraft:"+path.removeprefix("assets/minecraft/models/").removesuffix(".json")}]
    else:
        source = json.loads(read(path))
        if slot["group"] == "STATE_OPTION":
            ri, oi = slot["key"]
            rules = list(source["variants"].values()) if "variants" in source else [r["apply"] for r in source["multipart"]]
            rule = rules[ri]
            refs = [rule[oi] if isinstance(rule, list) else rule]
        else:
            rules = source["multipart"]
            matches = [i for i,rule in enumerate(rules)
                       if original.matches(rule.get("when",{}),slot["key"])]
            original.require(matches == slot["matched_rules"], "multipart selection changed")
            refs = [rules[i]["apply"] for i in matches]
            refs = [r[0] if isinstance(r,list) else r for r in refs]
    return [dict(r, type="block") for r in refs]


def point_match(a,b,tolerance=1e-6):
    return all(abs(x-y)<=tolerance for x,y in zip(a,b,strict=True))


def uv_faces_match(groups, faces):
    remaining=list(groups)
    mismatches=0
    for face in faces:
        corners=[(mc(vertex,16),uv) for vertex,uv in zip(face["vertices"],face["uv"],strict=True)]
        idx=next((i for i,group in enumerate(remaining) if len(group)==4 and
                  all(any(point_match(v,av,1.6e-5) and point_match(uv,auv) for av,auv in group)
                      for v,uv in corners)),None)
        if idx is None:
            mismatches+=1
        else:
            remaining.pop(idx)
    return mismatches,len(remaining)


def compare(row, path, ref, tex, item):
    cid = item["slot"]["case_id"]
    case = dict(case_id=cid, path=item["slot"]["path"], view=item["slot"]["view"],
                group=item["group"], reason=item.get("reason"),
                renderer_models=row.get("models"), triangles=row.get("triangles",0),
                camera=row.get("actualCamera"), material_flags=row.get("materialFlags"),
                animation_groups=row.get("firstFrames"), ms=row.get("ms"),
                disposition="HOLD", research_batches=0)
    if "error" in row:
        return dict(case, disposition="FAIL", error=row["error"], generated=False)
    if not path.is_file():
        return dict(case, generated=False, disposition={"ABSTRACT":"ABSTRACT_MODEL","NO_GEOMETRY":"NO_GEOMETRY"}.get(item.get("reason"),"INPUT_UNSUPPORTED"))
    raw = path.read_bytes()
    original.require(digest(raw)==row["png_sha256"], "renderer output bytes changed")
    with Image.open(io.BytesIO(raw)) as img:
        original.require(img.format=="PNG" and img.size==(256,256), "output dimensions")
        actual = list(img.convert("RGBA").getdata())
    w,h,pixels,_=png.Reader(bytes=raw).asRGBA8()
    rgba=bytes(v for p in actual for v in p)
    original.require((w,h)==(256,256) and b"".join(bytes(p) for p in pixels)==rgba,"independent PNG decode")
    coverage=sum(p[3]>0 for p in actual)
    case.update(generated=True,png_bytes=len(raw),png_sha256=digest(raw),rgba_sha256=digest(rgba),
                alpha_coverage=coverage, nonnearest_groups=row["nonNearest"])
    if ref is None:
        return dict(case,disposition="VISUAL_ONLY" if coverage else "HOLD",
                    render_role="CONTEXT_REQUIRED" if item.get("reason")=="TINT" else item.get("reason"))
    cam=ref["camera"]
    expected_position=mc([c+4*cam["scale"]*d for c,d in zip(cam["center"],cam["direction"],strict=True)],16)
    actual_cam=row["actualCamera"]
    cam_ok=(point_match(actual_cam["position"],expected_position)
            and point_match(actual_cam["up"],mc(cam["up"])) and actual_cam["projection"]=="orthographic"
            and point_match([actual_cam[k] for k in ("scale","near","far")],
                            [16*cam["scale"],16*cam["near"],16*cam["far"]]))
    desired=[mc(p,16) for face in ref["faces"] for p in face["vertices"]]
    actual_positions=row["positions"]
    missing=sum(not any(point_match(a,b,1.6e-5) for b in actual_positions) for a in desired)
    extra=sum(not any(point_match(a,b,1.6e-5) for b in desired) for a in actual_positions)
    predicted, geom, edge, ties=expected(ref,tex,cutout=True)
    diffs=[i for i,(a,b) in enumerate(zip(actual,predicted,strict=True)) if a!=b]
    interior=sum(i not in geom|edge for i in diffs)
    interior_coverage=sum(p[3]>0 and i not in geom|edge for i,p in enumerate(predicted))
    shape_ok=not missing and not extra and row["triangles"]==2*len(ref["faces"])
    uv_mismatch, uv_extra = uv_faces_match(row["faceUV"],ref["faces"])
    exact_rgba=digest(bytes(v for p in predicted for v in p))
    prior=item.get("blender")
    if prior:
        original.require(prior["expected_rgba_sha256"]==exact_rgba, "prior independent expectation drift")
    status = ("FAIL" if interior or not cam_ok or not shape_ok or row["nonNearest"] or uv_mismatch or uv_extra
              else "HOLD" if ties or not coverage or not interior_coverage or item["group"]!="baseline"
              else "VERIFIED_BOUNDED" if diffs else "VERIFIED_EXACT")
    return dict(case, disposition=status, pixels=len(actual), rgba_errors=len(diffs),
                interior_errors=interior, interior_coverage=interior_coverage, interior_pixels=len(actual)-len(geom|edge),
                boundary_errors=len(diffs)-interior, alpha_errors=sum(actual[i][3]!=predicted[i][3] for i in diffs),
                silhouette_errors=sum(bool(actual[i][3])!=bool(predicted[i][3]) for i in diffs),
                depth_ties=len(ties), camera_match=cam_ok, geometry_match=shape_ok, missing_corners=missing,
                extra_positions=extra, independent_faces=len(ref["faces"]),
                base_uv_missing_faces=uv_mismatch, base_uv_extra_groups=uv_extra, expected_rgba_sha256=exact_rgba,
                blender_rgba_match=(case["rgba_sha256"]==prior["rgba_sha256"]) if prior else None)


def read_scope(scope, rebuilt):
    if rebuilt:
        from van001_original_writer_probe import PINS
        from van001_preflight import SCOPE, c
        from van001_queue_writer import checked_rows
        raw=SCOPE.read_bytes()
        original.require(c.git_blob(raw)==PINS["scope"],"locked scope contract")
        sizes=json.loads(raw)["census"]["summary"]
        ledger=rebuilt/"scope"
        slots=checked_rows(ledger/"render_slots.jsonl",sizes["render"])
        source=checked_rows(ledger/"source_scope.jsonl",sizes["source"])
    else:
        original.require(digest(scope.read_bytes())==original.SCOPE,"scope transport pin")
        with ZipFile(scope) as z:
            slots=list(map(json.loads,z.open("render_slots.jsonl")))
            source=list(map(json.loads,z.open("source_scope.jsonl")))
    original.require(len(slots)==len({s["case_id"] for s in slots})==15284 and
                     len(source)==len({s["path"] for s in source})==10308, "locked ledger populations")
    return slots,source


def bind_writer(work, jar_path, scope, plan_path, locked, pins, cases, runtime, settings, rebuilt):
    selected=[locked[case_digest([g,"assets/minecraft/"+p,k,v])] for g,p,k,v in original.CASES]
    queue,previous=queue_positions(SimpleNamespace(scope=scope,plan=plan_path,previous=None,
                                   scope_dir=rebuilt/"scope" if rebuilt else None,
                                   plan_dir=rebuilt/"plan" if rebuilt else None),
                                   list(locked.values()),selected)
    original.require(all(cases[cid]["disposition"] in ("VERIFIED_EXACT","VERIFIED_BOUNDED")
                         for cid in previous["renders"]), "writer prerequisite")
    original.models.ROOT=work/"source"
    load=material_loader(work/"materials",static_first_frame=True)
    with ZipFile(jar_path) as jar:
        def read(path,optional=False):
            if optional and path not in pins:
                return None
            raw=jar.read(path)
            original.require(digest(raw)==pins[path]["sha256"],"source member drift")
            return raw
        for path in pins:
            dest=original.models.ROOT/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(read(path))
        prepared={}
        frames={}
        renders={}
        for slot in selected:
            cid=slot["case_id"]
            record=prepare(slot,pins.get,material_loader=load)
            prepared[cid]=record
            if cid not in previous["renders"]:
                original.require(record["reason"]=="TINT_UNSUPPORTED","expected isolated tint hold")
                continue
            ref,_=original.reference(slot,read,static_first_frame=True)
            original.check_geometry(record,ref)
            case=cases[cid]
            frames[cid]=dict(case_id=cid,png_sha256=case["png_sha256"],bytes=case["png_bytes"])
            renders[cid]={k:case[k] for k in ("pixels","interior_pixels","rgba_errors","interior_errors",
                "boundary_errors","alpha_errors","png_sha256","rgba_sha256","expected_rgba_sha256")}
            renders[cid].update(ties=case["depth_ties"],
                disposition=case["disposition"].replace("VERIFIED_","PASS_"))
        return write_probe(work/"db",pins,selected,queue,previous,prepared,frames,renders,
                           dict(runtime,settings=settings),read,work)


def run(jar_path, scope, out, plan_path=None, rebuilt=None):
    plan_bytes=PLAN.read_bytes()
    original.require(digest(plan_bytes)==PLAN_SHA256, "evaluation plan changed")
    plan=json.loads(plan_bytes)
    original.require(digest(jar_path.read_bytes())==plan["source_jar_sha256"], "official jar pin")
    slots,source=read_scope(scope,rebuilt)
    locked={r["case_id"]:r for r in slots}
    pins={r["path"]:r for r in source}
    entries=plan["cases"]
    original.require(len(entries)==20 and len({x["slot"]["case_id"] for x in entries})==20
                     and Counter(x["group"] for x in entries)=={"baseline":8,"exception":12}, "frozen trial count")
    requests=[]
    refs={}
    sources={}
    with ZipFile(jar_path) as jar:
        for item in entries:
            slot=item["slot"]
            cid=slot["case_id"]
            original.require(slot==locked[cid], "trial slot identity")
            used={}
            def read(path,optional=False):
                if optional and path not in pins:return None
                raw=jar.read(path)
                original.require(digest(raw)==pins[path]["sha256"],"original member mismatch")
                used[path]=pins[path]["sha256"]
                if item.get("reason")=="MEAN_MIP0" and path.endswith(".mcmeta"):
                    if json.loads(raw)=={"texture":{"mipmap_strategy":"mean"}}:
                        return None
                return raw
            r,t=None,None
            model_refs=models(slot,read)
            if item["group"]=="baseline" or item.get("reason") in CHECKABLE:
                r,t=original.reference(slot,read,static_first_frame=True)
            if item.get("reason")=="ZERO_AREA":
                r["faces"]=[f for f in r["faces"] if len(set(map(tuple,f["vertices"])))>=3]
            c=r["camera"] if r else camera([[-.5,-.5,-.5],[.5,.5,.5]],slot["view"])
            requests.append(dict(id=cid, models=model_refs, special_block=item.get("special_block"),
                                 camera=[mc(c["center"],16),mc(c["direction"]),mc(c["up"]),16*c["scale"],
                                         16*c["near"],16*c["far"]]))
            refs[cid]=r,t,item
            sources[cid]=used
    baseline=next(x for x in entries if x["group"]=="baseline" and x["slot"]["group"]=="MODEL"
                  and x["slot"]["path"].endswith("/acacia_planks.json") and x["slot"]["view"]=="ISO_NE")
    stairs=next(x for x in entries if x["group"]=="baseline" and x["slot"]["group"]=="STATE_OPTION")
    for control in plan["controls"]:
        item=stairs if control=="wrong_state_rotation" else baseline
        cid=item["slot"]["case_id"]
        base=next(x for x in requests if x["id"]==cid)
        req=dict(base,id=control,control=control)
        if control=="wrong_state_rotation":
            req["models"]=[dict(m,y=(m.get("y",0)+90)%360) for m in base["models"]]
        requests.append(req)
        refs[control]=refs[cid]
    writer=None
    with tempfile.TemporaryDirectory(prefix="van001-specialist-") as tmp:
        work=Path(tmp)
        manifest=work/"input.json"
        manifest.write_text(json.dumps(requests))
        subprocess.run(["node",str(ROOT/"run.mjs"),str(jar_path.resolve()),str(manifest),tmp],check=True,timeout=300)
        runtime=json.loads((work/"execution.json").read_bytes())
        observed=runtime.pop("rows")
        runtime.update(backend=plan["backend"]["id"], version=plan["backend"]["version"],
                       evaluation_plan_sha256=PLAN_SHA256,
                       dependency_lock_sha256=digest((ROOT/"package-lock.json").read_bytes()),
                       adapter_code_sha256={p.name:digest(p.read_bytes()) for p in (Path(__file__),ROOT/"run.mjs")},
                       actions={k:os.environ.get(k) for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_JOB","GITHUB_RUN_ATTEMPT")})
        original.require([r["id"] for r in observed]==[r["id"] for r in requests],"observed trial identities")
        cases={}
        controls={}
        for row in observed:
            cid=row["id"]
            result=compare(row,work/(cid+".png"),*refs[cid])
            if cid in plan["controls"]:
                base=cases[result["case_id"]]
                controls[cid]=dict(result, detected=bool(result.get("generated") and base.get("generated")
                    and result["rgba_sha256"]!=base["rgba_sha256"] and result.get("interior_errors",0)>0))
            else:
                cases[cid]=dict(result,independent_member_sha256=sources[cid])
        if (plan_path or rebuilt) and all(r["disposition"] in ("VERIFIED_EXACT","VERIFIED_BOUNDED")
                             for r in cases.values() if r["group"]=="baseline"):
            original.require(all(r["detected"] for r in controls.values()),"writer negative controls")
            writer=bind_writer(work,jar_path,scope,plan_path,locked,pins,cases,runtime,plan["rendering"],rebuilt)
    counts=dict(Counter(r["disposition"] for r in cases.values()))
    public=dict(backend=plan["backend"],plan_sha256=PLAN_SHA256,
                ledger_transport="REBUILT_PINNED_MEMBERS" if rebuilt else "PINNED_ZIP",
                dependency_lock_sha256=digest((ROOT/"package-lock.json").read_bytes()),
                code_sha256={p.name:digest(p.read_bytes()) for p in (Path(__file__),ROOT/"run.mjs")},
                provenance=dict(jar_sha256=plan["source_jar_sha256"],settings=plan["rendering"],job={
                    key:os.environ.get(key) for key in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_JOB","GITHUB_RUN_ATTEMPT")}),
                runtime=runtime,counts=counts,cases=cases,controls=controls,writer=writer,
                production_batches=0,media_transferred=False)
    out.mkdir(parents=True,exist_ok=True)
    (out/"summary.json").write_text(json.dumps(public,sort_keys=True,indent=2)+"\n")
    print(json.dumps(counts,sort_keys=True))


def applicability(jar_path, scope, out, baseline, rebuilt=None):
    original.require(digest(jar_path.read_bytes())==original.JAR,"applicability original pin")
    slots,_=read_scope(scope,rebuilt)
    with ZipFile(jar_path) as jar:
        requests=[dict(id=s["case_id"], inspect=True, models=models(s,jar.read)) for s in slots]
    with tempfile.TemporaryDirectory(prefix="van001-specialist-census-") as tmp:
        work=Path(tmp)
        manifest=work/"input.json"
        manifest.write_text(json.dumps(requests))
        subprocess.run(["node",str(ROOT/"run.mjs"),str(jar_path.resolve()),str(manifest),tmp],check=True,timeout=300)
        runtime=json.loads((work/"execution.json").read_bytes())
    rows=runtime.pop("rows")
    original.require([r["id"] for r in rows]==[s["case_id"] for s in slots], "slot census order")
    original.require(all("status" in r for r in rows),"applicability resolution failure")
    out.mkdir(parents=True,exist_ok=True)
    if baseline:
        raw=baseline.read_bytes()
        original.require(digest(raw)=="41904d38d28ea985a479688d512beb33622218fd25d5e40edab976b952f94ab7",
                         "historical applicability transport pin")
        with ZipFile(baseline) as z:
            prior=list(map(json.loads,z.open("audit/candidate/slots.jsonl")))
        original.require([r["case_id"] for r in prior]==[r["id"] for r in rows],"historical census order")
        for before,after in zip(prior,rows,strict=True):
            after["prior_blender"]=before["status"]
    counts=dict(Counter(r["status"] for r in rows))
    held_counts=dict(Counter(r["status"] for r in rows
                            if r.get("prior_blender","READY_BOUNDED_INPUT_ONLY")!="READY_BOUNDED_INPUT_ONLY"))
    (out/"slots.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in rows))
    summary=dict(counts=counts,prior_blender_hold_counts=held_counts,total=len(rows),runtime=runtime,
                 meaning="DECLARATION_PRECHECK_NOT_RENDER_OR_ACCURACY",media_transferred=False,
                 production_batches=0,rendered=0)
    (out/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
    print(json.dumps(counts,sort_keys=True))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ("jar","out"):
        cli.add_argument("--"+name,type=Path,required=True)
    ledger=cli.add_mutually_exclusive_group(required=True)
    ledger.add_argument("--scope",type=Path)
    ledger.add_argument("--rebuilt",type=Path)
    cli.add_argument("--plan",type=Path)
    cli.add_argument("--applicability",action="store_true")
    cli.add_argument("--baseline",type=Path)
    a=cli.parse_args()
    if a.rebuilt and a.plan:
        cli.error("rebuilt ledgers already include the plan")
    if a.applicability:
        applicability(a.jar,a.scope,a.out,a.baseline,a.rebuilt)
    else:
        run(a.jar,a.scope,a.out,a.plan,a.rebuilt)
