"""P05-G: only restore already-audited synthetic output, never render Minecraft assets."""
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path

PINS={"sweep":{"artifact":15369513479,"files":40,"bytes":2410251,"tree":"d8073ffd1fcaf3e16425c2c3e33875aff5340b7909594feaec76825efaa97f98"},
      "state":{"artifact":15369243590,"files":16,"bytes":55566,"tree":"02cda64747f6d4334732a37fb806dfa4aa2561dfde5cc1d4cd1cf69c3a0e2bcd"}}
SOURCE_RUN=46399968869
SOURCE_HEAD="598742eb6df54bfcdf8821997ccbe43f5646c8ec"
ROOT=Path("project/research_scope/vanilla/VAN001")
def req(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def identity():
    locks={"SCOPE_LOCK_V1.json":"f062658c88c404393befbe3cb7a796f6fb94a0f0","EXECUTION_PLAN_V1.json":"0a6fa978c55678680e84cceeb7fc70ba18a84521"}
    for n,h in locks.items():req(git((ROOT/n).read_bytes())==h,"lock drift")
    return dict(source_run=SOURCE_RUN,source_head=SOURCE_HEAD,source_pins=PINS,locks=locks,code=sha(Path(__file__).read_bytes()),head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),run=os.environ["GITHUB_RUN_ID"],attempt=os.environ["GITHUB_RUN_ATTEMPT"],rights="SYNTHETIC_TRANSPORT_ONLY")
def scan(root):
    req(root.is_dir() and not root.is_symlink(),"source directory")
    rows=[]
    for p in sorted(root.iterdir()):
        req(p.is_file() and not p.is_symlink(),"unexpected member")
        b=p.read_bytes();rows.append(dict(path=p.name,bytes=len(b),sha256=sha(b)))
    return rows
def check_payload(root):
    req({x.name for x in root.iterdir()}==set(PINS),"payload groups")
    result={}
    for group,pin in PINS.items():
        rr=scan(root/group)
        req(len(rr)==pin["files"] and sum(r["bytes"] for r in rr)==pin["bytes"] and sha(canon(rr))==pin["tree"],"fixed source payload mismatch: "+group)
        result[group]=rr
    return result
def verify(transfer,want,ident):
    req({p.name for p in transfer.iterdir()}=={"manifest.json","payload"},"transfer members")
    m=transfer/"manifest.json";req(m.is_file() and not m.is_symlink(),"manifest path")
    b=m.read_bytes();req(sha(b)==want,"manifest hash")
    d=json.loads(b);req(d["identity"]==ident,"manifest identity")
    req(d["producer_job"]=="producer" and os.environ["GITHUB_JOB"]=="consumer","independent jobs")
    req(check_payload(transfer/"payload")==d["files"],"manifest files")
    return d
def produce(root,out):
    ident=identity();req(os.environ["GITHUB_JOB"]=="producer","producer job")
    rows=check_payload(root)
    out.mkdir(parents=True,exist_ok=False)
    shutil.copytree(root,out/"payload")
    req(check_payload(out/"payload")==rows,"copy")
    b=canon(dict(identity=ident,producer_job="producer",files=rows))
    (out/"manifest.json").write_bytes(b)
    h=sha(b)
    with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("manifest_sha256="+h+"\n")
    print("VAN001_P05_RESTORE_PRODUCER "+canon(dict(manifest_sha256=h,files=sum(map(len,rows.values())),identity=ident,minecraft_renders=0)).decode(),flush=True)
def consume(transfer,want,out):
    ident=identity();d=verify(transfer,want,ident)
    out.mkdir(parents=True,exist_ok=False);shutil.copytree(transfer,out/"restored")
    req(verify(out/"restored",want,ident)==d,"restored manifest")
    controls=[]
    for case in ("missing","tampered","extra","manifest","identity"):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"transfer";shutil.copytree(out/"restored",dest);q=dest/"payload"/"state"/"case_00.png";expected=ident
            if case=="missing":q.unlink()
            elif case=="tampered":q.write_bytes(q.read_bytes()+b"x")
            elif case=="extra":q.with_name("unexpected.png").write_bytes(q.read_bytes())
            elif case=="manifest":(dest/"manifest.json").write_bytes((dest/"manifest.json").read_bytes()+b" ")
            elif case=="identity":expected={**ident,"source_head":"invalid"}
            try:verify(dest,want,expected)
            except ValueError:controls.append(case)
            else:raise ValueError("negative accepted: "+case)
    req(verify(out/"restored",want,ident)==d and verify(transfer,want,ident)==d,"post-test mutation")
    result=dict(status="PASS_BOUNDED_SYNTHETIC_TRANSFER",gate="PARTIAL_READ_ONLY",manifest_sha256=want,files=sum(map(len,d["files"].values())),bytes=sum(x["bytes"] for rr in d["files"].values() for x in rr),controls=controls,producer="producer",consumer="consumer",identity=ident,new_renders=0,minecraft_renders=0,production_restore=False,long_term_approval=False)
    (out/"summary.json").write_bytes(canon(result))
    print("VAN001_P05_RESTORE_CONSUMER "+canon(result).decode(),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("produce","consume"));p.add_argument("input",type=Path);p.add_argument("out",type=Path);p.add_argument("--manifest-sha");a=p.parse_args()
    if a.mode=="produce":produce(a.input,a.out)
    else:consume(a.input,a.manifest_sha,a.out)
