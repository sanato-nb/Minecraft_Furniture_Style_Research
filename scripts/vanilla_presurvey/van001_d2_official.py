#!/usr/bin/env python3
"""Pinned official mapping/class signature inspection; no game startup or binary redistribution."""
import hashlib,json,subprocess,sys
from pathlib import Path
from van001_official_oracle import get
D=Path("project/research_scope/vanilla/VAN001")
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    assert subprocess.check_output(["git","hash-object",str(D/"SCOPE_LOCK_V1.json")],text=True).strip()=="f062658c88c404393befbe3cb7a796f6fb94a0f0"
    s=json.loads((D/"SCOPE_LOCK_V1.json").read_bytes())["source"]
    m=json.loads(get("https://piston-meta.mojang.com/v1/packages/"+s["metadata_sha1"]+"/1.21.11.json",s["metadata_sha1"]))
    b=get(s["official_client_url"],s["official_client_sha1"],s["official_client_size"]);assert hashlib.sha256(b).hexdigest()==s["official_client_sha256"]
    jar=out/"client.jar";jar.write_bytes(b)
    mapping=m["downloads"].get("client_mappings")
    if not mapping:
        print("VAN001_D2_DIAGNOSTIC "+json.dumps(dict(status="HOLD_NO_OFFICIAL_MAPPING",client_sha256=s["official_client_sha256"])),flush=True);return
    raw=get(mapping["url"],mapping["sha1"],mapping.get("size"))
    wanted=("BlockElementFace","BlockElementFace$Deserializer","BlockModel","BlockModel$Deserializer","TextureSlots","TextureSlots$Resolver","TextureSlots$Data","Material","GrassColor","FoliageColor","DryFoliageColor","ARGB","RedStoneWireBlock","BlockColors")
    classes={}
    for line in raw.decode().splitlines():
        if line and not line[0].isspace() and " -> " in line and line.endswith(":"):
            name,obf=line[:-1].split(" -> ")
            if name.split(".")[-1] in wanted:classes[name]=obf
    result=dict(status="DIAGNOSTIC_ONLY",client_sha256=s["official_client_sha256"],mapping_sha1=mapping["sha1"],classes=classes)
    print("VAN001_D2_DIAGNOSTIC "+json.dumps(result,sort_keys=True),flush=True)
    for name,obf in classes.items():
        # Bytecode only for scoped texture/color helper classes; other classes signatures only.
        args=["javap","-classpath",str(jar),"-p","-s"]
        if name.split(".")[-1] in ("BlockElementFace","BlockElementFace$Deserializer","TextureSlots","TextureSlots$Resolver","TextureSlots$Data","GrassColor","FoliageColor","DryFoliageColor"):args+=["-c"]
        p=subprocess.run(args+[obf],capture_output=True,text=True)
        print("VAN001_D2_CLASS_BEGIN "+name+" "+obf,flush=True);print(p.stdout if p.returncode==0 else p.stderr,flush=True);print("VAN001_D2_CLASS_END "+name,flush=True)
    (out/"diagnostic.json").write_text(json.dumps(result,sort_keys=True)+"\n")
if __name__=="__main__":main(Path(sys.argv[1]))
