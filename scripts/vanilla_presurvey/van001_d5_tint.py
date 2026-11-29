#!/usr/bin/env python3
"""Actual official no-world provider lambdas and registration mapping, no registry bootstrap."""
import hashlib,json,subprocess,sys,re,io
from pathlib import Path
from collections import Counter
from PIL import Image
import van001_d1 as d
from van001_official_oracle import get
D=d.D
def main(out):
    out.mkdir(parents=True,exist_ok=True);assert d.T==d.tree("HEAD")
    s=json.loads((D/"SCOPE_LOCK_V1.json").read_bytes())["source"]
    m=json.loads(get("https://piston-meta.mojang.com/v1/packages/"+s["metadata_sha1"]+"/1.21.11.json",s["metadata_sha1"]))
    data=get(s["official_client_url"],s["official_client_sha1"],s["official_client_size"]);assert hashlib.sha256(data).hexdigest()==s["official_client_sha256"]
    jar=out/"client.jar";jar.write_bytes(data);mp=m["downloads"]["client_mappings"];raw=get(mp["url"],mp["sha1"],mp.get("size")).decode()
    blockfields={};inblocks=False
    for line in raw.splitlines():
        if line and not line[0].isspace() and " -> " in line and line.endswith(":"):inblocks=line.startswith("net.minecraft.world.level.block.Blocks -> dzs:")
        elif inblocks:
            q=re.fullmatch(r"\s+net\.minecraft\.world\.level\.block\.Block ([A-Z0-9_]+) -> (\w+)",line)
            if q:blockfields[q[2]]=q[1].lower()
    assert len(blockfields)>1000,len(blockfields)
    bytecode=subprocess.check_output(["javap","-classpath",str(jar),"-p","-c","-v","ggr"],text=True)
    # Bootstrap methods establish which actual lambda is bound to each invokedynamic.
    bootstrap=bytecode.split("BootstrapMethods:",1)[1]
    mapping={}
    for match in re.finditer(r"(?m)^\s+(\d+): #\d+ REF_invokeStatic java/lang/invoke/LambdaMetafactory\.metafactory.*?(?=^\s+\d+: #\d+ REF_|\Z)",bootstrap,re.S|re.M):
        target=re.search(r"REF_invokeStatic ggr\.(\w+):\(Leoh;Ldvq;Lis;I\)I",match[0])
        if target:mapping[int(match[1])]=target[1]
    assert len(mapping)==13,mapping
    body=bytecode.split("public static ggr a();",1)[1].split("\n  public ",1)[0]
    regs={};active=None;fields=[]
    for l in body.splitlines():
        match=re.search(r"invokedynamic.*// InvokeDynamic #(\d+):getColor:",l)
        if match:active=int(match[1]);fields=[]
        match=re.search(r"getstatic.*// Field dzs\.(\w+):Ldzq;",l)
        if match and active is not None:fields.append(blockfields[match[1]])
        if "Method a:(Lggq;[Ldzq;)V" in l:
            assert active in mapping and fields,(active,fields)
            for name in fields:assert name not in regs;regs[name]=mapping[active]
            active=None;fields=[]
    assert len(regs)>20 and regs["grass_block"]=="m" and regs["redstone_wire"]=="f",regs
    p=str(d.ROOT/"textures/colormap/grass.png");im=Image.open(io.BytesIO(d.raw(p))).convert("RGBA")
    R,G,B,A=im.getpixel((127,127));grass=(A<<24)|(R<<16)|(G<<8)|B
    fallback={"b":-9321636,"d":-2046180,"e":-1,"g":-1,"h":-10732494,"i":-12012264,"j":-8345771,"k":-10380959,"m":grass,"n":grass}
    expected={(name,i):(fallback[name]%(2**32) if name!="l" else 0) for name in fallback for i in range(3)}
    expected.update({("l",i):grass if i else 2**32-1 for i in range(3)})
    libs=[]
    for x in m["libraries"]:
        a=x.get("downloads",{}).get("artifact")
        if not a or "natives-" in x["name"]:continue
        p=out/"lib"/a["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(get(a["url"],a["sha1"],a.get("size")));libs.append(str(p))
    cp=":".join([str(jar),*libs]);subprocess.run(["javac","-cp",cp,"-d",str(out),"scripts/vanilla_presurvey/Van001D5Tint.java"],check=True)
    q=subprocess.run(["java","-cp",str(out)+":"+cp,"van001.Van001D5Tint"],capture_output=True,text=True);print(q.stderr,flush=True);q.check_returncode()
    seen={}
    for l in q.stdout.splitlines():
        if l.startswith("TINT\t"):
            _,n,i,v=l.split("\t");key=(n,int(i));assert key not in seen and int(v)==expected[key],(key,v,expected[key]);seen[key]=int(v)
    assert seen==expected and len(seen)==33
    rows=[json.loads(l) for l in (D/"PREFLIGHT_P04_D1_TINT_GROUPS.jsonl").read_text().splitlines()]
    counts=Counter();details=[]
    for row in rows:
        block=Path(row["state"]).stem;method=regs.get(block);v=seen.get((method,row["tintindex"]))
        mode="NO_REGISTERED_PROVIDER_STATIC" if method is None else "STATE_REQUIRED_HOLD" if v is None else "OFFICIAL_NO_WORLD_FALLBACK"
        counts[mode]+=row["face_occurrences"]*3
        details.append(dict(**row,block=block,provider=method,mode=mode,no_world_argb=v))
    assert sum(counts.values())==1749
    result=dict(status="PASS_BOUNDED_NO_WORLD_TINT",registered_blocks=len(regs),provider_map=regs,actual_no_world_cases=len(seen),counts=dict(counts),details=details,verified_libraries=len(libs),official_output_sha256=hashlib.sha256(q.stdout.encode()).hexdigest(),limits="Official lambda direct with null state/world/position only where bytecode supports fallback. Registration mapped statically from official bootstrap/mapping; not live registry. State-dependent and biome/world branches remain untested; no final rendered tint or sample promotion.")
    (out/"summary.json").write_text(d.canon(result)+"\n");print("VAN001_D5_TINT "+d.canon(result),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
