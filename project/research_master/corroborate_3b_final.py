"""Corroborate high-volume residual sources and reuse the verified face links."""
import argparse
import hashlib
import json
import math
import sqlite3
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from organize_3b_bulk12 import Evidence, encoded, require
from organize_3b_final import Ledgers, canonical, meaningful, mpath, png_path, verify_baseline, subset, one

TARGETS=(72,150,468,474,536,1186,1206,1215,2062,2316,2362)


class Followup:
    def __init__(self,e,folder,c):
        self.e=e
        self.l=Ledgers(e,folder)
        self.c=c
        self.boxes=defaultdict(dict)
        for (p,el),x in self.l.x.mod_elements.items():
            self.boxes[p][el]=tuple(map(float,x[2].split("|")))
        self.source_paths=defaultdict(set)
        for ref,r in e.rows(range(75,86)):
            if r["upstream_tree_sha"]==r["fetch_sha"]==r["independent_original_blob_sha"]:
                for model in r["model_refs"].split("|"):
                    if model:
                        self.source_paths[model].add((r["source_path"],r["upstream_tree_sha"],tuple(ref)))
        self.new_face_scope=defaultdict(set)
        for loc,f in c.execute("select locator,field from decisions where source_id=2359 and rule='STORED_UV_FACE_PROJECTION'"):
            self.new_face_scope[loc].add(f)
        self.e.raw(147)

    @lru_cache(maxsize=64)
    def gaps(self,p):
        a=self.boxes[p]
        out={}
        for i,b in a.items():
            values=[]
            for j,q in a.items():
                if i==j:
                    continue
                g=[max(b[k]-q[k+3],q[k]-b[k+3]) for k in range(3)]
                d=math.hypot(*(max(0,z) for z in g)) if any(z>0 for z in g) else max(g)
                values.append((d,j))
            if values:
                out[i]=min(values,key=lambda v:(max(0,v[0]),abs(v[0]),int(v[1])))
        return out

    @lru_cache(maxsize=1)
    def states_by_model(self):
        groups=defaultdict(set)
        for m,p,h in self.l.x.i.mod.execute("""
           select coalesce(m.resource_id,o.unresolved_target),s.path,s.sha from option o
             join state s on s.id=o.state_id left join model m using(model_key) where s.source_id='AF'"""):
            groups[m].add((p,h))
        return groups

    @lru_cache(maxsize=1)
    def face_pixels(self):
        idx=defaultdict(list)
        for ref,r in self.e.rows((1205,)):
            idx[subset(r,("wood","hinge","open","side","source_template_lower","source_template_upper","uv_bottom","uv_top"))].append((ref,r))
        return idx

    @lru_cache(maxsize=1)
    def atlas(self):
        data=defaultdict(list)
        audit=self.e.obj(548)["captures"]
        for sid,v in ((538,"1.21.1"),(539,"1.21.11")):
            require(hashlib.sha256(self.e.decoded(sid)).hexdigest()==audit[v]["sha256"],("archived capture SHA",sid))
            for ref,r in self.e.rows((sid,)):
                if r["kind"]=="SPRITE":
                    data[r["case"],r["key"]].append((ref,r["value"]))
        return data

    @lru_cache(maxsize=1)
    def cases(self):
        cursor=self.l.x.i.native[528].execute("select * from study_case")
        fields=[k[0] for k in cursor.description]
        return {r[0]:dict(zip(fields,r,strict=True)) for r in cursor}

    @lru_cache(maxsize=1)
    def faces(self):
        by=defaultdict(list)
        for ref,t in self.e.rows((475,)):
            by[t["case"]].append((ref,t))
        return by

    @lru_cache(maxsize=1)
    def identified_uv(self):
        out=defaultdict(list)
        for ref,row in self.e.rows((2359,)):
            if self.new_face_scope[ref[1]]>={"texture_slot","resolved_texture","element_from","element_to"}:
                k=subset(row,("source_sha","element_index","face_dir","derived_geometric_uv"))
                out[k].append((ref,row))
        return out

    def rules(self,sid,r):
        results={}
        def add(rule,key,values,refs):
            for f,v in values.items():
                if f in r and meaningful(r[f]) and meaningful(v) and canonical(r[f],v):
                    results[f]=(rule,[*key,f],{"references":sorted({tuple(q) for q in refs},key=encoded)})
        if sid==150:
            mid,i=subset(r,("source_key","element_index"))
            m=self.l.x.i.mod_models.get(mid)
            peer=self.gaps(mid).get(i)
            if m and peer and peer[1]==r["nearest_element"] and tuple(map(float,r["rotated_bbox"].split("|")))==self.boxes[mid][i]:
                add("MOD_VERSIONED_GEOMETRY",[m[0],self.l.x.i.mod_pins[m[0]],*m[2:4],mid,i,peer[1]],
                    {"rotated_aabb_signed_gap":f"{peer[0]:.8f}".rstrip("0").rstrip(".")},[[147],[192,mid,i,peer[1]]])
        elif sid==72:
            model=r["model_ref"]
            refs=self.source_paths.get(model,())
            pins={(path,h) for path,h,_ in refs}
            if pins and pins==self.states_by_model().get(model,set()):
                add("PINNED_SCOPE_AGGREGATE",["AF",self.l.x.i.mod_pins["AF"],model,sorted(pins)],
                    {"distinct_blockstate_sources":len(pins)},[[192],*[ref for _,_,ref in refs]])
        elif sid==468:
            a=self.cases().get(r["case"])
            geom=self.l.table(175,("case","block","state")).get(subset(r,("case","block","state")))
            if a and geom and a["block"].split(":")[-1]==r["block"] and a["cohort"]==r["mod"] and geom[1]["geometry_assembly_sha"]==r["assembly_sha"]:
                rows=self.faces()[r["case"]]
                if len(rows)==a["faces"]:
                    vals={"zero_thickness_elements":a["zero_thickness_elements"],"model_applications":a["applications"],
                          "total_faces":a["faces"],"sampled_faces":a["faces_measured"],
                          "faces_with_alpha_zero":a["faces_with_first_frame_alpha_zero"],"faces_with_alpha_partial":a["faces_with_first_frame_alpha_partial"],
                          "faces_fully_transparent":sum(bool(t["pixels"]) and t["pixels"]==t["alpha_zero"] for _,t in rows),
                          "face_statuses":dict(Counter(t["status"] for _,t in rows))}
                    add("PINNED_SCOPE_AGGREGATE",[*subset(r,("case","state","assembly_sha"))],vals,[geom[0],[528,r["case"]],*[t for t,_ in rows]])
        elif sid==474:
            keys=("case","rule_index","option_index","element_index","direction","frame")
            k=subset(r,keys)
            q=self.l.table(496,keys).get(k)
            if q and r["rgba_sha256"]==q[1]["rgba_sha256"]:
                add("FRAME_MEASUREMENT_CROSSWALK",[*k,r["rgba_sha256"],r["model_key"],r["texture_id"],r["uv"]],
                    q[1],[q[0]])
        elif sid==536:
            tid=r["texture_id"]
            native=self.l.x.i.native[528].execute("select resource_id,finding from texture_exception where texture_id=?",(int(tid),)).fetchone()
            if native and native==subset(r,("requested","finding")):
                a=one(self.atlas()[f"T{tid}","id"]); f=one(self.atlas()[f"T{tid}","frame_count"])
                if a and f and a[0][0]==f[0][0]:
                    add("FRAME_MEASUREMENT_CROSSWALK",[tid,*native,a[0][0]],{"requested":native[0],"finding":native[1],
                       "actual":a[1],"frames":f[1]},[[528,tid],[548],a[0],f[0]])
        elif sid==1186:
            p=subset(r,("provided_path","source_sha"))
            original=self.l.x.original(p) if self.e.pinned(*p) and r["source_sha"]==r["mirror_sha"] else None
            if original:
                f=original[1]["elements"][int(r["element_index"])]["faces"][r["face_side"]]
                u=f.get("uv")
                if u and f["texture"]==r["face_texture"]:
                    w=int(r["source_png_dimension"])
                    area=abs((u[2]-u[0])*(u[3]-u[1]))*(w/16)**2
                    vals={**{f"uv{i}":n for i,n in enumerate(u)},"face_rotation":f.get("rotation",0),
                          "uv_in_bounds":all(0<=a<=16 for a in u),"uv_nonzero":area>0,
                          "uv_integer_texel_edges":all((float(x)*w/16).is_integer() for x in u)}
                    if area.is_integer():
                        vals["source_texel_area"]=int(area)
                    add("STORED_UV_FACE_PROJECTION",[*p,r["element_index"],r["face_side"],w],vals,[original[0]])
        elif sid==1206:
            q=("1.21.11/assets/minecraft/blockstates/"+r["wood"]+"_door.json",r["source_blockstate_blob"])
            tpl=(mpath(r["template_lower"]),r["template_lower_blob"]),(mpath(r["template_upper"]),r["template_upper_blob"])
            leaf=[self.l.x.pin(mpath(r["blockstate_"+h+"_model"])) for h in ("lower","upper")]
            png=[self.l.x.pin(png_path(r["wood"]+"_door_"+end)) for end in ("bottom","top")]
            all_pins=(q,*tpl,*leaf,*png)
            if all(all_pins) and all(self.e.pinned(*p) for p in all_pins):
                k=subset(r,("wood","hinge","open","side","template_lower","template_upper","face_uv_lower","face_uv_upper"))
                samples=sorted(self.face_pixels()[k],key=lambda x:int(x[1]["panel_column"]))
                side=r["side"]
                a,b=[self.l.x.texture_binding(p,t,side,0) for p,t in zip(leaf,tpl,strict=True)]
                if len(samples)==16 and a and b and (a[1],b[1])==tuple(png):
                    uv=[t[2].get("uv") for t in (a,b)]
                    if None not in uv and tuple("|".join(map(str,u)) for u in uv)==subset(r,("face_uv_lower","face_uv_upper")):
                        rgba=[(tuple(map(int,t["upper_rgba"].split("|"))),tuple(map(int,t["lower_rgba"].split("|")))) for _,t in samples]
                        compass=("north","east","south","west")
                        vals={"world_face":compass[(compass.index(side)+int(r["blockstate_y"])//90)%4],
                              "uv_x_alignment":uv[0][::2]==uv[1][::2],"uv_v_alignment":uv[0][1::2]==uv[1][1::2],
                              "cullface_consistent":a[2].get("cullface")==b[2].get("cullface"),
                              "source_columns":"|".join(t["upper_png_x"] for _,t in samples),
                              "equal_rgba":sum(x==y for x,y in rgba),"both_opaque":sum(x[3]==y[3]==255 for x,y in rgba),
                              "alpha_mismatch":sum(x[3]!=y[3] for x,y in rgba),
                              "alpha_mismatch_columns":"|".join(t["panel_column"] for (_,t),(x,y) in zip(samples,rgba,strict=True) if x[3]!=y[3]),
                              "rgb_l1_mean":str(sum(sum(abs(u-v) for u,v in zip(x[:3],y[:3],strict=True)) for x,y in rgba)/16)}
                        add("STORED_UV_FACE_PROJECTION",[*all_pins,r["facing"],r["hinge"],r["open"],side],vals,
                          [ref for ref,_ in samples]+a[3]["source_definitions"]+b[3]["source_definitions"])
        elif sid==1215:
            p=(mpath(r["model_template"]),r["template_sha"])
            png=(png_path(r["wood"]+"_trapdoor"),r["png_sha"])
            original=self.l.x.original(p) if self.e.pinned(*p) else None
            leaves=[a for a in self.l.x.i.hash_paths.get(r["leaf_sha"],()) if r["wood"]+"_trapdoor_" in a]
            if original and len(leaves)==1 and self.e.pinned(*png):
                for i,el in enumerate(original[1].get("elements",[])):
                    f=el["faces"].get(r["side"])
                    if not f or "uv" not in f or "|".join(map(str,f["uv"]))!=r["uv"]:
                        continue
                    b=self.l.x.texture_binding((leaves[0],r["leaf_sha"]),p,r["side"],i)
                    if b and b[1]==png:
                        u=f["uv"]
                        vals={"uv_reverse_u":u[0]>u[2],"uv_reverse_v":u[1]>u[3],"cullface":f.get("cullface"),
                              "patch_width":abs(u[2]-u[0]),"patch_height":abs(u[3]-u[1])}
                        if r["alpha_partial"]=="0":
                            vals["alpha_sum"]=255*int(r["alpha_opaque"])
                        add("STORED_UV_FACE_PROJECTION",[*p,*png,leaves[0],r["leaf_sha"],i,r["side"]],vals,b[3]["source_definitions"])
        elif sid==2316:
            p=(mpath(r["template"]),r["template_sha"])
            png=(png_path(r["texture_source"]),r["texture_git_sha"])
            original=self.l.x.original(p) if self.e.pinned(*p) else None
            archive=self.l.table(2320,("asset_path","direct_fetched_git_blob_sha")).get(png)
            if original and archive and self.e.pinned(*png):
                el=original[1]["elements"][int(r["element"])]
                f=el["faces"][r["side"]]
                u=f.get("uv")
                if u and u==json.loads(r["uv_from_source"]) and r["texture_slot"]==f["texture"]:
                    x,y=int(archive[1]["width"]),int(archive[1]["height"])
                    area=abs(u[2]-u[0])*x/16*abs(u[3]-u[1])*y/16
                    if area.is_integer() and all(0<=q<=16 for q in u):
                        vals={"texture_source":png[0].split("/textures/")[1].removesuffix(".png"),"pixel_count":int(area)}
                        if archive[1]["all_pixels_opaque"]=="true":
                            vals.update(opaque=int(area),transparent=0,partial=0)
                        add("STORED_UV_FACE_PROJECTION",[*p,*png,r["element"],r["side"],u],vals,[original[0],archive[0]])
        elif sid==2362:
            names=("model","model_name","source_model")
            h=next((r[k] for k in ("source_sha","source_git_sha","model_blob_sha") if k in r),"")
            p=(mpath(next((r[k] for k in names if k in r),"")),h)
            if self.e.pinned(*p):
                el=r.get("element",r.get("element_index"))
                d=r.get("face_dir",r.get("side",r.get("face")))
                uv=r.get("derived_uv",r.get("derived_geometric_uv"))
                match=one(self.identified_uv()[p[1],el,d,uv])
                if match:
                    ref,t=match
                    add("SOURCE_ROW_CHAIN",[*p,el,d,uv],{"element":t["element_index"],"derived_uv":t["derived_geometric_uv"],
                         "texel_uses":t["uv_area_texels"]},[ref])
        return results


def follow(base,work):
    verify_baseline(base)
    c=sqlite3.connect(work)
    c.execute("create table if not exists followup_review(source_id integer primary key,reviewed integer,identified integer,errors text)")
    e=Evidence(base)
    stage=Followup(e,work.parent,c)
    for sid in TARGETS:
        if c.execute("select 1 from followup_review where source_id=?",(sid,)).fetchone():
            continue
        f,archive=e.table(sid)
        updates=[]; errors=Counter();groups={};n=0
        for a in c.execute("select section,locator,column_index,field,value from decisions where source_id=? and hold is not null order by 1,2,3",(sid,)):
            sec,loc,col,field,value=a
            n+=1
            require(archive[loc][field]==value and f[col]==field,("followup source value",sid,loc,field))
            if loc not in groups:
                try:
                    groups[loc]=stage.rules(sid,archive[loc])
                except (TypeError,ValueError,LookupError,AttributeError,ArithmeticError,sqlite3.Error) as exc:
                    errors[f"{type(exc).__name__}: {str(exc)[:120]}"]+=1
                    groups[loc]={}
            result=groups[loc].get(field)
            if result:
                code,key,evidence=result
                updates.append((code,encoded(key),encoded(evidence),sid,sec,loc,col))
        with c:
            c.executemany("""update decisions set rule=?,subject=?,evidence=?,hold=null,details=null,next_evidence=null
                       where (source_id,section,locator,column_index)=(?,?,?,?) and hold is not null""",updates)
            c.execute("insert into followup_review values(?,?,?,?)",(sid,n,len(updates),encoded(errors) if errors else None))
        print(sid,n,len(updates),dict(list(errors.items())[:3]),flush=True)
    print("followup cumulative",c.execute("select count(rule) from decisions").fetchone()[0],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("catalog",type=Path)
    a=p.parse_args()
    follow(a.base,a.catalog)
