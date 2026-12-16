"""Cross-check retained evidence for Bulk14, without measuring new game data."""
import argparse
import csv
import gzip
import io
import json
import re
import sqlite3
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from organize_3b_bulk12 import (
    Evidence, asset_key, encoded, get_json_value, model_path, one, pointer_tokens,
    raw_scalar, require, row_index, sha, state_path, subset,
)

BASE12 = "eff754904abfb20265991153005935ba11cc0afff759ba639dfcf4cfb9901ae4"
BULK13_SOURCES = {32,337,454,1992,2047,2316,2627,2737}
CONTRACTS = {
    "RETAINED_TABULAR_ROW": "Exact row repeated in corroborating retained ledgers, tied to a pinned scope.",
    "NATIVE_SNAPSHOT_ROW": "Same complete native table row and stable primary key in separate retained SQLite revisions.",
    "MOD_NATIVE_FACE": "Model provider and face declaration checked against the retained native mod database.",
    "VANILLA_FACE": "Pinned leaf, provider, element index and direction checked against retained source declaration and C face evidence.",
    "VANILLA_STAGE_C": "Explicit match to retained C counts for the same pinned asset.",
    "VANILLA_F_ARCHIVE": "Identified field matches a pinned F record with the same subject and geometry context.",
    "VANILLA_STATIC_FACE": "Matches a retained state or static face projection at the same source identities and locator.",
    "VANILLA_STATE_OPTION": "Exact retained state option, parent blockstate hash and alternative ordinal.",
    "RETAINED_ENGINE_CAPTURE": "Exact projection of a retained engine capture pinned by an independent archive SHA-256.",
    "ARCHIVED_MOD_OPTION": "Pinned archived mod blockstate options agree by exact condition, model and rotation fields.",
}


def number_vector(x):
    if not x:
        return ()
    if isinstance(x, list):
        parts = x
    elif x.startswith("["):
        parts = json.loads(x)
    else:
        parts = re.split(r"[| :]+", x)
    return tuple(Fraction(str(v)) for v in parts)


def matches(a,b):
    if a is None or b is None:
        return a is None and b is None
    if a == b:
        return True
    if isinstance(a, str) and isinstance(b, str):
        if a.lower() in ("true","false") and b.lower() in ("true","false"):
            return a.lower() == b.lower()
        if a.startswith("[") and b.startswith("["):
            try:
                return encoded(json.loads(a)) == encoded(json.loads(b))
            except ValueError:
                return False
    return False


def as_flag(value):
    return "1" if value else "0"


def matching_fields(row, values):
    return {field for field, val in values.items() if field in row and matches(row[field],val)}


def raw_fields(value):
    return {k:raw_scalar(v) for k,v in value.items()}


def db_from_source(e, sid, folder):
    if e.info[sid][0].endswith((".xz",".gz")):
        content=e.decoded(sid)
    else:
        content=e.raw(sid)
    dest=folder/f"native-{sid}.sqlite"
    if not dest.exists():
        dest.write_bytes(content)
    else:
        require(dest.read_bytes()==content, ("native cache differs",sid))
    return sqlite3.connect(dest.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)


def qident(text):
    return '"'+text.replace('"','""')+'"'


VANILLA_C = {
    "C_geometry_faces_prior":"C_applied_faces", "C_uv_explicit_faces_prior":"C_explicit_uv_faces",
    "C_uv_implicit_faces_prior":"C_implicit_uv_key_absent_faces",
    "C_bound_png_faces_prior":"C_bound_png_face_refs", "C_unbound_template_faces_prior":"C_template_unbound_face_refs",
}
FACE_FIELDS = {
    "from":"from", "to":"to", "original_element_from":"from", "original_element_to":"to",
    "source_element_from":"from", "source_element_to":"to", "model_from":"from","model_to":"to",
    "element_from":"from","element_to":"to","original_from":"from","original_to":"to", "element_rotation":"rotation",
    "original_element_rotation":"rotation",
}
FACE_ALIASES = {
    "face_texture_ref":"texture","texture_slot":"texture","face_texture_original":"texture",
    "original_texture_slot":"texture","source_face_texture_ref":"texture","cullface":"cullface",
    "source_cullface":"cullface","face_cullface":"cullface","tintindex":"tintindex","face_tintindex":"tintindex","face_uv_rotation":"rotation",
    "raw_texture_slot":"texture","face_rotation":"rotation",
    "uv_face_rotation":"rotation","UV_rotation":"rotation",
    "original_explicit_UV":"uv","original_explicit_uv":"uv","original_uv":"uv","source_original_uv":"uv",
    "source_explicit_uv":"uv","uv_from_source":"uv","UV":"uv","uv":"uv","uv_original":"uv",
}
BASE_PREFIX="1.21.11/assets/minecraft/"
MODELS = (
    ("source_model_path","model_git_sha"),("source_model_path","source_model_blob_SHA"),
    ("model_source_path","source_model_git_SHA"),("model_source_path","model_git_sha"),
    ("leaf_model_path","leaf_model_git_blob_sha"),("full_source_path","model_git_blob_sha"),
    ("model_path","model_sha"),("leaf_path","leaf_sha"),("path","sha"),
    ("leaf_source_path","leaf_git_blob_sha"),("full_source_path","git_blob_sha"),
    ("model_full_source_path","model_git_blob_sha"),
)
PROVIDERS = (
    ("geometry_source_path","geometry_source_blob_SHA"),("parent_model_path","parent_sha"),
    ("original_face_model_path","original_face_model_git_blob_sha"),
    ("geometry_full_source_path","geometry_blob_sha"),("geometry_source_path","geometry_source_git_blob_sha"),
    ("geometry_provider_path","geometry_provider_sha"),("provider_path","provider_sha"),
    ("geometry_path","geometry_sha"),("source_template_path","source_template_sha"),
    ("original_face_defining_path","original_face_defining_sha"),
    ("source_declaring_template_path","source_declaring_template_sha"),
    ("geometry_source_path","geometry_source_git_blob_sha"),
)
FACE_INDEX = ("element_index","source_element_index","element")
DIRECTIONS = ("face_direction","direction","side","face","local_face","face_side")
ABSENT = (None,"")
GEOMETRY = {"parent_chain_json","element_count","face_count","UV_explicit","UV_key_absent",
            "bbox_min_json","bbox_max_json","bbox_extent_json","axis_thickness_json","zero_elements",
            "thin_elements","rotated_elements","inverted_elements","outside_elements","tags","primary_archetype"}


def first_present(row, keys):
    return next((row[k] for k in keys if k in row and row[k] not in ABSENT),None)


def first_pin(e,row,candidates):
    for names in candidates:
        key=subset(row,names)
        if all(isinstance(k,str) for k in key) and key in e.pins:
            return key
    return None


class Indexes:
    def __init__(self,e,folder):
        self.e=e
        self.path_hashes=defaultdict(set)
        self.hash_paths=defaultdict(set)
        for p,h in e.pins:
            self.path_hashes[p].add(h)
            self.hash_paths[h].add(p)
        self.asset_records={}
        for sid in (1397,2733,2872):
            o=e.obj(sid)
            for key in ("source_records","models","files","records"):
                for pos,r in enumerate(o.get(key,[]) if isinstance(o,dict) else []):
                    if not isinstance(r,dict):
                        continue
                    k=first_pin(e,r,(("path","sha"),("full_source_path","git_blob_sha"),("source_path","git_blob_sha")))
                    raw=next((r.get(f) for f in ("source","original","original_json","original_JSON","json")
                              if isinstance(r.get(f),dict)),None)
                    if k and raw is not None:
                        self.asset_records.setdefault(k,[]).append(((sid,key,pos),raw))
        self.b_elements=row_index(e.rows((1386,1387,1388)),lambda r:subset(r,(
            "leaf_path","leaf_sha","provider_path","provider_sha","element_index")))
        self.c_faces=row_index(e.rows((1519,1529,1542,1555,1575)),lambda r:subset(r,(
            "leaf_path","leaf_sha","geometry_path","geometry_sha","element_index","direction")))
        self.b_scope=row_index(e.rows((1394,)),lambda r:asset_key(e,r))
        self.g_d_models={}
        for source,other in ((1622,2121),(2121,1622)):
            self.g_d_models[source]=row_index(e.rows((other,)),lambda r:subset(r,("blockstate_path","rule_index","model_path")))
        self.transitions={}
        def trans_key(r):
            return subset(r,("family","wood","changed_property","from_value","to_value","facing","half","hinge","side_chain",
                             "from_models","to_models"))
        for sid in (1239,1246):
            self.transitions[sid]=row_index(e.rows((sid,)),trans_key)
        self.door_faces=row_index(e.rows((1228,)),lambda r:subset(r,("wood","leaf","template_sha","face")))
        self.shelf_states=row_index(e.rows((1225,)),lambda r:subset(r,("wood","facing","powered")))
        self.shelf_faces=row_index(e.rows((1221,)),lambda r:subset(r,("wood","leaf","leaf_sha","template_sha","PNG_sha","element","side")))
        self.rotated_projection=row_index(e.rows((1191,)),lambda r:subset(r,("state_id","model_index","model_ref","template")))
        self.rotated_states=row_index(e.rows((1193,)),lambda r:r["state_id"])
        self.native_rules=defaultdict(list)
        self.c_scope=row_index(e.rows((1572,)),lambda r:asset_key(e,r))
        self.style_pairs={}
        for sid in e.select(lambda p,f:f=="TABLE" and "/phase_1-2-F/" in p and
                             Path(p).name in ("F_GEOMETRY_FEATURES.csv","STYLE_OBSERVATIONS.csv","F_MODEL_SOURCE_STATUS.csv",
                                             "F_ASSEMBLY_LINKS.csv","F_TEXTURE_VISUAL_EVIDENCE.csv")):
            group=str(Path(e.info[sid][0]).parent)
            filename=Path(e.info[sid][0]).name
            self.style_pairs.setdefault(group,{})[filename]=row_index(e.rows((sid,)),lambda r:asset_key(e,r))
        self.uv_r007=row_index(e.rows((645,)),lambda r:(*subset(r,("texture_id","prop","index")),model_path(r["model"]),r["local_face"]))
        self.uv_r012=row_index(e.rows((683,)),lambda r:(*subset(r,("texture_id","property","variant_index")),model_path(r["model"]),r["local_face"]))
        self.uv_r011=row_index(e.rows((678,)),lambda r:(*subset(r,("block","property","variant_index")),
                                                            model_path(r["model"]),r["local_face"]))
        self.bed_capture=row_index(e.rows((539,)),lambda r:subset(r,("case","key")) if r["kind"]=="BED" else None)
        self.bed_audit=e.obj(548)
        import hashlib
        require(hashlib.sha256(e.decoded(539)).hexdigest()==self.bed_audit["captures"]["1.21.11"]["sha256"],
                "retained bed capture SHA-256")
        e.raw(553)
        self.uv_r014=row_index(e.rows((698,)),lambda r:subset(r,("texture_id","property","variant_index","local_face")))
        self.trap_faces=row_index(e.rows((1217,)),lambda r:subset(r,(
            "leaf_sha","template_sha","source_png_sha","local_face")))
        self.mod=db_from_source(e,192,folder)
        self.mod_models=dict((r[0],r[1:]) for r in self.mod.execute(
            "select model_key,source_id,resource_id,path,sha from model"))
        self.mod_model_by_sha=defaultdict(list)
        for mid,record in self.mod_models.items():
            self.mod_model_by_sha[record[3]].append(mid)
        self.mod_pins=dict(self.mod.execute("select id,pin from source"))
        self.mod_faces=dict((r[:3],r[3:]) for r in self.mod.execute(
            """select f.provider_key,cast(f.element_index as text),f.direction,f.slot,f.uv,f.uv_declared,f.uv_rotation,
               f.cullface,f.tintindex,e.source_from,e.source_to,e.axis
               from face f join element e using(provider_key,element_index)"""))
        self.mod_templates=set(e.select(lambda p,f:f=="TABLE" and "/v20/" in p and
                                        ("template_face_source_batch_" in p or "69_templates_1362_original_faces" in p)))
        self.mod_state={(mod,state):(i,path,blob,kind,cls) for mod,state,i,path,blob,kind,cls in
                        self.mod.execute("select source_id,state_id,id,path,sha,kind,connection_class from state")}
        for i,n,condition in self.mod.execute("select state_id,rule_index,condition from rule order by rule_index"):
            if condition.startswith("{"):
                self.native_rules[i].append((n,json.loads(condition)))
            elif not condition:
                self.native_rules[i].append((n,{}))
        self.unbound_slots={(m,slot):(resource,count,provider) for m,resource,slot,count,provider in self.mod.execute(
            """select s.model_key,m.resource_id,s.slot,s.face_count,g.provider_key
            from model_slot s join model m using(model_key) join geometry g using(model_key) where s.texture_id is null""")}
        self.direct_models={m for m, in self.mod.execute("select distinct model_key from option where model_key is not null")}
        self.bound_children=defaultdict(list)
        for anchor,provider,slot,child,t in self.mod.execute("""
            select l.ancestor_key,g.provider_key,s.slot,m.resource_id,t.resource_id
            from lineage l join model m using(model_key) join geometry g using(model_key)
            join model_slot s using(model_key) join texture t on t.id=s.texture_id
            where l.position>0 and length(t.path)>0 order by 4,5
        """):
            key=(anchor,slot)
            if self.unbound_slots.get(key,("",0,None))[2]==provider:
                self.bound_children[key].append((child,t))
        e.raw(425)
        self.mod_rule_counts=dict(self.mod.execute("select state_id,count(*) from rule group by state_id"))
        self.mod_options={}
        for a,b in ((32,337),(33,383)):
            self.mod_options.update(self.mod_replay(a,b))
        self.tables=self.pair_identical_tables()
        self.native={sid:db_from_source(e,sid,folder) for sid in (435,488,528,2509,2715,2892,2902)}
        self.native_catalog={}
        self.f_replay=self.f_replay_index()
        self.g_rules=row_index(e.rows((2217,2231,2244,2256)),lambda r:subset(r,(
            "blockstate_path","sha","kind","rule_index","alternative_index","model_path")))
        self.style_png=row_index(e.rows((1993,)),lambda r:subset(r,(
            "original_PNG_path","original_PNG_git_sha","original_RGBA_SHA256","first_frame_RGBA_SHA256")))
        self.pixel_archive=row_index(e.rows((1286,1296,1308,2506)),lambda r:subset(
            r,("game_version","texture_id","source_path","sha256")))
        self.pixel_companions={}
        for sid in e.select(lambda p,f:f=="TABLE" and "/phase_1-2-F/" in p and
                             Path(p).name in ("F_PNG_DIRECT_VISUAL_OBSERVATIONS.csv","F_PNG_PIXEL_DECODE_STATUS.csv")):
            group=str(Path(e.info[sid][0]).parent)
            self.pixel_companions.setdefault(group,{})[sid]=row_index(e.rows((sid,)),lambda r:subset(r,("png_path","png_sha")))
        self.state_faces={}
        for sid in (751,757):
            self.state_faces[sid]=row_index(e.rows((sid,)),lambda r:subset(r,(
                "blockstate","variant_key","model","parent_template","element_index","local_face","texture_id")))
        self.trim_catalog=row_index(e.rows((235,)),lambda r:subset(r,("path","sha")))
        self.old_mod_geom=row_index(e.rows((258,)),lambda r:subset(r,("source_path","source_git_sha")))
        self.f3_style=row_index(e.rows((2021,)),lambda r:asset_key(e,r))
        self.f3_c_textures=row_index(e.rows((2018,)),lambda r:asset_key(e,r))
        self.f3_frame_paths=row_index(e.rows((1993,)),lambda r:subset(r,("original_PNG_path","original_PNG_git_sha")))
        self.rectangles={}
        for pos,a in enumerate(e.obj(2626)["rectangles"]):
            self.rectangles[(a["source_png_path"],a["original_png_git_blob_sha"],number_vector(a["source_UV_coordinates"]))]=(pos,a)
        self.rect_pngs={(a["source_path"],a["source_git_blob_sha"]):(i,a) for i,a in enumerate(e.obj(2625)["records"])}
        self.mod_uv_counts=row_index(e.rows((453,)),lambda r:subset(r,("texture_id","resource_id")))
        self.mod_native_textures=dict((str(t),(r,scope,h)) for t,r,scope,h in self.mod.execute(
            "select id,resource_id,texture_status,sha from texture"))
        self.mod_texture_slots=dict((str(i),n) for i,n in self.mod.execute(
            "select texture_id,sum(face_count) from model_slot where texture_id is not null group by texture_id"))
        self.mod_uv_native={}
        for tid,uv,count in self.mod.execute("""
             select ms.texture_id, f.uv, count(*) from model_slot ms
             join geometry g using(model_key) join face f on f.provider_key=g.provider_key and f.slot=ms.slot
             where ms.texture_id is not null and f.uv_declared=1 group by ms.texture_id,f.uv
        """):
            self.mod_uv_native[(str(tid),number_vector(uv))]=count
        self.style_png_audit=row_index(e.rows((2047,)),lambda r:subset(r,(
            "path","source_git_sha","source_RGBA_SHA256","first_frame_sha256")))

    def pin(self,path):
        hashes=self.path_hashes.get(path,())
        return (path,next(iter(hashes))) if len(hashes)==1 else None

    def f_replay_index(self):
        groups=defaultdict(dict)
        for sid in (1999,2000):
            for collection,suffix in (("features","F_GEOMETRY_FEATURES.csv"),
                 ("styles","STYLE_OBSERVATIONS.csv"),("sources","F_MODEL_SOURCE_STATUS.csv"),
                 ("assembly","F_ASSEMBLY_LINKS.csv"),("visuals","F_TEXTURE_VISUAL_EVIDENCE.csv")):
                idx=self.style_pairs.get(str(Path(self.e.info[sid][0]).parent),{}).get(suffix,{})
                for p,obj in enumerate(self.e.obj(sid).get(collection,())):
                    key=asset_key(self.e,obj)
                    m=one(idx,key)
                    if key and m and m[0][0]!=sid:
                        provider=first_pin(self.e,obj,PROVIDERS)
                        m_provider=first_pin(self.e,m[1],PROVIDERS)
                        if provider and m_provider!=provider:
                            continue
                        groups[sid][(collection,str(p))]=(key,m,provider)
        return groups

    def pair_identical_tables(self):
        pairs={}
        for sid,(path,blob,stage,fmt) in self.e.info.items():
            if fmt!="TABLE":
                continue
            ids=[i for i in self.e.by_blob[blob] if i!=sid and self.e.info[i][3]=="TABLE"]
            if ids:
                pairs[sid]=ids
        return pairs

    def mod_replay(self,json_sid,table_sid):
        e=self.e
        raw=e.obj(json_sid)
        table=e.table(table_sid)[1]
        by_name=defaultdict(list)
        for loc,row in sorted(table.items(),key=lambda item:int(item[0])):
            by_name[row.get("name",row.get("blockstate"))].append((loc,row))
        result=defaultdict(dict)
        for pos,block in enumerate(raw["rows"]):
            name=block["blockstate"]
            state=self.mod_state.get(("AF","another_furniture:"+name))
            if not state or state[1]!=block["source_path"] or state[2]!=block["prior_sha"]:
                continue
            if not block["A_direct_bytes_read"] or raw["source_pin"]!=self.mod_pins["AF"]:
                continue
            if not block["prior_sha"]==block["original_computed_git_sha"]==block["original_returned_sha"]:
                continue
            peers=by_name[name]
            applies=block["source_applies"]
            if len(peers)!=len(applies):
                continue
            for ordinal,((loc,r),a) in enumerate(zip(peers,applies,strict=True)):
                cols=("rotation_x","rotation_y","uvlock")
                observed=tuple(raw_scalar(a.get(k)) for k in ("x","y","uvlock"))
                if observed!=subset(r,cols) or r.get("model",r.get("apply_model"))!=a.get("model"):
                    continue
                if r["source_sha"]!=state[2] or r["kind"]!=state[3]:
                    continue
                if state[3]=="variants" and a.get("key")!=r["variant_key"]:
                    continue
                if state[3]=="multipart":
                    if "record_index" in r and r["record_index"]!=str(ordinal):
                        continue
                    if r.get("multipart_when") and encoded(json.loads(r["multipart_when"]))!=encoded(a.get("when")):
                        continue
                key=[self.mod_pins["AF"],state[1],state[2],state[3],ordinal,a.get("key"),a["model"]]
                for field in cols:
                    result[table_sid][(loc,field)]=("ARCHIVED_MOD_OPTION",[*key,field],{"source_apply":[json_sid,pos,ordinal]})
                for field in ("x","y","uvlock"):
                    result[json_sid][("rows",str(pos),"source_applies",str(ordinal),field)]=(
                        "ARCHIVED_MOD_OPTION",[*key,field],{"archived_options":[table_sid,loc]})
        return result

    def native_rows(self,sid,section):
        if (sid,section) in self.native_catalog:
            return self.native_catalog[sid,section]
        native=self.native[sid]
        table=section.removeprefix("table:")
        cols=list(native.execute(f"pragma table_info({qident(table)})"))
        pk=sorted((r[5],r[1]) for r in cols if r[5])
        if not pk:
            self.native_catalog[sid,section]=({}, {}, ())
            return self.native_catalog[sid,section]
        names=tuple(r[1] for r in cols)
        key_indices=tuple(names.index(n) for _,n in pk)
        by_key={}
        for row in native.execute(f"select * from {qident(table)}"):
            as_text=tuple(raw_scalar(v) for v in row)
            key=tuple(as_text[i] for i in key_indices)
            if key in by_key:
                self.native_catalog[sid,section]=({}, {}, ())
                return self.native_catalog[sid,section]
            by_key[key]=as_text
        locator_rows={}
        records=self.e.conn.execute(
            "select locator,payload from source_record where source_id=? and section=?",(sid,section))
        for locator,body in records:
            recorded=tuple("" if v is None else v for _,v in json.loads(body))
            key=tuple(recorded[i] for i in key_indices)
            if by_key.get(key)==recorded:
                locator_rows[locator]=(key,recorded)
        result=by_key,locator_rows,names
        self.native_catalog[sid,section]=result
        return result

    def native_proof(self,sid,section,loc,field,value):
        group=(435,488) if sid in (435,488) else (2509,2715,2892,2902)
        if sid not in group or not section.startswith("table:"):
            return None
        _own,locators,names=self.native_rows(sid,section)
        a=locators.get(loc)
        if not a or field not in names or a[1][names.index(field)]!=value or value in ("","not measured","unknown"):
            return None
        key,record=a
        refs=[]
        for other in group:
            if other==sid or self.e.info[other][1]==self.e.info[sid][1]:
                continue
            raw,_locs,b_names=self.native_rows(other,section)
            if names==b_names and raw.get(key)==record:
                refs.append(other)
        if refs:
            return "NATIVE_SNAPSHOT_ROW",[section,list(key),field],{"native_revision_sources":refs,"native_key":key}
        return None

    def asset_original(self,key):
        candidates=self.asset_records.get(key,())
        if candidates and all(encoded(r[1])==encoded(candidates[0][1]) for r in candidates):
            return candidates[0]
        return None

    def vanilla_face(self,row):
        e=self.e
        leaf=first_pin(e,row,MODELS)
        if sid_hint := row.get("template_sha"):
            if row.get("template") and e.pinned(model_path(row["template"]),sid_hint):
                leaf=(model_path(row["template"]),sid_hint)
        provider=first_pin(e,row,PROVIDERS) or leaf
        if not leaf or not provider:
            return {},None,None
        loc=first_present(row,FACE_INDEX)
        direction=first_present(row,DIRECTIONS)
        if loc is None or direction is None:
            return {},None,None
        loc=str(loc)
        key=(*leaf,*provider,loc,direction)
        elements=one(self.b_elements,key[:5])
        original=self.asset_original(provider)
        if not original or (leaf!=provider and not elements):
            return {},None,None
        ref,source=original
        all_elements=source.get("elements",[])
        ordinal=int(loc)
        if not 0<=ordinal<len(all_elements):
            return {},None,None
        element=all_elements[ordinal]
        face=element.get("faces",{}).get(direction)
        if not face or (elements and encoded(json.loads(elements[1]["raw_faces"]).get(direction))!=encoded(face)):
            return {},None,None
        data={}
        for field,source_field in FACE_FIELDS.items():
            if source_field in element:
                data[field]=raw_scalar(element[source_field])
        for field,source_field in FACE_ALIASES.items():
            if source_field in face:
                f=raw_scalar(face[source_field])
                if field in row and source_field=="uv" and row[field] and number_vector(row[field])==number_vector(f):
                    f=row[field]
                data[field]=f
        data.update(face_direction=direction,face=direction,side=direction,local_face=direction,
                    UV_key_explicit=raw_scalar("uv" in face),
                    original_UV_key_present=raw_scalar("uv" in face))
        if "original_face_declaration" in row:
            data["original_face_declaration"]=encoded(face)
        if "face_raw_json" in row:
            data["face_raw_json"]=encoded(face)
        if "from" in element and "to" in element:
            values_from=number_vector(element["from"])
            values_to=number_vector(element["to"])
            flat=any(a==b for a,b in zip(values_from,values_to,strict=True))
            data["element_zero_thickness"]=raw_scalar(flat)
            data["zero_thickness"]=raw_scalar(flat)
            data["zero_thickness_axes"]=encoded([ax for ax,a,b in zip("xyz",values_from,values_to,strict=True) if a==b])
        if "uv" in face:
            u,v,x,y=number_vector(face["uv"])
            data.update(uv_reversed=raw_scalar(u>x or v>y),uv_reversed_u=raw_scalar(u>x),uv_reversed_v=raw_scalar(v>y))
        if "source_uv_status" in row and row["source_uv_status"] in {"explicit_source","absent_UNVERIFIED_implicit_candidate"}:
            data["source_uv_status"]="explicit_source" if "uv" in face else "absent_UNVERIFIED_implicit_candidate"
        data["element"]=str(ordinal)
        data["uv_face_rotation"]=str(face.get("rotation",0))
        ev={"source_definition":ref}
        if elements:
            ev["B_element"]=elements[0]
        evidence=self.c_faces.get(key,())
        if evidence and all(subset(r,("slot_chain","png_path","resolved_texture","face_texture"))==
                            subset(evidence[0][1],("slot_chain","png_path","resolved_texture","face_texture"))
                            for _,r in evidence):
            _,c=evidence[0]
            if c["face_texture"]==face.get("texture") and self.pin(c["png_path"]):
                data.update(texture_alias_chain=c["slot_chain"],resolved_source_texture_path=c["png_path"],
                            resolved_texture_path=c["resolved_texture"] if row.get("resolved_texture_path","").startswith("minecraft:") else c["png_path"],
                            texture_resolved_original_path=c["png_path"],resolved_source_png_path=c["png_path"],
                            resolved_texture=c["resolved_texture"])
                ev["C_face"]=[r for r,_ in evidence]
        return data,key,ev

    def template_face(self,row):
        models=[mid for mid in self.mod_model_by_sha.get(row["template_sha"],()) if
                self.mod_models[mid][0]=="AF" and self.mod_models[mid][1] in {
                "another_furniture:block/"+row["template"], "another_furniture:block/template/"+row["template"]}]
        if len(models)!=1:
            return {},None,None
        mid,=models
        key=(mid,row["element_index"],row["face"])
        if key not in self.mod_faces:
            return {},None,None
        slot,uv,explicit,rotation,cull,tint,start,end,axis=self.mod_faces[key]
        if row["face_texture_ref"]!=slot or number_vector(row["uv"])!=number_vector(uv):
            return {},None,None
        bounds=(number_vector(start),number_vector(end))
        if (number_vector(row["from"]),number_vector(row["to"]))!=bounds:
            return {},None,None
        values={"from":row["from"],"to":row["to"],"face":key[-1],"face_texture_ref":slot,
                "uv":row["uv"],"uv_missing":as_flag(not explicit),"face_uv_rotation":str(rotation),
                "cullface":raw_scalar(cull),"tintindex":raw_scalar(tint),
                "element_rotated":as_flag(bool(axis)),"element_flat":as_flag(any(a==b for a,b in zip(*bounds)))}
        if uv:
            u,v,x,y=number_vector(uv)
            values["uv_zero_area"]=as_flag(u==x or v==y)
            values["uv_reversed"]=as_flag(u>x or v>y)
        return values,(self.mod_pins["AF"],self.mod_models[mid][2],row["template_sha"],*key),{"native_mod_database":192}

    def uv_proofs(self,sid,row):
        if sid in (645,683,696):
            if sid==645:
                key=subset(row,("texture_id","prop","index","model","local_face"))
            elif sid==683:
                key=subset(row,("texture_id","property","variant_index","model","local_face"))
            else:
                key=subset(row,("texture_id","property","variant_index","source_model","local_face"))
            key=(*key[:3],model_path(key[3]),key[4])
            pin=self.pin(key[3])
            r7=one(self.uv_r007,key)
            r12=one(self.uv_r012,key)
            if not (pin and r7 and r12):
                return {},None,None
            hits={"R007":r7[0],"R012":r12[0]}
            columns={"x":"x","y":"y","world_face_math":"R007_world_face","local_face":"local_face"}
            for a,b in (("top_left","TL"),("top_right","TR"),("bottom_right","BR"),("bottom_left","BL")):
                for axis in ("u","v"):
                    columns[f"{a}_{axis}"]=f"R007_{b}_{axis}"
            if sid==645:
                vals={a:r12[1][b] for a,b in columns.items()}
            elif sid==683:
                vals={b:r7[1][a] for a,b in columns.items()}
                r11=one(self.uv_r011,key)
                context=one(self.uv_r014,(*key[:3],key[-1]))
                if r11:
                    vals["R012_world_face"]=r11[1]["R011_source_rotation_world_face"]
                    vals["world_direction_changed"]=r11[1]["face_direction_changed"]
                    hits["R011_rotation"]=r11[0]
                if context and row["R012_world_face"]==context[1]["world_face"]:
                    vals["UV_corner_coordinates_changed"]=context[1]["R012_UV_corners_changed_vs_R007"]
                    hits["R014_context"]=context[0]
                    if vals["UV_corner_coordinates_changed"]=="false":
                        for field,val in list(vals.items()):
                            if field.startswith("R007_") and field[-2:] in ("_u","_v"):
                                vals["R012_"+field[5:]]=val
            else:
                c=one(self.uv_r014,(*key[:3],key[-1]))
                vals={}
                if c and row["world_face"]==c[1]["world_face"] and row["world_face"]==r12[1]["R012_world_face"]:
                    hits["R014_context"]=c[0]
                    if c[1]["source_value_coordinate_unchanged"]=="true" and row[
                        "source_rotated_normalized_position"]==row["inx_d_interning_return_normalized_position"]:
                        vals["inx_d_interning_return_normalized_position"]=row["source_rotated_normalized_position"]
                    if c[1]["actual_ingame_render_verified"]=="false":
                        vals["actual_ingame_baked_vertex_observed"]="false"
                key=(*key,row["source_local_vertex_index"])
            return vals,(*pin,*key),hits
        if sid==1215:
            key=subset(row,("leaf_sha","template_sha","png_sha","side"))
            matches_=self.trap_faces.get(key,())
            if not matches_ or any(len(self.hash_paths.get(h,()))!=1 for h in key[:3]):
                return {},None,None
            mapping={"uv":"UV","UV_rotation":"UV_rotation","texel_references":"texels",
                     "alpha_zero":"alpha_zero","alpha_opaque":"alpha_opaque","alpha_partial":"alpha_partial"}
            refs=[ref for ref,peer in matches_ if all(row[a]==peer[b] for a,b in mapping.items())]
            if refs:
                return {a:row[a] for a in mapping},key,{"R009_state_face_projections":refs}
        return {},None,None

    @staticmethod
    def assignment_matches(condition,props):
        for k,v in condition.items():
            if k in ("AND","OR") and isinstance(v,list):
                results=[Indexes.assignment_matches(x,props) for x in v]
                if any(x is None for x in results) or not results:
                    return None
                if not (all(results) if k=="AND" else any(results)):
                    return False
            elif isinstance(v,str) and k in props:
                if v.startswith("!") or not isinstance(props[k],str):
                    return None
                if props[k] not in v.split("|"):
                    return False
            else:
                return None
        return True

    def table_proofs(self,sid,loc,row):
        e=self.e
        proof={}
        def add(rule,vals,key,refs):
            if key:
                for f in matching_fields(row,vals):
                    proof.setdefault(f,(rule,[*key,f],refs))
        if sid==549:
            key=subset(row,("part","quad"))
            m=one(self.bed_capture,key)
            if m and row["part"] in ("foot","head") and self.bed_audit["vanilla_bed"]["png_size"]==[64,64]:
                vertices=m[1]["value"].split(";")
                i=int(row["vertex"])
                if 0<=i<len(vertices)==4:
                    x,y,z,u,v=map(float,vertices[i].split(","))
                    values=dict(zip(
                        ("block_x","block_y","block_z","texture_u_px","texture_v_px"),(x,y,z-(row["part"]=="head"),u*64,v*64),strict=True))
                    vals={f:row[f] for f,n in values.items() if float(row[f])==round(n,6)}
                    add("RETAINED_ENGINE_CAPTURE",vals,("1.21.11",self.bed_audit["captures"]["1.21.11"]["sha256"],*key,i),
                        {"retained_engine_row":m[0],"capture_manifest":548,"projection_rule":553})
        if sid==420:
            key=subset(row,("model_key","slot"))
            x=self.unbound_slots.get(key)
            if x and (x[0],x[2])==subset(row,("model","provider_key")):
                children=self.bound_children.get(key,[])
                status="BOUND_CHILD_CONTEXT" if children else "UNBOUND_NO_BOUND_CHILD"
                leading=subset(row,("example_child","example_texture"))
                if status==row["outcome"] and leading==(children[0] if children else ("","")):
                    subject=self.mod_models[key[0]]
                    vals={"face_instances":str(x[1]),"direct_blockstate_selection":str(int(key[0] in self.direct_models)),
                          "bound_child_models":str(len(children)),"unique_child_textures":str(len({t for _,t in children}))}
                    add("MOD_NATIVE_FACE",vals,(self.mod_pins[subject[0]],subject[2],subject[3],*key,x[2]),
                        {"native_mod_database":192,"retained_query":425})
        if sid==158:
            key=subset(row,("mod","state_id"))
            state=self.mod_state.get(key)
            if state and state[3]=="multipart" and self.mod_rule_counts[state[0]]==len(self.native_rules[state[0]]):
                assignment=json.loads(row["observed_domain_assignment"])
                if isinstance(assignment,dict) and assignment:
                    answers=[(n,self.assignment_matches(r,assignment)) for n,r in self.native_rules[state[0]]]
                    if all(a is not None for _,a in answers):
                        selected=[n for n,a in answers if a]
                        if selected and "|".join(map(str,selected))==row["selected_rule_indices"] and len(selected)==int(row["selected_rule_count"]):
                            add("ARCHIVED_MOD_OPTION",{"observed_domain_assignment":row["observed_domain_assignment"]},
                                (*key,state[1],state[2],assignment),{"native_rule_database":192,"rules":selected})
        if sid==1206:
            state=(state_path(row["wood"]+"_door"),row["source_blockstate_blob"])
            proofs=[]
            values={}
            if e.pinned(*state):
                for height in ("lower","upper"):
                    m=row["blockstate_"+height+"_model"].removeprefix("minecraft:block/")
                    expected=(row["wood"],m,row["template_"+height+"_blob"],row["side"])
                    p=one(self.door_faces,expected)
                    if p and e.pinned(model_path(m),p[1]["leaf_sha"]) and e.pinned(
                                model_path(row["template_"+height]),expected[2]):
                        proofs.append(p[0])
                        values["face_uv_"+height]=p[1]["UV"]
                        values["cullface_"+height]=p[1]["cullface"]
                if len(proofs)==2:
                    values["cullface_consistent"]=raw_scalar(values["cullface_upper"]==values["cullface_lower"] and
                                                            values["cullface_lower"]==row["side"])
                    add("VANILLA_STATIC_FACE",values,(*state,*subset(row,("facing","hinge","open","side")),
                        row["template_lower_blob"],row["template_upper_blob"]),{"R011_source_door_faces":proofs})
        if sid in (1239,1246):
            key=subset(row,("family","wood","changed_property","from_value","to_value","facing","half","hinge","side_chain",
                            "from_models","to_models"))
            m=one(self.transitions[1239 if sid==1246 else 1246],key)
            if m:
                target=row if sid==1246 else m[1]
                block=state_path(row["wood"]+"_"+row["family"])
                if e.pinned(block,target["source_blockstate_sha"]):
                    def endpoint(text):
                        return [s.split("|") for s in text.split(";")]
                    a,b=(endpoint(row[k]) for k in ("from_models","to_models"))
                    if all(len(item)==5 and self.pin(model_path(item[0])) for item in a+b):
                        vals={"model_changed":raw_scalar([x[0] for x in a]!=[x[0] for x in b]),
                              "model_count_changed":raw_scalar(len(a)!=len(b)),
                              "source_model_selection_different":raw_scalar(a!=b)}
                        for col,axis in enumerate("xyz",1):
                            field=axis+"_rotation_changed" if sid==1246 else "source_static_"+axis+"_rotation_changed"
                            vals[field]=raw_scalar([x[col] for x in a]!=[x[col] for x in b])
                        if sid==1239:
                            vals={"source_model_count":str(len(a)),**{k:v for k,v in vals.items() if k.startswith("source_static_")}}
                        add("VANILLA_STATIC_FACE",vals,(block,target["source_blockstate_sha"],*key),
                            {"archived_endpoint_pair":m[0]})
        if sid==1224:
            base=subset(row,("wood","facing","powered"))
            sha_=row["leaf_sha"]
            name=row["model"]
            fkey=(*subset(row,("wood","model","leaf_sha","template_sha","PNG_sha","element")),row["local_face"])
            face=one(self.shelf_faces,fkey)
            cand=[]
            if face and self.e.pinned(model_path(name),sha_) and len(self.hash_paths.get(row["template_sha"],()))==1:
                for ref,state in self.shelf_states.get(base,()):
                    if row["side_chain"]!=state["side_chain"]:
                        continue
                    if not self.e.pinned(state_path(row["wood"]+"_shelf"),state["blockstate_sha"]):
                        continue
                    if (name,sha_) in {subset(state,("body_model","body_sha")),subset(state,("front_model","front_sha"))}:
                        cand.append(ref)
                if len(cand)==1 and face[1]["UV"]==row["UV"]:
                    add("VANILLA_STATIC_FACE",{"side_chain":row["side_chain"]},(*base,*fkey,row["side_chain"]),
                        {"shelf_state":cand[0],"shelf_face":face[0]})
        if sid==1193:
            key=subset(row,("state_id","model_index","model_ref","template"))
            leaf=(model_path(row["model_ref"]),row["model_source_sha"])
            provider=self.pin(model_path(row["template"]))
            state=self.pin(state_path(row["blockstate"]))
            peers=self.rotated_projection.get(key,())
            scope=one(self.b_scope,leaf)
            if state and e.pinned(*leaf) and provider and peers and scope and (
                subset(scope[1],("geometry_provider_path","geometry_provider_sha"))==provider):
                vals={"geometry_elements":scope[1]["effective_element_instances"]}
                axes=[f"world_{axis}_{end}" for axis in "xyz" for end in ("min","max")]
                if len(peers)==int(row["projected_faces"]) and all(
                        all(p[a] and 0<=Fraction(p[a])<=16 for a in axes) for _,p in peers):
                    elt={p["element_index"] for _,p in peers}
                    if len(elt)==int(scope[1]["effective_element_instances"]):
                        vals["geometry_inside_unit_block"]="true"
                add("VANILLA_STATIC_FACE",vals,(*leaf,*provider,*state,*key),
                    {"B_effective_geometry":scope[0],"rotated_face_projections":[r for r,_ in peers]})
        if sid==1194:
            all_models=self.rotated_states.get(row["state_id"],())
            if all_models and self.pin(state_path(row["blockstate"])) and all(
                self.e.pinned(model_path(m["model_ref"]),m["model_source_sha"]) and m["properties"]==row["properties"]
                for _,m in all_models):
                add("VANILLA_STATIC_FACE",{"models":str(len(all_models)),
                    "projected_faces":str(sum(int(m["projected_faces"]) for _,m in all_models))},
                    (*self.pin(state_path(row["blockstate"])),row["state_id"]),
                    {"rotated_models":[r for r,_ in all_models]})
        if sid in self.g_d_models:
            key=subset(row,("blockstate_path","rule_index","model_path"))
            m=one(self.g_d_models[sid],key)
            if m and self.pin(key[0]) and self.pin(key[2]):
                d,g=(row,m[1]) if sid==1622 else (m[1],row)
                model=(g["model_path"],g["model_git_sha_from_prior_D_C"])
                if self.e.pinned(*model) and self.e.pinned(d["blockstate_path"],d["blockstate_sha"]):
                    condition=d["variant_key"] if d["structure"]=="variants" else json.loads(d["multipart_when"] or "null")
                    if d["structure"]==g["rule_kind"] and encoded(condition)==encoded(json.loads(g["condition_json"])):
                        if encoded(json.loads(d["original_apply"]))==encoded(json.loads(g["original_apply_json"])):
                            a="original_apply" if sid==1622 else "original_apply_json"
                            add("VANILLA_STATE_OPTION",{a:row[a]},(*key,d["blockstate_sha"],d["choice_index"],model[1]),
                                {"D_or_G_correspondence":m[0]})
        if sid in self.tables:
            verified=[p for p in self.tables[sid] if e.table(p)[1].get(loc)==row]
            recognizable=asset_key(e,row) or first_present(row,("sha256","png_sha256","source_sha256","source_sha","texture_id",
                                                              "source_png_sha256","source_file","texture_name"))
            if verified and recognizable:
                # Full body digest and exact parsed row in each archive. The address remains distinct.
                add("RETAINED_TABULAR_ROW",row,("identical-archive-record",e.info[sid][1],loc,recognizable),
                    {"same_git_blob_sources":verified})
        key=asset_key(e,row)
        if key:
            b_scope=one(self.b_scope,key)
            chain_field=next((x for x in ("parent_chain_json","parent_chain") if row.get(x,"").startswith("[")),None)
            if b_scope and chain_field and "/phase_1-2-" in e.info[sid][0]:
                chain=json.loads(row[chain_field])
                b_row=b_scope[1]
                b_path=json.loads(b_row["parent_chain_paths"])
                b_sha=json.loads(b_row["parent_chain_shas"])
                if chain and all(isinstance(x,dict) for x in chain):
                    pairs=[subset(x,("path","sha")) for x in chain]
                    if pairs==list(zip(b_path,b_sha,strict=True)) and all(e.pinned(*pin) for pin in pairs):
                        exact=True
                        refs=[b_scope[0]]
                        for x,pin in zip(chain,pairs,strict=True):
                            if "parent_ref" in x or "own_elements" in x:
                                r=self.asset_original(pin)
                                if not r:
                                    exact=False
                                    break
                                record=r[1]
                                if x.get("parent_ref")!=record.get("parent") or (
                                   "own_elements" in x and x["own_elements"] not in (
                                       len(record.get("elements",[])), None if "elements" not in record else -1)):
                                    exact=False
                                    break
                                refs.append(r[0])
                        if exact:
                            add("VANILLA_F_ARCHIVE",{chain_field:row[chain_field]},key,{"retained_source_chain":refs})
            m=one(self.c_scope,key)
            if m:
                vals={a:m[1][b] for a,b in VANILLA_C.items()}
                add("VANILLA_STAGE_C",vals,key,{"C_final":m[0]})
            records=self.style_pairs.get(str(Path(e.info[sid][0]).parent),{})
            for file_,mappings in records.items():
                m=one(mappings,key)
                if not m or m[0][0]==sid:
                    continue
                p=first_pin(e,row,PROVIDERS)
                p_other=first_pin(e,m[1],PROVIDERS)
                if p and p_other and p!=p_other:
                    continue
                if not p and not p_other and not any("E_exception" in x for x in (row,m[1])):
                    continue
                vals={k:m[1][k] for k in GEOMETRY & m[1].keys() if m[1][k] not in ("","N/A","[]")}
                add("VANILLA_F_ARCHIVE",vals,key,{"F_companion":m[0]})
        if sid in (1286,1296,1308,2506):
            key=subset(row,("game_version","texture_id","source_path","sha256"))
            fields={"width","height","pixels_total","visible_pixels","visible_pct","fully_opaque_pct","mean_alpha",
                "unique_rgb_visible","dominant_rgb","dominant_pct_visible","median_rgb","mean_luma","luma_std",
                "mean_saturation","adjacent_horizontal_delta","adjacent_vertical_delta","direction_ratio_vertical_over_horizontal",
                "left_right_seam_delta","top_bottom_seam_delta","shannon_entropy_colors_bits","png_bytes"}
            archived=[(r,m) for r,m in self.pixel_archive.get(key,()) if r[0]!=sid and
                      e.info[r[0]][1]!=e.info[sid][1] and all(m.get(f)==row.get(f) for f in fields)]
            if archived and self.pin(key[0]+"/"+key[2]):
                add("RETAINED_TABULAR_ROW",{f:row[f] for f in fields},key,{"historical_pixel_records":[r for r,_ in archived]})
        if sid in (235,258):
            if sid==258:
                key=subset(row,("source_path","source_git_sha"))
                m=one(self.trim_catalog,key)
                mapping={"elements":"els","declared_faces":"faces","rotated_elements":"rot","flat_elements":"flat",
                         "model_root":"parent","render_layer":"render"}
            else:
                key=subset(row,("path","sha"))
                m=one(self.old_mod_geom,key)
                mapping={"els":"elements","faces":"declared_faces","rot":"rotated_elements","flat":"flat_elements",
                         "parent":"model_root","render":"render_layer"}
            if m and any(self.mod_models[i][2]==key[0] for i in self.mod_model_by_sha.get(key[1],())):
                add("MOD_NATIVE_FACE",{a:m[1][b] for a,b in mapping.items() if m[1][b]},key,{"historical_geometry":m[0],"native":192})
        if sid in (751,757):
            key=subset(row,("blockstate","variant_key","model","parent_template","element_index","local_face","texture_id"))
            m=one(self.state_faces[757 if sid==751 else 751],key)
            prior=row if sid==751 else m[1] if m else {}
            if m and all(e.pinned(path,prior.get(sha_)) for path,sha_ in [
                    (state_path(key[0]),"blockstate_blob_sha1"),(model_path(key[2]),"model_blob_sha1"),
                    (model_path(key[3]),"template_blob_sha1")]):
                mapping={"local_face":"local_face","uv_original":"model_uv","uvlock":"uvlock",
                         "transform_x_deg":"state_x_deg","transform_y_deg":"state_y_deg",
                         "sampled_alpha0":"prior_R004_alpha0_UV_count"}
                if sid==757:
                    mapping={b:a for a,b in mapping.items()}
                add("VANILLA_STATIC_FACE",{a:m[1][b] for a,b in mapping.items()},key,{"retained_state_face":m[0]})
        if sid in self.mod_templates:
            vals,key,ev=self.template_face(row)
            add("MOD_NATIVE_FACE",vals,key,ev)
        elif e.info[sid][2] in ("1-1","1-2") and any(k in row for k in FACE_INDEX):
            vals,key,ev=self.vanilla_face(row)
            add("VANILLA_FACE",vals,key,ev)
        if sid in (645,683,696,1215):
            vals,key,ev=self.uv_proofs(sid,row)
            add("VANILLA_STATIC_FACE",vals,key,ev)
        if sid in (337,383):
            for f in row:
                m=self.mod_options.get(sid,{}).get((loc,f))
                if m:
                    proof[f]=m
        if sid==151:
            key=subset(row,("mod","state_id"))
            record=self.mod_state.get(key)
            if record and (record[1],record[2])==subset(row,("source_path","source_sha")):
                v={"classification":record[4],"json_rule_count":str(self.mod_rule_counts.get(record[0],0))}
                add("ARCHIVED_MOD_OPTION",v,(*key,record[1],record[2]),{"native_mod_database":192})
        pix=self.pixel_companions.get(str(Path(e.info[sid][0]).parent),{})
        pngkey=subset(row,("png_path","png_sha"))
        if sid in pix and e.pinned(*pngkey):
            fields={"width","height","first_frame_visible_pixels","first_frame_transparent_pixels",
                    "first_frame_partial_alpha_pixels","first_frame_unique_RGB","dominant_RGB"}
            for other,catalog in pix.items():
                m=one(catalog,pngkey)
                if other!=sid and m and all(row.get(k)==m[1].get(k) for k in fields):
                    add("VANILLA_F_ARCHIVE",{k:m[1][k] for k in fields},pngkey,{"F_frame_counterpart":m[0]})
        if sid==454:
            key=subset(row,("texture_id","resource_id"))
            m=one(self.mod_uv_counts,key)
            uv=number_vector(row["uv"])
            exact=self.mod_uv_native.get((row["texture_id"],uv))
            if m and exact is not None and len(uv)==4:
                u,v,x,y=uv
                if (row["reason"]=="ZERO_UV_AREA" and (u==x or v==y)) or (
                    row["reason"]=="OUTSIDE_TEXTURE_UV" and (min(uv)<0 or max(uv)>16)):
                    add("MOD_NATIVE_FACE",{"uv":row["uv"],"face_instances":str(exact)},(*key,m[1]["source_sha"],row["uv"]),
                        {"native_mod_database":192,"texture_tally":m[0]})
            if row["reason"] in ("MISSING_PINNED_PNG","MISSING_PNG_WITHOUT_FACE"):
                native=self.mod_native_textures.get(row["texture_id"])
                count=self.mod_texture_slots.get(row["texture_id"],0)
                if native and native[0]==row["resource_id"] and "MISSING" in native[1] and not native[2] and not uv:
                    add("MOD_NATIVE_FACE",{"face_instances":str(count)},(*key,native[1]),{"native_mod_database":192})
        if sid==2627:
            k=subset(row,("PNG_source_path","PNG_original_blob_SHA"))
            p=self.rect_pngs.get(k)
            vals,subject,ev=self.vanilla_face(row)
            uv=number_vector(row["measured_source_UV_rectangle"])
            m=self.rectangles.get((*k,uv))
            if p and m and subject and self.e.pinned(*k):
                n,a=m
                q,png=p
                if matches(row["original_UV_key_present"],vals.get("original_UV_key_present")):
                    reported="original_explicit_UV_if_present" if row["original_UV_key_present"].lower()=="true" else "calculated_implicit_UV_candidate"
                    if number_vector(row[reported])==uv:
                        mapping={"sampled_RGBA_pixel_count_per_face":"source_rectangle_pixels_per_face",
                                 "sampled_distinct_RGBA_colors":"measured_unique_RGBA_colors_per_region",
                                 "source_alpha0_pixels_per_face":"measured_alpha0_per_region",
                                 "source_alpha255_pixels_per_face":"measured_alpha255_per_region",
                                 "source_alpha_partial_pixels_per_face":"measured_alpha_partial_per_region",
                                 "UV_u_axis_reversed":"original_u_reversed","UV_v_axis_reversed":"original_v_reversed"}
                        vals={f:raw_scalar(a[g]) for f,g in mapping.items()}
                        vals.update({reported:row[reported],"measured_source_UV_rectangle":row["measured_source_UV_rectangle"],
                                     "original_source_image_width":str(png["decoded_RGBA_dimensions"][0]),
                                     "original_source_image_height":str(png["decoded_RGBA_dimensions"][1])})
                        add("VANILLA_FACE",vals,(*subject,*k,row[reported]),{**ev,"retained_rectangle":[2626,n],"direct_png_record":[2625,q]})
        if sid==1992:
            key=asset_key(e,row)
            g=one(self.f3_style,key)
            c=one(self.f3_c_textures,key)
            provider=first_pin(e,row,PROVIDERS)
            if key and g and c and provider==first_pin(e,g[1],PROVIDERS):
                vals={}
                geom=g[1]
                for a,b in {"geometry_tags":"tags","element_count":"element_count","face_count":"face_count",
                            "F3_visual_vs_geometry_type":"F3_visual_type",
                            "F3_visual_vs_geometry_interpretation":"F3_visual_vs_geometry_interpretation"}.items():
                    if b in geom:
                        vals[a]=geom[b]
                originals=json.loads(c[1]["F_original_PNG_paths_sha_json"])
                originals_keys={(r["path"],r["sha"]) for r in originals if self.e.pinned(r["path"],r["sha"])}
                frames=json.loads(row["PNG_path_sha_firstframe_json"] or "[]")
                sources=[]
                for f in frames:
                    pin=(f["path"],f["sha"])
                    seen=one(self.f3_frame_paths,pin)
                    if seen and pin in originals_keys and f["first_frame_sha256"]==seen[1]["first_frame_RGBA_SHA256"]:
                        sources.append(seen[0])
                if len(sources)==len(frames):
                    if frames and geom["F3_source_observed"].startswith("YES_") and int(geom["F3_linked_PNG_count"])==len(frames):
                        vals["F3_source_visual_status"]="FIRST_FRAME_PNG_VISUAL_LINK_VERIFIED"
                    vals.update(unique_bound_C_png=str(len(originals_keys)),observed_first_frame_png=str(len(sources)))
                    if frames and all("alpha" in f for f in frames):
                        coverage=[Fraction(f["alpha"]) for f in frames]
                        for column,target in (("alpha_coverage_min",min(coverage)),("alpha_coverage_max",max(coverage))):
                            if row[column] and Fraction(row[column])==target:
                                vals[column]=row[column]
                add("VANILLA_F_ARCHIVE",vals,(*key,*(provider or ())),{"F3_style":g[0],"F_C_texture":c[0],"first_frame_refs":sources})
        if sid in (1993,2047):
            if sid==1993:
                key=subset(row,("original_PNG_path","original_PNG_git_sha","original_RGBA_SHA256","first_frame_RGBA_SHA256"))
                m=one(self.style_png_audit,key)
                if m:
                    p=m[1]
                    vals={"full_dimensions":p["full_width"]+"x"+p["full_height"],
                          "first_frame_dimensions":p["first_frame_width"]+"x"+p["first_frame_height"],
                          "first_frame_alpha_coverage":p["alpha_covered"],"partial_alpha_pixels":p["partly_transparent_pixels"],
                          "avg_visible_RGB":p["avg_visible_RGB"]}
            else:
                key=subset(row,("path","source_git_sha","source_RGBA_SHA256","first_frame_sha256"))
                m=one(self.style_png,key)
                if m:
                    p=m[1]
                    full=p["full_dimensions"].split("x")
                    frame=p["first_frame_dimensions"].split("x")
                    vals={"full_width":full[0],"full_height":full[1],"first_frame_width":frame[0],"first_frame_height":frame[1],
                          "alpha_covered":p["first_frame_alpha_coverage"],"partly_transparent_pixels":p["partial_alpha_pixels"],
                          "avg_visible_RGB":p["avg_visible_RGB"]}
                    if int(frame[1]) and int(full[1]) % int(frame[1])==0:
                        vals["approx_frame_count"]=str(int(full[1])//int(frame[1]))
            if m and self.e.pinned(*key[:2]):
                add("VANILLA_F_ARCHIVE",vals,key,{"F3_frame_pair":m[0]})
        return proof

    def json_proof(self,sid,obj,tokens):
        if sid in (32,33):
            return self.mod_options.get(sid,{}).get(tuple(tokens))
        if len(tokens)==2 and isinstance(obj,list) and tokens[0].isdigit():
            row=obj[int(tokens[0])]
            if isinstance(row,dict):
                key=subset(row,("png_path","png_sha"))
                group=str(Path(self.e.info[sid][0]).parent.parent)
                fields={"width","height","first_frame_visible_pixels","first_frame_transparent_pixels",
                        "first_frame_partial_alpha_pixels","first_frame_unique_RGB","dominant_RGB"}
                peers=self.pixel_companions.get(group,{})
                if tokens[1] in fields and self.e.pinned(*key):
                    for catalog in peers.values():
                        m=one(catalog,key)
                        if m and all(row.get(k)==m[1].get(k) for k in fields):
                            return "VANILLA_F_ARCHIVE",[*key,tokens[1]],{"F_frame_counterpart":m[0]}
        if len(tokens)==3:
            m=self.f_replay.get(sid,{}).get(tuple(tokens[:2]))
            if m and tokens[2] in GEOMETRY|{"D_original_rule_choices","D_blockstate_paths_json","C_prior_face_rows",
                                          "F_PNG_unique_count","unresolved_slots_json","source_confidence"}:
                key,match,provider=m
                f=tokens[2]
                value=get_json_value(obj,tokens)
                if f in match[1] and matches(raw_scalar(value),match[1][f]):
                    return "VANILLA_F_ARCHIVE",[*key,*(provider or ()),f],{"F_companion":match[0]}
        if len(tokens)>=3:
            for end in range(len(tokens)-1,max(len(tokens)-4,0),-1):
                objpart=get_json_value(obj,tokens[:end])
                if not isinstance(objpart,dict) or not any(k in objpart for k in FACE_INDEX):
                    continue
                try:
                    values,key,ref=self.vanilla_face(raw_fields(objpart))
                except (ArithmeticError,ValueError,TypeError,KeyError):
                    continue
                field=tokens[end]
                if key and field in values and field in objpart:
                    value=objpart[field]
                    if matches(raw_scalar(value),values[field]):
                        return "VANILLA_FACE",[*key,*tokens[end:]],ref
        # Within a source snapshot a recorded parent object can name the original state.
        if len(tokens)>=5 and tokens[0] in ("rows","records") and tokens[2] in ("analysis","choices"):
            outer=get_json_value(obj,tokens[:2])
            state=first_pin(self.e,outer,(("path","sha"),("path","expected_git_sha")))
            off=4 if tokens[2]=="analysis" and tokens[3]=="choices" else 3
            if state and len(tokens)>off+1 and tokens[off].isdigit():
                choice=get_json_value(obj,tokens[:off+1])
                model=choice.get("model_path")
                key=(*state,choice.get("kind"),str(choice.get("rule_index")),str(choice.get("alternative_index")),model)
                peers=self.g_rules.get(key,())
                raw=choice.get("apply")
                if not peers or not isinstance(raw,dict) or not self.pin(model or ""):
                    return None
                match=[(ref,r) for ref,r in peers if ref[0]!=sid and encoded(json.loads(r["raw_apply_json"]))==encoded(raw)
                       and encoded(json.loads(r["condition_json"]))==encoded(choice.get("condition"))]
                rest=tokens[off+1:]
                if match and len(rest)==2 and rest[0]=="explicit" and rest[1] in ("x","y","uvlock","weight"):
                    flag=rest[1]+"_key_present"
                    if all(r[flag].lower()==raw_scalar(get_json_value(obj,tokens)) for _,r in match):
                        return "VANILLA_STATE_OPTION",[*key,*rest],{"alternate_state_option_refs":[r for r,_ in match]}
        return None


def review_group(e, index, sid, entries):
    path,blob,stage,fmt=e.info[sid]
    json_root=e.obj(sid) if fmt=="JSON" and not path.endswith(".jsonl") else None
    json_lines=e.jsonl(sid) if fmt=="JSON" and path.endswith(".jsonl") else None
    loc_current=None
    rules={}
    found=[]
    holds=Counter()
    for sec,loc,col,field,pointer,value,before in entries:
        proof=None
        if sec=="table" and fmt=="TABLE":
            if loc_current!=loc:
                tab=e.table(sid)
                row=tab[1][loc]
                try:
                    rules=index.table_proofs(sid,loc,row)
                    row_error=None
                except (ArithmeticError,ValueError,KeyError,IndexError,TypeError) as error:
                    rules={}
                    row_error=type(error).__name__
                loc_current=loc
            require(tab[0][col]==field and row[field]==value,(sid,loc,field,"stored value differs"))
            proof=rules.get(field)
            reason="no corroborating record for the subject and exact field value" if not row_error else "field-format or evidence-row conflict: "+row_error
        elif pointer and sec in ("json","jsonl") and (json_root is not None or json_lines is not None):
            obj=json_lines[loc] if json_lines is not None else json_root
            tokens=pointer_tokens(pointer)
            require(encoded(get_json_value(obj,tokens))==encoded(json.loads(value)), (sid,loc,pointer,"JSON value differs"))
            proof=index.json_proof(sid,obj,tokens)
            reason="no pinned parent object and pointer counterpart"
        elif sec.startswith("table:"):
            try:
                proof=index.native_proof(sid,sec,loc,field,value)
            except sqlite3.Error as error:
                reason="native SQLite comparison unavailable: "+type(error).__name__
            else:
                reason="no agreed native table primary key and complete row in a second revision"
        else:
            reason="no applicable structured evidence contract"
        if proof:
            found.append([sid,sec,loc,col,pointer,value,before,*proof])
        else:
            holds[reason]+=1
    return found,holds


def scan(base, database, folder):
    require(sha(base)==BASE12,"exact Bulk12 checkpoint")
    e=Evidence(base)
    idx=Indexes(e,folder)
    c=sqlite3.connect(database)
    c.executescript("""create table if not exists candidates(source_id integer,section text,locator text,
                        address text,line text,primary key(source_id,section,locator,address)) without rowid;
                        create table if not exists reviewed(source_id integer primary key,n integer,holds text,error text);""")
    groups=c.execute("select p.source_id,count(*) n from pending p left join reviewed r using(source_id) "
                     "where r.source_id is null group by 1 order by case when p.source_id in (32,337,454,1992,2047,2316,2627,2737) "
                     "then 0 else 1 end,n desc,p.source_id").fetchall()
    for ordinal,(sid,count) in enumerate(groups,1):
        try:
            rows,reasons=review_group(e,idx,sid,c.execute(
                "select section,locator,column_index,field,pointer,value,bulk11_status from pending where source_id=? "
                "order by section,locator,column_index,pointer",(sid,)))
            require(len(rows)+sum(reasons.values())==count,(sid,"reviewed count"))
        except (ValueError,IndexError,KeyError,TypeError,ArithmeticError,sqlite3.Error,csv.Error) as error:
            with c:
                c.execute("insert into reviewed values(?,0,?,?)",(sid,"{}",repr(error)))
            print("source deferred",sid,repr(error),flush=True)
            continue
        with c:
            c.executemany("insert into candidates values(?,?,?,?,?)",
                          ((r[0],r[1],r[2],encoded(r[3:5]),encoded(r)) for r in rows))
            c.execute("insert into reviewed values(?,?,?,null)",(sid,count,encoded(dict(reasons))))
        if rows or ordinal%100==0:
            print("group",ordinal,"/",len(groups),"source",sid,"examined",count,"candidates",len(rows),flush=True)
    (folder/"evidence_blobs.json").write_text(encoded({s:e.info[s][1] for s in sorted(e.checked)})+"\n")
    print(c.execute("select count(*),sum(n),count(error) from reviewed").fetchone(),
          c.execute("select count(*) from candidates").fetchone(),flush=True)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline",type=Path)
    p.add_argument("catalog",type=Path)
    p.add_argument("work",type=Path)
    a=p.parse_args()
    scan(a.baseline,a.catalog,a.work)
