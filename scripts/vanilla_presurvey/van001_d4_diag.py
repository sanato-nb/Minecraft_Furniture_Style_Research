#!/usr/bin/env python3
import hashlib,json,subprocess,sys
from pathlib import Path
from van001_official_oracle import get
D=Path("project/research_scope/vanilla/VAN001")
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    s=json.loads((D/"SCOPE_LOCK_V1.json").read_bytes())["source"]
    data=get(s["official_client_url"],s["official_client_sha1"],s["official_client_size"]);assert hashlib.sha256(data).hexdigest()==s["official_client_sha256"]
    jar=out/"client.jar";jar.write_bytes(data)
    records=[]
    for cl in ("ilk","ilk$a","ilk$b","ilp","hqi","ggr"):
        p=subprocess.run(["javap","-classpath",str(jar),"-p","-c","-s",cl],capture_output=True,text=True,check=True)
        records.append(dict(cls=cl,sha256=hashlib.sha256(p.stdout.encode()).hexdigest()))
        print("VAN001_D4_CLASS_BEGIN "+cl,flush=True);print(p.stdout,flush=True);print("VAN001_D4_CLASS_END "+cl,flush=True)
    result=dict(status="DIAGNOSTIC_ONLY",client_sha256=s["official_client_sha256"],records=records)
    (out/"summary.json").write_text(json.dumps(result,sort_keys=True));print("VAN001_D4_DIAG "+json.dumps(result),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
