"""Small synthetic integration probe for the generalized texture and Blender paths."""
import argparse
import io
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image
import design_contract as c
import van001_model_domain as model
import van001_render_bridge_audit as oracle
import van001_render_cutout_frame as cutout
import van001_render_domain as domain
import van001_render_input_bridge as bridge

SIZES = ((16, 16), (32, 32), (12, 20), (12, 20))
IMAGE = "sha256:09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6"
LOCK = "fe50c306359bb3d58a3d453b7572b0c774ce4c1b46e7d31656e96ef279b07592"


def fixture(root):
    source = root / "synthetic"
    source.mkdir()
    textures = root / "textures"
    textures.mkdir()
    pins = {}
    records = {}
    expected = {}
    previous = model.ROOT
    model.ROOT = source

    def save(path, raw):
        dest = source / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        pins[path] = dict(path=path, git_blob=c.git_blob(raw), sha256=model.sha(raw), bytes=len(raw))

    def png(width, height, kind):
        def color(x, y):
            return ((13*x+19*y)%256, (31*x+51*y)%256, (37*x+5*y)%256,
                    0 if kind=="cutout" and (x+y)%3==0 else 255)
        pixels = [color(x,y) for y in range(height) for x in range(width)]
        img = Image.new("RGBA",(width,height))
        img.putdata(pixels)
        buf = io.BytesIO()
        img.save(buf,format="PNG")
        return buf.getvalue(), pixels

    load = cutout.material_loader(textures)
    try:
        for i,(width,height) in enumerate(SIZES):
            name = f"dimension_{i}"
            path = f"assets/fixture/models/block/{name}.json"
            tex = f"assets/fixture/textures/block/{name}.png"
            animated = i==3
            raw,pixels=png(width*2 if animated else width,height,"cutout" if i==2 else "opaque")
            save(tex,raw)
            if animated:
                save(tex+".mcmeta",model.enc({"animation":{"width":width,"height":height,"frametime":2,"frames":[{"index":1,"time":5},0,1]}}))
                pixels=[pixels[y*2*width+width+x] for y in range(height) for x in range(width)]
            save(path,model.enc({"textures":{"all":"fixture:block/"+name},"elements":[
                {"from":[2,10,2],"to":[14,10,14],"faces":{"up":{"texture":"#all","uv":[0,0,16,16]}}}]}))
            view="ISO_SW" if i%2 else "ISO_NE"
            key=["MODEL",path,"canonical",view]
            slot=dict(zip(("group","path","key","view"),key),case_id=bridge.digest(key))
            rec=bridge.prepare(slot,pins.get,material_loader=load)
            assert rec["status"]=="READY_BOUNDED_INPUT_ONLY",rec
            mat=rec["materials"][tex]
            assert mat["rgba_sha256"]==model.sha(bytes(v for p in pixels for v in p))
            assert mat["size"]==[width,height] and mat["source_sha256"]==pins[tex]["sha256"]
            if animated:
                assert mat["declared_schedule"]==[(1,5),(0,2),(1,2)] and mat["frame_rect"]==[width,0,width,height]
                assert mat["metadata_sha256"]==pins[tex+".mcmeta"]["sha256"]
            records[name]=rec
            expected[tex]=pixels
            if animated:
                for bad,reason in [
                    ({"width":5,"height":20},"ANIMATION_SCHEDULE"),
                    ({"width":12,"height":20,"frames":[2]},"ANIMATION_SCHEDULE"),
                ]:
                    save(tex+".mcmeta",model.enc({"animation":bad}))
                    rejected=bridge.prepare(slot,pins.get,material_loader=load)
                    assert rejected["status"]=="HOLD" and rejected["reason"]==reason,rejected
                save(tex,b"not a PNG")
                rejected=bridge.prepare(slot,pins.get,material_loader=load)
                assert rejected["reason"]=="TEXTURE_FORMAT",rejected
    finally:
        model.ROOT=previous
    return records,expected


def check_sample(rec, pixels, expected):
    # Independent 3D plane calculation for the single axis-aligned face fixture.
    face=rec["faces"][0]
    vertices=face["vertices"]
    camera=rec["camera"]
    path=face["texture"]
    width,height=rec["materials"][path]["size"]
    uvs=face["uv"]
    edge_x=[vertices[1][i]-vertices[0][i] for i in range(3)]
    edge_y=[vertices[3][i]-vertices[0][i] for i in range(3)]
    samples=0
    for y in range(1,256,9):
        for x in range(1,256,7):
            dx=(x+.5-128)*camera["scale"]/256
            dy=(128-y-.5)*camera["scale"]/256
            position=[camera["center"][i]+dx*camera["right"][i]+dy*camera["up"][i] for i in range(3)]
            direction=camera["direction"]
            t=(vertices[0][2]-position[2])/direction[2]
            offset=[position[i]+t*direction[i]-vertices[0][i] for i in range(3)]
            u=oracle.dot(edge_x,offset)/oracle.dot(edge_x,edge_x)
            v=oracle.dot(edge_y,offset)/oracle.dot(edge_y,edge_y)
            if not (.01<u<.99 and .01<v<.99):
                continue
            xy=[uvs[0][i]+u*(uvs[1][i]-uvs[0][i])+v*(uvs[3][i]-uvs[0][i]) for i in range(2)]
            ij=[xy[0]*width,(1-xy[1])*height]
            if any(abs(i-round(i))<1e-8 for i in ij):
                continue
            pixel=pixels[path][int(ij[1])*width+int(ij[0])]
            assert expected[y*256+x]==(pixel if pixel[3] else (0,0,0,0))
            samples+=1
    assert samples>0
    return samples


def main(args):
    records,pixels=fixture(args.out)
    inp=args.out/"input_records.json"
    inp.write_bytes(model.enc(records))
    frames=args.out/"frames"
    if args.lock:
        import probe
        raw=args.lock.read_bytes()
        if model.sha(raw)!=LOCK:
            raise ValueError("runtime lock")
        probe.observe(json.loads(raw),IMAGE)
        script=Path(__file__).with_name("van001_render_blender_core.py")
        subprocess.run(["xvfb-run","-a","blender","--background","--factory-startup","--threads","2","--python-exit-code","1",
                        "--python",str(script),"--",str(inp),str(args.out/"textures"),str(frames)],check=True)
        manifest=json.loads((frames/"render.json").read_bytes())
        assert manifest["input_sha256"]==model.sha(inp.read_bytes()) and set(manifest["frames"])==set(records)
        assert (manifest["engine"],manifest["threads"],manifest["samples"])==("BLENDER_EEVEE",2,1)
        assert manifest["device"]["device_type_get"]=="SOFTWARE" and not any(manifest["stamp_flags"].values())
    results={}
    for name,rec in records.items():
        expected,geometry,texels,ties=oracle.expected(rec,pixels,cutout=True)
        assert not ties
        samples=check_sample(rec,pixels,expected)
        material=next(iter(rec["materials"].values()))
        result=dict(size=material["size"],alpha=material["alpha_class"],frame_index=material["first_playback_index"],
                    expected_rgba_sha256=model.sha(bytes(v for p in expected for v in p)),analytic_points=samples)
        if args.lock:
            frame=manifest["frames"][name]
            assert frame["case_id"]==rec["case_id"] and frame["faces"]==1
            camera=rec["camera"]
            origin=[a+b*camera["distance"] for a,b in zip(camera["center"],camera["direction"])]
            for j,axis in enumerate((camera["right"],camera["up"],camera["direction"],origin)):
                assert max(abs(frame["camera_world"][i][j]-v) for i,v in enumerate(axis))<2e-6
            assert all(abs(frame[k]-camera[k])<1e-5 for k in ("scale","near","far"))
            raw=(frames/(name+".png")).read_bytes()
            info=domain.validate_png(raw,frame)
            with Image.open(io.BytesIO(raw)) as image:
                actual=list(image.getdata())
            bad=[i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b]
            interior=sum(i not in geometry and i not in texels for i in bad)
            alpha=sum(actual[i][3]!=expected[i][3] for i in bad)
            result.update(png_sha256=frame["png_sha256"],actual_rgba_sha256=info["rgba_sha256"],
                          pixels=len(actual),geometry_boundary=len(geometry),texel_boundary=len(texels),
                          interior_pixels=len(actual)-len(geometry)-len(texels),mismatches=len(bad),
                          interior_mismatches=interior,alpha_mismatches=alpha,
                          status="FAIL" if interior else "PASS_BOUNDED" if bad else "PASS_EXACT")
        results[name]=result
    name,rec=next(iter(records.items()))
    material=next(iter(rec["materials"]))
    try:
        oracle.expected(rec,{**pixels,material:pixels[material][:-1]},cutout=True)
    except ValueError as exc:
        assert str(exc)=="texel count"
    else:
        raise ValueError("short texel buffer accepted")
    flipped=dict(rec,faces=[dict(rec["faces"][0],uv=[[1-u,v] for u,v in rec["faces"][0]["uv"]])])
    baseline,geometry,texels,_=oracle.expected(rec,pixels,cutout=True)
    wrong,bad_geometry,bad_texels,_=oracle.expected(flipped,pixels,cutout=True)
    uv_failures=sum(a!=b and i not in geometry|texels|bad_geometry|bad_texels
                    for i,(a,b) in enumerate(zip(baseline,wrong)))
    assert uv_failures>0
    report=dict(cases=results,material_holds=3,short_buffer_rejected=True,wrong_uv_inner_differences=uv_failures,
                new_original_renders=0)
    (args.out/"summary.json").write_bytes(model.enc(report))
    print(json.dumps(report,sort_keys=True))
    assert all(r.get("status")!="FAIL" for r in results.values())


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--lock",type=Path)
    main(parser.parse_args())
