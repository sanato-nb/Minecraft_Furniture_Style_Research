"""Compare exact raw output and independent mathematical expectation for synthetic A/B."""
import argparse,json
from pathlib import Path
import van001_p05_assembly_oracle as o
import van001_p05_stamp_audit as s
import van001_p05_synthetic_audit as a

def req(v,m):o.req(v,m)
def run(root):
    req(o.git(o.RENDER.read_bytes())=="ed5996955a9fd71fe4c861cec08ae0927db96bad","fixture pin")
    req(o.git(o.PRIOR.read_bytes())=="90f0509bfe7c159adc1e65be73f4421476b8ab2e","prior pin")
    prior=json.loads(o.PRIOR.read_bytes())["local_direct_readback"]
    roots={m:root/m for m in ("CLIP","EXTEND")}
    q={m:s.inspect(p) for m,p in roots.items()}
    for m,v in q.items():
        req(v["render"]["extension"]==m and v["render"]["interpolation"]=="Closest","material")
        req(v["render"]["texture_sha256"]==prior["source_texture_sha256"],"texture pin")
        req(v["render"]["mesh_sequence"]==["plane","base","upright","angled"],"fixture geometry")
    req(q["CLIP"]["environment"]==q["EXTEND"]["environment"] and q["CLIP"]["render"]["device"]==q["EXTEND"]["render"]["device"],"environment differs")
    for n,v in q["CLIP"]["cases"].items():
        h=prior["hashes"][n.split("_")[0]]
        req(v["png_sha256"]==h["png"] and v["rgba_sha256"]==h["rgba"],"CLIP baseline drift "+n)
    req(all(q["CLIP"]["cases"][n]==q["EXTEND"]["cases"][n] for n in ("plane_0.png","plane_1.png")),"plane control drift")
    reports={};raws={}
    for m,p in roots.items():
        raw,w,h,data=a.decode(p/"assembly_0.png")
        reports[m]=o.analyze(data);raws[m]=data
        req(reports[m]["expected_rgba_sha256"]=="4d55a3ede1f2889adf9bd8d82d3aa755014e88f9f32c25e3ceec128104f6569a","oracle drift")
    c=reports["CLIP"];req(len(c["mismatches"])==1 and (c["mismatches"][0]["x"],c["mismatches"][0]["y"],c["mismatches"][0]["actual"])==(58,33,[0,0,0,255]),"baseline anomaly")
    changes=[]
    for i in range(128*128):
        b,e=raws["CLIP"][i*4:i*4+4],raws["EXTEND"][i*4:i*4+4]
        if b!=e:changes.append(dict(x=i%128,y=i//128,clip=list(b),extend=list(e)))
    passed=not reports["EXTEND"]["mismatches"] and reports["EXTEND"]["census"]["alpha_mismatches"]==0 and changes==[dict(x=58,y=33,clip=[0,0,0,255],extend=[222,110,131,255])]
    report=dict(status="PASS_BOUNDED_EXTENSION_INTERVENTION" if passed else "HOLD_EXTENSION_INTERVENTION",gate="PARTIAL_READ_ONLY",reports=reports,changes=changes,cases={m:v["cases"] for m,v in q.items()},device=q["CLIP"]["render"]["device"],platform=q["CLIP"]["environment"]["platform"],synthetic_renders=8,minecraft_renders=0,raw_rewritten=False,baseline_png_exact=4,plane_png_exact=2,limits="Only texture extension differs in same procedural fixture; exact interpolation/CLIP implementation cause not proven. EXTEND not approved for Minecraft renderer.")
    (root/"summary.json").write_text(a.canon(report),encoding="utf-8")
    print("VAN001_P05_EDGE "+a.canon(report),flush=True)
    req(passed,"edge not resolved by extension")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);run(p.parse_args().root)
