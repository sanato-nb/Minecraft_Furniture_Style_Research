"""Read-only candidate comparison, actual wheel tamper control and synthetic render audit."""
import argparse,hashlib,io,json,os,shutil,struct,subprocess,sys,tempfile
from pathlib import Path
import van001_p05_env_verify as v
def req(x,msg):v.req(x,msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def preinstall(wheels):
    e=v.candidate();v.preflight(e,wheels)
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/"wheels";shutil.copytree(wheels,dest)
        p=next(dest.glob("*.whl"))
        with p.open("ab") as f:f.write(b"synthetic tamper")
        try:v.preflight(e,dest)
        except ValueError as exc:req("wheel filename/hash mismatch" in str(exc),"wrong rejection")
        else:raise ValueError("actual wheel tamper accepted")
    v.preflight(e,wheels)
    print("P05_WHEEL_BYTES_REJECTED",flush=True)
def env(path):
    raw=subprocess.check_output([sys.executable,"scripts/vanilla_presurvey/van001_p05_env_probe.py"],text=True)
    n=json.loads(next(l.split("VAN001_P05_ENV ",1)[1] for l in raw.splitlines() if l.startswith("VAN001_P05_ENV ")))
    d=v.compare(v.candidate(),n)
    req(set(d)<= {"platform"},"non-host environment drift "+canon(d))
    # Only synthetic test is authorized here; strict comparison still rejects platform drift.
    req(n["new_renders"]==0,"unexpected game render")
    n["strict_differences"]=d;n["job"]={k:os.environ[k] for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_SHA")}
    path.write_text(canon(n),encoding="utf-8")
def decode(p):
    from PIL import Image
    import png
    raw=p.read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        req(im.mode=="RGBA","RGBA required");w,h=im.size;data=im.tobytes()
    pw,ph,rows,_=png.Reader(bytes=raw).asRGBA8()
    req((w,h,data)==(pw,ph,b"".join(bytes(row) for row in rows)),"dual decode")
    return raw,w,h,data
def color(x,y):return bytes((19+x*29,17+y*31,23+((x*3+y*5)%8)*27,255))
def chunks(raw):
    i=8;out=[]
    while i<len(raw):
        n=struct.unpack(">I",raw[i:i+4])[0];kind=raw[i+4:i+8].decode("ascii");body=raw[i+8:i+8+n]
        req(i+12+n<=len(raw),"chunk length");out.append(dict(kind=kind,bytes=n,sha256=sha(body)));i+=n+12
    req(i==len(raw),"chunk end");return out
def diff(a,b):
    ar,aw,ah,ad=decode(a);br,bw,bh,bd=decode(b)
    req((aw,ah)==(bw,bh),"dimensions differ")
    px=[(ad[i:i+4],bd[i:i+4]) for i in range(0,len(ad),4)]
    return dict(png=ar==br,rgba=ad==bd,pixel_mismatches=sum(x!=y for x,y in px),visible_rgb_mismatches=sum(x[:3]!=y[:3] and (x[3] or y[3]) for x,y in px),alpha_mismatches=sum(x[3]!=y[3] for x,y in px),transparent_rgb_mismatches=sum(x[3]==y[3]==0 and x[:3]!=y[:3] for x,y in px),chunks_a=chunks(ar),chunks_b=chunks(br))
def inspect(root):
    env=json.loads((root/"environment.json").read_bytes())
    r=json.loads((root/"render.json").read_bytes())
    req(r["synthetic_renders"]==4 and r["minecraft_renders"]==0,"render count")
    raw,w,h,tex=decode(root/"synthetic_texture.png")
    req((w,h)==(8,8) and tex==b"".join(color(x,y) for y in range(8) for x in range(8)) and sha(raw)==r["texture_sha256"],"synthetic source")
    cases={}
    for name in ("plane","assembly"):
        for i in range(2):
            f=name+"_"+str(i)+".png";raw,w,h,data=decode(root/f);req((w,h)==(128,128) and sha(raw)==r["cases"][f],"output pin")
            alpha=data[3::4];opaque=alpha.count(255);trans=alpha.count(0)
            req(opaque>0 and trans>0,"empty or unmasked")
            metrics=dict(png_sha256=sha(raw),rgba_sha256=sha(data),opaque=opaque,transparent=trans,partial=128*128-opaque-trans)
            if name=="plane":
                bad=flipped=0
                for y in range(128):
                    for x in range(128):
                        actual=data[4*(y*128+x):4*(y*128+x)+4]
                        if 32<=x<96 and 32<=y<96:
                            u=(x-32)//8;v_=(y-32)//8
                            bad+=actual!=color(u,v_);flipped+=actual!=color(7-u,v_)
                        else:bad+=actual[3]!=0;flipped+=actual[3]!=0
                req(bad==0 and flipped==4096,"plane independent oracle "+str((bad,flipped)))
                metrics.update(oracle_mismatch=bad,flipped_mismatch=flipped)
            cases[f]=metrics
    req(set(r["cases"])==set(cases),"case set")
    repeats={name:diff(root/(name+"_0.png"),root/(name+"_1.png")) for name in ("plane","assembly")}
    return dict(environment=env,render=r,cases=cases,repeats=repeats)
def compare(a,b):
    x,y=inspect(a),inspect(b);e,f=x["environment"],y["environment"]
    req(e["job"]["GITHUB_RUN_ID"]==f["job"]["GITHUB_RUN_ID"] and e["job"]["GITHUB_SHA"]==f["job"]["GITHUB_SHA"] and e["job"]["GITHUB_JOB"]!=f["job"]["GITHUB_JOB"],"not separate jobs")
    drift=v.compare(e,f);req(set(drift)<= {"platform"},"unexpected cross job environment difference")
    matches={name:diff(a/name,b/name) for name in x["cases"]}
    all_pairs=list(matches.values())+list(x["repeats"].values())+list(y["repeats"].values())
    pixel_pass=all(m["rgba"] for m in all_pairs)
    byte_pass=all(m["png"] for m in all_pairs)
    report=dict(status="PASS_SYNTHETIC_MATCH" if pixel_pass and byte_pass else "HOLD_PNG_BYTE_DRIFT" if pixel_pass else "HOLD_SYNTHETIC_PIXEL_DRIFT",pixel_pass=pixel_pass,byte_pass=byte_pass,repeats=[x["repeats"],y["repeats"]],strict_candidate_status="HOLD_IF_PLATFORM_DIFFERS",host_distinct=e["platform"]!=f["platform"],platforms=[e["platform"],f["platform"]],candidate_differences=[e["strict_differences"],f["strict_differences"]],cross_job_drift=drift,jobs=[e["job"],f["job"]],devices=[x["render"]["device"],y["render"]["device"]],cases=[x["cases"],y["cases"]],matches=matches,synthetic_renders=8,minecraft_renders=0,gate="PARTIAL_READ_ONLY")
    print("VAN001_P05_SYNTHETIC "+canon(report),flush=True)
    req(report["status"]=="PASS_SYNTHETIC_MATCH","synthetic output drift")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("preinstall","env","inspect","compare"));p.add_argument("paths",type=Path,nargs="+");a=p.parse_args()
    if a.mode=="preinstall":preinstall(a.paths[0])
    elif a.mode=="env":env(a.paths[0])
    elif a.mode=="inspect":
        q=inspect(a.paths[0]);print("VAN001_P05_SYNTHETIC_LOCAL "+canon({k:q[k] for k in ("render","cases","repeats")}),flush=True)
    else:compare(*a.paths)
