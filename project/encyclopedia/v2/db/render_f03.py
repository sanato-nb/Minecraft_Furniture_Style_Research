"""Use pinned TV001 renderer functions unchanged; F03 adapter for six cameras."""
import argparse, hashlib, importlib.util, json, sys
from pathlib import Path
import bpy
args=sys.argv[sys.argv.index("--")+1:]
p=argparse.ArgumentParser();p.add_argument("--renderer",type=Path,required=True);p.add_argument("--input",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args(args)
raw=a.renderer.read_bytes()
assert hashlib.sha1(("blob "+str(len(raw))+chr(0)).encode()+raw).hexdigest()=="81c243c092b41e8a540cf0f70fe3634a9c1b3b0b"
spec=importlib.util.spec_from_file_location("tv001_renderer",a.renderer)
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
root=a.input.resolve()
m=json.loads((root/"assets/f03/models/block/medium_table.json").read_text())
tex=root/"assets/f03/textures/block/medium_table.png"
camera=r.setup()
# TV001 main resets factory mesh before building each case; reuse that function.
r.reset_scene()
assert not [o for o in bpy.data.objects if o.type=='MESH'], 'factory mesh remains'
inst={"x":0,"y":0,"uvlock":False}
a.out.mkdir(parents=True,exist_ok=True)
for i,e in enumerate(m["elements"]):
    el={"from":e["from"],"to":e["to"],"faces":{k:{**v,"png":str(tex)} for k,v in e["faces"].items()}}
    r.make_element(el,inst,i)
for view in ("iso","north","south","east","west","up"):
    r.camera_at(camera,view)
    bpy.context.scene.render.filepath=str((a.out/(view+".png")).resolve())
    bpy.ops.render.render(write_still=True)
print("F03_RENDERER "+json.dumps({"blender":bpy.app.version_string,"renderer_blob":"81c243c092b41e8a540cf0f70fe3634a9c1b3b0b","views":6,"orthographic_scale":1.8,"size":[256,256],"uv_rotation":0,"game_equivalence":False}),flush=True)
