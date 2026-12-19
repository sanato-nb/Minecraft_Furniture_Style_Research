"""Apply exact field correspondences from the shared versioned subject index."""
import argparse
import csv
import gzip
import hashlib
import json
import sqlite3
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from organize_3b_bulk12 import Evidence, encoded, get_json_value, pointer_tokens, require
from organize_3b_final import C_FACES, Ledgers, canonical, first, mpath, meaningful, png_path, subset
from checkpoint_3b_bulk15 import write_json
from subject_3b_index import BASE,PENDING,PRIOR,SharedEvidence,SubjectIndex,canon_json,verify_base

CONTRACTS={
 "INDEX_F3_ARCHIVED_INTERPRETATION":"Exact archived F3 static interpretation supported by model, provider, binding, first-frame scope and screening.",
 "INDEX_R10_ARCHIVED_CAPTURE":"Versioned archived item and particle readback joined to original declaration and display ledger.",
 "INDEX_SOURCE_FACE":"Exact pinned leaf, geometry provider, element, local face and retained declaration.",
 "INDEX_STATE_OPTION":"Exact pinned blockstate condition, rule and alternative in an archived application.",
 "INDEX_PNG_SCOPE":"Matching full PNG or UV rectangle with an identical source digest and retained measurement scope.",
 "INDEX_LEDGER_PROJECTION":"Corroborating retained row bound to the same versioned original and explicitly aligned address.",
 "INDEX_MODEL_GEOMETRY":"Pinned original, provider chain and corroborating retained geometry for the same field.",
 "INDEX_NATIVE_RECORD":"Pinned research-native primary key and exact exported field.",
}
D_ALTS=(1596,1622,1657,1673,1706,1737,1768,1844,1889,1915,1939,1963)
D_SYNTHETIC={1657:1656,1673:1672,1706:1705,1737:1736,1768:1767}
C_BIND=(1522,1534,1547,1560)
FACES=set(C_FACES)|{742,782,793,1186,1202,2328,2488,2536,2538,2659,2690,2722,2772,2830,2838,2845,2858}
MODEL_TABLES={1181,2126,1543,1556,1579}
JSON_MODELS={2658,2771,2825,2841,2857}
PNG_BATCH={2640,2641,2642,2643,2644,2645}
STATE_D={1673,1844,1845,2121,1246,1239,1194}

def pick(r,*keys):
    return next((r[k] for k in keys if r.get(k) not in (None,"")),None)


def normal_measure(k,v):
    if not isinstance(v,str):
        return v
    if k in ("from","to","uv") and v[:1]=="[":
        return json.loads(v)
    if k in ("from","to","uv") and ("|" in v or " " in v):
        return [float(i) if "." in i else int(i) for i in v.replace("|"," ").split()]
    return v


def recursively_equal(raw,expected):
    if isinstance(expected,(list,dict)):
        return raw==expected
    return raw==expected


class Integration:
    def __init__(self,idx):
        self.idx=idx
        self.e=idx.e
        self.l=idx.ledgers
        self.x=idx.x
        self.c=idx.c
        self.metric=Counter()
        self.now={}
        self.derived={}
        self.d_sources=defaultdict(list)
        self.d_options=defaultdict(list)
        for ref,r in self.e.rows(D_ALTS):
            state=pick(r,"blockstate_path","blockstate_source_path")
            sha=pick(r,"blockstate_sha","blockstate_git_sha","blockstate_source_sha")
            m=pick(r,"model_path")
            mh=pick(r,"model_sha","model_git_sha")
            pin=idx.vanilla_asset(state,sha) if state and sha else None
            model=idx.vanilla_asset(m,mh) if m else None
            ordinal=pick(r,"alternative_index","choice_index")
            no=pick(r,"rule_index","source_rule_index")
            raw=pick(r,"original_apply")
            if pin and model and no is not None and ordinal is not None:
                key=pin[2],pin[3],int(no),int(ordinal),model[2]
                self.d_options[key].append((ref,r))
                if raw:
                    self.d_sources[key].append((ref,json.loads(raw)))
        self.c_faces=defaultdict(list)
        for ref,r in self.e.rows(C_FACES):
            p=idx.vanilla_asset(r["leaf_path"],r["leaf_sha"])
            q=idx.vanilla_asset(r["geometry_path"],r["geometry_sha"])
            if p and q:
                self.c_faces[p].append((ref,r))
                self.c_faces[(p,q,int(r["element_index"]),r["direction"])].append((ref,r))
        self.frozen_png=self._png_rectangles()
        self.side_png={}

    def _png_rectangles(self):
        results=defaultdict(list)
        for sid in sorted(PNG_BATCH):
            root=self.e.obj(sid)
            for group in ("original_PNG_records","UV_rectangle_records","records"):
                for n,r in enumerate(root.get(group,())):
                    path=pick(r,"source_PNG_path","full_source_path")
                    h=pick(r,"git_blob_sha")
                    p=self.idx.vanilla_asset(path,h) if path and h else None
                    if p:
                        uv=r.get("original_explicitUV")
                        results[p,canon_json(uv)].append(([sid,group,n],r))
        return results

    def pin(self,r,kind):
        if kind=="leaf":
            names=("leaf_path","model_path","full_source_path","source_path","source_model_leaf_path","leaf_original_source_model_path",
              "original_lit_leaf_path","source_model_path","model_full_source_path","path","leaf_model_path")
            hs=("leaf_sha","model_sha","git_blob_sha","model_git_sha","source_sha","source_model_leaf_git_sha","leaf_original_source_model_git_blob_sha",
                "original_lit_leaf_git_blob_sha","leaf_git_blob_sha","model_git_blob_sha","source_blob_sha","source_git_sha","sha","leaf_model_git_blob_sha")
        elif kind=="provider":
            names=("geometry_path","provider_path","source_declaring_template_path","source_geometry_owner_path","geometry_parent_source_path",
                   "parent_path","original_parent_path","geometry_source_path")
            hs=("geometry_sha","provider_sha","source_declaring_template_sha","source_geometry_owner_git_sha","geometry_parent_git_blob_sha",
                "parent_git_sha","parent_sha","original_parent_git_blob_sha","geometry_source_sha")
        elif kind=="state":
            names=("blockstate_path","blockstate_source_path","source_blockstate_path","path")
            hs=("blockstate_sha","blockstate_git_sha","blockstate_source_sha","source_blockstate_sha","git_blob_sha","sha")
        else:
            names=("png_path","source_PNG_path","source_original_texture_path","full_source_path","path")
            hs=("png_sha","source_PNG_git_blob_sha","source_png_git_sha","git_blob_sha","sha")
        found=[]
        for n in names:
            p=r.get(n)
            for hh in hs:
                if p and r.get(hh):
                    a=self.idx.vanilla_asset(p,r[hh])
                    if a and a not in found:
                        found.append(a)
        return found[0] if len(found)==1 else None

    @lru_cache(maxsize=24000)
    def original_face(self,p,q,en,direction):
        if not p or not q:
            return None
        geometry=self.x.geometry(p[2:])
        original=self.x.original(q[2:])
        if not original:
            return None
        if p!=q and (not geometry or not geometry[2] or geometry[2][0]!=q[2:]):
            return None
        arr=original[1].get("elements",[])
        if not 0<=en<len(arr) or direction not in arr[en]["faces"]:
            return None
        element=arr[en]
        f=element["faces"][direction]
        self.idx.model(p)
        self.idx.model(q)
        pack=[("leaf",p),("provider",q)]
        hit=self.x.texture_binding(p[2:],q[2:],direction,en)
        if hit:
            png=self.idx.vanilla_asset(*hit[1])
            if png:pack.append(("texture",png))
        nid=self.idx.node("local_face","original_face_declaration",tuple(pack),(en,direction))
        return nid,element,f,original[0],hit

    def emit(self,n,fields,refs,contract):
        if not fields or not refs:
            return
        self.idx.observed(n,{f:normal_measure(f,v) for f,v in fields.items()},refs)
        for f,v in fields.items():
            if v is not None and v!="":
                self.now[f].append((n,v,refs,contract))

    def face(self,sid,r):
        p=self.pin(r,"leaf")
        q=self.pin(r,"provider")
        d=pick(r,"direction","face_direction","face_side","source_face_side","face","source_face","local_face","side")
        n=pick(r,"element_index","source_element_index","original_element_index","element_idx","element","index")
        if sid==1202:
            q=self.idx.vanilla_asset(mpath(r["template"]),r["template_blob"])
            p=q
        if sid==2328:
            q=self.idx.vanilla_asset(mpath(r["model"]),r["source_sha"])
            p=q
        if sid==742:
            q=self.idx.vanilla_asset(mpath(r["model_template"]),r["model_blob_sha1"])
            p=q
        if sid in (782,793):
            p=self.idx.vanilla_asset(mpath(r["model_leaf"]),r["leaf_git_blob_sha"])
            q=self.idx.vanilla_asset(mpath("cube"),r["source_model_git_blob_sha"])
            state=self.idx.vanilla_asset("1.21.11/assets/minecraft/blockstates/"+r["texture_id"]+".json",r["blockstate_git_blob_sha"])
            if not state:
                return
        if not q:
            q=p
        if n is None and sid in (782,793):
            n=0
        if not d or n is None:
            return
        f=self.original_face(p,q,int(n),d)
        if f is None:
            return
        node,el,face,ref,bind=f
        uv=face.get("uv")
        tex=face.get("texture")
        refs=[ref]
        values={"face":d,"direction":d,"original_face_declaration":face,"source_face_declaration":face,
          "UV_key_present":"uv" in face,"original_explicitUV":"uv" in face,"uv_explicit_in_original":"uv" in face,
          "source_explicit_uv_present":"uv" in face,"element_rotation":el.get("rotation"),
          "element_rotation_original_JSON":el.get("rotation"),"source_element_rotation":el.get("rotation"),
          "original_element_rotation":el.get("rotation"),"from":el["from"],"to":el["to"],
          "original_from":el["from"],"original_to":el["to"],"source_from":el["from"],"source_to":el["to"],
          "to_xyz":"|".join(map(str,el["to"])),"from_xyz":"|".join(map(str,el["from"])),
          "source_cullface":face.get("cullface"),"cullface":face.get("cullface"),"cullface_original":face.get("cullface"),
          "source_uv_rotation":face.get("rotation",0),"face_rotation":face.get("rotation",0),
          "source_face_rotation_key_present":"rotation" in face,"source_tintindex_key_present":"tintindex" in face,
          "source_cullface_key_present":"cullface" in face,"source_texture_ref":tex,"source_slot":tex,"source_texture_slot":tex,
          "raw_texture_slot":tex,"original_texture_ref":tex,"source_uv":uv,"original_uv":uv,
          "original_face_explicit_UV":uv,"source_explicit_uv":uv}
        for k in ("from","to","source_uv","original_uv","source_explicit_uv"):
            if isinstance(r.get(k),str) and r[k] and r[k][0] not in "[{":
                v=values[k]
                join="|" if "|" in r[k] else " "
                if isinstance(v,list):
                    values[k]=join.join(map(str,v))
        if bind:
            aliases,png,_,facts=bind
            resource="minecraft:"+png[0].split("/textures/",1)[1].removesuffix(".png")
            values.update(resolved_texture=resource,leaf_resolved_texture=resource,resolved_source_png_path=png[0],
                          slot_chain=">".join(aliases),texture_status="resolved")
            refs.extend(facts["source_definitions"])
        elif tex and tex.startswith("#"):
            g=self.x.chain(p[2:])
            if g:
                aliases=[]
                slot=tex[1:]
                resolved=None
                while slot and slot not in aliases:
                    aliases.append(slot)
                    resolved=next((o["textures"][slot] for _,_,o in g if slot in o.get("textures",{})),None)
                    slot=resolved[1:] if isinstance(resolved,str) and resolved.startswith("#") else None
                if resolved is None and slot is None:
                    # C defines this as a slot missing in the complete pinned parent chain.
                    values["slot_chain"]=">".join(aliases)
                    if sid in C_FACES:
                        values["texture_status"]="missing_slot"
                    refs.extend(q[1] for q in g)
        if sid==742 and p:
            if uv is None and el["from"]==[0,0,0] and el["to"]==[16,16,16]:
                uv=[0,0,16,16]
            if uv and r["slot"]==tex and list(map(float,r["uv_original"].split()))==uv:
                pp=self.idx.vanilla_asset(png_path(r["texture_id"]))
                if pp:
                    vv=self.l.png_records.get(pp[2:],())
                    for rr,frame in vv:
                        if tuple(str(frame.get(k)) for k in ("width","height"))!=("16","16"):
                            continue
                        values["uv_original"]=" ".join(map(str,uv))
                        area=abs((uv[2]-uv[0])*(uv[3]-uv[1]))
                        values["sampled_texels"]=area
                        if area==256:
                            fields=("transparent_pixels","opaque_pixels")
                            if all(k in frame for k in fields):
                                values["sampled_alpha0"]=frame[fields[0]]
                                values["sampled_alpha255"]=frame[fields[1]]
                                refs.append(rr)
        if sid in (1202,2328) and isinstance(uv,list):
            name="UV" if sid==1202 else "uv"
            delimiter="|" if "|" in r[name] else " "
            actual=normal_measure("uv",r[name])
            if actual==uv:
                values[name]=r[name]
                values["rotation"]=face.get("rotation",0)
                values["uv_rotation"]=face.get("rotation",0)
                values["uv_reversed"]=uv[0]>uv[2] or uv[1]>uv[3]
                values.update(reverse_U=uv[0]>uv[2],reverse_V=uv[1]>uv[3])
        if sid in (782,793) and bind and d and el["from"]==[0,0,0] and el["to"]==[16,16,16] and "uv" not in face:
            parent=self.x.chain(p[2:])
            if len(parent)>=3 and parent[1][0][1]==r["template_cube_all_git_blob_sha"]:
                values.update(leaf_parent=parent[0][2]["parent"],parent_parent=parent[1][2]["parent"],
                  uv_source="implicit_Minecraft_default_full_face_UV_not_explicit_array",
                  uv_u0=0,uv_u1=16,uv_v0=0,uv_v1=16,png_sample_region="x0..15,y0..15",per_face_source_texel_references=256)
                refs.extend(v[1] for v in parent)
        self.emit(node,values,refs,"INDEX_SOURCE_FACE")

    def model_table(self,sid,r):
        p=self.pin(r,"leaf")
        if not p:
            return
        rid=self.idx.model(p)
        g=self.x.geometry(p[2:])
        if not g:
            return
        data,chain,provider,refs=g
        v={"applied_elements":data["effective_element_applications"],"applied_faces":data["effective_face_applications"],
          "elements":data["effective_element_applications"],"faces":data["effective_face_applications"],
          "UV_explicit":data["effective_original_explicitUV_faces"],"UV_implicit":data["effective_original_implicitUV_faces"],
          "chain_depth":len(chain)}
        if provider:
            vp=self.pin(r,"provider")
            if vp and vp[2:]!=provider[0]:
                return
        if sid==1181 and r.get("source_sha")==r.get("mirror_sha"):
            rid=self.idx.node("model","original_leaf_declaration",(("leaf",p),),())
            o=chain[0][2]
            v={}
            if "parent" in o:
                v.update(expected_parent=o["parent"], actual_parent=o["parent"])
            v.update(elements=len(o.get("elements",[])),actual_textures=o.get("textures",{}), expected_textures=o.get("textures",{}))
        if sid==2126:
            c=self.l.table(1572,("source_path","git_blob_sha")).get(p[2:])
            if c:
                ref,t=c
                if str(v["faces"])==t["C_applied_faces"]:
                    v.update(bound_faces=t["C_bound_png_face_refs"],template_unbound_faces=t["C_template_unbound_face_refs"])
                    refs={"all":[ref,*refs["source_definitions"]]}
        ref_list=refs.get("all",refs.get("source_definitions",[]))
        self.emit(rid,v,ref_list,"INDEX_MODEL_GEOMETRY")

    @lru_cache(maxsize=6)
    def synthetics(self,sid):
        out=defaultdict(list)
        source=D_SYNTHETIC[sid]
        for loc,r in self.e.jsonl(source).items():
            p=self.idx.vanilla_asset(r["blockstate_path"],r["blockstate_sha"])
            if p:
                for a in r["model_options"]:
                    key=(p[2],p[3],a["rule_index"],a["alternative_index"],a["model_path"],r["state_id"])
                    out[key].append(([source,loc],a))
        return out

    def option(self,sid,r):
        state=self.pin(r,"state")
        leaf=self.pin(r,"leaf")
        n=pick(r,"rule_index","source_rule_index")
        alt=pick(r,"alternative_index","choice_index")
        path=pick(r,"model_path")
        if not leaf and path:
            leaf=self.idx.vanilla_asset(path,r.get("model_git_sha"))
        if not(state and leaf and n is not None):
            return
        no=int(n)
        if alt is None:
            return
        ordinal=int(alt)
        key=(*state[2:],no,ordinal,leaf[2])
        opt=self.l.state_options(state[2:],no)
        refs=[]
        vals={}
        scope=None
        if opt:
            ref,scope,cond,options=opt
            if ordinal<len(options):
                raw=options[ordinal]
                if mpath(raw["model"])!=leaf[2]:
                    return
                vals["alternative_count"]=len(options)
                vals.update(self.explicit(raw))
                vals["raw_apply"]=canon_json(raw)
                refs.append(ref)
        if sid in D_SYNTHETIC:
            out=self.synthetics(sid).get((*key,r["state_id"]),())
            if len(out)==1:
                ref,t=out[0]
                if t["model_path"]==leaf[2] and t["alternative_index"]==ordinal and t["rule_index"]==no:
                    vals["alternative_count"]=t["alternative_count"]
                    refs.append(ref)
        if sid in (1844,1845):
            for ref,a in self.d_options[key]:
                if ref[0]==sid:
                    continue
                if ref[0] in (1596,1622) and a.get("original_apply"):
                    raw=json.loads(a["original_apply"])
                    if mpath(raw["model"])==leaf[2]:
                        if isinstance(r.get("rule_condition"),str) and a.get("variant_key") and r["rule_condition"]!=a["variant_key"]:
                            continue
                        vals.update(self.explicit(raw))
                        refs.append(ref)
        if refs:
            node=self.idx.node("state_alternative","original_static_apply",(("state",state),("model",leaf)),(no,ordinal,r.get("state_id")))
            self.emit(node,vals,refs,"INDEX_STATE_OPTION")

    @staticmethod
    def explicit(raw):
        fields={}
        for k in ("x","y","uvlock","weight"):
            fields[k+"_explicit"]=k in raw
            fields[k+"_key_present"]=k in raw
            if k in raw:
                fields[k+"_value"]=raw[k]
                fields[k+"_value_if_present"]=raw[k]
        return fields

    @lru_cache(maxsize=1)
    def states(self):
        groups=defaultdict(list)
        for ref,r in self.e.rows((1193,)):
            p=self.idx.vanilla_asset(mpath(r["model_ref"]),r["model_source_sha"])
            if r["leaf_source_verified"]=="true" and p and r["state_id"]==r["blockstate"]+"|"+r["properties"]:
                groups[r["blockstate"],r["properties"]].append((ref,r,p))
        return groups

    def transitions(self,sid,r):
        kind,wood=r["family"],r["wood"]
        block=wood+"_"+kind
        if kind not in ("door","trapdoor","shelf"):
            return
        state=self.idx.vanilla_asset("1.21.11/assets/minecraft/blockstates/"+block+".json",r.get("source_blockstate_sha"))
        if not state:
            return
        refs=[]
        models=[]
        pins=[]
        endpoint=[]
        changed=r["changed_property"]
        for label,attrs in (("from",r["from_value"]),("to",r["to_value"])):
            fields={k:r.get(k) for k in ("facing","half","hinge","open","powered","side_chain") if r.get(k)}
            fields[changed]=attrs
            if kind=="shelf":
                # Unpowered shelf receives the same front for each represented side-chain.
                key=(wood,fields["facing"],fields.get("powered","false"),fields.get("side_chain","unconnected"))
                held=self.l.table(1225,("wood","facing","powered","side_chain")).get(key)
                if not held:
                    return
                ref,peer=held
                if peer["blockstate_sha"]!=state[3]:
                    return
                refs.append(ref)
                chosen=[]
                selected=[]
                for name in ("body","front"):
                    model=peer[name+"_model"]
                    h=peer[name+"_sha"]
                    p=self.idx.vanilla_asset(mpath(model),h)
                    if not p:
                        return
                    chosen.append([model,"0",peer["yaw"],"0","false"])
                    selected.append(p)
            else:
                props=",".join(k+"="+v for k,v in sorted(fields.items()))
                results=self.states().get((block,props),())
                if not results:
                    return
                chosen=[]
                selected=[]
                for ref,peer,p in sorted(results,key=lambda a:int(a[1]["model_index"])):
                    chosen.append([Path(p[2]).stem,peer["block_x_rotation"],peer["block_y_rotation"],"0","false"])
                    selected.append(p)
                    refs.append(ref)
            actual="+".join("|".join(item) for item in chosen)
            if actual!=r[label+"_models"]:
                return
            models.append(chosen)
            pins.append(selected)
            endpoint.append(sorted(fields.items()))
        a,b=models
        vals={"model_changed":[x[0] for x in a]!=[x[0] for x in b],"model_count_changed":len(a)!=len(b),
              "source_model_selection_different":a!=b}
        for pos,axis in enumerate("xyz",1):
            yes=[x[pos] for x in a]!=[x[pos] for x in b]
            vals[axis+"_rotation_changed"]=yes
            vals["source_static_"+axis+"_rotation_changed"]=yes
        if sid==1239 and len(a)==len(b):
            vals["source_model_count"]=len(a)
        if sid==1239:
            measures=[]
            for group in pins:
                result=[]
                for p in group:
                    g=self.x.geometry(p[2:])
                    if not g or not g[2]:
                        return
                    provider=g[2][2]
                    result.append([{"from":e["from"],"to":e["to"],"rotation":e.get("rotation")} for e in provider["elements"]])
                    refs.extend(g[3]["source_definitions"])
                measures.append(result)
            if len(a)==len(b)==1:
                vals.update(from_model_element_bounds=measures[0][0],to_model_element_bounds=measures[1][0],
                            source_geometry_element_bounds_changed=measures[0]!=measures[1])
        roles=[("state",state)]
        for end,group in enumerate(pins):
            for n,p in enumerate(group):
                roles.append((f"endpoint_{end}_model_{n}",p))
                self.idx.model(p)
        node=self.idx.node("state_transition","static_source_endpoints",tuple(roles),(endpoint,models))
        self.emit(node,vals,refs,"INDEX_STATE_OPTION")

    def shelf(self,r):
        p=self.idx.vanilla_asset("1.21.11/assets/minecraft/blockstates/"+r["wood"]+"_shelf.json",r["blockstate_sha"])
        leaf=[self.idx.vanilla_asset(mpath(r[q+"_model"]),r[q+"_sha"]) for q in ("body","front")]
        if not p or None in leaf:
            return
        g=[self.x.geometry(a[2:]) for a in leaf]
        if not all(a and a[2] for a in g):
            return
        keys=("wood","facing","powered","side_chain")
        in_state=subset(r,keys)
        samples=[(ref,x) for ref,x in self.shelf_sample().get(in_state,()) if x["leaf_sha"] in {a[3] for a in leaf}]
        n=sum(a[0]["effective_face_applications"] for a in g)
        if len(samples)!=n or len({subset(x,("model","element","local_face")) for _,x in samples})!=n:
            return
        matches=sum(int(x["source_texel_uses"]) for _,x in samples)
        node=self.idx.node("state_assembly","original_static_projected_faces",(("state",p),("body",leaf[0]),("front",leaf[1])),in_state)
        values={"faces":n,"models":len(leaf),"source_texel_uses":matches}
        self.emit(node,values,[ref for ref,_ in samples]+[ref for a in g for ref in a[3]["source_definitions"]],"INDEX_STATE_OPTION")

    @lru_cache(maxsize=1)
    def shelf_sample(self):
        d=defaultdict(list)
        for ref,r in self.e.rows((1224,)):
            d[subset(r,("wood","facing","powered","side_chain"))].append((ref,r))
        return d

    def json_group(self,sid,ptr):
        tokens=pointer_tokens(ptr)
        if len(tokens)<3 or not tokens[1].isdigit():
            return
        group=tokens[0]
        n=int(tokens[1])
        root=self.e.obj(sid)
        if not isinstance(root,dict) or group not in root or not isinstance(root[group],list) or n>=len(root[group]):
            return
        record=root[group][n]
        if not isinstance(record,dict):
            return
        field=tokens[2]
        proof=None
        canonical_field="/".join(tokens[2:])
        if sid in PNG_BATCH:
            p=self.pin(record,"png")
            if p:
                matches=self.frozen_png.get((p,canon_json(record.get("original_explicitUV"))),())
                candidates=[(ref,r) for ref,r in matches if ref[0]!=sid and canonical_field in r]
                if candidates and all(canon_json(t)==canon_json(record) for _,t in candidates):
                    val=get_json_value(record,tokens[2:])
                    scope="retained_uv_rectangle" if record.get("original_explicitUV") else "retained_full_png"
                    node=self.idx.node("png_rectangle" if record.get("original_explicitUV") else "texture",scope,
                        (("texture",p),),record.get("original_explicitUV"))
                    proof=(node,val,[q for q,_ in candidates],"INDEX_PNG_SCOPE")
        elif sid in (2144,2145,2146,2147,2148,2149,2150,2151) and group=="assets" and len(tokens)==4 and field.upper()=="PNG":
            p=self.pin(record,"png")
            png_field=tokens[3]
            name={"C_height":"height","C_width":"width","C_opaque":"opaque_pixels","C_transparent":"transparent_pixels",
                  "C_partial":"partial_alpha_pixels","C_unique_alpha":"unique_alpha_values","C_mode":"mode",
                  "C_RGBA_SHA256":"rgba_sha256","C_RGBA_sha256":"rgba_sha256"}.get(png_field)
            ledger=next((self.e.by_path[path] for path,h in root["ref_sha"].items() if path.endswith("/C_PNG_UNIQUE_ALL.csv")
                         and path in self.e.by_path and self.e.info[self.e.by_path[path]][1]==h),None)
            if p and ledger and name:
                peer=self.l.table(ledger,("png_path","png_sha")).get(p[2:])
                if peer:
                    node=self.idx.node("texture","native_png_census",(("texture",p),),())
                    proof=(node,peer[1][name],[peer[0]],"INDEX_PNG_SCOPE")
        elif sid==1998 and group=="D_choices" and field=="raw_apply":
            pin=self.pin(record,"state")
            model=self.idx.vanilla_asset(record.get("model_path"))
            no=pick(record,"rule_index","source_rule_index")
            alt=pick(record,"alternative_index","choice_index")
            if pin and model and no is not None and alt is not None:
                key=(*pin[2:],int(no),int(alt),model[2])
                original=self.l.state_options(pin[2:],int(no))
                refs=[]
                actual=[]
                if original and int(alt)<len(original[3]):
                    refs.append(original[0]);actual.append(original[3][int(alt)])
                for ref,raw in self.d_sources[key]:
                    refs.append(ref);actual.append(raw)
                if actual and all(a==actual[0] for a in actual) and mpath(actual[0]["model"])==model[2]:
                    value=get_json_value(root,tokens)
                    if json.loads(value)==actual[0]:
                        node=self.idx.node("state_alternative","original_static_apply",(("state",pin),("model",model)),(int(no),int(alt)))
                        proof=(node,value,refs,"INDEX_STATE_OPTION")
        elif sid in JSON_MODELS:
            p=self.pin(record,"leaf")
            if sid==2771 and group=="faces" or sid==2857 and group=="lit_applied_parent_face_instances":
                self.face(sid,record)
                for node,value,refs,contract in self.now.get(field,()):
                    v=get_json_value({field:value},tokens[2:])
                    proof=(node,v,refs,contract)
                    break
            elif p:
                g=self.x.geometry(p[2:])
                if not g:
                    return
                data,chain,provider,refs=g
                if sid==2825 and field=="own_face_evidence" and len(tokens)>=5:
                    x=record[field][int(tokens[3])]
                    hit=self.original_face(p,p,int(x["index"]),x["direction"])
                    if hit:
                        node,el,face,ref,_=hit
                        vals={"direction":x["direction"],"UV_key_present":"uv" in face,"original_uv":face.get("uv"),"cullface":face.get("cullface")}
                        if tokens[4] in vals:
                            value=get_json_value(vals,tokens[4:])
                            proof=(node,value,[ref],"INDEX_SOURCE_FACE")
                elif sid==2658 and field=="source_elements":
                    direct=self.x.original(p[2:])
                    if direct and "elements" in direct[1] and direct[1]["elements"]==record["source_elements"]:
                        proof=(self.idx.model(p),get_json_value(record,tokens[2:]),[direct[0]],"INDEX_MODEL_GEOMETRY")
                elif sid==2857 and provider and provider[0]==(record.get("parent_path"),record.get("parent_sha")):
                    key={"inherited_elements":"effective_element_applications","original_explicit_UV_faces":"effective_original_explicitUV_faces"}.get(field)
                    vals={"parent_path":provider[0][0]}
                    if key:vals[field]=data[key]
                    if field in vals:
                        proof=(self.idx.model(p),vals[field],refs["source_definitions"],"INDEX_MODEL_GEOMETRY")
        if proof:
            node,value,refs,contract=proof
            if value is not None and value!="":
                self.emit(node,{canonical_field:value},refs,contract)
        return canonical_field

    def native(self,sid,r):
        if sid!=149:
            return
        mid=r["model_key"]
        p=self.idx.mods.get(mid)
        q=self.idx.mods.get(r["geometry_source_key"])
        if not p or not q or p[:2]!=q[:2] or p[2:]!=(r["path"],r["source_hash"]):
            return
        d=self.x.i.mod
        all_rows=d.execute("select terminal_status,provider_key,element_instances,face_instances from geometry where model_key=?",(mid,)).fetchone()
        if not all_rows or all_rows[1]!=r["geometry_source_key"]:
            return
        v={"geometry_status":all_rows[0],"effective_elements":all_rows[2],"effective_faces":all_rows[3]}
        if r["minecraft"]=="1.21.1":
            values=d.execute("select angle,source_from,source_to,rotated_bbox from element where provider_key=?",(r["geometry_source_key"],)).fetchall()
            if len(values)==all_rows[2]:
                v["elements_nonvanilla_1_21_1_angle"]=sum(a not in (-45,-22.5,0,22.5,45) for a,*_ in values)
                v["elements_outside_vanilla_1_21_1_coord_limit"]=sum(
                    any(float(x)<-16 or float(x)>32 for x in (a+"|"+b).split("|")) for _,a,b,_ in values)
                def outside(vals):
                    return any(float(x)<0 or float(x)>16 for x in vals.split("|"))
                v.update(outside_raw=int(any(outside(a+"|"+b) for _,a,b,_ in values)),
                         outside_rotated=int(any(outside(box) for *_,box in values)))
        node=self.idx.node("model","native_mod_geometry",(("leaf",p),("provider",q)),(mid,r["minecraft"]))
        self.emit(node,v,[[192,mid,r["geometry_source_key"]],[147]],"INDEX_NATIVE_RECORD")

    def process_group(self,sid,loc,row):
        self.now=defaultdict(list)
        if sid in FACES:
            self.face(sid,row)
        if sid in MODEL_TABLES:
            self.model_table(sid,row)
        if sid in (1673,1844,1845):
            self.option(sid,row)
        if sid in (1239,1246):
            self.transitions(sid,row)
        if sid==1225:
            self.shelf(row)
        if sid==149:
            self.native(sid,row)
        return self.now

    def select(self,claims,value,is_json):
        matches=[]
        contradict=[]
        for node,expected,refs,contract in claims:
            agree=(value==expected) if is_json else canonical(value,expected)
            if agree:
                matches.append((node,expected,refs,contract))
            else:
                contradict.append((node,expected,refs,contract))
        if len({(p[0],p[3]) for p in matches})==1 and not contradict:
            return matches[0],None
        if contradict:
            return None,[{"subject":t[0],"value":t[1],"references":t[2][:5],"contract":t[3]} for t in contradict[:4]]
        return None,None


TABLE_MATCH=FACES|MODEL_TABLES|STATE_D|{1225,149}
JSON_MATCH=JSON_MODELS|PNG_BATCH|{1998,*range(2144,2152)}


def init_catalog(c,base):
    if not c.execute("select 1 from sqlite_schema where name='pending'").fetchone():
        c.execute("attach database ? as db",(base.resolve().as_uri()+"?mode=ro&immutable=1",))
        c.executescript("""create table pending as select source_id,section,locator,column_index,pointer,field,value,bulk11_status
          from db.org3bw_pending;
          create index pending_by_ledger on pending(source_id,section,locator);""")
        c.execute("detach database db")
    require(c.execute("select count(*) from pending").fetchone()==(PENDING,),"exact baseline pending count")


def read_holds(file):
    all_holds={}
    with gzip.open(file,"rt",encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            col=r["column_index"]
            k=int(r["source_id"]),r["section"],r["locator"],int(col) if col else None,None if col else r["pointer"]
            require(k not in all_holds,("duplicate address in prior hold ledger",k))
            all_holds[k]=(r["hold_reason"],r["review_details_json"],r["additional_evidence_needed"])
    require(len(all_holds)==PENDING,"prior reviewed address census")
    return all_holds


def scan(base,catalog,remaining):
    verify_base(base)
    e=SharedEvidence(base)
    t0=time.perf_counter()
    idx=SubjectIndex(e,catalog)
    c=idx.c
    init_catalog(c,base)
    c.executescript("""create table if not exists decisions(
       source_id integer,section text,locator text,column_index integer,pointer text,field text,value,bulk11_status,
       contract text,subject_key text,evidence text,hold text,details text,need text);
       create index if not exists decision_source on decisions(source_id,section,locator);
       create table if not exists review_error(source_id integer primary key,errors_json text not null);""")
    reasons=read_holds(remaining)
    rules=Integration(idx)
    ledger_groups=list(c.execute("select source_id,count(*) from pending group by 1 order by 2 desc,1"))
    for sid,n in ledger_groups:
        if c.execute("select 1 from checkpoint where rule='shared-original' and source_id=?",(sid,)).fetchone():
            continue
        path,h,stage,fmt=e.info[sid]
        if sid in TABLE_MATCH and fmt=="TABLE":
            fields,rows=e.table(sid)
        else:
            rows=None
        output=[]
        related=0
        errors=Counter()
        group=None
        current={}
        for r in c.execute("""
          select source_id,section,locator,column_index,pointer,field,value,bulk11_status from pending
          where source_id=? order by section,locator,column_index,pointer""",(sid,)):
            _,sec,loc,col,ptr,field,value,_=r
            reason,detailed,need=reasons[r[:5]]
            covered=False
            proof=None
            contrary=None
            if rows is not None and sec=="table":
                require(rows[loc][field]==value and fields[col]==field,("table value",sid,loc,col))
                if group!=loc:
                    try:
                        current=rules.process_group(sid,loc,rows[loc])
                    except (KeyError,TypeError,IndexError,ValueError,AttributeError,ArithmeticError) as ex:
                        errors[f"{type(ex).__name__}: {str(ex)[:120]}"]+=1
                        current={}
                    group=loc
                covered=bool(current)
                candidates=current.get(field,())
                for subject,*_ in candidates:
                    idx.target(subject,r[:5],field)
                if meaningful(value):
                    proof,contrary=rules.select(candidates,value,False)
            elif ptr and sid in JSON_MATCH and sec=="json":
                rules.now=defaultdict(list)
                try:
                    key=rules.json_group(sid,ptr)
                    candidates=rules.now.get(key,())
                    for subject,*_ in candidates:
                        idx.target(subject,r[:5],key)
                    if candidates:
                        covered=True
                        native=json.loads(value)
                        if native is not None and meaningful(native):
                            proof,contrary=rules.select(candidates,native,True)
                except (KeyError,TypeError,IndexError,ValueError,AttributeError,ArithmeticError) as ex:
                    errors[f"{type(ex).__name__}: {str(ex)[:120]}"]+=1
            related+=covered
            if proof:
                node,v,refs,contract=proof
                record=c.execute("select kind,version,namespace,scope,canonical_key from subject where id=?",(node,)).fetchone()
                output.append((*r,contract,encoded([*record[:4],json.loads(record[4]),field or ptr]),
                               encoded({"references":sorted({tuple(q) for q in refs},key=encoded)}),None,None,None))
            else:
                if contrary:
                    detailed=encoded({**json.loads(detailed),"indexed_disagreements":contrary})
                    reason="CONFLICTING_RETAINED_EVIDENCE"
                    need="Compare the recorded field and retained counterpart in the same declared version, subject, ordinal and measurement scope."
                output.append((*r,None,None,None,reason,detailed,need))
        require(len(output)==n,("address inventory",sid))
        with c:
            c.executemany("insert into decisions values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",output)
            c.execute("insert into checkpoint values(?,?,?,?)",("shared-original",sid,h,n))
            if errors:c.execute("insert or replace into review_error values(?,?)",(sid,encoded(errors)))
        accepted=sum(v[8] is not None for v in output)
        if accepted or errors:
            print(sid,stage,n,related,accepted,dict(list(errors.items())[:3]),flush=True)
    require(c.execute("select count(*) from decisions").fetchone()==(PENDING,),"complete coordinate review")
    print(c.execute("select count(contract) from decisions").fetchone(),flush=True)
    result=idx.audit()
    result["wall_seconds"]=round(time.perf_counter()-t0,3)
    result["source_io"]=dict(e.metrics)
    write_json(catalog.with_name("index_audit.json"),result)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("catalog",type=Path)
    p.add_argument("remaining",type=Path)
    a=p.parse_args()
    scan(a.base,a.catalog,a.remaining)

if __name__=="__main__":
    main()
