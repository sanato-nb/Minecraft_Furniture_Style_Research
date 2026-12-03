"""Stdlib source tree pin lookup, usable without Blender."""
import subprocess
def source_tree():
    out={}
    for row in subprocess.check_output(["git","ls-tree","-rlz","b2960c684f8e48ef3b413d408853cfd8a96d7746","--","1.21.11/assets"]).split(b"\0"):
        if row:
            meta,path=row.split(b"\t",1);mode,kind,sha,size=meta.decode().split()
            if kind=="blob":out[path.decode()]=sha
    return out
