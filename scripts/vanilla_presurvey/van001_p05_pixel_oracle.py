"""Read-only, independent nearest-texel oracle for two prior opaque cube renders.
No render creation, no image export, no Minecraft game execution.
"""
import argparse,hashlib,io,itertools,json,math,sqlite3,tempfile,zipfile
from pathlib import Path
from PIL import Image
import png

ARTIFACT_SHA="20db335d3bc69f5b5bd06762d2f17ddb31ef5d7a96fd9255afd37735809421c4"
ROOT="assets/minecraft/models/block/acacia_planks.json"
TEX="assets/minecraft/textures/block/acacia_planks.png"
OFFICIAL="project/research_scope/vanilla/VAN001/PREFLIGHT_P04_B1_OFFICIAL.tsv"
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def req(v,s):
    if not v:raise ValueError(s)
def projection(face,x,y,z):
    return {"down":(x,16-z),"up":(x,z),"north":(16-x,16-y),"south":(x,16-y),"west":(z,16-y),"east":(16-z,16-y)}[face]
def check_official():
    raw=Path(OFFICIAL).read_bytes()
    req(git(raw)=="9b853998fab6aa25d6e625ec7ff04878124ce4f2","official pin")
    n=0
    for line in raw.decode().splitlines():
        t=line.split("\t")
        if len(t)!=6 or t[0]!="FACE" or t[2]!="0":continue
        p=list(map(float,t[4].split(",")));uv=list(map(float,t[5].split(",")))
        req(all(abs(a/16-b)<1e-9 for a,b in zip(projection(t[1],*p),uv)),"official projection")
        n+=1
    req(n==24,"official corner count")
    return n
def decode(raw):
    with Image.open(io.BytesIO(raw)) as im:
        w,h=im.size; rgba=im.convert("RGBA").tobytes()
    pw,ph,rows,_=png.Reader(bytes=raw).asRGBA8()
    req((pw,ph,b"".join(bytes(row) for row in rows))==(w,h,rgba),"decoder mismatch")
    return w,h,rgba
def source(rec):
    pins=rec["source_pins"];raw={}
    for path,pin in pins.items():
        body=(Path("1.21.11")/path).read_bytes()
        req(sha(body)==pin["sha256"] and git(body)==pin["git_blob"] and len(body)==pin["bytes"],"source pin")
        raw[path]=body
    p=ROOT;nodes=[];seen=set()
    while p in raw:
        req(p not in seen,"parent cycle");seen.add(p);j=json.loads(raw[p]);nodes.append((p,j))
        if "parent" not in j:break
        p="assets/minecraft/models/"+j["parent"].removeprefix("minecraft:")+".json"
    req(set(raw)==seen|{TEX},"pin coverage")
    provider,els=next((p,j["elements"]) for p,j in nodes if "elements" in j)
    req(provider==rec["provider"] and len(els)==1,"provider")
    e=els[0];req(e["from"]==[0,0,0] and e["to"]==[16,16,16] and "rotation" not in e,"cube extent")
    slots={}
    for _,j in reversed(nodes):slots.update(j.get("textures",{}))
    req(set(e["faces"])=={"north","south","east","west","up","down"},"cube faces")
    for f,fd in e["faces"].items():
        req(not set(fd)-{"texture","cullface"} and fd.get("cullface")==f,"default UV only")
        v=fd["texture"];visited=set()
        while v.startswith("#"):
            req(v not in visited,"slot cycle");visited.add(v);v=slots[v[1:]]
        req(v.removeprefix("minecraft:")=="block/acacia_planks","texture binding")
    w,h,rgba=decode(raw[TEX]);req((w,h)==(16,16) and set(rgba[3::4])=={255},"opaque texture")
    return rgba,sha(raw[TEX])
def norm(v):
    s=math.sqrt(sum(x*x for x in v));return tuple(x/s for x in v)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def case(rec,image,tex):
    dx,dy,dz=rec["camera"]["direction_mc"]
    req((rec["view"],[dx,dy,dz]) in [("ISO_NE",[1,1,-1]),("ISO_SW",[-1,1,1])],"camera direction")
    cid=sha(json.dumps(["MODEL",ROOT,"canonical",rec["view"]],separators=(",",":")).encode())
    req(cid==rec["case_id"] and rec["camera"]["center_blender"]==[0,0,0],"case identity")
    v=norm((dx,-dz,dy));right=norm(cross((0,0,1),v));up=cross(v,right)
    scale=1.125*4/math.sqrt(6)
    req(abs(scale-rec["camera"]["scale"])<1e-6,"camera scale")
    counts={};bg=bad_alpha=0;wrong={k:0 for k in ("flip_u","flip_v","swap_uv","wrong_rgb")}
    for y,x in itertools.product(range(256),repeat=2):
        p=[((x+.5-128)*right[i]+(128-y-.5)*up[i])*scale/256 for i in range(3)]
        a=[sorted(((-.5-p[i])/v[i],(.5-p[i])/v[i])) for i in range(3)]
        near=max(t[0] for t in a);far=min(t[1] for t in a)
        rgba=image[4*(y*256+x):4*(y*256+x)+4]
        if near>far:
            bg+=1;bad_alpha+=int(rgba[3]!=0);continue
        axis=min(range(3),key=lambda i:a[i][1]);b=[p[i]+far*v[i] for i in range(3)]
        face=("east" if dx>0 else "west","north" if dz<0 else "south","up")[axis]
        u,w=projection(face,16*(b[0]+.5),16*(b[2]+.5),16*(-b[1]+.5))
        i,j=[max(0,min(15,math.floor(t))) for t in (u,w)]
        sample=lambda i,j:tex[4*(16*j+i):4*(16*j+i)+4]
        ex=sample(i,j)
        c=counts.setdefault(face,{"pixels":0,"exact":0,"near_texel_boundary":0,"stable_exact":0,"texels":set()})
        c["pixels"]+=1;c["exact"]+=int(rgba==ex);c["texels"].add((i,j));bad_alpha+=int(rgba[3]!=255)
        boundary=min(abs(u-round(u)),abs(w-round(w)))<.001
        c["near_texel_boundary"]+=int(boundary);c["stable_exact"]+=int(not boundary and rgba==ex)
        for k,alt in (("flip_u",sample(15-i,j)),("flip_v",sample(i,15-j)),("swap_uv",sample(j,i)),("wrong_rgb",bytes((ex[0]^1,ex[1],ex[2],ex[3])))):
            wrong[k]+=int(rgba!=alt)
    for c in counts.values():c["texels"]=len(c["texels"])
    req(bad_alpha==0 and all(c["pixels"]==c["exact"] for c in counts.values()),"pixel mismatch")
    req(all(n>0 for n in wrong.values()),"negative oracle insensitive")
    return dict(view=rec["view"],case_id=cid,faces=counts,background=bg,alpha_mismatch=bad_alpha,visible_pixels=65536-bg,negative_mismatches=wrong,rgba_sha256=sha(image))
def main(artifact):
    from contextlib import contextmanager
    @contextmanager
    def files():
        if artifact.is_dir():
            class Directory:
                def read(self,name):return (artifact/name).read_bytes()
            yield Directory()
        else:
            req(sha(artifact.read_bytes())==ARTIFACT_SHA,"artifact pin")
            with zipfile.ZipFile(artifact) as z:
                req(z.testzip() is None,"zip crc");yield z
    n=check_official();out=[]
    with files() as z,tempfile.TemporaryDirectory() as tmp:
        manifest=z.read("manifest.json")
        req(sha(manifest)=="1a5fd399e11db3d9e282f04ff6215bb9f3e95e1d828181013f8babaff86c6f28","manifest pin")
        m=json.loads(manifest);raw=z.read("fixture.sqlite")
        req(sha(raw)==m["db_sha256"],"DB pin");p=Path(tmp)/"db.sqlite";p.write_bytes(raw)
        db=sqlite3.connect(p.as_uri()+"?mode=ro",uri=True)
        try:
            for status,body in db.execute("SELECT status,actual_json FROM validation_result"):
                rec=json.loads(body)["render_inputs"]["generated"]
                if not rec:continue
                req(status=="HOLD","existing verdict");tex,texhash=source(rec)
                raw=z.read("evidence/render-png-"+rec["png_sha256"]+".png")
                req(sha(raw)==rec["png_sha256"],"PNG pin");w,h,img=decode(raw);req((w,h)==(256,256),"resolution")
                out.append(dict(case(rec,img,tex),source_png_sha256=texhash,source_rgba_sha256=sha(tex),png_sha256=sha(raw)))
        finally:db.close()
    req(len(out)==2 and {v["view"] for v in out}=={"ISO_NE","ISO_SW"},"case count")
    print("VAN001_P05_PIXELS "+json.dumps(dict(status="PASS_BOUNDED",official_corners=n,images=out,visible_pixels=sum(v["visible_pixels"] for v in out),new_renders=0,gate="PARTIAL_READ_ONLY"),sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("artifact",type=Path);main(a.parse_args().artifact)
