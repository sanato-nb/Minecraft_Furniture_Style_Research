#!/usr/bin/env python3
"""Bounded official color helper probe and animation/tint route inspection."""
import hashlib,json,re,subprocess,sys,io,zipfile
from pathlib import Path
from PIL import Image
import van001_d1 as d
from van001_official_oracle import get
D=d.D
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    assert d.T==d.tree("HEAD")
    assert subprocess.check_output(["git","hash-object",str(D/"SCOPE_LOCK_V1.json")],text=True).strip()=="f062658c88c404393befbe3cb7a796f6fb94a0f0"
    s=json.loads((D/"SCOPE_LOCK_V1.json").read_bytes())["source"]
    m=json.loads(get("https://piston-meta.mojang.com/v1/packages/"+s["metadata_sha1"]+"/1.21.11.json",s["metadata_sha1"]))
    client=get(s["official_client_url"],s["official_client_sha1"],s["official_client_size"]);assert hashlib.sha256(client).hexdigest()==s["official_client_sha256"]
    jar=out/"client.jar";jar.write_bytes(client)
    mp=m["downloads"]["client_mappings"];raw=get(mp["url"],mp["sha1"],mp.get("size")).decode()
    groups={};current=None
    for line in raw.splitlines():
        if line and not line[0].isspace() and " -> " in line and line.endswith(":"):
            name,obf=line[:-1].split(" -> ");current=name;groups[name]=dict(obf=obf,methods=[])
        elif current and line.startswith("    ") and " -> " in line:
            groups[current]["methods"].append(line.strip())
    argb=groups["net.minecraft.util.ARGB"];matches=[x for x in argb["methods"] if re.search(r"\bint multiply\(int,int\) -> ",x)]
    assert len(matches)==1,matches
    method=matches[0].split(" -> ")[-1]
    # Map only targeted classes/methods; not the full official mapping.
    routes=[]
    for n,v in groups.items():
        short=n.rsplit(".",1)[-1]
        if short.startswith(("SpriteContents","SpriteTicker","TextureAtlasSprite","BlockColors","BlockColor","FaceBakery")) or (("texture" in n.lower() or "atlas" in n.lower()) and ("animat" in short.lower() or "interpolat" in short.lower())):
            methods=[x for x in v["methods"] if re.search("interpolat|animat|tick|upload|color|tint|bake|winding|direction",x,re.I)]
            if methods:routes.append(dict(name=n,obf=v["obf"],methods=methods[:40]))
    shaders=[]
    with zipfile.ZipFile(io.BytesIO(client)) as z:
        for p in z.namelist():
            if p.startswith("assets/minecraft/shaders/") and re.search("animat|interpolat|sprite|atlas",p,re.I):
                b=z.read(p);shaders.append(dict(path=p,sha256=hashlib.sha256(b).hexdigest()))
    # Pair actual original texels from three tint-associated PNGs with 108 verified colormap outputs.
    prior=json.loads((D/"PREFLIGHT_P04_D2B_EVIDENCE.json").read_bytes());colors=prior["color_cases"]
    assert len(colors)==108
    input_pairs=set();sources=[]
    for name in ("grass_block_top","oak_leaves","leaf_litter"):
        p=str(d.ROOT/"textures/block"/(name+".png"))
        if p not in d.T:continue
        im=Image.open(io.BytesIO(d.raw(p))).convert("RGBA");w,h=im.size
        picks=[(0,0),(w//2,h//2),(w-1,h-1),(w//3,h//3)]
        sources.append(dict(path=p,positions=picks))
        for x,y in picks:
            R,G,B,A=im.getpixel((x,y));a=(A<<24)|(R<<16)|(G<<8)|B
            for c in colors:input_pairs.add((a,c["argb"]))
    assert len(sources)>=2
    # Independent control with synthetic extremes to cover rounding and alpha.
    for a in (0,0xffffffff,0x80808080,0x01020304,0x7f0100ff):
        for b in (0,0xffffffff,0x80808080,0x01020304,0xfffefd01):input_pairs.add((a,b))
    inputs=sorted(input_pairs);path=out/"inputs.tsv";path.write_text("".join(f"{a}\t{b}\n" for a,b in inputs))
    libs=[]
    for x in m["libraries"]:
        a=x.get("downloads",{}).get("artifact")
        if not a or "natives-" in x["name"]:continue
        p=out/"lib"/a["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(get(a["url"],a["sha1"],a.get("size")));libs.append(str(p))
    cp=":".join([str(jar),*libs]);subprocess.run(["javac","-cp",cp,"-d",str(out),"scripts/vanilla_presurvey/Van001D3Color.java"],check=True)
    q=subprocess.run(["java","-cp",str(out)+":"+cp,"van001.Van001D3Color",argb["obf"],method,str(path)],capture_output=True,text=True)
    print(q.stderr,flush=True)
    if q.returncode:raise SystemExit(q.returncode)
    seen=set();negative=0;rounding_diff=0
    for line in q.stdout.splitlines():
        if not line.startswith("MUL\t"):continue
        _,a,b,v=line.split("\t");a,b,v=int(a),int(b),int(v);assert (a,b) in input_pairs and (a,b) not in seen;seen.add((a,b))
        ref=sum((((a>>k)&255)*((b>>k)&255)//255)<<k for k in (0,8,16,24))
        assert v==ref,(a,b,v,ref)
        negative+=int(v!=a)
        rounded=sum(round(((a>>k)&255)*((b>>k)&255)/255)<<k for k in (0,8,16,24))
        rounding_diff+=int(v!=rounded)
    assert seen==input_pairs and negative>0 and rounding_diff>0
    result=dict(status="PASS_BOUNDED_ARGB_MULTIPLY",client_sha256=s["official_client_sha256"],mapping_sha1=mp["sha1"],official_method=dict(class_name="net.minecraft.util.ARGB",obf=argb["obf"],method=matches[0]),verified_libraries=len(libs),input_pairs=len(seen),sources=sources,identity_negative_differences=negative,rounded_negative_differences=rounding_diff,output_sha256=hashlib.sha256(q.stdout.encode()).hexdigest(),routes=routes,shader_candidates=shaders,limits="Generic official ARGB integer helper only; not proof of block tint render shader arithmetic or animation interpolation. Route discovery from official mapping and shader file paths only, no game startup.")
    (out/"summary.json").write_text(d.canon(result)+"\n");print("VAN001_D3_COLOR "+d.canon(result),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
