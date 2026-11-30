"""Synthetic-only stamp control. Raw Blender PNGs are never rewritten."""
import argparse,json,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_p05_synthetic_render as original

def main(out):
    s=bpy.context.scene.render
    flags=sorted(p.identifier for p in s.bl_rna.properties if p.type=="BOOLEAN" and not p.is_readonly and (p.identifier=="use_stamp" or p.identifier.startswith("use_stamp_")))
    if not {"use_stamp","use_stamp_date","use_stamp_render_time"}<=set(flags):raise ValueError("stamp flags absent")
    for k in flags:setattr(s,k,False)
    if any(getattr(s,k) for k in flags):raise ValueError("stamp flag still enabled")
    original.main(out)
    p=out/"render.json";v=json.loads(p.read_bytes())
    v["stamp_flags"]={k:getattr(s,k) for k in flags}
    if any(v["stamp_flags"].values()):raise ValueError("stamp flag changed during render")
    v["raw_png_rewritten"]=False
    p.write_text(json.dumps(v,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",required=True,type=Path);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
