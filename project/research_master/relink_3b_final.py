"""Verify unresolved addresses reachable through newly validated UV and state links."""
import argparse
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

from organize_3b_bulk12 import Evidence, encoded, get_json_value, pointer_tokens, require
from organize_3b_final import Ledgers, canonical, meaningful, mpath, png_path, verify_baseline, subset, one


class Relink:
    def __init__(self,e,c,work):
        self.e=e
        self.c=c
        self.l=Ledgers(e,work)
        self.verified=defaultdict(set)
        for sid,loc,f in c.execute("select source_id,locator,field from decisions where source_id in (2359,1622,2121) and rule is not null"):
            self.verified[sid,loc].add(f)
        self.faces={}
        for ref,t in self.e.rows((2359,)):
            if self.verified[ref]>={"element_from","element_to","texture_slot","resolved_texture"}:
                k=subset(t,("source_sha","element_index","face_dir","derived_geometric_uv"))
                self.faces[k]=(ref,t) if k not in self.faces else None
        self.shelf_views=defaultdict(list)
        for ref,t in e.rows((1224,)):
            k=subset(t,("wood","leaf_sha","template_sha","PNG_sha","element","local_face","UV"))
            self.shelf_views[k].append((ref,t))
        self.rule_relinks=defaultdict(dict)
        for k,rs in self.l.d_old.items():
            bp,h,idx,opt,model=k
            for ref,t in rs:
                if "structure" in self.verified[ref] and t["structure"]=="multipart":
                    raw=json.loads(t["original_apply"])
                    cond=json.loads(t["multipart_when"] or "null")
                    self.rule_relinks[bp,h].setdefault(int(idx),[]).append((int(opt),model,raw,cond,ref))

    def table(self,sid,r):
        if sid==2362:
            p=(mpath(r["model"]),r["model_sha"])
            png=(png_path(r["material"]),r["material_sha"])
            m=self.faces.get(subset(r,("model_sha","element","face_side","derived_uv")))
            if m and self.e.pinned(*p) and self.e.pinned(*png):
                ref,t=m
                expected=png_path(t["resolved_texture"])
                if png[0]==expected and t["model"]==r["model"]:
                    b=self.l.table(2361,("source_path","source_sha")).get(png)
                    metrics={"element":t["element_index"],"derived_uv":t["derived_geometric_uv"],
                             "texel_uses":t["uv_area_texels"],"material":expected.split("/")[-1].removesuffix(".png")}
                    refs=[ref]
                    if b:
                        m=b[1]
                        refs.append(b[0])
                        if m["partial_alpha_pixels"]=="0":
                            metrics["partial_uses"]=0
                        if m["transparent_pixels"]==m["partial_alpha_pixels"]=="0":
                            metrics.update(transparent_uses=0,opaque_uses=t["uv_area_texels"])
                    return [*p,*png,r["element"],r["face_side"],r["derived_uv"]],metrics,refs
        elif sid==1221:
            leaf=(mpath(r["leaf"]),r["leaf_sha"])
            parent=(mpath(r["template"]),r["template_sha"])
            k=subset(r,("wood","leaf_sha","template_sha","PNG_sha","element","side","UV"))
            frames=self.shelf_views.get(k,())
            if not frames or any(subset(s,("source_texel_uses","alpha_zero","alpha_partial"))!=
                subset(frames[0][1],("source_texel_uses","alpha_zero","alpha_partial")) for _,s in frames):
                return None
            n=int(r["element"])
            bind=self.l.x.texture_binding(leaf,parent,r["side"],n)
            if bind and bind[1][1]==r["PNG_sha"]:
                geo=self.l.x.original(parent)
                f=bind[2]
                u=f.get("uv")
                if not u or "|".join(map(str,u))!=r["UV"]:
                    return None
                el=geo[1]["elements"][n]
                m=frames[0][1]
                vals={"alpha_zero":m["alpha_zero"],"alpha_partial":m["alpha_partial"],"UV":m["UV"],
                      "alpha_opaque":int(m["source_texel_uses"])-int(m["alpha_zero"])-int(m["alpha_partial"]),
                      "source_RGBA_texel_uses":m["source_texel_uses"],"element":m["element"],"UV_rotation":f.get("rotation",0),
                      "from":"|".join(map(str,el["from"])),"to":"|".join(map(str,el["to"]))}
                for ref,t in self.l.png_records[bind[1]]:
                    if str(t.get("width"))=="32" and str(t.get("height"))=="32":
                        vals.update(actual_patch_width=int(2*abs(u[2]-u[0])),actual_patch_height=int(2*abs(u[3]-u[1])))
                        refs=[ref];break
                else:
                    refs=[]
                return [*leaf,*parent,*bind[1],n,r["side"],u],vals,refs+[geo[0],frames[0][0]]
        elif sid in (645,678):
            keys=("texture_id","property","variant_index","model","local_face")
            bx=self.l.table(683,keys)
            m=mpath(r["model"])
            tex=r.get("texture_id",r.get("block"))
            prop=r.get("property",r.get("prop"))
            ordinal=r.get("variant_index",r.get("index"))
            side=r["local_face"]
            option=self.l.x.slots.get((tex,prop,ordinal))
            p=self.l.x.pin(m)
            if not(p and option and option[1]["source_model"]=="minecraft:block/"+Path(m).stem):
                return None
            ref,a=option
            b=bx.get((tex,prop,ordinal,a["source_model"],side))
            state=subset(a,("source_json_path","source_git_blob"))
            if not b or not self.e.pinned(*state):
                return None
            bref,ledger=b
            if subset(r,("x","y"))!=subset(a,("x","y")) or subset(ledger,("x","y","z"))!=subset(a,("x","y","z")):
                return None
            if sid==678:
                fields={"local_face":ledger["local_face"],"R007_world_face_math":ledger["R007_world_face"],
                        "R011_source_rotation_world_face":ledger["R012_world_face"],"face_direction_changed":ledger["world_direction_changed"]}
                return [*state,*p,ordinal,side],fields,[ref,bref]
            corners=tuple(int(ledger[f"R007_{c}_{u}"]) for c in ("TL","TR","BR","BL") for u in ("u","v"))
            if corners!=tuple(int(r[k+"_"+a]) for k in ("top_left","top_right","bottom_right","bottom_left") for a in ("u","v")):
                return None
            tl,tr,br,bl=[corners[i:i+2] for i in range(0,8,2)]
            # The recorded screen basis maps unit screen axes into the 16-texel source plane.
            ux,uy=(tr[0]-tl[0])//16,(bl[0]-tl[0])//16
            vx,vy=(tr[1]-tl[1])//16,(bl[1]-tl[1])//16
            fields={"screen_U_x":ux,"screen_U_y":uy,"screen_V_x":vx,"screen_V_y":vy,"det":ux*vy-vx*uy}
            g=self.l.x.chain(p)
            if g:
                fields["model_parent_chain"]=">".join(t[0][0].split("/models/")[1].removesuffix(".json") for t in g)
            return [*state,*p,ordinal,side],fields,[ref,bref,*[t[1] for t in g]]
        return None

    def nested(self,sid,loc,pointer,value):
        if sid!=2474:
            return None
        toks=pointer_tokens(pointer)
        if len(toks)<4:
            return None
        obj=self.e.obj(sid)
        r=obj[int(toks[0])]
        pin=subset(r,("full_source_path","source_blob_sha"))
        if not self.e.pinned(*pin):
            return None
        direct=self.l.state(pin)
        if direct:
            ref,blob=direct
            rules=blob.get("multipart")
            refs=[ref]
        else:
            peers=self.rule_relinks.get(pin,{})
            if set(peers)!=set(range(r["source_rule_count"])):
                return None
            rules=[]
            refs=[]
            for k in sorted(peers):
                p=one(peers[k])
                if not p or p[0]!=0:
                    return None
                _,m,raw,cond,ref=p
                rules.append({"apply":raw,**({"when":cond} if cond is not None else {})})
                refs.append(ref)
        if encoded(rules)!=encoded(r["source_rules"]):
            return None
        i=int(toks[2])
        if toks[1]=="source_rules":
            extra=[i]
        elif toks[1]=="derived_states":
            state=r["derived_states"][i]
            selected=[]
            models=[]
            calls=[]
            for n,rule in enumerate(rules):
                predicate=self.l.x.i.assignment_matches(rule.get("when") or {},state["properties"])
                if predicate is None:
                    return None
                if predicate:
                    selected.append(n)
                    opts=rule["apply"] if isinstance(rule["apply"],list) else [rule["apply"]]
                    calls.extend(opts);models.extend(op["model"] for op in opts)
            if (selected,models,calls)!=(state["rule_indices"],state["models"],state["applies"]):
                return None
            if not all(self.l.x.pin(mpath(m)) for m in models):
                return None
            extra=[state["properties"],selected]
        else:
            return None
        require(encoded(get_json_value(obj,toks))==value,("residual JSON field",sid,pointer))
        return [*pin,*extra,*toks[1:]],{"references":refs}


def run(base,work):
    verify_baseline(base)
    c=sqlite3.connect(work)
    c.execute("create table if not exists relink_review(source_id integer primary key,reviewed integer,identified integer,errors text)")
    e=Evidence(base)
    a=Relink(e,c,work.parent)
    for sid in (645,678,1221,2362,2474):
        if c.execute("select 1 from relink_review where source_id=?",(sid,)).fetchone():
            continue
        n=0; new=[]; errors=set();cached={}
        source=e.table(sid)[1] if sid!=2474 else None
        for sec,loc,col,ptr,f,val in c.execute("select section,locator,column_index,pointer,field,value from decisions where source_id=? and hold is not null",(sid,)):
            n+=1
            try:
                if source is not None:
                    if loc not in cached:
                        cached[loc]=a.table(sid,source[loc])
                    hit=cached[loc]
                    proof=([*hit[0],f],{"references":hit[2]}) if hit and f in hit[1] and meaningful(hit[1][f]) and canonical(val,hit[1][f]) else None
                else:
                    proof=a.nested(sid,loc,ptr,val)
            except (KeyError,IndexError,ValueError,TypeError,ArithmeticError) as err:
                errors.add(str(err)[:150])
                continue
            if proof and meaningful(val):
                new.append(("SOURCE_ROW_CHAIN",encoded(proof[0]),encoded(proof[1]),sid,sec,loc,col,ptr))
        with c:
            c.executemany("""update decisions set rule=?,subject=?,evidence=?,hold=null,details=null,next_evidence=null
               where source_id=? and section=? and locator=? and column_index is ? and pointer is ? and hold is not null""",new)
            c.execute("insert into relink_review values(?,?,?,?)",(sid,n,len(new),encoded(sorted(errors)) if errors else None))
        print(sid,n,len(new),sorted(errors)[:3],flush=True)
    print("final matched",c.execute("select count(rule) from decisions").fetchone()[0],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("catalog",type=Path)
    a=p.parse_args()
    run(a.base,a.catalog)
