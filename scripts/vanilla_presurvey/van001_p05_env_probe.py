"""Collect candidate environment identity without opening game assets or rendering."""
import hashlib, json, os, pathlib, platform, re, subprocess, sys
def run(*args):return subprocess.check_output(args,text=True).strip()
def file_hash(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):h.update(b)
    return h.hexdigest()
exe=pathlib.Path(run("which","blender")).resolve()
version=run(str(exe),"--version")
assert version.splitlines()[0]=="Blender 4.0.2",version
packages=run("dpkg-query","-W","-f=${Package}=${Version}\\n","blender","blender-data").splitlines()
assert set(packages)=={"blender=4.0.2+dfsg-1ubuntu8","blender-data=4.0.2+dfsg-1ubuntu8"},packages
libs={}
for l in run("ldd",str(exe)).splitlines():
    assert "not found" not in l,l
    m=re.search(r"(?:=>\s*)?(/\S+)\s+\(",l)
    if m:
        p=pathlib.Path(m.group(1)).resolve();libs[str(p)]=file_hash(p)
from PIL import __version__ as pillow
import png
assert sys.version_info[:3]==(3,12,16) and pillow=="11.3.0" and png.__version__=="0.20220715.0"
embedded=run(str(exe),"--background","--factory-startup","--python-expr","import sys,bpy,json; print('P05_EMBEDDED '+json.dumps({'python':sys.version,'blender':bpy.app.version_string,'build_hash':bpy.app.build_hash.decode()}))")
embedded=json.loads(next(l.split("P05_EMBEDDED ",1)[1] for l in embedded.splitlines() if l.startswith("P05_EMBEDDED ")))
wheels={p.name:file_hash(p) for p in pathlib.Path(os.environ["P05_WHEELS"]).glob("*.whl")}
assert len(wheels)==2,wheels
print("VAN001_P05_ENV "+json.dumps(dict(status="CANDIDATE_CAPTURE_ONLY",new_renders=0,python=sys.version,python_executable_sha256=file_hash(sys.executable),pillow=pillow,pypng=png.__version__,blender_version=version,blender_path=str(exe),blender_sha256=file_hash(exe),packages=packages,libraries=libs,wheel_hashes=wheels,embedded=embedded,runner_image=os.getenv("ImageOS"),runner_image_version=os.getenv("ImageVersion"),platform=platform.platform(),graphics_probe=run("xvfb-run","-a","glxinfo","-B"),limits="Observed candidate; ldd direct/transitive ELF dependencies only; GLX probe not Blender render device; no second environment verification or full dependency pin."),sort_keys=True,separators=(",",":")),flush=True)
