"""Bounded cutout and first-declared animation frame material adapter.
Original fixtures only in the CLI. No runtime animation or blend sorting approval.
"""
import argparse, copy, io, json, subprocess, time, platform
from pathlib import Path
from PIL import Image
import png
import design_contract as c
import van001_model_domain as m
import van001_render_input_bridge as b
import van001_texture_domain as td
import van001_render_domain as rd
import van001_render_bridge_audit as audit

def req(ok,msg):b.exact(ok,msg)
def hold(ok,msg):b.require(ok,msg)
def sha(raw):return m.sha(raw)

def material_loader(target, *, static_first_frame=False, mean_mip0_only=False):
    def load(tp,pin):
        source_pin=pin(tp);hold(source_pin is not None,"SOURCE_MISSING")
        raw=m.read(source_pin);meta=pin(tp+".mcmeta");md=None;source_mip0=False
        if meta is not None:
            meta_raw=m.read(meta)
            try:md=json.loads(meta_raw)
            except (UnicodeDecodeError,json.JSONDecodeError) as exc:raise b.Hold("METADATA_UNSUPPORTED") from exc
            source_mip0=mean_mip0_only and md=={"texture":{"mipmap_strategy":"mean"}}
            hold(source_mip0 or (isinstance(md,dict) and set(md)=={"animation"} and
                                 isinstance(md["animation"],dict)),"METADATA_UNSUPPORTED")
        try:
            with Image.open(io.BytesIO(raw)) as source:
                hold(source.format=="PNG","TEXTURE_FORMAT");im=source.convert("RGBA")
        except (OSError,Image.DecompressionBombError) as exc:raise b.Hold("TEXTURE_FORMAT") from exc
        w,h=im.size;pw,ph,rows,_=png.Reader(bytes=raw).asRGBA8();rows=[bytes(row) for row in rows]
        req((w,h,im.tobytes())==(pw,ph,b"".join(rows)),"dual decoder")
        a=md.get("animation") if md is not None else None
        if a is not None:
            hold(set(a)<={"width","height","frametime","frames","interpolate"},"ANIMATION_FIELDS")
            # Only the declared frame at elapsed time zero is used in this opt-in trial.
            # The runtime sequence and interpolation defaults remain unchanged.
            hold(a.get("interpolate",False) is False or
                 (static_first_frame and a.get("interpolate") is True),"INTERPOLATION_UNSUPPORTED")
            hold("frames" not in a or isinstance(a["frames"],list) and bool(a["frames"]),"ANIMATION_SCHEDULE")
        try:fw,fh,seq,interp=td.schedule(a,w,h)
        except (ValueError,TypeError,KeyError,ZeroDivisionError):raise b.Hold("ANIMATION_SCHEDULE")
        hold(bool(seq),"ANIMATION_SCHEDULE")
        index=seq[0][0]
        if interp:
            hold(static_first_frame and index == 0, "INTERPOLATION_UNSUPPORTED")
        x=index%(w//fw)*fw;y=index//(w//fw)*fh
        frame=im.crop((x,y,x+fw,y+fh));ref=b"".join(row[x*4:(x+fw)*4] for row in rows[y:y+fh])
        req(frame.tobytes()==ref,"frame decoder disagreement")
        alpha=td.alpha(ref);kind=td.alpha_class(alpha)
        hold(kind in ("OPAQUE","BINARY"),"PARTIAL_ALPHA_SORTING_UNSUPPORTED")
        hold(alpha["opaque"]>0,"ALL_TRANSPARENT_UNSUPPORTED")
        dest=target/tp;dest.parent.mkdir(parents=True,exist_ok=True);frame.save(dest,format="PNG")
        return dict(path=tp,sha256=sha(dest.read_bytes()),rgba_sha256=sha(ref),size=[fw,fh],source_sha256=sha(raw),metadata_sha256=meta["sha256"] if meta else None,source_size=[w,h],first_playback_index=index,first_duration_ticks=seq[0][1],declared_schedule=seq,interpolate_declared=interp,interpolation_progress=0,frame_rect=[x,y,fw,fh],alpha_class=kind,alpha_counts=alpha,runtime_animation=False,
                    **({"mean_source_mip0_candidate":True} if source_mip0 else {}))
    return load

def fixtures(out):
    root=out/"synthetic";root.mkdir();target=out/"textures";target.mkdir()
    pins={};old=m.ROOT;m.ROOT=root
    def put(path,value):
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True)
        raw=value if isinstance(value,bytes) else m.enc(value);p.write_bytes(raw)
        pins[path]=dict(path=path,git_blob=c.git_blob(raw),sha256=sha(raw),bytes=len(raw))
    def mp(n):return "assets/fixture/models/block/"+n+".json"
    def tp(n):return "assets/fixture/textures/block/"+n+".png"
    def color(n,x,y):
        if n=="cutout":return (30+x*21,40+y*19,80+(x+y)*7,255 if (x+y)%2 else 0)
        if n=="back":return (40+x*7,110+y*10,170,255)
        if n=="sheet":return (30+120*(y//8)+x*9,20+(y%8)*24,80+(y//8)*40,255)
        if n=="partial":return (90,100,110,128)
        if n=="empty":return (90,100,110,0)
        raise ValueError(n)
    def image(n,h=8):
        im=Image.new("RGBA",(8,h));im.putdata([color(n,x,y) for y in range(h) for x in range(8)])
        buf=io.BytesIO();im.save(buf,format="PNG");put(tp(n),buf.getvalue())
    def plane(y,tex):
        return {"from":[2,y,2],"to":[14,y,14],"faces":{"up":{"texture":tex,"uv":[0,0,16,16]}}}
    def model(n,front,back=False):
        es=[plane(12,"#front")]
        if back:es.append(plane(4,"#back"))
        put(mp(n),dict(textures={"front":"fixture:block/"+front,"back":"fixture:block/back"},elements=es))
    def slot(n,view="ISO_NE"):
        path=mp(n);return dict(group="MODEL",path=path,key="canonical",view=view,case_id=b.digest(["MODEL",path,"canonical",view]))
    try:
        for n in ("cutout","back","partial","empty"):image(n)
        image("sheet",16)
        put(tp("sheet")+".mcmeta",{"animation":{"frametime":2,"frames":[{"index":1,"time":3},0,1]}})
        model("cut","cutout");model("over","cutout",True);model("anim","sheet")
        load=material_loader(target)
        slots={"cutout_ne":slot("cut"),"cutout_sw":slot("cut","ISO_SW"),"cutout_over":slot("over"),"animation_first":slot("anim")}
        records={n:b.prepare(q,pins.get,material_loader=load) for n,q in slots.items()}
        req(all(v["status"]=="READY_BOUNDED_INPUT_ONLY" for v in records.values()),"fixture inputs")
        req([len(records[n]["faces"]) for n in slots]==[1,1,2,1],"face counts")
        a=records["animation_first"]["materials"][tp("sheet")]
        req(a["first_playback_index"]==1 and a["frame_rect"]==[0,8,8,8] and a["first_duration_ticks"]==3 and a["declared_schedule"]==[(1,3),(0,2),(1,2)],"first declared frame")
        # Independent expected texels from fixture color formulas, not crop bytes.
        tex={tp(n):[color(n,x,y) for y in range(8) for x in range(8)] for n in ("cutout","back")}
        tex[tp("sheet")]=[color("sheet",x,y+8) for y in range(8) for x in range(8)]
        for rec in records.values():
            for path,v in rec["materials"].items():req(sha(bytes(c for px in tex[path] for c in px))==v["rgba_sha256"],"fixture expected pixels")
        negative=copy.deepcopy(records["animation_first"]);wrong=tp("wrong_frame")
        im=Image.new("RGBA",(8,8));im.putdata([color("sheet",x,y) for y in range(8) for x in range(8)])
        dest=target/wrong;im.save(dest,format="PNG")
        negative["materials"]={wrong:dict(a,path=wrong,sha256=sha(dest.read_bytes()),rgba_sha256=sha(im.tobytes()),first_playback_index=0,frame_rect=[0,0,8,8])}
        for face in negative["faces"]:face["texture"]=wrong
        records["animation_wrong_frame"]=negative
        negatives={}
        def expect_hold(name,reason):
            rec=b.prepare(slot(name),pins.get,material_loader=load)
            req(rec["status"]=="HOLD" and rec["reason"]==reason and "faces" not in rec,name+str(rec));negatives[name]=reason
        model("partial","partial");expect_hold("partial","PARTIAL_ALPHA_SORTING_UNSUPPORTED")
        model("empty","empty");expect_hold("empty","ALL_TRANSPARENT_UNSUPPORTED")
        put(tp("interp"),(root/tp("sheet")).read_bytes());put(tp("interp")+".mcmeta",{"animation":{"interpolate":True}});model("interp","interp");expect_hold("interp","INTERPOLATION_UNSUPPORTED")
        put(tp("bad"),(root/tp("sheet")).read_bytes());put(tp("bad")+".mcmeta",{"animation":{"frames":[2]}});model("bad","bad");expect_hold("bad","ANIMATION_SCHEDULE")
        put(tp("meta"),(root/tp("sheet")).read_bytes());put(tp("meta")+".mcmeta",{"texture":{"blur":True}});model("meta","meta");expect_hold("meta","METADATA_UNSUPPORTED")
        # Prior default behaviour preserved for both alpha and metadata.
        for n,reason in (("cut","NONOPAQUE_UNSUPPORTED"),("anim","ANIMATION_METADATA_UNSUPPORTED")):
            rec=b.prepare(slot(n),pins.get);req(rec["status"]=="HOLD" and rec["reason"]==reason,"legacy gate drift")
        return records,tex,negatives
    finally:m.ROOT=old

def main(out,lock):
    start=time.monotonic();import probe
    raw=lock.read_bytes();req(sha(raw)=="fe50c306359bb3d58a3d453b7572b0c774ce4c1b46e7d31656e96ef279b07592","runtime pin")
    probe.observe(json.loads(raw),"sha256:09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6")
    records,tex,holds=fixtures(out)
    inp=out/"input_records.json";inp.write_bytes(m.enc(records))
    frames=out/"frames";script=Path(__file__).with_name("van001_render_bridge_blender.py")
    subprocess.run(["xvfb-run","-a","/usr/bin/blender","--background","--factory-startup","--threads","2","--python-exit-code","1","--python",str(script),"--","--fixture-mode","cutout_frame","--input",str(inp),"--textures",str(out/"textures"),"--out",str(frames)],check=True)
    manifest=json.loads((frames/"render.json").read_bytes())
    req((manifest["blender"],manifest["engine"],manifest["threads"],manifest["samples"],manifest["input_sha256"],manifest["minecraft_renders"])==("4.0.2","BLENDER_EEVEE",2,1,sha(inp.read_bytes()),0),"environment")
    req("llvmpipe" in manifest["device"]["renderer_get"] and manifest["device"]["device_type_get"]=="SOFTWARE","device")
    req(not any(manifest["stamp_flags"].values()) and manifest["raw_png_rewritten"] is False and set(manifest["frames"])==set(records),"manifest")
    results={}
    for name,row in manifest["frames"].items():
        neg=name=="animation_wrong_frame";rec=records["animation_first" if neg else name];cam=rec["camera"]
        req(row["case_id"]==rec["case_id"] and row["faces"]==len(rec["faces"]) and row["loops"]==4*len(rec["faces"]) and row["materials"]==len(rec["materials"]),"frame binding")
        origin=[a+b*cam["distance"] for a,b in zip(cam["center"],cam["direction"])]
        for j,v in enumerate((cam["right"],cam["up"],cam["direction"],origin)):req(max(abs(row["camera_world"][i][j]-v[i]) for i in range(3))<2e-6,"camera")
        req(abs(row["scale"]-cam["scale"])<1e-6 and abs(row["near"]-cam["near"])<1e-6 and abs(row["far"]-cam["far"])<1e-5,"camera clips")
        raw=(frames/(name+".png")).read_bytes();metrics=rd.validate_png(raw,row)
        with Image.open(io.BytesIO(raw)) as im:actual=list(im.getdata())
        want,geom,edges,ties=audit.expected(rec,tex,cutout=True);boundary=geom|edges
        bad=[i for i,(a,b) in enumerate(zip(actual,want)) if a!=b];inner=[i for i in bad if i not in boundary]
        alpha=[i for i,(a,b) in enumerate(zip(actual,want)) if a[3]!=b[3]]
        alpha_inner=[i for i in alpha if i not in boundary]
        # Alpha=0 RGB is counted, never silently normalized.
        result=dict(pixels=65536,geometry_boundary=len(geom),texel_boundary=len(edges),interior=65536-len(boundary),rgba_mismatch=len(bad),interior_mismatch=len(inner),alpha_mismatch=len(alpha),alpha_interior_mismatch=len(alpha_inner),depth_ties=len(ties),actual_alpha=metrics,expected_rgba_sha256=sha(bytes(c for px in want for c in px)),actual_rgba_sha256=metrics["rgba_sha256"],png_sha256=row["png_sha256"],strict_status="PASS" if not bad and not ties else "HOLD",boundary_status="PASS_BOUNDED" if not inner and not alpha_inner and not ties else "HOLD",negative=neg,first_mismatches=[dict(x=i%256,y=i//256,expected=want[i],actual=actual[i],boundary=i in boundary) for i in bad[:20]])
        results[name]=result
    good=[v for v in results.values() if not v["negative"]];negative=results["animation_wrong_frame"]
    req(results["cutout_over"]["actual_alpha"]["opaque"]>results["cutout_ne"]["actual_alpha"]["opaque"],"backing did not fill holes")
    ok=all(v["boundary_status"]=="PASS_BOUNDED" for v in good) and negative["interior_mismatch"]>0
    report=dict(status="PASS_BOUNDED_CUTOUT_FRAME" if ok else "HOLD",cases=results,normal=4,negative=1,normal_pixels=4*65536,normal_interior=sum(v["interior"] for v in good),normal_interior_mismatches=sum(v["interior_mismatch"] for v in good),normal_mismatches=sum(v["rgba_mismatch"] for v in good),hold_controls=holds,legacy_hold_controls=2,first_frame_index=1,first_frame_duration_ticks=3,host_kernel=platform.release(),seconds=time.monotonic()-start,minecraft_renders=0,production_approved=False,partial_alpha="HOLD_MULTI_LAYER_SORTING",runtime_animation=False)
    (out/"summary.json").write_bytes(m.enc(report));print("VAN001_P05_CUTOUT_FRAME "+m.enc(report).decode(),flush=True)
    req(ok,"cutout/frame mismatch (see summary)")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--lock",type=Path,required=True);a=p.parse_args();main(a.out,a.lock)
