"""Read-only runtime observation and a bounded source-first oracle for archived evidence."""
import argparse
from hashlib import sha256
import io
import json
import math
import os
from pathlib import Path
import platform
import sys

from PIL import Image, __version__ as pillow_version
import png

MANIFEST = "sha256:09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6"
CONFIG = "sha256:8f441826c6dc85cc1d89810aa50909d353fd0359314b55c73fd73ad22138928d"
ARCHIVE = "2ed8f2b077fb4fbca6940ed613bd09d3bb5b1f96eca5c2d906aa130dd6d88024"
LOCK = "fe50c306359bb3d58a3d453b7572b0c774ce4c1b46e7d31656e96ef279b07592"


def digest_bytes(raw):
    return sha256(raw).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def capture(lock_file, manifest_file, archive_file, config_file):
    import probe

    lock_raw = lock_file.read_bytes()
    require(digest_bytes(lock_raw)==LOCK,"runtime lock digest")
    manifest = manifest_file.read_bytes()
    require("sha256:"+digest_bytes(manifest)==MANIFEST,"OCI manifest")
    config = config_file.read_text().strip()
    require(config==CONFIG==json.loads(manifest)["config"]["digest"],"OCI config")
    require(probe.hash_file(archive_file)==ARCHIVE,"Docker archive")
    verified = json.loads(lock_raw)
    graphics = probe.observe(verified,MANIFEST)
    version = probe.run(str(probe.BLENDER),"--version")
    require(version.splitlines()[0]=="Blender 4.0.2","Blender version")
    base = Path("scripts/vanilla_presurvey")
    code = {p.name:probe.hash_file(p) for p in sorted(base.glob("van001_*.py"))}
    for p in (Path("/probe/probe.py"),Path("/probe/render-lock.json")):
        code[str(p)]=probe.hash_file(p)
    cpu = {}
    for line in Path("/proc/cpuinfo").read_text().split("\n\n",1)[0].splitlines():
        key,_,value = line.partition(":")
        if key.strip() in {"vendor_id","model name","flags"}:
            cpu[key.strip()]=value.strip()
    return {
        "kind":"LIVE_ARCHIVED_EVIDENCE_REPLAY_PREFLIGHT",
        "image":{"manifest":MANIFEST,"config":CONFIG,"archive_sha256":ARCHIVE,"runtime_lock_sha256":LOCK},
        "userspace":{"blender_build":version,"blender_sha256":verified["blender_sha256"],
                     "python":sys.version,"python_sha256":verified["python_sha256"],
                     "pillow":pillow_version,"pypng":png.__version__,"wheels":verified["wheel_hashes"],
                     "libraries":verified["libraries"],"drivers":verified["driver"],"graphics":graphics,
                     "os_release":Path("/etc/os-release").read_text(),"settings":verified["settings"]},
        "host":{"kernel":platform.release(),"architecture":platform.machine(),"cpu":cpu},
        "github":{k:os.environ[k] for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","P05_HEAD")},
        "pins":{"scope":probe.hash_file(Path("project/research_scope/vanilla/VAN001/SCOPE_LOCK_V1.json")),
                "plan":probe.hash_file(Path("project/research_scope/vanilla/VAN001/EXECUTION_PLAN_V1.json"))},
        "code":code,"new_renders":0,
    }


def read_attestation(path,expected):
    raw=path.read_bytes()
    require(digest_bytes(raw)==expected,"observed environment changed")
    out=json.loads(raw)
    require(out["kind"]=="LIVE_ARCHIVED_EVIDENCE_REPLAY_PREFLIGHT" and out["new_renders"]==0,"environment kind")
    require(out["image"]=={"manifest":MANIFEST,"config":CONFIG,"archive_sha256":ARCHIVE,
                          "runtime_lock_sha256":LOCK},"attested image")
    require(out["github"]["GITHUB_JOB"]=="attest","environment job")
    return out


def source_fixture(record, texture_raw):
    """Reconstitute and authenticate the two archived synthetic input bytes."""
    path = record["objects"][0]["path"]
    texture = "assets/fixture/textures/block/cutout.png"
    source = {"textures":{"front":"fixture:block/cutout","back":"fixture:block/back"},
              "elements":[{"from":[2,12,2],"to":[14,12,14],
                           "faces":{"up":{"texture":"#front","uv":[0,0,16,16]}}}]}
    model_raw = json.dumps(source,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    entries={path:model_raw,texture:texture_raw}
    require(set(record["pins"])==set(entries),"synthetic pinned dependency set")
    for name,raw in entries.items():
        pin=record["pins"][name]
        require(pin["path"]==name and digest_bytes(raw)==pin["sha256"] and len(raw)==pin["bytes"],
                "source byte pin "+name)
    return model_raw,texture_raw


def independent_plane(model_raw,texture_raw):
    """Expected ISO_NE RGBA for one horizontal synthetic plane with binary alpha.

    Reads the fixture bytes. This narrow oracle does not consume bridge vertices,
    materials, UV transforms, or Blender output. Unsupported shapes stop here.
    """
    model=json.loads(model_raw)
    require(set(model)=={"textures","elements"} and len(model["elements"])==1,"unsupported source geometry")
    row=model["elements"][0]
    require(set(row)=={"from","to","faces"} and set(row["faces"])=={"up"},"unsupported plane")
    a,b=row["from"],row["to"]
    face=row["faces"]["up"]
    require(a==[2,12,2] and b==[14,12,14] and face=={"texture":"#front","uv":[0,0,16,16]}
            and model["textures"]["front"]=="fixture:block/cutout","outside independent fixture scope")
    with Image.open(io.BytesIO(texture_raw)) as im:
        require(im.format=="PNG" and im.mode=="RGBA","independent source PNG")
        width,height=im.size
        tex=im.tobytes()
    require(set(tex[3::4])=={0,255},"independent binary alpha")
    predicted=bytearray()
    scale=4.5/math.sqrt(6)
    plane=(a[1]-8)/16
    west,east=(a[0]-8)/16,(b[0]-8)/16
    south,north=(8-b[2])/16,(8-a[2])/16
    for y in range(256):
        for x in range(256):
            u=(x+.5-128)*scale/256
            v=(128-y-.5)*scale/256
            dz=plane-2*v/math.sqrt(6)
            px=-u/math.sqrt(2)-v/math.sqrt(6)+dz
            py=u/math.sqrt(2)-v/math.sqrt(6)+dz
            pixel=b"\x00"*4
            if west<=px<east and south<py<=north:
                tx=int((px-west)/(east-west)*width)
                ty=int((north-py)/(north-south)*height)
                offset=4*(ty*width+tx)
                if tex[offset+3]:
                    pixel=tex[offset:offset+4]
            predicted.extend(pixel)
    return digest_bytes(predicted)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("lock","manifest","archive","config","out"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    data=capture(args.lock,args.manifest,args.archive,args.config)
    args.out.write_text(json.dumps(data,sort_keys=True,separators=(",",":"))+"\n")
