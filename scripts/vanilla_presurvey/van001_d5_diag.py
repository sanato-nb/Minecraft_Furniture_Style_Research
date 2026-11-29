#!/usr/bin/env python3
"""Inspect official block color registration and helper signatures, no registry bootstrap."""
import hashlib,json,re,subprocess,sys
from pathlib import Path
from van001_official_oracle import get
D=Path("project/research_scope/vanilla/VAN001")
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    s=json.loads((D/"SCOPE_LOCK_V1.json").read_bytes())["source"]
    m=json.loads(get("https://piston-meta.mojang.com/v1/packages/"+s["metadata_sha1"]+"/1.21.11.json",s["metadata_sha1"]))
    data=get(s["official_client_url"],s["official_client_sha1"],s["official_client_size"]);assert hashlib.sha256(data).hexdigest()==s["official_client_sha256"]
    jar=out/"client.jar";jar.write_bytes(data);mp=m["downloads"]["client_mappings"];raw=get(mp["url"],mp["sha1"],mp.get("size")).decode()
    names=("BlockColors","BlockColor","RedStoneWireBlock","StemBlock","AttachedStemBlock","BiomeColors","GrassColor","FoliageColor","DryFoliageColor","BlockRenderDispatcher","LiquidBlockRenderer","BlockEntityRenderers")
    groups={};current=None
    for line in raw.splitlines():
        if line and not line[0].isspace() and " -> " in line and line.endswith(":"):
            name,obf=line[:-1].split(" -> ");current=name if name.rsplit(".",1)[-1] in names else None
            if current:groups[current]={"obf":obf,"members":[]}
        elif current and line.startswith("    ") and " -> " in line:groups[current]["members"].append(line.strip())
    records=[]
    for name,q in groups.items():
        args=["javap","-classpath",str(jar),"-p","-s"]
        if name.rsplit(".",1)[-1] in ("BlockColors","BiomeColors","RedStoneWireBlock","GrassColor","FoliageColor","DryFoliageColor"):args+=["-c"]
        j=subprocess.run(args+[q["obf"]],capture_output=True,text=True,check=True)
        records.append(dict(name=name,obf=q["obf"],sha256=hashlib.sha256(j.stdout.encode()).hexdigest(),members=[x for x in q["members"] if re.search("color|tint|power|register|render|lambda|default",x,re.I)]))
        print("VAN001_D5_CLASS_BEGIN "+name,flush=True);print(j.stdout,flush=True);print("VAN001_D5_CLASS_END "+name,flush=True)
    result=dict(status="DIAGNOSTIC_ONLY",client_sha256=s["official_client_sha256"],mapping_sha1=mp["sha1"],records=records,limits="Official mappings and bytecode only, no block registry initialization or runtime provider execution.")
    (out/"summary.json").write_text(json.dumps(result,sort_keys=True)+"\n");print("VAN001_D5_DIAG "+json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
