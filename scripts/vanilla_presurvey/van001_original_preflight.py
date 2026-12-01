"""Read verified Mojang client members and run a bounded, metadata-only preflight."""
import argparse
from collections import Counter
from hashlib import sha256
import io
import itertools
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

from PIL import Image
import png
import van001_render_input_bridge as bridge
import van001_model_domain as models
import van001_state_domain as state
from van001_render_cutout_frame import material_loader
from van001_render_bridge_audit import expected
from van001_original_writer_probe import PINS, queue_positions, run as run_writer

JAR = "1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd"
SCOPE = "6dfdeffb90490f1a017d661574303c716f3a067730bb91d937d669e75a7725a1"
# Fixed distinct cases. Unsupported inputs are retained as HOLD, never substituted.
CASES = [
    ("MODEL","models/block/acacia_planks.json","canonical","ISO_NE"),
    ("MODEL","models/block/acacia_planks.json","canonical","ISO_SW"),
    ("MODEL","models/block/torch.json","canonical","ISO_NE"),
    ("MODEL","models/block/sea_lantern.json","canonical","ISO_NE"),
    ("MODEL","models/block/spruce_leaves.json","canonical","ISO_NE"),
    ("STATE_OPTION","blockstates/oak_stairs.json",[0,0],"ISO_NE"),
    ("MULTIPART_ASSEMBLY","blockstates/oak_fence.json",
     {"east":"true","north":"false","south":"false","west":"false"},"ISO_NE"),
]


FIRST_FRAME_CASES = {
    "assets/minecraft/models/block/blast_furnace_on.json": "e83fe219dc5ad19f610c2861fdf80f0e925dae6430fb64b27a5e0f1b85e950ea",
    "assets/minecraft/models/block/magma_block.json": "d8d22d64ca1192a213d8a31fa0be0d88f20e31b151968d44135abc51e22b041e",
}


def first_frame_start(index, progress):
    require(type(index) is int and index == 0 and type(progress) is int and progress == 0,
            "independent static first frame start")


def digest(raw):
    return sha256(raw).hexdigest()


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def matches(condition,values):
    for key,value in condition.items():
        if key in ("OR","AND"):
            parts=[matches(p,values) for p in value]
            if not (any(parts) if key=="OR" else all(parts)):
                return False
        else:
            neg=value.startswith("!")
            if (values.get(key) in value.lstrip("!").split("|"))==neg:
                return False
    return True


def reference(slot,read,*,static_first_frame=False):
    group,path,key=slot["group"],slot["path"],slot["key"]
    def doc(p):
        return json.loads(read(p))
    def location(identifier,kind,suffix):
        ns,sep,name=identifier.partition(":")
        return "assets/"+(ns if sep else "minecraft")+"/"+kind+"/"+(name if sep else ns)+suffix
    if group=="MODEL":
        selected=[(path,0,0,False)]
    else:
        source=doc(path)
        if group=="STATE_OPTION":
            rules=list(source["variants"].values()) if "variants" in source else [v["apply"] for v in source["multipart"]]
            rule=rules[key[0]]
            choices=[rule] if isinstance(rule,dict) else rule
            options=[choices[key[1]]]
        else:
            options=[]
            indices=[]
            for i,rule in enumerate(source["multipart"]):
                if matches(rule.get("when",{}),key):
                    value=rule["apply"]
                    options.append(value if isinstance(value,dict) else value[0])
                    indices.append(i)
            require(indices==slot["matched_rules"],"independent multipart rules")
        selected=[(location(v["model"],"models",".json"),v.get("x",0),v.get("y",0),v.get("uvlock",False)) for v in options]
    faces=[]
    textures={}
    dimensions={}
    for initial,x,y,lock in selected:
        chain=[]
        p=initial
        while p:
            require(all(p!=k for k,v in chain),"independent parent cycle")
            row=doc(p);chain.append((p,row))
            p=location(row["parent"],"models",".json") if "parent" in row else None
        provider=next(row for p,row in chain if "elements" in row)
        names={}
        for _,row in reversed(chain):
            names.update(row.get("textures",{}))
        for e in provider["elements"]:
            for direction,fd in sorted(e["faces"].items()):
                name=fd["texture"];visited=set()
                while name.startswith("#"):
                    require(name not in visited,"independent texture cycle")
                    visited.add(name);name=names[name[1:]]
                p=location(name,"textures",".png")
                if p not in textures:
                    w,h,rows,_=png.Reader(bytes=read(p)).asRGBA8()
                    source_size=[w,h]
                    index=x0=y0=0
                    rgba=b"".join(bytes(row) for row in rows)
                    meta=read(p+".mcmeta",optional=True)
                    if meta:
                        metadata=json.loads(meta)
                        require(set(metadata)=={"animation"} and isinstance(metadata["animation"],dict),
                                "independent metadata scope")
                        animation=metadata["animation"]
                        require(set(animation)<={"width","height","frametime","frames","interpolate"},
                                "independent animation fields")
                        interpolate=animation.get("interpolate",False)
                        require(type(interpolate) is bool and (not interpolate or static_first_frame),
                                "independent interpolation")
                        fw=animation.get("width",w if "height" in animation else min(w,h))
                        fh=animation.get("height",h if "width" in animation else min(w,h))
                        first=(animation.get("frames") or [0])[0]
                        index=first["index"] if isinstance(first,dict) else first
                        if interpolate:
                            first_frame_start(index,0)
                        require(type(index) is int and fw>0 and fh>0 and
                                w%fw==h%fh==0 and 0<=index<(w//fw)*(h//fh),"independent frame bounds")
                        row,col=divmod(index,w//fw)
                        x0,y0=col*fw,row*fh
                        rgba=b"".join(rgba[(j*w+col*fw)*4:(j*w+(col+1)*fw)*4] for j in range(row*fh,(row+1)*fh))
                        w,h=fw,fh
                    dimensions[p]=dict(size=[w,h],source_size=source_size,first_playback_index=index,
                                       frame_rect=[x0,y0,w,h],rgba_sha256=digest(rgba))
                    if static_first_frame and meta and interpolate:
                        dimensions[p].update(interpolate_declared=True, interpolation_progress=0)
                    textures[p]=list(zip(*(rgba[i::4] for i in range(4))))
                _,uv,positions=state.reference(e,direction,x,y,lock)
                faces.append(dict(texture=p,uv=[[u,1-v] for u,v in uv],
                    vertices=[[a/16-.5,.5-c/16,b/16-.5] for a,b,c in positions]))
    points=[p for f in faces for p in f["vertices"]]
    bounds=[(min(-.5,*v),max(.5,*v)) for v in zip(*points)]
    center=[sum(l)/2 for l in bounds]
    sign=1 if slot["view"]=="ISO_NE" else -1
    n=[sign/math.sqrt(3),sign/math.sqrt(3),1/math.sqrt(3)]
    right=[-sign/math.sqrt(2),sign/math.sqrt(2),0]
    up=[-sign/math.sqrt(6),-sign/math.sqrt(6),2/math.sqrt(6)]
    def extent(axis):
        proj=[sum(a*b for a,b in zip(c,axis)) for c in itertools.product(*bounds)]
        return max(proj)-min(proj)
    scale=1.125*max(1,extent(right),extent(up))
    return dict(camera=dict(center=center,direction=n,right=right,up=up,scale=scale,
                            distance=4*scale,near=.01,far=16*scale+1,resolution=[256,256]),
                faces=faces,materials=dimensions),textures


def check_geometry(record, ref):
    require(len(record["faces"])==len(ref["faces"])>0,"independent face counts")
    for actual, want in zip(record["faces"], ref["faces"], strict=True):
        require(actual["texture"]==want["texture"],"independent face texture")
        for key,width in (("vertices",3),("uv",2)):
            require(len(actual[key])==len(want[key])==4 and
                    all(len(a)==len(b)==width and all(abs(x-y)<1e-6 for x,y in zip(a,b,strict=True))
                        for a,b in zip(actual[key],want[key],strict=True)),"independent geometry/UV")
    require(set(record["materials"])==set(ref["materials"]) and
            all(all(record["materials"][p][k]==v for k,v in want.items())
                for p,want in ref["materials"].items()),"independent texture frame")
    for k in ("center","direction","right","up"):
        require(len(record["camera"][k])==len(ref["camera"][k])==3 and
                all(abs(x-y)<1e-6 for x,y in zip(record["camera"][k],ref["camera"][k],strict=True)),
                "independent camera input")
    require(all(abs(record["camera"][k]-ref["camera"][k])<1e-6 for k in ("scale","distance","near","far"))
            and record["camera"]["resolution"]==ref["camera"]["resolution"],"independent camera projection")


def shape_controls(record, ref):
    from copy import deepcopy
    checked=[]
    for name,mutate in (
        ("face_count",lambda r:r["faces"].pop()),
        ("vertex_count",lambda r:r["faces"][0]["vertices"].pop()),
        ("vertex_width",lambda r:r["faces"][0]["vertices"][0].pop()),
        ("uv_count",lambda r:r["faces"][0]["uv"].pop()),
        ("texture_size",lambda r:next(iter(r["materials"].values()))["size"].pop()),
        ("far_clip",lambda r:r["camera"].__setitem__("far",1)),
    ):
        changed=deepcopy(record)
        mutate(changed)
        try:
            check_geometry(changed,ref)
        except ValueError:
            checked.append(name)
        else:
            raise ValueError("accepted malformed "+name)
    return checked


def first_frame_controls(slot, read, record, ref):
    from copy import deepcopy

    target=next(p for p,v in ref["materials"].items() if v.get("interpolate_declared"))
    sidecar=target+".mcmeta"
    width,height=ref["materials"][target]["size"]
    with Image.open(io.BytesIO(read(target))) as sheet:
        sheet=sheet.convert("RGBA")
        x,y=(width,0) if sheet.width>width else (0,height)
        require(x+width<=sheet.width and y+height<=sheet.height,"second frame control shape")
        next_frame=digest(sheet.crop((x,y,x+width,y+height)).tobytes())
    require(next_frame!=ref["materials"][target]["rgba_sha256"],"second frame control must differ")

    def altered_metadata(change):
        def modified(path, optional=False):
            raw=read(path,optional)
            if path==sidecar:
                meta=json.loads(raw)
                change(meta)
                return models.enc(meta)
            return raw
        return modified

    def altered_record(key,value):
        trial=deepcopy(record)
        trial["materials"][target][key]=value
        return trial

    checks=(
        ("index",lambda:reference(slot,altered_metadata(lambda m:m["animation"].update(frames=[1,0])),
                                  static_first_frame=True)),
        ("position",lambda:check_geometry(altered_record("frame_rect",[1,0,*ref["materials"][target]["size"]]),ref)),
        ("different_frame",lambda:check_geometry(altered_record("rgba_sha256",next_frame),ref)),
        ("progress",lambda:check_geometry(altered_record("interpolation_progress",1),ref)),
        ("expectation",lambda:check_geometry(record,dict(ref,materials={}))),
        ("metadata",lambda:reference(slot,altered_metadata(lambda m:m.update(texture={"unknown":True})),
                                     static_first_frame=True)),
    )
    passed=[]
    for name, check in checks:
        try:
            check()
        except ValueError:
            passed.append(name)
        else:
            raise ValueError("static first frame negative accepted "+name)
    return passed


def run(args):
    require(digest(args.jar.read_bytes())==JAR,"source archive pin")
    if args.scope_dir:
        from van001_preflight import SCOPE as SCOPE_LOCK, c
        raw=SCOPE_LOCK.read_bytes()
        require(c.git_blob(raw)==PINS["scope"],"scope contract")
        locked=json.loads(raw)["census"]["summary"]
        ledgers=[]
        for file,key in (("source_scope.jsonl","source"),("render_slots.jsonl","render")):
            data=(args.scope_dir/file).read_bytes()
            require(digest(data)==locked[key]["sha256"],"rebuilt scope ledger "+key)
            rows=list(map(json.loads,data.splitlines()))
            require(len(rows)==locked[key]["rows"],"rebuilt scope ledger count "+key)
            ledgers.append(rows)
        source,slots=ledgers
        pins={v["path"]:v for v in source}
    else:
        require(digest(args.scope.read_bytes())==SCOPE,"scope archive pin")
        with ZipFile(args.scope) as z:
            pins={v["path"]:v for v in map(json.loads,z.open("source_scope.jsonl"))}
            slots=list(map(json.loads,z.open("render_slots.jsonl")))
    require(len(pins)==10308 and len(slots)==15284,"scope denominator")
    table={bridge.digest([s[k] for k in ("group","path","key","view")]):s for s in slots}
    require(len(table)==len(slots) and all(k==s["case_id"] for k,s in table.items()),"slot identity")
    selected=[table[bridge.digest([g,"assets/minecraft/"+p,k,v])] for g,p,k,v in CASES]
    if args.first_frame_render:
        selected=[table[cid] for cid in FIRST_FRAME_CASES.values()]
        require(all((s["path"],s["group"],s["key"],s["view"])==(path,"MODEL","canonical","ISO_NE")
                    for path,s in zip(FIRST_FRAME_CASES,selected,strict=True)),"first frame case lock")
    queue,previous=queue_positions(args,slots,selected) if args.writer else ({},None)
    writer=None
    with tempfile.TemporaryDirectory() as tmp,ZipFile(args.jar) as jar:
        root=Path(tmp)
        models.ROOT=root/"source"
        materials=root/"materials"
        require(len(jar.namelist())==len(set(jar.namelist())),"duplicate original members")
        def read(name,optional=False):
            if optional and name not in pins:
                return None
            raw=jar.read(name)
            pin=pins[name]
            require(digest(raw)==pin["sha256"] and len(raw)==pin["bytes"],"original byte drift "+name)
            return raw
        for name in pins:
            raw=read(name)
            p=models.ROOT/name
            p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
        # The locked plan is a static image of the first declared playback frame.
        # Keep a legacy gate for regression checks and leave other readers unchanged.
        static_first_frame=not args.legacy_interpolation_hold
        basic_load=material_loader(materials,static_first_frame=static_first_frame,
                                   mean_mip0_only=args.mean_mip0_candidate)
        saved={}
        issues={}
        def load(tp,pin):
            pin(tp);pin(tp+".mcmeta")
            if tp in issues:
                raise bridge.Hold(issues[tp])
            if tp not in saved:
                try:saved[tp]=basic_load(tp,pin)
                except bridge.Hold as e:issues[tp]=str(e);raise
            return saved[tp]
        summaries={}
        counter=Counter()
        rows=[]
        records={}
        refs={}
        prepared={}
        checks=[]
        frame_checks={}
        frame_sources={}
        wanted={v["case_id"] for v in selected}
        for slot in (slots if args.all else selected):
            try:
                rec=bridge.prepare(slot,pins.get,material_loader=load,
                                   omit_exact_zero_area=args.zero_area_candidate)
                status=rec["status"] if rec["status"]!="HOLD" else rec["reason"]
            except (ValueError,KeyError,TypeError,AssertionError) as exc:
                status="PREPARATION_REVIEW_"+type(exc).__name__
                rec=None
            counter[status]+=1
            if args.all:
                row=dict(case_id=slot["case_id"],status=status)
                if args.zero_area_candidate and rec and rec.get("zero_area_declarations"):
                    row["zero_area_declarations"]=len(rec["zero_area_declarations"])
                rows.append(row)
            cid=slot["case_id"]
            if cid in wanted:
                summaries[cid]=dict(path=slot["path"],view=slot["view"],group=slot["group"],key=slot["key"],status=status)
                prepared[cid]=rec
                if rec and rec["status"]=="READY_BOUNDED_INPUT_ONLY":
                    ref,tex=reference(slot,read,static_first_frame=static_first_frame)
                    check_geometry(rec,ref)
                    if not checks:
                        checks=shape_controls(rec,ref)
                    if args.first_frame_render:
                        frame_checks[cid]=first_frame_controls(slot,read,rec,ref)
                        frame_sources[cid]={p:v for p,v in ref["materials"].items() if v.get("interpolate_declared")}
                    records[cid]=rec;refs[cid]=ref,tex
                    summaries[cid].update(faces=len(rec["faces"]),sources={p:r["sha256"] for p,r in rec["pins"].items()})
        if args.first_frame_render:
            require(len(refs)==2 and all(len(v)==1 for v in frame_sources.values()),"two static first-frame references")
        renders={}
        if args.lock:
            from van001_render_readiness_evidence import LOCK,MANIFEST
            import probe
            require(digest(args.lock.read_bytes())==LOCK,"runtime lock")
            graphics=probe.observe(json.loads(args.lock.read_bytes()),MANIFEST)
            inp=root/"inputs.json";inp.write_bytes(models.enc(records))
            script=Path(__file__).with_name("van001_render_blender_core.py")
            output=root/"frames"
            subprocess.run(["xvfb-run","-a","blender","--background","--factory-startup","--threads","2","--python-exit-code","1",
                "--python",str(script),"--",str(inp),str(materials),str(output)],check=True,stdout=subprocess.DEVNULL)
            manifest=json.loads((output/"render.json").read_bytes())
            require(manifest["input_sha256"]==digest(inp.read_bytes()) and set(manifest["frames"])==set(records),"Blender input binding")
            for cid,(ref,tex) in refs.items():
                raw=(output/(cid+".png")).read_bytes()
                frame=manifest["frames"][cid]
                require(digest(raw)==frame["png_sha256"] and frame["case_id"]==cid,"render output binding")
                camera=ref["camera"];origin=[a+4*camera["scale"]*b for a,b in zip(camera["center"],camera["direction"])]
                require(len(frame["camera_world"])==4 and all(len(row)==4 for row in frame["camera_world"]),
                        "independent camera matrix shape")
                for j,axis in enumerate((camera["right"],camera["up"],camera["direction"],origin)):
                    require(max(abs(frame["camera_world"][i][j]-v) for i,v in enumerate(axis))<2e-6,"independent camera")
                require(all(abs(frame[k]-camera[k])<2e-6 for k in ("scale","near","far"))
                        and frame["resolution"]==camera["resolution"],"independent rendered clipping")
                predicted,g,t,ties=expected(ref,tex,cutout=True)
                interior_pixels=len(predicted)-len(g|t)
                require(len(predicted)==65536 and interior_pixels>0 and
                        any(px[3] and i not in g|t for i,px in enumerate(predicted)), "no independent interior coverage")
                with Image.open(io.BytesIO(raw)) as im:
                    require(im.mode=="RGBA" and im.size==(256,256),"output format");actual=list(im.getdata())
                diffs=[i for i,(a,b) in enumerate(zip(actual,predicted,strict=True)) if a!=b]
                interior=sum(i not in g|t for i in diffs)
                alpha=sum(actual[i][3]!=predicted[i][3] for i in diffs)
                renders[cid]=dict(pixels=len(actual),interior_pixels=interior_pixels,rgba_errors=len(diffs),interior_errors=interior,
                    boundary_errors=len(diffs)-interior,alpha_errors=alpha,ties=len(ties),png_sha256=digest(raw),
                    rgba_sha256=digest(bytes(v for p in actual for v in p)),
                    expected_rgba_sha256=digest(bytes(v for p in predicted for v in p)),
                    disposition="FAIL" if interior else "HOLD" if ties else "PASS_BOUNDED" if diffs else "PASS_EXACT")
            runtime=dict(blender=manifest["blender"],engine=manifest["engine"],device=manifest["device"],glx=graphics,
                manifest=MANIFEST,runtime_lock=LOCK,host=os.uname().release,
                architecture=os.uname().machine,host_cpu=next(line.split(":",1)[1].strip() for line in
                    Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")),
                config=args.config,archive_sha256=args.archive_sha256,
                settings={k:manifest[k] for k in ("engine","threads","samples","stamp_flags","input_sha256")},
                actions={k:os.environ.get(k) for k in ("GITHUB_RUN_ID","GITHUB_JOB","GITHUB_RUN_ATTEMPT","GITHUB_SHA")})
            if args.writer:
                writer=run_writer(root/"db",pins,selected,queue,previous,prepared,
                                  manifest["frames"],renders,runtime,read,output)
        else:
            runtime=None
    args.out.mkdir(exist_ok=True,parents=True)
    result=dict(source_sha256=JAR,source_verified_count=len(pins),slot_denominator=len(slots),processed_slots=sum(counter.values()),
        preparation_status=dict(counter),registered_cases=summaries,source_first_cases=len(refs),renders=renders,runtime=runtime,
        production_batches=0,media_transferred=False,writer=writer,oracle_controls=checks,
        static_first_frame_candidate=args.static_first_frame_candidate,
        first_frame_render=args.first_frame_render,first_frame_controls=frame_checks,first_frame_sources=frame_sources,
        static_first_frame_enabled=static_first_frame,
        zero_area_candidate=args.zero_area_candidate,mean_mip0_candidate=args.mean_mip0_candidate)
    (args.out/"summary.json").write_bytes(models.enc(result)+b"\n")
    if args.all:
        (args.out/"slots.jsonl").write_bytes(b"".join(models.enc(row)+b"\n" for row in rows))
    print(json.dumps({k:v for k,v in result.items() if k not in ("registered_cases",)}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("jar","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    sources=parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--scope",type=Path)
    sources.add_argument("--scope-dir",type=Path)
    parser.add_argument("--all",action="store_true")
    parser.add_argument("--lock",type=Path)
    parser.add_argument("--writer",action="store_true")
    parser.add_argument("--first-frame-render",action="store_true")
    parser.add_argument("--zero-area-candidate",action="store_true")
    parser.add_argument("--mean-mip0-candidate",action="store_true")
    policy=parser.add_mutually_exclusive_group()
    policy.add_argument("--static-first-frame-candidate",action="store_true")
    policy.add_argument("--legacy-interpolation-hold",action="store_true")
    plans=parser.add_mutually_exclusive_group()
    plans.add_argument("--plan",type=Path)
    plans.add_argument("--plan-dir",type=Path)
    parser.add_argument("--previous",type=Path)
    parser.add_argument("--config")
    parser.add_argument("--archive-sha256")
    args=parser.parse_args()
    if args.writer and (args.all or not all((args.lock,(args.plan or args.plan_dir),args.config,args.archive_sha256))):
        parser.error("--writer requires the bounded run and all OCI/plan/prior pins")
    if (args.static_first_frame_candidate or args.zero_area_candidate or args.mean_mip0_candidate) and (not args.all or args.lock or args.writer):
        parser.error("read-only candidates require --all and cannot be used in rendering or writer")
    if args.first_frame_render and (args.all or args.writer or args.static_first_frame_candidate or args.legacy_interpolation_hold or
                                    not all((args.lock,args.config,args.archive_sha256))):
        parser.error("--first-frame-render requires approved OCI and the two-case isolated trial")
    run(args)
