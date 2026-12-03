"""Download verified official inputs; invoke pure calculation helpers, not game startup."""
import hashlib,json,subprocess,sys,urllib.request
from pathlib import Path
D=Path("project/research_scope/vanilla/VAN001")
def sha(b):return hashlib.sha1(b).hexdigest()
def get(url,h,size=None):
    if not url.startswith(("https://piston-meta.mojang.com/","https://piston-data.mojang.com/","https://libraries.minecraft.net/")):raise ValueError("nonofficial endpoint "+url)
    with urllib.request.urlopen(url,timeout=60) as r:b=r.read()
    if sha(b)!=h or size is not None and len(b)!=size:raise ValueError("download digest "+url)
    return b
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    scope=json.loads((D/"SCOPE_LOCK_V1.json").read_bytes());s=scope["source"]
    assert subprocess.check_output(["git","hash-object",str(D/"SCOPE_LOCK_V1.json")],text=True).strip()=="f062658c88c404393befbe3cb7a796f6fb94a0f0"
    meta=get("https://piston-meta.mojang.com/v1/packages/"+s["metadata_sha1"]+"/1.21.11.json",s["metadata_sha1"])
    m=json.loads(meta);client=get(s["official_client_url"],s["official_client_sha1"],s["official_client_size"])
    assert hashlib.sha256(client).hexdigest()==s["official_client_sha256"]
    jar=out/"client.jar";jar.write_bytes(client)
    # Non-native Java libraries only, no launcher or native code. All artifacts verified individually.
    libs=[];records=[]
    for x in m["libraries"]:
        a=x.get("downloads",{}).get("artifact")
        if not a or "natives-" in x["name"]:continue
        # Class linking may require other official Java libraries even for pure helpers.
        # Download verified non-native artifacts only; no game main, authentication or network service calls.
        name=x["name"]
        raw=get(a["url"],a["sha1"],a.get("size"));p=out/"lib"/a["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);libs.append(str(p));records.append({"name":name,"sha1":a["sha1"],"size":len(raw)})
    cp=":".join([str(jar),*libs])
    for name in ("hqd","hqd$a","hqd$b"):
        p=subprocess.run(["javap","-classpath",cp,"-p","-c","-s",name],capture_output=True,text=True)
        print("VAN001_ELEMENT_CLASS_BEGIN "+name,flush=True)
        print(p.stdout if p.returncode==0 else p.stderr,flush=True)
        print("VAN001_ELEMENT_CLASS_END "+name,flush=True)
    subprocess.run(["javac","-cp",cp,"-d",str(out),"scripts/vanilla_presurvey/Van001Oracle.java"],check=True)
    result=subprocess.run(["java","-cp",str(out)+":"+cp,"van001.Van001Oracle"],check=False,capture_output=True,text=True)
    (out/"oracle.tsv").write_text(result.stdout)
    print(result.stderr,flush=True)
    print("VAN001_ORACLE_EXIT",result.returncode,flush=True)
    print("VAN001_OFFICIAL_ORACLE "+json.dumps(dict(client_sha256=s["official_client_sha256"],metadata_sha1=s["metadata_sha1"],libs=records,lines=len(result.stdout.splitlines()),java=subprocess.check_output(["java","-version"],stderr=subprocess.STDOUT,text=True).splitlines()[0])),flush=True)
    for line in result.stdout.splitlines():
        if line.startswith(("FACE\t","STATE\t","ELEMENT\t","ELEMENT_HOLD\t")):print("VAN001_ORACLE_ROW "+line,flush=True)
    if result.returncode:raise SystemExit(result.returncode)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
