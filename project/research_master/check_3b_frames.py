"""Verify static first-frame observations and retained texture exception rollups."""
import argparse
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

from organize_3b_bulk12 import Evidence, encoded, require
from organize_3b_final import Ledgers, canonical, meaningful, subset, verify_baseline


def run(base,work):
    verify_baseline(base)
    c=sqlite3.connect(work)
    c.execute("create table if not exists frame_review(source_id integer primary key,reviewed integer,identified integer,errors text)")
    e=Evidence(base)
    idx=Ledgers(e,work.parent)
    model_rows=defaultdict(set)
    style_rows=dict((subset(r,("model_path","model_sha")),r) for _,r in e.rows((1903,)))
    texture_rows=e.table(1901)[1]
    unique_styles={subset(r,("model_path","model_sha")) for r in texture_rows.values()}
    require(len(style_rows)==len(unique_styles)==len(texture_rows) and style_rows.keys()==unique_styles,"F-entry2 complete texture scope")
    pinned_scope=all(e.pinned(*p) for p in unique_styles)
    for loc,r in texture_rows.items():
        pin=subset(r,("model_path","model_sha"))
        for path in json.loads(r["F_original_PNG_paths_json"]):
            if idx.x.pin(path):
                model_rows[path].add((loc,pin))
    database=idx.x.i.native[528]
    q=database.execute("select * from texture_exception")
    names=[x[0] for x in q.description]
    cases={str(row[0]):dict(zip(names,row,strict=True)) for row in q}
    for sid in (1861,1899,485):
        if c.execute("select 1 from frame_review where source_id=?",(sid,)).fetchone():
            continue
        data=e.table(sid)[1]
        n=0;updates=[]
        for sec,loc,col,f,value in c.execute("select section,locator,column_index,field,value from decisions where source_id=? and hold is not null",(sid,)):
            n+=1
            row=data[loc]
            require(row[f]==value,("retained source value",sid,loc,f))
            proof=None
            if sid==485:
                native=cases.get(row["texture_id"])
                if native and row["resource_id"]==native["resource_id"] and row["finding"]==native["finding"]:
                    version=row.get("minecraft",native["minecraft"])
                    if version==native["minecraft"] and f in native and meaningful(native[f]) and canonical(value,native[f]):
                        proof=(["texture_exception",row["texture_id"],row["resource_id"],version,f],[[528,row["texture_id"]]])
            else:
                p=(row["png_path"],row.get("png_sha",row.get("git_blob_sha")))
                size=subset(row,("width","height"))
                if not e.pinned(*p) or size[0]!=size[1]:
                    continue
                if sid==1861 and row["visual_frame"]!="FULL_IMAGE":
                    continue
                if sid==1899 and idx.x.pin(p[0]+".mcmeta"):
                    continue
                provenance=defaultdict(list)
                for ref,r in idx.png_records[p]:
                    fields=("rgba_sha256","opaque_pixels","transparent_pixels","partial_alpha_pixels")
                    if all(k in r for k in fields) and tuple(map(str,subset(r,("width","height"))))==size:
                        provenance[tuple(map(str,subset(r,fields)))].append(ref)
                if len(provenance)==1:
                    (digest,opaque,transparent,partial),refs=next(iter(provenance.items()))
                    if int(opaque)+int(transparent)+int(partial)==int(size[0])*int(size[1]):
                        vals={"first_frame_visible_pixels":int(opaque)+int(partial),
                              "first_frame_transparent_pixels":int(transparent),"first_frame_partial_alpha_pixels":int(partial)}
                        if f in vals and canonical(value,vals[f]):
                            proof=([*p,digest,*size,f],refs)
                if sid==1899 and f=="models_linked" and pinned_scope and model_rows[p[0]]:
                    refs=sorted(model_rows[p[0]])
                    if value==str(len(refs)):
                        proof=([*p,"F_ENTRY2",f],[[1901,k,*m] for k,m in refs])
            if proof:
                updates.append(("FRAME_MEASUREMENT_CROSSWALK" if sid!=485 else "PINNED_SCOPE_AGGREGATE",
                               encoded(proof[0]),encoded({"references":proof[1]}),sid,sec,loc,col))
        with c:
            c.executemany("""update decisions set rule=?,subject=?,evidence=?,hold=null,details=null,next_evidence=null
                              where (source_id,section,locator,column_index)=(?,?,?,?) and hold is not null""",updates)
            c.execute("insert into frame_review values(?,?,?,null)",(sid,n,len(updates)))
        print(sid,n,len(updates),flush=True)
    print("all final matches",c.execute("select count(rule) from decisions").fetchone()[0],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("catalog",type=Path)
    a=p.parse_args()
    run(a.base,a.catalog)
