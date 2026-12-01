"""Historical synthetic fixture selection and negative controls for the Blender core."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from van001_render_blender_core import render_batch,req


def main(inp,textures,out,*,fixture_mode="opaque"):
    raw=inp.read_bytes()
    records=json.loads(raw)
    req(fixture_mode in ("opaque","cutout_frame"),"fixture mode")
    req(len(records)==(6 if fixture_mode=="opaque" else 5),"fixture count")
    diagnostics={}
    if fixture_mode=="opaque":
        negative=dict(records["variant_0"])
        paths=sorted(negative["materials"])
        req(len(paths)==2,"fixture material control")
        records["variant_0_negative"]=negative
        diagnostics["variant_0_negative"]=dict(zip(paths,reversed(paths)))
    else:
        diagnostics["animation_wrong_frame"]={}
    render_batch(records,textures,out,input_bytes=raw,diagnostics=diagnostics)
    manifest=out/"render.json"
    report=json.loads(manifest.read_bytes())
    report["minecraft_renders"]=0
    manifest.write_text(json.dumps(report,sort_keys=True))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--fixture-mode",choices=("opaque","cutout_frame"),default="opaque")
    for name in ("input","textures","out"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);main(a.input,a.textures,a.out,fixture_mode=a.fixture_mode)
