"""Fail-closed candidate environment comparison; no game data or render."""
import argparse,copy,hashlib,json,os,subprocess,sys
from pathlib import Path
CANDIDATE=Path("project/research_scope/vanilla/VAN001/PREFLIGHT_P05_ENV_CANDIDATE.json")
PIN="f12b619370e87035e1fadd40425f95bcfa5c2a19"
FIELDS=("blender_path","blender_sha256","blender_version","embedded","packages","libraries","wheel_hashes","python","python_executable_sha256","pillow","pypng","runner_image","runner_image_version","platform")
GL_FIELDS=("OpenGL vendor string","OpenGL renderer string","OpenGL core profile version string","OpenGL core profile shading language version string","OpenGL version string","OpenGL ES profile version string")
def req(v,msg):
    if not v:raise ValueError(msg)
def hash_file(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):h.update(block)
    return h.hexdigest()
def candidate():
    raw=CANDIDATE.read_bytes()
    req(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==PIN,"candidate blob drift")
    d=json.loads(raw);req(d["approval"]=="CANDIDATE_CAPTURE_ONLY","candidate status")
    e=d["environment"];req(len(e["libraries"])==339 and len(e["wheel_hashes"])==2,"candidate denominator")
    return e
def graphics(raw):
    d={}
    for l in raw.splitlines():
        key,sep,v=l.partition(":")
        if sep and key in GL_FIELDS:
            req(key not in d,"duplicate GL field");d[key]=v.strip()
    req(set(d)==set(GL_FIELDS),"missing GL field")
    return d
def compare(old,new):
    diffs={}
    for k in FIELDS:
        if old[k]!=new.get(k):
            if k in ("libraries","wheel_hashes") and isinstance(new.get(k),dict):
                a,b=old[k],new[k]
                diffs[k]={"missing":sorted(a.keys()-b.keys()),"extra":sorted(b.keys()-a.keys()),"changed":sorted(p for p in a.keys()&b.keys() if a[p]!=b[p])}
            else:diffs[k]={"expected":old[k],"actual":new.get(k)}
    if graphics(old["graphics_probe"])!=graphics(new["graphics_probe"]):diffs["graphics"]=dict(expected=graphics(old["graphics_probe"]),actual=graphics(new["graphics_probe"]))
    return diffs
def preflight(e,wheels):
    req(hash_file(Path(sys.executable))==e["python_executable_sha256"],"Python executable mismatch before install")
    files=list(wheels.iterdir());req(all(p.is_file() and not p.is_symlink() and p.suffix==".whl" for p in files),"unexpected wheel member")
    actual={p.name:hash_file(p) for p in files}
    req(actual==e["wheel_hashes"],"wheel filename/hash mismatch before install")
    print("VAN001_P05_PREINSTALL "+json.dumps(dict(python=True,wheel_hashes=actual),sort_keys=True),flush=True)
def verify(e):
    raw=subprocess.check_output([sys.executable,"scripts/vanilla_presurvey/van001_p05_env_probe.py"],text=True)
    n=json.loads(next(l.split("VAN001_P05_ENV ",1)[1] for l in raw.splitlines() if l.startswith("VAN001_P05_ENV ")))
    req(n["new_renders"]==0,"unexpected render")
    controls={}
    for key in ("blender_sha256","python_executable_sha256","runner_image_version","platform"):
        bad=copy.deepcopy(e);bad[key]="tampered";controls[key]=key in compare(e,bad)
    for k in ("libraries","wheel_hashes"):
        for op in ("changed","missing","extra"):
            bad=copy.deepcopy(e);p=next(iter(bad[k]))
            if op=="changed":bad[k][p]="0"*64
            elif op=="missing":del bad[k][p]
            else:bad[k]["unexpected"]="0"*64
            controls[k+"_"+op]=bool(compare(e,bad)[k][op])
    bad=copy.deepcopy(e);bad["graphics_probe"]=bad["graphics_probe"].replace("OpenGL vendor string: Mesa","OpenGL vendor string: tampered")
    controls["graphics"]="graphics" in compare(e,bad)
    bad=copy.deepcopy(e);bad["embedded"]["python"]="tampered";controls["embedded"]="embedded" in compare(e,bad)
    req(all(controls.values()) and not compare(e,e),"comparison controls")
    diffs=compare(e,n);common=set(e["libraries"])&set(n["libraries"])
    report=dict(status="PASS_CANDIDATE_MATCH" if not diffs else "HOLD_ENVIRONMENT_DRIFT",gate="PARTIAL_READ_ONLY",candidate_blob=PIN,controls=controls,differences=diffs,library_expected=len(e["libraries"]),library_actual=len(n["libraries"]),library_equal=sum(e["libraries"][p]==n["libraries"][p] for p in common),compared_fields=len(FIELDS)+len(GL_FIELDS),wheel_hashes=n["wheel_hashes"],blender_sha256=n["blender_sha256"],python_sha256=n["python_executable_sha256"],graphics=graphics(n["graphics_probe"]),new_renders=0,runner_image=n["runner_image_version"],limits="Candidate fields only; no full dependency closure, actual Blender rendering device, or image reproducibility. Volatile GLX display and memory counters excluded by explicit allowlist.")
    print("VAN001_P05_ENV_VERIFY "+json.dumps(report,sort_keys=True,separators=(",",":")),flush=True)
    req(not diffs,"candidate environment drift")
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("mode",choices=("preinstall","verify"));a.add_argument("--wheels",type=Path);v=a.parse_args();e=candidate()
    if v.mode=="preinstall":preflight(e,v.wheels)
    else:verify(e)
