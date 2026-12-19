"""Corroborate the residual 3-B addresses using versioned source and ledger joins."""
import argparse
import csv
import gzip
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from checkpoint_3b_bulk15 import write_json
from organize_3b_bulk12 import Evidence, encoded, get_json_value, model_path, pointer_tokens, readonly, require, sha
from organize_3b_bulk15 import Crosswalks, UNKNOWN, first, matches, normal, pair, raw_scalar, subset, unique_index

BASE="19a8931793ac1c753523cc693ec0475317ec6510e068e7626bc0eb4c76cd3258"
PENDING=241949
TOTAL=3815547
BINDINGS=(1522,1534,1547,1560)
C_FACES=(1519,1529,1542,1555,1575)
G_PNG=(2075,2128,2224,2237,2249,2261)
SUMMARY_D={1658:(1656,1657),1674:(1672,1673),1707:(1705,1706),1738:(1736,1737),1769:(1767,1768)}
ROUNDS_F={
    1903:(1888,1889,1896,1897,1901),
    1929:(1914,1915,1922,1923,1927),
    1953:(1938,1939,1946,1947,1951),
    1977:(1962,1963,1970,1971,1975),
    2020:(1997,0,2013,2014,2018),
    2021:(1997,0,2013,2014,2018),
}
CONTRACTS={
    "C_TEXTURE_DECLARATION":"Exact retained C binding and leaf/provider/face source declaration, scoped by pinned model.",
    "D_ARCHIVED_SELECTION":"Syntactic state and model-option projections corroborated by source rule and complete archived selections.",
    "F_SOURCE_CROSSWALK":"Unique pinned model with matching retained geometry, assembly or texture ledger attributes.",
    "PNG_BINARY_CROSSWALK":"Identical pinned PNG and raster digest or explicit PNG binary audit record with matching archived evidence.",
    "G_PINNED_JSON_PROJECTION":"Field addressed through the exact pinned archived parent record and a corroborating ledger.",
    "MOD_VERSIONED_GEOMETRY":"Source path and Git blob paired with the declared mod version and an independently retained geometry record.",
    "STORED_UV_FACE_PROJECTION":"Pinned stored face, its native source definition and corroborating retained UV record.",
    "HISTORICAL_RULE_PROJECTION":"Retained state endpoints, effects or source blockstate alternatives corroborated within the archived scope.",
    "FRAME_MEASUREMENT_CROSSWALK":"Archived frame observation verified by a matching per-frame RGBA digest and source texture.",
    "PINNED_SCOPE_AGGREGATE":"Existing case count or aggregate reconciled with the complete archived population of the same exact scope.",
    "SOURCE_ROW_CHAIN":"Exact pinned field crossed to a newly verified row at the same native address scope.",
}


def git_blob(s):
    return hashlib.sha1(f"blob {len(s)}\0".encode()+s).hexdigest()


def mpath(ref):
    ref=ref.removeprefix("minecraft:").removeprefix("block/")
    return model_path(ref.removesuffix(".json"))


def png_path(ref):
    ref=ref.removeprefix("minecraft:").removeprefix("block/")
    return "1.21.11/assets/minecraft/textures/block/"+ref.removesuffix(".png")+".png"


def meaningful(v):
    return v not in (None,"",[]) and (not isinstance(v,str) or not UNKNOWN.search(v))


def canonical(raw,value):
    if isinstance(value,(list,dict)):
        try:
            return json.loads(raw)==value
        except (TypeError,ValueError):
            return False
    if isinstance(value,bool):
        return str(raw).lower()==str(value).lower()
    return str(raw)==str(value)


def one(rows):
    return rows[0] if len(rows)==1 else None


def exact_path(e,p,h):
    if p in e.by_path and e.info[e.by_path[p]][1]==h:
        return e.by_path[p]
    return None


def get_blob_pin(e,row,paths):
    for names in paths:
        p=tuple(row.get(k) for k in names)
        if e.pinned(*p):
            return p
    return None


class Ledgers:
    def __init__(self,e,work):
        self.e=e
        self.x=Crosswalks(e,work)
        self.tables={}
        self.refs=defaultdict(list)
        self.raw_states=defaultdict(list)
        self.raw_states.update((p,list(r)) for p,r in self.x.g_rows.items() if "/blockstates/" in p[0])
        for sid,group,fields in (
            (1595,"samples",("source_path","source_git_sha","raw_json")),
            (2103,"records",("path","sha","source_json")),
            (2675,"originals",("full_source_path","git_blob_sha","original")),
        ):
            for n,row in enumerate(e.obj(sid)[group]):
                p,h,o=(row[k] for k in fields)
                if e.pinned(p,h):
                    if isinstance(o,str):
                        if git_blob(o.encode())!=h:
                            continue
                        o=json.loads(o)
                    self.raw_states[p,h].append(([sid,group,n],o))
        for sid in e.select(lambda p,f:f=="JSON" and "/phase_1-2-G/" in p and "/source_batches/" in p):
            o=e.obj(sid)
            for n,r in enumerate(o.get("records",())):
                if r.get("type")=="BLOCKSTATE_JSON" and r.get("source_read") and not r.get("errors"):
                    p,h=subset(r,("path","expected_sha"))
                    if e.pinned(p,h) and h==r.get("returned_sha")==r.get("computed_git_sha"):
                        orig=r.get("original_json")
                        if isinstance(orig,dict):
                            self.raw_states[p,h].append(([sid,"records",n],orig))
        self.cbind=defaultdict(list)
        for ref,row in e.rows(BINDINGS):
            self.cbind[subset(row,("leaf_path","leaf_sha"))].append((ref,row))
        self.cface=defaultdict(list)
        for ref,row in e.rows(C_FACES):
            self.cface[subset(row,("leaf_path","leaf_sha"))].append((ref,row))
        self.mod_by_path=defaultdict(list)
        for mid,record in self.x.i.mod_models.items():
            self.mod_by_path[record[2],record[3]].append((mid,record))
        self.png_records=defaultdict(list)
        for rid in (1521,1532,1545,1558,1571,1581):
            for ref,r in e.rows((rid,)):
                p=first(r,"png_path","source_path")
                h=first(r,"png_sha","git_blob_sha")
                if p and h and e.pinned(p,h):
                    self.png_records[p,h].append((ref,r))
        for q,(p,h,_,fmt) in e.info.items():
            if fmt!="JSON" or "PNG_BINARY_BATCH_" not in p and not ("G_ENTRY2_ORIGINAL_SOURCE_" in p):
                continue
            for n,r in enumerate(e.obj(q).get("records",())):
                p=first(r,"source_path","path")
                h=first(r,"expected_git_blob_sha","expected_git_sha")
                computed=first(r,"git_blob_sha_computed","git_sha_computed")
                if p and p.endswith(".png") and h and h==computed and e.pinned(p,h):
                    audit=r.get("analysis",r)
                    if isinstance(audit,dict):
                        self.png_records[p,h].append(((q,"records",n),audit))
        for rid in G_PNG:
            for ref,r in e.rows((rid,)):
                p=first(r,"path","source_path")
                h=first(r,"git_blob_sha","expected_git_blob_sha")
                if p and h and e.pinned(p,h):
                    self.png_records[p,h].append((ref,r))
        self.d_old=defaultdict(list)
        for ref,r in e.rows((1596,1622)):
            p=first(r,"blockstate_path")
            h=first(r,"blockstate_sha")
            k=(p,h,r["rule_index"],r["choice_index"],r["model_path"])
            if e.pinned(p,h):
                self.d_old[k].append((ref,r))
        self.prior_edges={}

    def table(self,sid,cols):
        k=(sid,tuple(cols))
        if k not in self.tables:
            self.tables[k]=unique_index(self.e.rows((sid,)),lambda r:subset(r,cols))
        return self.tables[k]

    def model_peer(self,sid,pin):
        return self.table(sid,("model_path","model_sha")).get(pin) if sid else None

    @lru_cache(maxsize=1024)
    def state(self,pin):
        records=self.raw_states.get(pin,())
        if not records or len({encoded(r) for _,r in records})!=1:
            return None
        return records[0]

    def state_options(self,pin,rule_index):
        rec=self.state(pin)
        if rec is None:
            return None
        ref,original=rec
        if "multipart" in original and "variants" not in original:
            item=original["multipart"][rule_index]
            kind,cond,apply="multipart",item.get("when"),item["apply"]
        elif "variants" in original and "multipart" not in original:
            cond,apply=list(original["variants"].items())[rule_index]
            kind="variants"
        else:
            return None
        return ref,kind,cond,apply if isinstance(apply,list) else [apply]

    def c_texture(self,sid,row,add):
        if sid==1874:
            leaf=subset(row,("model_path","model_sha"))
            if not self.e.pinned(*leaf):
                return
            citation=exact_path(self.e,row["C_binding_path"],row["C_binding_file_sha"])
            hits=[(r,c) for r,c in self.cbind.get(leaf,()) if r[0]==citation and c["slot"]==row["slot"]]
            match=one(hits)
            if match and match[1]["defining_source_path"]==row["defining_model_source_path"]:
                ref,c=match
                add("C_TEXTURE_DECLARATION",[*leaf,row["slot"],row["C_binding_file_sha"]],
                    {f:c[f] for f in ("raw_value","resolved_texture","slot_chain","status")},[ref])
        elif sid in C_FACES:
            leaf=subset(row,("leaf_path","leaf_sha"))
            provider=subset(row,("geometry_path","geometry_sha"))
            if not (self.e.pinned(*leaf) and self.e.pinned(*provider)):
                return
            index=int(row["element_index"])
            direction=row["direction"]
            result=self.x.texture_binding(leaf,provider,direction,index)
            if result:
                chain,png,face,cites=result
                if face.get("texture","")==row["face_texture"] and png[0]==row["png_path"]:
                    resource="minecraft:"+png[0].split("/textures/",1)[1].removesuffix(".png")
                    add("C_TEXTURE_DECLARATION",[*leaf,*provider,index,direction,*png],
                        {"slot_chain":">".join(chain),"texture_status":"resolved","resolved_texture":resource},
                        [cites["B_effective_geometry"],*cites["source_definitions"]])
            elif row["face_texture"].startswith("#"):
                slot=row["face_texture"][1:]
                target=one([(ref,r) for ref,r in self.cbind.get(leaf,()) if r["slot"]==slot])
                original=self.x.original(provider)
                if target and original and original[1]["elements"][index]["faces"][direction]["texture"]==row["face_texture"]:
                    ref,c=target
                    vals={f:c[f] for f in ("slot_chain","resolved_texture")}
                    vals["texture_status"]=c["status"]
                    add("C_TEXTURE_DECLARATION",[*leaf,*provider,index,direction,slot],vals,[ref,original[0]])
        elif sid in (1543,1556,1579,2126,2536):
            leaf=pair(self.e,row)
            if not leaf:
                return
            g=self.x.geometry(leaf)
            if not g or not g[2]:
                return
            val,chain,provider,cites=g
            if sid in (1543,1556,1579) and subset(row,("geometry_path","geometry_sha"))==provider[0]:
                add("C_TEXTURE_DECLARATION",[*leaf,*provider[0]],{"face_count":val["effective_face_applications"]},
                    [cites["B_effective_geometry"],*cites["source_definitions"]])
            elif sid==2536 and subset(row,("geometry_source_path","geometry_source_sha"))==provider[0]:
                n=int(row["element_index"]); d=row["face_side"]
                hit=self.x.texture_binding(leaf,provider[0],d,n)
                if hit:
                    _,png,face,_=hit
                    r="minecraft:"+png[0].split("/textures/",1)[1].removesuffix(".png")
                    if face["texture"]==row["original_texture_ref"]:
                        add("C_TEXTURE_DECLARATION",[*leaf,*provider[0],n,d,*png],
                            {"parent_or_self":"inherited_source_geometry" if provider[0]!=leaf else "direct_source_geometry",
                             "resolved_texture_source_ref":r},[cites["B_effective_geometry"],*cites["source_definitions"]])

    @lru_cache(maxsize=8)
    def selected_d(self,sid):
        jl,table=SUMMARY_D[sid]
        linked=defaultdict(list)
        for ref,r in self.e.rows((table,)):
            pin=(r["blockstate_path"],first(r,"blockstate_sha","blockstate_git_sha"))
            linked[pin].append((ref,r))
        states=defaultdict(list)
        for loc,r in self.e.jsonl(jl).items():
            pin=subset(r,("blockstate_path","blockstate_sha"))
            states[pin].append(((jl,loc),r))
        return linked,states

    def selection(self,sid,r,add):
        if sid in SUMMARY_D:
            pin=subset(r,("path","git_blob_sha"))
            if not self.e.pinned(*pin):
                return
            lines,groups=self.selected_d(sid)
            state=groups[pin]
            if not state:
                return
            projections=Counter((s["state_id"],str(op["rule_index"]),str(op["alternative_index"]),op["model_path"])
                                for _,s in state for op in s["model_options"])
            pairs=Counter(subset(s,("state_id","rule_index","alternative_index","model_path")) for _,s in lines[pin])
            if pairs!=projections or any(count!=1 for count in pairs.values()):
                return
            choices={key[1:] for key in pairs}
            if len({s["state_id"] for _,s in state})!=len(state):
                return
            # Archived syntactic-domain census includes unmatched states when present.
            output={"rule_choice_rows":len(choices),"syntactic_candidates":len(state),
                    "syntactic_cases_matched":sum(bool(s["model_options"]) for _,s in state),
                    "model_option_applications":len(pairs)}
            add("PINNED_SCOPE_AGGREGATE",list(pin),output,[[i] for i in SUMMARY_D[sid]])
        elif sid in (1597,1622,1673,1845,2121):
            if sid==1845:
                self.f_option(r,add)
            elif sid==1597:
                self.d1_assembly(r,add)
            else:
                self.option(sid,r,add)

    def option(self,sid,r,add):
        path=r["blockstate_path"]
        pin=self.x.pin(path)
        model=r["model_path"]
        m=self.x.pin(model)
        if not pin or not m:
            return
        h=first(r,"blockstate_sha","blockstate_git_sha")
        mh=first(r,"model_git_sha","model_git_sha_from_prior_D_C")
        if (h and h!=pin[1]) or (mh and mh!=m[1]):
            return
        idx=int(r["rule_index"])
        n=first(r,"choice_index","alternative_index")
        if sid==2121:
            n=None
        options=self.state_options(pin,idx)
        if options:
            ref,kind,cond,opts=options
            matches_=[(a,op) for a,op in enumerate(opts) if mpath(op["model"])==m[0] and (n is None or int(n)==a)]
            if first(r,"original_apply_json","original_apply"):
                matches_=[(a,op) for a,op in matches_ if json.loads(first(r,"original_apply_json","original_apply"))==op]
            hit=one(matches_)
            if hit:
                no,a=hit
                add("D_ARCHIVED_SELECTION",[*pin,idx,no,*m],
                    {"alternative_count":len(opts),"original_apply_json":a,"original_apply":a,"structure":kind,
                     "uvlock_key_present":"uvlock" in a},[ref])
        if sid==2121:
            old=[]
            for n in range(30):
                old.extend(self.d_old.get((*pin,str(idx),str(n),model),()))
            ok=one([(ref,t) for ref,t in old if json.loads(t["original_apply"])==json.loads(r["original_apply_json"]) and 
                    (encoded(t["variant_key"]) if r["rule_kind"]=="variants" else encoded(json.loads(t["multipart_when"] or "null")))==r["condition_json"]])
            if ok:
                ref,t=ok
                add("D_ARCHIVED_SELECTION",[*pin,idx,t["choice_index"],*m],
                    {"uvlock_key_present":t["uvlock_explicit"],"original_apply_json":json.loads(t["original_apply"])},[ref])

    @lru_cache(maxsize=1)
    def d1links(self):
        out=defaultdict(list)
        for ref,r in self.e.rows((1598,)):
            out[(*subset(r,("blockstate_source_path","blockstate_source_sha")),r["state_id"])].append((ref,r))
        return out

    def d1_assembly(self,r,add):
        pin=subset(r,("blockstate_path","blockstate_sha"))
        if not self.e.pinned(*pin):
            return
        links=self.d1links().get((*pin,r["state_id"]),())
        rules=r["matched_rules"].split("|")
        actual=json.loads(r["model_options_json"])
        look={(a.get("rule_index"),a.get("choice_index"),a.get("model_ref")) for a in actual}
        expected={(int(v["source_rule_index"]),int(v["alternative_index"]),v["model_ref"]) for _,v in links}
        original=self.state(pin)
        if links and len(expected)==len(links)==len(actual)==len(look) and look==expected and {str(v[0]) for v in expected}==set(rules):
            values={"model_option_count":len(expected)}
            if original and len(set(original[1])&{"variants","multipart"})==1:
                values["structure"]=next(iter(set(original[1])&{"variants","multipart"}))
                verified=[]
                for a in actual:
                    opts=self.state_options(pin,a["rule_index"])[3]
                    op=opts[a["choice_index"]]
                    acceptable=op.get("model")==a["model_ref"]
                    for f in ("x","y","uvlock","weight"):
                        if f+"_explicit" in a:
                            acceptable=acceptable and a[f+"_explicit"]==(f in op)
                        if f in a:
                            acceptable=acceptable and a[f]==op.get(f)
                    if acceptable:
                        verified.append(a)
                if verified==actual:
                    values["model_options_json"]=actual
            refs=[ref for ref,_ in links]
            if original:
                refs.append(original[0])
            add("D_ARCHIVED_SELECTION",[*pin,r["state_id"]],values,refs)

    def f_option(self,r,add):
        m=subset(r,("model_path","model_git_sha"))
        s=subset(r,("blockstate_path","blockstate_source_sha"))
        if not self.e.pinned(*m) or not self.e.pinned(*s):
            return
        ledger=exact_path(self.e,r["D_link_path"],r["D_link_blob_sha"])
        if ledger is None:
            return
        i,alt=r["rule_index"],r["alternative_index"]
        rec=self.state_options(s,int(i))
        if not rec:
            return
        ref,kind,condition,records=rec
        a=records[int(alt)]
        if mpath(a["model"])!=m[0]:
            return
        links=self.table(ledger,("state_id","model_path","alternative_index","model_git_sha"))
        hit=links.get((r["state_id"],m[0],alt,m[1]))
        if not hit or first(hit[1],"source_rule_index","rule_index")!=i:
            return
        values={f+"_explicit":f in a for f in ("x","y","uvlock","weight")}
        values.update({f+"_value":a[f] for f in ("x","y","uvlock","weight") if f in a})
        add("D_ARCHIVED_SELECTION",[*m,*s,kind,i,alt,r["state_id"]],values,[ref,hit[0]])

    @lru_cache(maxsize=16)
    def f_choices(self,sid):
        by=defaultdict(list)
        for ref,r in self.e.rows((sid,)):
            pin=subset(r,("model_path","model_sha"))
            if self.e.pinned(*pin) and self.e.pinned(*subset(r,("blockstate_path","blockstate_sha"))):
                by[pin].append((ref,r))
        return by

    def f_style(self,sid,r,add):
        pin=pair(self.e,r)
        if not pin:
            return
        if sid in ROUNDS_F:
            assembly,options,geometry,status,texture=ROUNDS_F[sid]
            for peer,fmap,rule in (
                (assembly,{"D_original_rule_choices":"D_original_rule_choices"},"F_SOURCE_CROSSWALK"),
                (geometry,{"axis_thickness_json":"axis_thickness_json","C_prior_face_rows":"face_count"},"F_SOURCE_CROSSWALK"),
                (texture,{"F_visual_vs_geometry":"detail_vs_geometry","F_visual_source_note":"F_observed_first_PNG_note",
                          "C_prior_face_rows":"C_prior_face_rows","C_prior_binding_rows":"C_prior_binding_rows",
                          "F_PNG_first_frame_observed":"F_first_frame_direct_visual_observed"},"F_SOURCE_CROSSWALK"),
            ):
                a=self.model_peer(peer,pin)
                if a and (peer!=geometry or subset(a[1],("geometry_provider_path","geometry_provider_sha"))==
                          subset(r,("geometry_provider_path","geometry_provider_sha"))):
                    add(rule,[*pin,self.e.info[peer][1]],{f:a[1][k] for f,k in fmap.items() if k in a[1]},[a[0]])
            if options:
                opts=self.f_choices(options).get(pin,())
                if opts and len({subset(t,("blockstate_path","rule_index","alternative_index")) for _,t in opts})==len(opts):
                    paths=sorted({t["blockstate_path"] for _,t in opts})
                    actual=json.loads(r.get("D_blockstate_paths_json") or "[]")
                    if sorted(actual)==paths and r.get("D_direct_selected")=="YES":
                        add("PINNED_SCOPE_AGGREGATE",[*pin,paths],{"D_original_rule_choices":len(opts)},[p for p,_ in opts])
        if sid in (1876,1901,1927,1951,1975,2018):
            rows=self.cface.get(pin,())
            bindings=self.cbind.get(pin,())
            scope=self.table(1572,("source_path","git_blob_sha")).get(pin)
            if scope and len(rows)==int(scope[1]["C_applied_faces"]):
                bound=[(ref,t) for ref,t in rows if t["png_path"] and self.x.pin(t["png_path"])]
                actual={r["png_path"] for _,r in bound}
                vals={"C_prior_face_rows":len(rows)}
                if len(bindings)==int(scope[1]["C_binding_rows"]):
                    vals.update(C_prior_binding_rows=len(bindings),C_prior_slot_rows_joined=len(bindings))
                    b_names=[b for _,b in bindings if b["status"]=="resolved" and b["resolved_texture"]]
                    matched=sum(png_path(b["resolved_texture"]) in actual for b in b_names)
                    vals.update(C_prior_resolved_texture_refs=len(b_names),C_prior_face_png_ledger_hits=matched,
                                C_prior_png_not_in_face_ledger_refs=len(b_names)-matched,C_prior_face_png_unique=len(actual))
                candidate=first(r,"F_original_PNG_paths_sha_json","F_original_PNG_paths_json","F_direct_source_PNG_paths")
                if candidate:
                    children=json.loads(candidate)
                    expected={i["path"] if isinstance(i,dict) else i[0] if isinstance(i,list) else i for i in children}
                    if expected==actual and all(self.x.pin(p) for p in expected):
                        vals["F_PNG_unique_count"]=len(expected)
                add("F_SOURCE_CROSSWALK",[*pin,scope[1]["C_assignment"]],vals,[scope[0],*[ref for ref,_ in rows],*[ref for ref,_ in bindings]])
        if sid in (1843,1878):
            ar=self.model_peer(1843,pin)
            st=self.table(1878,("source_path","git_blob_sha")).get(pin)
            options=self.f_choices(1844).get(pin,())
            distinct={(r["blockstate_path"],r["rule_index"],r["alternative_index"]) for _,r in options}
            if options and len(options)==len(distinct):
                vals={"F_D_original_rule_choices":len(options),"D_original_rule_choice_count_F":len(options)}
                vals.update({f"F_D_original_{f}_explicit_choices":sum(t[f+"_key_present"].lower()=="true" for _,t in options)
                             for f in ("x","y","uvlock","weight")})
                add("PINNED_SCOPE_AGGREGATE",[*pin,"F_ENTRY1_RULE_OPTIONS"],vals,[ref for ref,_ in options])
            if ar and ar[1]["D_direct_selected"]=="YES":
                cite=json.loads(ar[1]["D_prior_entry_files"] or "[]")
                links=[]
                for p in cite:
                    ds=self.e.by_path.get(p)
                    if ds is not None:
                        links.extend((ref,t) for ref,t in self.e.rows((ds,)) if t.get("model_path")==pin[0] and
                                     first(t,"model_git_sha","model_sha")==pin[1])
                if links and len({t["state_id"] for _,t in links}) and all(
                    self.e.pinned(first(t,"blockstate_path","blockstate_source_path"),first(t,"blockstate_sha","blockstate_source_sha","blockstate_git_sha"))
                    for _,t in links):
                    distinct=len({t["state_id"] for _,t in links})
                    paths={first(t,"blockstate_path","blockstate_source_path") for _,t in links}
                    if paths==set(json.loads(ar[1]["D_blockstate_paths"])):
                        add("F_SOURCE_CROSSWALK",[*pin,sorted(paths)],{
                            "D_state_model_rows":len(links),"D_distinct_syntactic_states":distinct,"D_distinct_blockstate_paths":len(paths),
                            "D_state_model_links_F":len(links),"D_unique_syntactic_state_ids_F":distinct,"D_unique_blockstate_paths_F":len(paths),
                        },[ar[0],*[ref for ref,_ in links]])
            if st and sid==1878:
                texture=self.model_peer(1876,pin)
                geometry=self.table(1858,("source_path","git_blob_sha")).get(pin)
                if texture:
                    t=texture[1]
                    if t["F_direct_source_PNG_paths"]==r["F_direct_source_PNG_paths"]:
                        add("F_SOURCE_CROSSWALK",[*pin,"F_ENTRY1_TEXTURE"],{
                            "C_texture_slot_links_F":t["C_prior_slot_rows_joined"],"C_unique_face_png_paths_F":t["C_prior_face_png_unique"],
                            "F_direct_source_PNG_count":t["F_direct_source_PNG_count"]},[texture[0]])
                if geometry:
                    g=geometry[1]
                    axes=json.loads(g["axis_dim_per_element"] or "[]")
                    if axes:
                        values=[x for dim in axes for x in dim]
                        add("F_SOURCE_CROSSWALK",[*pin,"F_ENTRY1_AXES"],
                            {"element_axis_min_thickness":min(values),"element_axis_max_thickness":max(values)},[geometry[0]])

    def png(self,sid,r,add):
        if sid==2059:
            png=subset(r,("png","png_git_sha"))
            leaf=subset(r,("child","child_git_sha"))
            if not self.e.pinned(*png) or not self.e.pinned(*leaf):
                return
            g=self.x.geometry(leaf)
            if g and g[2] and g[2][0][0]==r["geometry_provider"]:
                val,_,provider,refs=g
                add("C_TEXTURE_DECLARATION",[*leaf,*provider[0],*png],{"faces":val["effective_face_applications"]},
                    [refs["B_effective_geometry"],*refs["source_definitions"]])
            for ref,t in self.png_records[png]:
                if t.get("rgba_sha256")==r["rgba_sha256"]:
                    add("PNG_BINARY_CROSSWALK",list(png),{f:t[f] for f in ("width","height") if f in t},[ref])
            return
        pin=get_blob_pin(self.e,r,(("path","git_blob_sha"),("source_path","expected_git_blob_sha"),
                                     ("source_path","source_git_sha_expected"),("png_path","png_sha"),("png_path","git_blob_sha")))
        if not pin or not pin[0].endswith(".png"):
            return
        digest=first(r,"rgba_sha256","RGBA_sha256","PNG_RGBA_sha256")
        if not digest:
            return
        mapping={"PNG_original_bytes":"bytes","PNG_original_mode":"mode"}
        for ref,t in self.png_records[pin]:
            if ref[0]==sid or first(t,"rgba_sha256","RGBA_sha256")!=digest:
                continue
            fields={f:t[f] for f in ("bytes","mode","opaque_pixels","transparent_pixels","partial_alpha_pixels",
                      "unique_alpha_values","width","height","rgba_sha256") if f in t}
            fields.update({a:t[b] for a,b in mapping.items() if b in t})
            if "width" in t and "height" in t:
                fields["PNG_dimension"]=f'{t["width"]}x{t["height"]}'
            if all(k in t for k in ("opaque_pixels","transparent_pixels","partial_alpha_pixels")):
                fields["PNG_alpha_pixels"]="|".join(str(t[k]) for k in ("opaque_pixels","transparent_pixels","partial_alpha_pixels"))
            if ref[0]==1571 and matches(raw_scalar(t["rgba_sha256"]),digest):
                fields["C_RGBA_match"]="PASS"
                fields["C_dimensions_mode_alpha_match"]="PASS" if all(
                  raw_scalar(t[k])==r.get(k) for k in ("width","height","mode","opaque_pixels","transparent_pixels","partial_alpha_pixels")) else None
                fields["mcmeta_animation_static"]="NO" if not t["mcmeta_sha"] and not r.get("mcmeta_sha") else None
            add("PNG_BINARY_CROSSWALK",[*pin,digest],fields,[ref])

    @lru_cache(maxsize=4)
    def historical_face(self,sid):
        return self.table(sid,("historical_original_csv_line","historical_file_git_SHA"))

    def archival_uv(self,sid,loc,r,add):
        if sid==2359:
            p=(mpath(r["model"]),r["source_sha"])
            line=str(int(loc)+1)
            a=self.historical_face(2830).get((line,self.e.info[2359][1]))
            if not a or not self.e.pinned(*p):
                return
            ref,m=a
            if subset(m,("source_model_leaf_path","source_model_leaf_git_sha"))!=p or subset(m,("original_element_index","face_direction"))!=subset(r,("element_index","face_dir")) or m["original_source_JSON_sha_and_face_verified"]!="true":
                return
            original=self.x.original(p)
            if original:
                el=original[1]["elements"][int(r["element_index"])]
                face=el["faces"][r["face_dir"]]
                xy=json.loads(m["geometric_candidate_uv_not_authenticated"])
                if xy!=json.loads(r["derived_geometric_uv"]):
                    return
                fields={"element_from":el["from"],"element_to":el["to"],"texture_slot":face["texture"],
                        "source_explicit_uv_present":"uv" in face,"source_uv_rotation":face.get("rotation",0),
                        "cullface":face.get("cullface"),"resolved_texture":m["resolved_texture_path"],
                        "uv_area_texels":abs((xy[2]-xy[0])*(xy[3]-xy[1]))}
                add("STORED_UV_FACE_PROJECTION",[*p,r["element_index"],r["face_dir"],line],fields,[ref,original[0]])
        if sid==757:
            key=subset(r,("blockstate","variant_key","model","parent_template","element_index","local_face","texture_id"))
            m=self.x.tex03_state.get(key)
            if not m:
                return
            ref,t=m
            pp=(mpath(r["parent_template"]),r["user_template_git_blob_sha1"])
            leaf=(mpath(r["model"]),t["model_blob_sha1"])
            state=("1.21.11/assets/minecraft/blockstates/"+r["blockstate"]+".json",t["blockstate_blob_sha1"])
            if not all(self.e.pinned(*p) for p in (pp,leaf,state)) or pp[1]!=t["template_blob_sha1"]:
                return
            original=self.x.original(pp)
            if original and r["state_x_deg"]=="0" and r["state_y_deg"]==t["transform_y_deg"]:
                el=original[1]["elements"][int(r["element_index"])]
                direct=el["faces"][r["local_face"]]
                if any(raw_scalar(el[name][a])!=r[f"{name}_{axis}"] for a,axis in enumerate("xyz") for name in ("from","to")):
                    return
                y=int(r["state_y_deg"])
                values={"uv_source":"explicit" if "uv" in direct else "inferred_full_cube" if el["from"]==[0,0,0] and el["to"]==[16,16,16] else None}
                if not el.get("rotation") and y in (0,90,180,270):
                    vectors=[]
                    for x in (el["from"][0],el["to"][0]):
                        for z in (el["from"][2],el["to"][2]):
                            vectors.append({0:(x,z),90:(16-z,x),180:(16-x,16-z),270:(z,16-x)}[y])
                    for col,axis in enumerate(("x","z")):
                        values[f"rotated_{axis}_min"]=min(a[col] for a in vectors)
                        values[f"rotated_{axis}_max"]=max(a[col] for a in vectors)
                add("STORED_UV_FACE_PROJECTION",[*state,*leaf,*pp,*key],values,[ref,original[0]])

    def mod_geometry(self,sid,r,add):
        if sid not in (231,235,258,322,323,324,325,149):
            return
        pin=(first(r,"path","source_path"),first(r,"sha","source_git_sha","source_hash"))
        hit=one(self.mod_by_path[pin])
        if not hit:
            return
        mid,body=hit
        source=body[0]
        if source not in self.x.i.mod_pins:
            return
        commit=self.x.i.mod_pins[source]
        if r.get("source_commit") and r["source_commit"]!=commit:
            return
        if r.get("mod") in ("Handcrafted","Another Furniture") and source!={"Handcrafted":"HC","Another Furniture":"AF"}[r["mod"]]:
            return
        if sid in (322,323,324,325):
            for q in (322,323,324,325):
                if q==sid or self.e.info[q][3]!="TABLE":
                    continue
                fields=("source_path","sha","source_commit")
                p=self.table(q,fields).get((*pin,commit))
                if p and r["template"]==p[1].get("template"):
                    permitted=set(r)&set(p[1])-{"template","source_path","sha","source_commit"}
                    add("MOD_VERSIONED_GEOMETRY",[source,commit,mid,*pin],{k:p[1][k] for k in permitted},[p[0],[192,mid]])
        if sid in (231,235,258,322,149):
            elems=[v for (m,_),v in self.x.mod_elements.items() if m==mid]
            faces=[v for (m,_),g in self.x.mod_faces.items() if m==mid for v in g]
            geom=self.x.mod_geometry.get(mid)
            if elems and (not geom or geom[0]!=mid or geom[1:]!=(len(elems),len(faces))):
                return
            vals={}
            if sid in (231,235,258,322):
                n=len(elems); f=len(faces)
                dims=[tuple(float(y)-float(x) for x,y in zip(a[0].split("|"),a[1].split("|"),strict=True)) for a in elems]
                lo=[min(float(x[k]) for e in elems for x in (e[0].split("|"),e[1].split("|"))) for k in range(3)] if elems else []
                hi=[max(float(x[k]) for e in elems for x in (e[0].split("|"),e[1].split("|"))) for k in range(3)] if elems else []
                zero=sum(0 in d for d in dims)
                native=self.x.i.mod.execute("select count(*) from element where provider_key=? and axis<>''",(mid,)).fetchone()[0]
                vals.update(dict(elements=n,els=n,faces=f,declared_faces=f,possible_face_slots=n*6,undeclared_face_slots=n*6-f,
                                 flat=zero,flat_elements=zero,has_flat=int(zero>0),has_rotated=int(native>0),rot=native,
                                 rotated=native,rotated_elements=native,zero_thickness_elements=zero))
                if elems:
                    out=[int(lo[k]<0 or hi[k]>16) for k in range(3)]
                    vals["bbox_outside_0_16"]=int(any(out))
                    vals["bbox_outside_axes"]=sum(out)
                    vals["face_declaration_rate"]=f"{f/(n*6):.6f}".rstrip("0").rstrip(".")
                    bounds=";".join(f"{a:g}:{b:g}" for a,b in zip(lo,hi,strict=True))
                    vals["bbox"]=bounds
                if sid==322:
                    uv_rows=self.x.i.mod.execute("select uv,uv_declared,uv_rotation,cullface,direction,slot from face where provider_key=?",(mid,)).fetchall()
                    vals.update(missing_uv_faces=sum(not d for _,d,*_ in uv_rows),rotated_face_uv=sum(rot!=0 for _,d,rot,*_ in uv_rows),
                                declared_cullfaces=sum(bool(c) for _,_,_,c,*_ in uv_rows),
                                face_directions=len({d for _,_,_,_,d,_ in uv_rows}),unique_face_texture_refs=len({t for *_,t in uv_rows}))
            add("MOD_VERSIONED_GEOMETRY",[source,commit,mid,*pin],vals,[[192,mid]])

    @lru_cache(maxsize=1)
    def uv_face_groups(self):
        by=defaultdict(list)
        for ref,r in self.e.rows((983,)):
            m=(mpath(r["model_id"]),r["model_git_blob_sha1"])
            if self.e.pinned(*m):
                by[m].append((ref,r))
        return by

    def uv_scope(self,sid,loc,r,add):
        if sid==1003:
            p=("1.21.11/assets/minecraft/blockstates/"+r["block_id"]+".json",r["source_blockstate_git_sha1"])
            if not self.e.pinned(*p):
                return
            names=r["selected_model_ids"].split("|")
            if r["selected_models"]!=str(len(names)):
                return
            refs=[]
            fields={}
            if r["row_kind"]=="multipart" and r["block_id"]=="chiseled_bookshelf":
                sel=dict(v.split("=",1) for v in r["state_key"].split(";"))
                peer=self.x.shelf.get((sel["facing"],sel["mask"]))
                if not peer or peer[1]["occupancy_mask_binary"]!=sel["slots"]:
                    return
                ref,raw=peer
                expect=[v.removeprefix("minecraft:block/") for v in (raw["base_model"],*raw["slot_model_names"])]
                if expect!=names:
                    return
                refs.append(ref)
                fields["base_uvlock"]=raw["base_uvlock_declared"]
            elif r["row_kind"]=="variant":
                st=self.state(p)
                if not st or r["state_key"] not in st[1].get("variants",{}):
                    # The complete D rule ledgers are a second pinned representation.
                    matches_=[(ref,old) for key,items in self.d_old.items() if key[:2]==p for ref,old in items
                              if old["variant_key"]==r["state_key"]]
                    if len(matches_)!=1:
                        return
                    ref,one_rule=matches_[0]
                    a=json.loads(one_rule["original_apply"])
                else:
                    ref=st[0]
                    a=st[1]["variants"][r["state_key"]]
                if not isinstance(a,dict) or [a["model"].removeprefix("minecraft:block/")]!=names or any(
                    raw_scalar(a.get(x,0))!=r[f"model_{x}_degrees"] for x in ("x","y")):
                    return
                fields["base_uvlock"]=a.get("uvlock","unspecified")
                refs.append(ref)
            else:
                return
            counts=Counter()
            areas=Counter()
            total=0
            area=0
            for name in names:
                pin=self.x.pin(mpath(name))
                faces=self.uv_face_groups().get(pin,())
                archived=self.table(984,("source_path","source_git_blob_sha1")).get(pin)
                if not faces or not archived:
                    return
                before=sum(int(a["uv_texel_area_uses"]) for _,a in faces)
                if (len(faces),before)!=(int(archived[1]["effective_face_count"]),int(archived[1]["model_face_texel_area_uses"])):
                    return
                refs.append(archived[0]);refs.extend(ref for ref,_ in faces)
                total+=len(faces);area+=before
                for _,a in faces:
                    if a["is_1_1_08_target_texture"]=="true":
                        name=a["resolved_texture_source_path"].split("/")[-1].removesuffix(".png")
                        counts[name]+=1
                        areas[name]+=int(a["uv_texel_area_uses"])
            fields.update(all_model_face_instances=total,target_face_instances=sum(counts.values()),
                          other_face_instances=total-sum(counts.values()),all_UV_area_uses=area,
                          target_UV_area_uses=sum(areas.values()),other_UV_area_uses=area-sum(areas.values()))
            for field,actual in (("fixed21_target_face_counts",counts),("fixed21_target_UV_areas",areas)):
                if r[field] and dict((k,int(v)) for k,v in (i.split(":") for i in r[field].split("|")))==dict(actual):
                    fields[field]=r[field]
            add("PINNED_SCOPE_AGGREGATE",[*p,r["state_key"],names],fields,refs)
        elif sid==983:
            pin=(mpath(r["model_id"]),r["model_git_blob_sha1"])
            g=self.x.geometry(pin)
            if not g or not g[2] or Path(g[2][0][0]).name!=r["geometry_declared_in"]:
                return
            vals,chain,provider,refs=g
            axis=r["source_face"]
            hits=[(i,el) for i,el in enumerate(provider[2]["elements"]) if axis in el["faces"] and
                  "|".join(map(str,el["from"]))==r["geometry_from_xyz"] and "|".join(map(str,el["to"]))==r["geometry_to_xyz"]]
            matching=one(hits)
            if matching:
                i,el=matching
                tex=self.x.texture_binding(pin,provider[0],axis,i)
                face=el["faces"][axis]
                fields={"geometry_from_xyz":"|".join(map(str,el["from"])),"geometry_to_xyz":"|".join(map(str,el["to"])),
                        "source_face_texture_slot":face["texture"],"uv_from_source_explicit":"uv" in face,
                        "cullface_declared":face.get("cullface")}
                if tex:
                    fields["resolved_texture_source_path"]="minecraft:"+tex[1][0].split("/textures/")[1].removesuffix(".png")
                if "uv" in face:
                    u=face["uv"]
                    fields["uv_rect_xyxy"]="|".join(map(str,u))
                    fields["uv_texel_area_uses"]=abs((u[2]-u[0])*(u[3]-u[1]))
                add("STORED_UV_FACE_PROJECTION",[*pin,*provider[0],i,axis],fields,
                    [refs["B_effective_geometry"],*refs["source_definitions"]])

    @lru_cache(maxsize=2)
    def endpoint(self,sid):
        cols=("family","wood","changed_property","from_value","to_value","facing","half","hinge","from_models","to_models")
        return self.table(sid,cols)

    def transition(self,sid,r,add):
        peer=1246 if sid==1239 else 1239
        cols=("family","wood","changed_property","from_value","to_value","facing","half","hinge","from_models","to_models")
        hit=self.endpoint(peer).get(subset(r,cols))
        if not hit:
            return
        ref,t=hit
        path="1.21.11/assets/minecraft/blockstates/"+r["wood"]+"_"+r["family"]+".json"
        p=self.x.pin(path)
        if not p or first(r,"source_blockstate_sha") not in (None,p[1]) or first(t,"source_blockstate_sha") not in (None,p[1]):
            return
        old,new=[[x.split("|") for x in r[field].split(";")] for field in ("from_models","to_models")]
        if not all(len(x)==5 for x in (*old,*new)):
            return
        pins=[[self.x.pin(mpath(a[0])) for a in group] for group in (old,new)]
        if any(not model for group in pins for model in group):
            return
        # Retain the source-only endpoint interpretation. Require both ledgers to agree on shared address qualifiers.
        if r.get("side_chain")!=t.get("side_chain"):
            return
        fields={}
        if sid==1239:
            fields["side_chain"]=t["side_chain"]
            if len(old)==len(new):
                fields["source_model_count"]=len(old)
            for n,axis in enumerate("xyz",1):
                fields[f"source_static_{axis}_rotation_changed"]=t[f"{axis}_rotation_changed"]
                if fields[f"source_static_{axis}_rotation_changed"]!=str([g[n] for g in old]!=[g[n] for g in new]).lower():
                    fields.pop(f"source_static_{axis}_rotation_changed")
            definitions=[[],[]]
            more=[]
            for g,binds in enumerate(pins):
                for pin in binds:
                    geom=self.x.geometry(pin)
                    if not geom or not geom[2]:
                        return
                    elements=geom[2][2]["elements"]
                    definitions[g].append([{"from":e["from"],"to":e["to"],"rotation":e.get("rotation")} for e in elements])
                    more.extend([geom[3]["B_effective_geometry"],*geom[3]["source_definitions"]])
            for i,name in enumerate(("from_model_element_bounds","to_model_element_bounds")):
                if len(definitions[i])==1:
                    fields[name]=definitions[i][0]
            if len(old)==len(new)==1:
                fields["source_geometry_element_bounds_changed"]=definitions[0]!=definitions[1]
        else:
            more=[]
            fields={"model_changed":[a[0] for a in old]!=[a[0] for a in new],
                    "model_count_changed":len(old)!=len(new),"source_model_selection_different":old!=new,
                    "side_chain":t["side_chain"]}
            fields.update({f"{axis}_rotation_changed":t[f"source_static_{axis}_rotation_changed"] for axis in "xyz"})
        add("HISTORICAL_RULE_PROJECTION",[*p,*subset(r,cols[2:]),pins],fields,[ref,*more])

    def nested(self,sid,tok,root):
        if sid in range(2144,2152) and len(tok)>=4 and tok[0]=="assets":
            n=int(tok[1]); asset=root["assets"][n]
            pin=subset(asset,("path","sha"))
            if not self.e.pinned(*pin):
                return None
            field=tok[3]
            mode=tok[2]
            allowed={**{"F_element_count":"element_count","F_face_count":"face_count","F_UV_explicit":"UV_explicit",
                         "F_UV_absent":"UV_key_absent","F_geometry_provider":"geometry_provider_path","F_provider_SHA":"geometry_provider_sha"},
                     "F_parent_chain":"parent_chain_json","E_exception":"E_exception","F_original_sha":"model_sha"}
            c_allowed={"C_face_count":"C_applied_faces","C_bound_faces":"C_bound_png_face_refs","C_unbound_faces":"C_template_unbound_face_refs","C_original_sha":"git_blob_sha"}
            for path,h in root["ref_sha"].items():
                source=exact_path(self.e,path,h)
                if source is None:
                    continue
                f=None;peer=None
                if mode=="model" and field in c_allowed and path.endswith("C_SCOPE_2390_FINAL_STATUS.csv"):
                    f=c_allowed[field];peer=self.table(source,("source_path","git_blob_sha")).get(pin)
                if mode=="model" and field in allowed and path.endswith(("F_GEOMETRY_FEATURES.csv","F_MODEL_SOURCE_STATUS.csv")):
                    f=allowed[field];peer=self.model_peer(source,pin)
                if mode=="png" and path.endswith("C_PNG_UNIQUE_ALL.csv"):
                    f={"C_RGBA_SHA256":"rgba_sha256","C_width":"width","C_height":"height","C_mode":"mode",
                       "C_opaque":"opaque_pixels","C_transparent":"transparent_pixels","C_partial_alpha":"partial_alpha_pixels"}.get(field)
                    peer=self.table(source,("png_path","png_sha")).get(pin)
                v=get_json_value(root,tok)
                if f and peer and f in peer[1] and meaningful(v) and canonical(peer[1][f],v):
                    return "G_PINNED_JSON_PROJECTION",[*pin,*tok[2:]],[peer[0]]
        if sid==2103 and len(tok)>=5 and tok[0]=="records" and tok[2]=="choices":
            r=root["records"][int(tok[1])]
            p=subset(r,("path","sha"))
            a=r["choices"][int(tok[3])]
            opts=self.state_options(p,a["rule_index"])
            if opts:
                ref,kind,cond,records=opts
                n=a["choice_index"]; op=records[n]
                m=self.x.pin(mpath(op["model"]))
                if m and kind==a["kind"] and cond==a["condition"] and a["model_path"]==m[0]:
                    checks={**{f+"_explicit":f in op for f in ("x","y","uvlock","weight")},
                            **{f:op.get(f) for f in ("x","y","uvlock","weight")}}
                    if tok[4] in checks and a[tok[4]]==checks[tok[4]] and a[tok[4]] is not None:
                        refs=[ref]
                        for hit,_ in self.d_old.get((*p,str(a["rule_index"]),str(n),*m[:1]),()):
                            refs.append(hit)
                        if any(x[0]!=sid for x in refs):
                            return "G_PINNED_JSON_PROJECTION",[*p,*m,a["rule_index"],n,tok[4]],refs
        return None

    def table_proofs(self,sid,loc,r):
        proofs={}
        disagree={}
        def add(rule,key,fields,refs):
            for field,v in fields.items():
                if field not in r or not meaningful(v) or not meaningful(r[field]):
                    continue
                if canonical(r[field],v):
                    prior=proofs.get(field)
                    if not prior:
                        proofs[field]=(rule,[*key,field],{"references":sorted({tuple(q) for q in refs},key=encoded)})
                else:
                    disagree.setdefault(field,[]).append({"rule":rule,"archived_value":v,"references":refs[:8]})
        self.c_texture(sid,r,add)
        self.selection(sid,r,add)
        if sid in ROUNDS_F or sid in (1843,1878,1876,1901,1927,1951,1975,2018):
            self.f_style(sid,r,add)
        if sid in G_PNG or sid in (2136,2059):
            self.png(sid,r,add)
        self.archival_uv(sid,loc,r,add)
        self.mod_geometry(sid,r,add)
        self.uv_scope(sid,loc,r,add)
        if sid in (1239,1246):
            self.transition(sid,r,add)
        # Conflicts across applicable recorded counterparts defer the field.
        return {f:t for f,t in proofs.items() if f not in disagree},disagree


NEEDED={
    "ORIGINAL_SUBJECT_KEY_NEEDED":"Versioned original path and blob plus a unique model/texture/state or case key for the archived row.",
    "INDEPENDENT_LEDGER_LINK_NEEDED":"A corroborating ledger for the same pinned subject, condition and exact retained field.",
    "CONFLICTING_RETAINED_EVIDENCE":"Resolve the differing values against a common original digest and the same revision, coordinates or frame.",
    "UNSPECIFIED_OR_INCOMPLETE_RESEARCH_VALUE":"A retained explicit value for this original field and revision, or confirmation of declared absence where omission is meaningful.",
    "JSON_PARENT_OR_FIELD_LINK_NEEDED":"A pinned parent-object key and the exact field path or array ordinal in a second retained source.",
    "ORIGINAL_BULK13_CANDIDATE_UNAVAILABLE":"The original Bulk13 candidate archive/digest and matching address, or independent exact evidence for this field.",
    "APPLICABILITY_OR_VERSION_NEEDS_CORROBORATION":"The original revision and applicable state, render method, frame or runtime scope.",
    "AGGREGATE_OR_DOCUMENT_METADATA_WITHOUT_SUBJECT":"The retained input population and exact aggregation scope, or an explicit subject for this note.",
    "NATIVE_PRIMARY_KEY_OR_EVIDENCE_LINK_NEEDED":"A matching native primary key and separately pinned export with an identical research value.",
    "SOURCE_FORMAT_OR_ROW_ERROR":"Resolve the recorded source format or address error before accepting a relation.",
}


def context_for(row):
    broad=("source_path","full_source_path","leaf_path","model_path","provider_path","template_sha","leaf_sha",
           "source_sha","model_sha","git_blob_sha","source_blockstate_sha","model","model_id","wood","texture_id",
           "blockstate","variant_key","rule_index","alternative_index","condition","case","element_index","direction",
           "local_face","face","face_direction","frame","side","from_models","to_models")
    return {k:str(row[k])[:130] for k in broad if k in row and meaningful(row[k])}


def verify_baseline(base):
    require(sqlite3.sqlite_version=="3.55.0" and base.stat().st_size==3256152064 and sha(base)==BASE,"exact Bulk16 database and SQLite 3.55.0")


def scan(base,work,prior_csv):
    verify_baseline(base)
    e=Evidence(base)
    c=sqlite3.connect(work,uri=True)
    if not c.execute("select 1 from sqlite_schema where name='pending'").fetchone():
        c.execute("attach database ? as original",(base.resolve().as_uri()+"?mode=ro&immutable=1",))
        c.executescript("""create table pending as select source_id,section,locator,column_index,pointer,
          field,value,bulk11_status from original.org3bv_pending;
          create index pending_source on pending(source_id,section,locator);""")
        c.execute("detach database original")
    require(c.execute("select count(*) from pending").fetchone()==(PENDING,),"exact residual census")
    c.executescript("""create table if not exists review(source_id integer primary key,reviewed integer,errors text);
      create table if not exists decisions(source_id integer,section text,locator text,column_index integer,pointer text,
        field text,value,bulk11_status,rule text,subject text,evidence text,hold text,details text,next_evidence text);
      create index if not exists decision_key on decisions(source_id,section,locator,column_index,pointer);""")
    need={}; by_source=defaultdict(set)
    with gzip.open(prior_csv,"rt",encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            col=r["column_index"]
            k=int(r["source_id"]),r["section"],r["locator"],int(col) if col else None,None if col else r["pointer"]
            require(k not in need,("repeated Bulk16 CSV address",k))
            need[k]=r["hold_reason"];by_source[k[0]].add(k)
    require(len(need)==PENDING,"Bulk16 residual CSV count")
    ledgers=Ledgers(e,work.parent)
    sources=c.execute("select source_id,count(*) from pending group by 1 order by count(*) desc,source_id").fetchall()
    for sid,n in sources:
        if c.execute("select 1 from review where source_id=?",(sid,)).fetchone():
            continue
        path,blob,stage,fmt=e.info[sid]
        output=[]
        errors=Counter()
        group=None; context={}
        proof={}; conflicts={}
        fields=[]; tab={}
        if fmt=="TABLE":
            try:
                fields,tab=e.table(sid)
            except (ValueError,TypeError,KeyError,IndexError,UnicodeError,csv.Error,sqlite3.Error) as error:
                errors[str(error)[:180]]+=1
        for rec in c.execute("""select source_id,section,locator,column_index,pointer,field,value,bulk11_status from pending
                                where source_id=? order by section,locator,column_index,pointer""",(sid,)):
            _,sec,loc,col,ptr,field,value,status=rec
            k=rec[:5]
            require(k in by_source[sid],("Bulk16 CSV and database mismatch",k))
            if group!=(sec,loc):
                group=sec,loc
                context={};proof={};conflicts={}
                if tab:
                    try:
                        context=context_for(tab[loc])
                        proof,conflicts=ledgers.table_proofs(sid,loc,tab[loc])
                    except (ValueError,TypeError,LookupError,AttributeError,ArithmeticError,sqlite3.Error) as err:
                        errors[f"{type(err).__name__} {str(err)[:120]}"]+=1
            fact=None;reason=need[k]
            details={"source_format":fmt,"subject_context":context}
            if tab and col is not None:
                require(fields[col]==field and tab[loc][field]==value,("archived CSV value differs",k))
                if field in proof:
                    fact=proof[field]
                elif field in conflicts:
                    reason="CONFLICTING_RETAINED_EVIDENCE"
                    details["compared_candidates"]=conflicts[field][:3]
            elif fmt=="JSON" and ptr:
                tok=pointer_tokens(ptr)
                details.update(parent_pointer="/"+"/".join(ptr.split("/")[1:-1]),leaf_segment=tok[-1])
                if sid==2103 or 2144<=sid<=2151:
                    try:
                        root=e.obj(sid)
                        require(encoded(get_json_value(root,tok))==value,("archived JSON value differs",k))
                        match=ledgers.nested(sid,tok,root)
                        if match and meaningful(json.loads(value)):
                            fact=(match[0],match[1],{"references":match[2]})
                    except (LookupError,ValueError,TypeError) as err:
                        errors[f"{type(err).__name__} {str(err)[:120]}"]+=1
                        details["pointer_check_error"]=str(err)[:120]
            elif sec.startswith("table:"):
                details["native_table"]=sec.removeprefix("table:")
                details["native_record_locator"]=loc
            if fact:
                rule,key,refs=fact
                output.append((*rec,rule,encoded(key),encoded(refs),None,None,None))
            else:
                if reason=="UNSPECIFIED_OR_INCOMPLETE_RESEARCH_VALUE":
                    details["recorded_value_or_marker"]=str(value)[:180]
                output.append((*rec,None,None,None,reason,encoded(details),NEEDED[reason]))
        require(len(output)==n,("reviewed source positions",sid,n))
        with c:
            c.executemany("insert into decisions values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",output)
            c.execute("insert into review values(?,?,?)",(sid,n,encoded(errors) if errors else None))
        accepted=sum(t[8] is not None for t in output)
        if accepted or errors:
            print(sid,stage,n,accepted,dict(list(errors.items())[:3]),flush=True)
    require(c.execute("select sum(reviewed) from review").fetchone()==(PENDING,),"full review count")
    print("initial evidence pass",c.execute("select count(*),count(rule) from decisions").fetchone(),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline",type=Path)
    parser.add_argument("catalog",type=Path)
    parser.add_argument("baseline_residual_csv",type=Path)
    args=parser.parse_args()
    scan(args.baseline,args.catalog,args.baseline_residual_csv)


if __name__=="__main__":
    main()
