"""Synthetic fixture A/B: change only texture extension; preserve raw PNGs."""
import argparse,json,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_p05_stamp_render as stamp
import van001_p05_synthetic_render as original

def main(out,mode):
    create=original.mesh
    seen=[]
    def mesh(name,verts,faces,mat):
        nodes=[n for n in mat.node_tree.nodes if n.type=="TEX_IMAGE"]
        if len(nodes)!=1:raise ValueError("texture node count")
        t=nodes[0]
        if t.interpolation!="Closest":raise ValueError("interpolation drift")
        t.extension=mode
        seen.append(name)
        return create(name,verts,faces,mat)
    original.mesh=mesh
    try:stamp.main(out)
    finally:original.mesh=create
    if seen!=["plane","base","upright","angled"]:raise ValueError("fixture sequence")
    mats=[m for m in bpy.data.materials if m.name=="original_pattern"]
    if len(mats)!=1:raise ValueError("material identity")
    t=next(n for n in mats[0].node_tree.nodes if n.type=="TEX_IMAGE")
    if t.extension!=mode:raise ValueError("extension drift")
    p=out/"render.json";v=json.loads(p.read_bytes())
    v.update(extension=mode,mesh_sequence=seen,interpolation=t.interpolation)
    p.write_text(json.dumps(v,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);a.add_argument("--mode",choices=("CLIP","EXTEND"),required=True);v=a.parse_args(sys.argv[sys.argv.index("--")+1:]);main(v.out,v.mode)
