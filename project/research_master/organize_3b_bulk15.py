"""Identify retained research positions by corroborating existing source ledgers."""
import argparse
import csv
import json
import re
import sqlite3
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from organize_3b_bulk12 import Evidence, encoded, get_json_value, model_path, pointer_tokens, readonly, require, sha
from prepare_3b_bulk14 import Indexes, matches, number_vector, raw_fields, raw_scalar, subset

BASE = "af7717d03db2d136f9c5122e680a0403cc35631c7e9c0fa4315659a2e1c3af55"
TOTAL = 3815547
PENDING = 318212
CONTRACTS = {
    "ARCHIVE_PROJECTION": "Exact field projection from a matching archived record with the same pinned asset and qualifiers.",
    "STATIC_RULE_OPTION": "Legacy state projection checked against retained rule, alternative, position and seed evidence.",
    "GEOMETRY_CACHE": "Model and provider verified by pinned source definitions with effective geometry and face records.",
    "STATIC_PIXEL_PROJECTION": "Archived pixel or seam observation cross-checked against an independent retained projection.",
    "RECTANGLE_PIXEL_RECORD": "Pinned texture and UV rectangle matched to the same archived measurement row.",
    "MOD_NATIVE_GEOMETRY": "Stored mod model relationship joined by provider, element, case and original native keys.",
    "SLOT_BINDING": "Face texture slot traced through the pinned leaf-to-provider source chain.",
    "NATIVE_LEDGER_EXPORT": "The exact retained tabular export matches the versioned native SQLite row by its full primary key.",
    "BINARY_SOURCE_RECORD": "Archived PNG metrics agree with paired decoded metrics scoped to the same pinned original and frame.",
    "PINNED_REPORT_RECORD": "Explicit reported observation shares the same unique subject and detailed fields in the cited archive.",
}

UNKNOWN = re.compile(r"^(?:\s*$|unknown$|n/?a$|null$|none$|not[_ ]|unverified$|unresolved$|pending$|missing$)",re.I)
SAFETY_FIELDS = re.compile(r"(runtime|in_game|ingame|render|complete|verified|status|claim|narrative|note|hypothesis|interpretation|confidence|report)",re.I)
COORD_KEYS = ("element_index","source_element_index","element","element_id","face_direction","direction","local_face",
              "source_face","face_side","side","face","frame","vertex","vertex_index","corner","slot","option_index",
              "alternative_index","variant_index","rule_index","state_id","state_key","case","scenario","facing",
              "mask_decimal","panel","world_face","width","height")
ANCHOR_PATHS = ("model_full_source_path","full_source_path","leaf_path","leaf_source_path","leaf_model_path",
                "model_path","source_model_path","source_path","original_PNG_path","source_PNG_path","png_path","blockstate_path","path")
ALIAS = {
    "original_p_n_g_path":"png_path", "original_p_n_g_git_sha":"png_sha",
    "png_git_blob_sha":"png_sha", "source_model_blob_sha":"model_sha",
    "element":"element_index", "source_element_index":"element_index", "element_id":"element_index",
    "face_side":"face_direction", "side":"face_direction", "face":"face_direction", "local_face":"face_direction", "direction":"face_direction",
    "original_explicit_uv":"original_uv", "original_uv_if_present":"original_uv",
}
QUALIFIER_GROUPS = (
    ("element", "element_index", "source_element_index", "element_id"),
    ("face", "direction", "local_face", "face_side", "face_direction", "side"),
    ("rule_index", "source_rule_index"),
    ("option_index", "alternative_index", "variant_index", "choice_index"),
    ("state_id", "state_key", "variant_key", "state", "property"),
    ("frame", "frame_index"), ("vertex", "vertex_index"), ("slot", "texture_slot"),
    ("facing",), ("mask_decimal", "mask"), ("world_face",), ("case", "scenario"),
    ("corner",), ("panel",), ("seam",), ("x","block_x"), ("y","block_y"), ("z","block_z"),
    ("u",), ("v",), ("level",), ("byte_offset",), ("sequence_index",),
)


def clean_key(name):
    return re.sub(r"[^a-z0-9]+","_",name.lower()).strip("_")


def canonical_field(name):
    key=clean_key(name)
    return ALIAS.get(key,key)


def family(path):
    part=path.split("/")
    if "/vanilla_models/v" in path:
        return "historical_vanilla_models"
    if "/vanilla_textures/by_stage/" in path:
        return "/".join(part[:4])
    if "/furniture_mods/v" in path:
        return "/".join(part[:2])
    if len(part)>3:
        return "/".join(part[:3])
    return None


def normal(value):
    # Only canonicalize representations the archived table formats are known to vary on.
    if isinstance(value,str) and value[:1] in "[{":
        try:
            return ("json",encoded(json.loads(value)))
        except ValueError:
            pass
    if isinstance(value,(list,dict)):
        return ("json",encoded(value))
    return ("scalar",raw_scalar(value))


def normalized_row(row):
    out={}
    for f,v in row.items():
        n=canonical_field(f)
        val=normal(v)
        if n in out and out[n]!=val:
            out[n]=None
        else:
            out[n]=val
    return out


def unique_index(records, key):
    result={}
    for ref,row in records:
        k=key(row)
        if k is not None:
            result[k]=None if k in result else (ref,row)
    return result


def walk_objects(value,tokens=()):
    if isinstance(value,dict):
        yield tokens,value
        for key, child in value.items():
            if isinstance(child,(dict,list)):
                yield from walk_objects(child,(*tokens,key))
    elif isinstance(value,list):
        for i,child in enumerate(value):
            if isinstance(child,(dict,list)):
                yield from walk_objects(child,(*tokens,str(i)))


def sha_values(obj):
    for name,value in obj.items():
        if isinstance(value,str) and ("sha" in name.lower() or "blob" in name.lower() or "hash" in name.lower()):
            if re.fullmatch("[0-9a-f]{40}",value):
                yield value


class ArchiveIndex:
    def __init__(self,e,indexes,held_ids):
        self.e=e
        self.indexes=indexes
        self.held_ids=held_ids
        self.data=defaultdict(list)
        self.checked=set()
        self.report_conflicts=0
        # Restrict the generic projections to archived study directories and pinned source rows.
        for sid,(path,_,stage,fmt) in e.info.items():
            if fmt not in ("TABLE","JSON") or not family(path):
                continue
            if not (stage in ("1-1","1-2","1-3","1-4","1-5")):
                continue
            if path.endswith((".jsonl",".jsonl.gz")):
                continue
            try:
                rows=self.rows(sid,fmt)
                checked=False
                for loc,row in rows:
                    key=self.signature(path,row)
                    if key:
                        self.data[key].append((sid,loc,normalized_row(row)))
                        checked=True
                if checked:
                    self.checked.add(sid)
            except (ValueError,TypeError,KeyError,AttributeError,IndexError,csv.Error,UnicodeError,sqlite3.Error):
                continue

    def rows(self,sid,fmt):
        if fmt=="TABLE":
            f,rows=self.e.table(sid)
            return rows.items()
        return walk_objects(self.e.obj(sid))

    def signature(self,path,row):
        hashes=set(sha_values(row))
        if not hashes:
            return None
        domain=family(path)
        values=set()
        for field in ANCHOR_PATHS:
            p=row.get(field)
            if not isinstance(p,str):
                continue
            if p.startswith("assets/minecraft/"):
                p="1.21.11/"+p
            for h in self.indexes.path_hashes.get(p,()):
                if h in hashes:
                    values.add((p,h))
        # Ambiguous rows that mention more than one asset require explicit field-level rules.
        if len(values)!=1:
            return None
        pin,=values
        quals=[]
        for aliases in QUALIFIER_GROUPS:
            present=[normal(row[f]) for f in aliases if f in row and row[f] not in (None,"")]
            if len(set(present))>1:
                return None
            if present:
                quals.append((aliases[0],present[0]))
        # Row-level scope can be borrowed only for the same dimensional context.
        if any(k in row for k in ("face","face_side","element_index","source_element_index")) and not quals:
            return None
        return domain,pin,tuple(quals)

    @lru_cache(maxsize=16000)
    def project(self,sid,loc):
        path,_,_,fmt=self.e.info[sid]
        row=self.e.table(sid)[1][loc] if fmt=="TABLE" else get_json_value(self.e.obj(sid),list(loc))
        key=self.signature(path,row)
        if key is None:
            return {},False
        there=self.data.get(key,())
        if sum(s==sid for s,_,_ in there)!=1:
            return {},False
        current=normalized_row(row)
        proven={}
        conflict=set()
        own={}
        other_groups=Counter(s for s,_,_ in there)
        for other,other_loc,other_row in there:
            if other==sid or other_groups[other]!=1:
                continue
            common=current.keys()&other_row.keys()
            matches_={k for k in common if current[k] is not None and current[k]==other_row[k]
                      and not UNKNOWN.search(str(current[k][1])) and not SAFETY_FIELDS.search(k)}
            # Require agreement beyond the path/hash pair; reject incompatible numeric/coordinate claims.
            contextual={k for k in matches_ if not any(word in k for word in ("path","sha","blob","model","source","name","priority","game_version"))}
            if len(contextual)<3:
                continue
            differing={k for k in common if current[k] is not None and other_row[k] is not None
                       and current[k]!=other_row[k] and not SAFETY_FIELDS.search(k)
                       and not any(word in k for word in ("sha","source","evidence","path","version","round","priority"))}
            if differing:
                conflict.update(differing)
                continue
            for f,v in row.items():
                if canonical_field(f) in matches_ and not isinstance(v,dict):
                    own.setdefault(f,[]).append([other,list(other_loc) if isinstance(other_loc,tuple) else other_loc])
        for field,refs in own.items():
            if canonical_field(field) not in conflict:
                proven[field]=("ARCHIVE_PROJECTION",[key[1],key[2],field],{"archive_rows":refs[:4]})
        return proven,bool(conflict)


class Crosswalks:
    def __init__(self,e,paths):
        self.e=e
        self.i=Indexes(e,paths)
        self.model_rows=unique_index(e.rows((1394,)),lambda r:subset(r,("full_source_path","git_blob_sha")))
        self.asset_pins=self.i.path_hashes
        self.parent_cache={}
        self.g_rows={}
        for sid in e.select(lambda p,f:f=="JSON" and "/source_batches/" in p and "/phase_1-2-G/" in p):
            if e.info[sid][0].endswith(".json"):
                for n,row in enumerate(e.obj(sid).get("records",())):
                    a=row.get("content")
                    path=row.get("path")
                    h=row.get("expected_git_sha")
                    if isinstance(a,dict) and path and h and h==row.get("git_sha_computed")==row.get("connector_git_sha"):
                        if e.pinned(path,h):
                            self.g_rows.setdefault((path,h),[]).append(([sid,"records",n],a))
        self.seed=unique_index(e.rows((703,)),lambda r:subset(r,("x","y","z")))
        self.slots=unique_index(e.rows((688,)),lambda r:subset(r,("block","property","variant_index")))
        self.odds=unique_index(e.rows((693,)),lambda r:subset(r,("block","property","canonical_variant_key")))
        self.edges=unique_index(e.rows((884,)),lambda r:subset(
            r,("texture_id","boundary","rotation_left_or_top_image_cw_deg","rotation_right_or_bottom_image_cw_deg")))
        self.panel_metrics=unique_index(e.rows((904,)),lambda r:r["panel"])
        self.corners=unique_index(e.rows((907,)),lambda r:subset(r,("texture_id","facing","screen_x","screen_y")))
        self.world_faces=unique_index(e.rows((903,)),lambda r:subset(r,("texture_id","placed_facing","world_face_normal")))
        self.r05_points=defaultdict(list)
        for ref,r in e.rows((909,)):
            for side in ("first","second"):
                key=(r["texture_id"],r[side+"_original_png_x"],r[side+"_original_png_y"])
                self.r05_points[key].append((ref,side,r[side+"_RGBA"]))
        self.r05_sides=unique_index(e.rows((913,)),lambda r:subset(r,("texture_id","world_face","placed_facing","assumed_UV_CW_sign")))
        self.tex03_prior=unique_index(e.rows((742,)),lambda r:subset(r,("texture_id","model_blob_sha1","element_index","face","slot")))
        self.tex03_state=unique_index(e.rows((751,)),lambda r:subset(
            r,("blockstate","variant_key","model","parent_template","element_index","local_face","texture_id")))
        self.tex03_projected=unique_index(e.rows((757,)),lambda r:subset(
            r,("blockstate","variant_key","model","parent_template","element_index","local_face","texture_id")))
        self.texture_rects=defaultdict(list)
        for sid in (2615,2626,2645):
            obj=e.obj(sid)
            for n,rec in enumerate(obj.get("records",obj.get("rectangles",[]))):
                path=first(rec,"source_PNG_path","source_png_path","source_path")
                h=first(rec,"source_png_git_blob_sha","original_png_git_blob_sha","git_blob_sha","source_png_sha")
                uv=first(rec,"original_explicitUV","UV_coordinates","source_UV_coordinates","ordered_UV_rectangle","original_explicit_UV","original_explicit_uv","UV_rectangle")
                if path and h and isinstance(uv,list) and e.pinned(path,h):
                    self.texture_rects[path,h,tuple(uv)].append(([sid,n],rec))
        self.shelf_json=e.obj(2675)
        self.shelf_source=self.shelf_json["originals"][0]
        self.shelf=unique_index((( (2675,n),r) for n,r in enumerate(self.shelf_json["bookshelf"]["entries"])),
                                lambda r:(r["facing"],str(r["occupancy_mask_decimal"])))
        self.shelf_table=unique_index(e.rows((995,)),lambda r:subset(r,("facing","mask_decimal")))
        self.f3_unbound=unique_index(e.rows((1995,)),lambda r:subset(r,("model_path","model_sha")))
        self.f3_main=unique_index(e.rows((1992,)),lambda r:subset(r,("model_path","model_sha")))
        self.mod_elements={(key,str(i)):rest for key,i,*rest in self.i.mod.execute(
            "select provider_key,element_index,source_from,source_to,rotated_bbox,part_candidate,part_evidence from element")}
        self.mod_geometry={key:(p,n,f) for key,p,n,f in self.i.mod.execute(
            "select model_key,provider_key,element_instances,face_instances from geometry")}
        self.mod_faces=defaultdict(list)
        for provider,i,direction,slot in self.i.mod.execute("select provider_key,element_index,direction,slot from face"):
            self.mod_faces[provider,str(i)].append((direction,slot))
        self.mod_case_opts={(case,str(rule),provider,str(i)) for case,rule,provider,i in self.i.mod.execute(
            "select sample_id,rule_index,provider_key,element_index from sample_part")}
        self.native_compare=unique_index(e.rows((138,)),lambda r:r["source_key"])

    def pin(self,p):
        return self.i.pin(p)

    def original(self,pin):
        exact=self.i.asset_original(pin)
        direct=self.g_rows.get(pin,())
        if exact:
            if direct and any(encoded(o)!=encoded(exact[1]) for _,o in direct):
                return None
            return exact
        if direct and len({encoded(v) for _,v in direct})==1:
            return direct[0]
        return None

    @lru_cache(maxsize=8000)
    def chain(self,pin):
        result=[]
        paths=set()
        while pin and pin[0] not in paths:
            d=self.original(pin)
            if not d:
                return ()
            result.append((pin,*d))
            paths.add(pin[0])
            parent=d[1].get("parent")
            if parent is None:
                return tuple(result)
            pin=self.pin(model_path(parent.removeprefix("block/")))
        return ()

    @lru_cache(maxsize=8000)
    def geometry(self,pin):
        row=self.model_rows.get(pin)
        chain=self.chain(pin)
        if not row or not chain:
            return None
        ref,record=row
        actual=[x[0] for x in chain]
        expected=list(zip(json.loads(record["parent_chain_paths"]),json.loads(record["parent_chain_shas"]),strict=True))
        if expected!=actual:
            return None
        leaf=chain[0][2]
        provider=next((x for x in chain if "elements" in x[2]),None)
        elem=provider[2]["elements"] if provider else []
        if provider and tuple(provider[0])!=subset(record,("geometry_provider_path","geometry_provider_sha")):
            return None
        faces=[v for x in elem for v in x["faces"].values()]
        dim=[[abs(b-a) for a,b in zip(x["from"],x["to"],strict=True)] for x in elem]
        own=leaf.get("elements",[])
        data={
            "original_own_elements":len(own),"original_own_faces":sum(len(x["faces"]) for x in own),
            "effective_element_applications":len(elem),"effective_face_applications":len(faces),
            "effective_original_explicitUV_faces":sum("uv" in f for f in faces),
            "effective_original_implicitUV_faces":sum("uv" not in f for f in faces),
            "effective_rotated_element_applications":sum("rotation" in x for x in elem),
            "effective_zero_thickness_element_applications":sum(0 in d for d in dim),
            "axis_dim_per_element":dim, "B_element_face_sum":len(faces),"applied_elements":len(elem),
            "zero_thickness_elements":sum(0 in d for d in dim),"thin_le_1_elements":sum(min(d)<=1 for d in dim),
            "outside_bounds_elements":sum(any(a<0 or a>16 for a in x["from"]+x["to"]) for x in elem),
            "source_parent":leaf.get("parent"),"raw_parent_ref":leaf.get("parent"),
            "leaf_declares_elements":bool(own),
        }
        if elem:
            lo=[min(min(x["from"][a],x["to"][a]) for x in elem) for a in range(3)]
            hi=[max(max(x["from"][a],x["to"][a]) for x in elem) for a in range(3)]
            data.update(bbox_min=lo,bbox_max=hi,bbox_extent=[b-a for a,b in zip(lo,hi,strict=True)])
        for field, original in (("effective_element_applications","effective_element_instances"),
                                ("effective_face_applications","effective_face_declaration_refs"),
                                ("effective_zero_thickness_element_applications","zero_thickness_elements")):
            if str(data[field])!=record[original]:
                return None
        return data,chain,provider,{"B_effective_geometry":ref,"source_definitions":[r for _,r,_ in chain]}

    def texture_binding(self,pin,provider_pin,direction,ordinal):
        g=self.geometry(pin)
        if not g or not g[2] or g[2][0]!=provider_pin:
            return None
        vals,chain,provider,evidence=g
        elements=provider[2]["elements"]
        if not 0<=ordinal<len(elements):
            return None
        face=elements[ordinal]["faces"].get(direction)
        if not face or "texture" not in face:
            return None
        tex=face["texture"]
        aliases=[]
        while tex.startswith("#"):
            slot=tex[1:]
            if slot in aliases:
                return None
            aliases.append(slot)
            tex=next((obj["textures"][slot] for _,_,obj in chain if slot in obj.get("textures",{})),None)
            if not tex:
                return None
        ref=tex.removeprefix("minecraft:")
        if not ref.startswith(("block/","entity/","item/")):
            return None
        png="1.21.11/assets/minecraft/textures/"+ref+".png"
        texture=self.pin(png)
        if not texture:
            return None
        return aliases,texture,face,evidence

    def rule_proofs(self,sid,loc,row):
        proofs={}
        conflicts=False
        def add(rule,key,vals,evidence):
            nonlocal conflicts
            for f,val in vals.items():
                if f not in row or val is None:
                    continue
                expected=raw_scalar(val)
                if matches(row[f],expected):
                    proofs.setdefault(f,(rule,[*key,f],evidence))
                elif row[f] and expected:
                    conflicts=True
        pin=pair(self.e,row)
        if pin and "/vanilla_models/" in self.e.info[sid][0]:
            g=self.geometry(pin)
            if g:
                vals,chain,provider,evidence=g
                dest_path=first(row,"geometry_provider_path","geometry_source_path","geometry_provider")
                dest_sha=first(row,"geometry_provider_sha","geometry_source_sha","provider_git_sha")
                provider_ok=not dest_path or provider and provider[0]==(dest_path,dest_sha)
                if provider_ok:
                    static={**vals}
                    text=[" > ".join(Path(p[0]).stem for p,_,_ in chain[:n]) for n in range(2,len(chain)+1)]
                    if row.get("parent_chain") in text:
                        static["parent_chain"]=row["parent_chain"]
                    if sid==1858:
                        style=unique_index_cached(self.e,1878,("source_path","git_blob_sha")).get(pin)
                        if style:
                            static["geometry_tags"]=style[1]["geometry_tags"]
                            static["primary_archetype"]=style[1]["primary_geometry_archetype"]
                            evidence={**evidence,"style_row":style[0]}
                    add("GEOMETRY_CACHE",pin,static,evidence)
        if sid in (2138,2139,2140,2141):
            provider=subset(row,("provider_path","provider_sha"))
            ordinal=int(row["element_index"])
            hit=self.texture_binding(pin,provider,row["face_direction"],ordinal) if pin else None
            if hit:
                aliases,texture,face,details=hit
                if encoded(face)==encoded(json.loads(row["face_raw_json"])) and face["texture"]==row["face_texture_original"]:
                    add("SLOT_BINDING",(*pin,*provider,ordinal,row["face_direction"],*texture),
                        {"texture_alias_chain":"->".join(aliases),"resolved_source_texture_path":texture[0]},details)
        if sid==704:
            p=subset(row,("x","y","z"))
            seed=self.seed.get(p)
            group=row["group"]
            block,prop=(group,"") if group=="stone" else ("deepslate","axis="+group[-1])
            slot=self.slots.get((block,prop,row["selected_variant_index"]))
            if seed and slot and self.e.pinned(*subset(slot[1],("source_json_path","source_git_blob"))):
                if seed[1]["default_blockstate_seed_signed_long"]==row["source_default_block_state_seed"] and (
                    seed[1]["weighted_nextInt_4_slot"]==row["selected_variant_index"]==row["source_first_random_slot"]):
                    original=slot[1]
                    outcome="|".join(original[k] for k in ("source_model","x","y","z","uvlock"))
                    odds=self.odds.get((block,prop,outcome))
                    vals={"source_first_random_slot":seed[1]["weighted_nextInt_4_slot"],
                          "selected_x":original["x"],"selected_y":original["y"],"selected_z":original["z"],
                          "uvlock":original["uvlock"],"model_declared_weight":original["effective_weight"],
                          "conditional_probability_slot":original["probability_if_uniform_bounded_random"],
                          "actual_game_model_render_observed":seed[1]["game_runtime_observed"]}
                    refs={"position_seed":seed[0],"weighted_slot":slot[0]}
                    if odds:
                        vals["collapsed_structural_outcome_probability"]=odds[1]["probability_if_uniform_bounded_random"]
                        refs["weighted_outcome"]=odds[0]
                    add("STATIC_RULE_OPTION",(*p,block,prop,original["source_git_blob"],row["selected_variant_index"]),vals,refs)
        if sid==889:
            positions=subset(row,("tl_image_cw","tr_image_cw","bl_image_cw","br_image_cw"))
            tex=row["texture_id"]
            pin=self.pin("1.21.11/assets/minecraft/textures/block/"+tex+".png")
            edges=((0,1,"horizontal","top_horizontal_mae"),(2,3,"horizontal","bottom_horizontal_mae"),
                   (0,2,"vertical","left_vertical_mae"),(1,3,"vertical","right_vertical_mae"))
            measured={}
            refs=[]
            l1=0
            exact=0
            for a,b,axis,name in edges:
                m=self.edges.get((tex,axis,positions[a],positions[b]))
                if m:
                    refs.append(m[0]); l1+=int(m[1]["abs_channel_delta_sum_over_48"]);exact+=int(m[1]["exact_equal_rgb_pixel_pairs_out_of_16"])
                    measured[name]=f"{float(m[1]['rgb_mae']):.6f}"
            if len(refs)==4 and pin:
                measured.update(mean_four_edge_rgb_mae=f"{l1/192:.6f}",exact_matching_full_rgb_pairs_out_of_64=exact)
                add("STATIC_PIXEL_PROJECTION",(*pin,*positions),measured,{"edge_pairs":refs})
        if sid in (751,757):
            self.tex03(sid,row,add)
        if sid in (995,):
            m=self.shelf.get(subset(row,("facing","mask_decimal")))
            if m:
                obj=m[1]
                src=subset(self.shelf_source,("full_source_path","git_blob_sha"))
                models=[obj["base_model"],*obj["slot_model_names"]]
                if self.e.pinned(*src) and all(self.pin(model_path(x)) for x in models):
                    fields={"base_model":models[0].removeprefix("minecraft:block/"),
                            "model_count":obj["matching_rule_count"],"body_uvlock":obj["base_uvlock_declared"],
                            "overlay_uvlock":"unspecified","yaw_degrees":obj["applied_y_rotation"]}
                    fields.update({f"slot{n}":v.removeprefix("minecraft:block/") for n,v in enumerate(models[1:])})
                    add("STATIC_RULE_OPTION",(*src,row["facing"],row["mask_decimal"],obj["matching_rule_indices"]),fields,
                        {"shelf_original_row":m[0]})
        if sid==1992:
            pin=subset(row,("model_path","model_sha"))
            peer=self.f3_unbound.get(pin)
            if peer and self.e.pinned(*pin) and all(peer[1][k]==row[k] for k in (
                "geometry_provider_path","geometry_provider_sha","element_count","face_count","E_exception","D_direct_selected")):
                add("PINNED_REPORT_RECORD",pin,{f:peer[1][f] for f in ("F3_source_visual_status","F3_visual_vs_geometry_interpretation")},
                    {"F3_unbound_detail":peer[0]})
        if sid in (138,149,170):
            self.native(sid,row,add)
        if sid==2616:
            self.rect_proof(row,add)
        if sid==909:
            self.top_seam(loc,row,add)
        self.later_ledger_proofs(sid,loc,row,add)
        self.retained_proofs(sid,loc,row,add)
        self.application_proofs(sid,loc,row,add)
        return proofs,conflicts

    def tex03(self,sid,row,add):
        k=subset(row,("blockstate","variant_key","model","parent_template","element_index","local_face","texture_id"))
        state=self.tex03_state.get(k)
        if not state:
            return
        ref,s=state
        p=(model_path(s["parent_template"]),s["template_blob_sha1"])
        leaf=(model_path(s["model"]),s["model_blob_sha1"])
        state_pin=("1.21.11/assets/minecraft/blockstates/"+s["blockstate"]+".json",s["blockstate_blob_sha1"])
        png=self.pin("1.21.11/assets/minecraft/textures/block/"+s["texture_id"]+".png")
        prior=self.tex03_prior.get((s["texture_id"],p[1],s["element_index"],s["local_face"],s["slot"]))
        if not (png and prior and all(self.e.pinned(*a) for a in (p,leaf,state_pin))):
            return
        r,t=prior
        if s["uv_original"]!=t["uv_original"] or s["sampled_alpha0"]!=t["sampled_alpha0"]:
            return
        values={}
        if sid==751:
            values.update(sampled_texels=t["sampled_texels"],sampled_alpha255=t["sampled_alpha255"],
                          transparent_face=int(t["sampled_alpha0"])>0)
        else:
            if (row["model_uv"],row["user_template_git_blob_sha1"],row["state_y_deg"],row["state_x_deg"])!=(
                t["uv_original"],p[1],s["transform_y_deg"],s["transform_x_deg"]):
                return
            uv=number_vector(t["uv_original"])
            if len(uv)!=4:
                return
            values.update(uv_x_reversed=uv[0]>uv[2],uv_y_reversed=uv[1]>uv[3])
            origin=self.original(p)
            if origin:
                element=origin[1]["elements"][int(s["element_index"])]
                face=element["faces"].get(s["local_face"],{})
                if "uv" in face and number_vector(face["uv"])==uv:
                    values["uv_source"]="explicit"
                if face.get("cullface","")==row["local_cullface"] and s["transform_x_deg"]=="0":
                    order=("north","east","south","west")
                    steps=int(s["transform_y_deg"])//90
                    for f,name in ((s["local_face"],"projected_face_after_blockstate_y"),
                                   (row["local_cullface"],"projected_cullface_after_blockstate_y")):
                        if f:
                            values[name]=order[(order.index(f)+steps)%4] if f in order else f
        add("STATIC_PIXEL_PROJECTION",(*state_pin,*leaf,*p,*png,*k),values,{"state_faces":ref,"archived_alpha_record":r})

    def native(self,sid,row,add):
        mid=first(row,"model_key","source_key")
        if sid==138:
            model=self.i.mod_models.get(mid)
            g=self.mod_geometry.get(mid)
            if model and g and g[0]==mid and model[1]==row["model_id"]:
                n=sum(v[0]==mid for v in self.mod_geometry.values())
                add("MOD_NATIVE_GEOMETRY",(model[0],mid,model[2],model[3]),
                    {"effective_model_count":n,"elements":g[1],"faces":g[2]},{"native_model":[192,mid]})
            return
        m=self.i.mod_models.get(mid)
        g=self.mod_geometry.get(mid)
        if not (m and g):
            return
        if sid==149:
            if m[1:]==(row["model_id"],row["path"],row["source_hash"]) and g[0]==row["geometry_source_key"]:
                add("MOD_NATIVE_GEOMETRY",(m[0],mid,*m[1:],g[0]),
                    {"effective_elements":g[1],"effective_faces":g[2]},{"native_geometry":[192,mid]})
        elif sid==170:
            provider,ordinal=subset(row,("provider_key","element_index"))
            case,rule=subset(row,("case","rule_index"))
            el=self.mod_elements.get((provider,ordinal))
            if g[0]!=provider or not el or (case,rule,provider,ordinal) not in self.mod_case_opts:
                return
            faces=self.mod_faces[provider,ordinal]
            size=[abs(b-a) for a,b in zip(number_vector(el[0]),number_vector(el[1]),strict=True)]
            def fmt(n):
                return str(n.numerator) if n.denominator==1 else str(float(n))
            size_text="|".join(map(fmt,size))
            values={"faces":len(faces),"local_size":size_text,"c_part_candidate":el[3],
                    "texture_slots":"|".join(sorted({slot for _,slot in faces})),
                    "zero_axes":"|".join(n for n,s in zip("xyz",size,strict=True) if s==0)}
            add("MOD_NATIVE_GEOMETRY",(m[0],mid,m[3],provider,ordinal,case,rule),values,{"native_sample_part":[192,case,rule,provider,ordinal]})

    def rect_proof(self,row,add):
        src=subset(row,("source_PNG_path","PNG_git_blob_sha"))
        pin=subset(row,("model_full_source_path","model_git_blob_sha"))
        provider=(model_path(Path(row["geometry_source_model"]).stem),row["geometry_source_git_blob_sha"])
        hit=self.texture_binding(pin,provider,row["face_side"],int(row["element_index"]))
        uv=json.loads(row["original_explicit_UV"])
        if not hit or hit[1]!=src or hit[2].get("uv")!=uv:
            return
        for ref,obj in self.texture_rects.get((*src,tuple(uv)),()):
            if ref[0]!=2615:
                continue
            vals={a:obj[b] for a,b in {
                "original_explicit_UV":"original_explicit_uv","source_rect_width_pixels":"rectangle_width",
                "source_rect_height_pixels":"rectangle_height","source_rect_sampled_pixels":"pixels_per_face_rectangle",
                "alpha0":"alpha_0_pixels","alpha255":"alpha_255_pixels","alpha_partial":"alpha_partial_pixels",
                "source_rect_distinct_RGBA":"distinct_source_RGBA_colors_in_rectangle","UV_u_axis_reversed":"u_axis_reversed",
                "UV_v_axis_reversed":"v_axis_reversed"}.items()}
            add("RECTANGLE_PIXEL_RECORD",(*pin,*provider,row["element_index"],row["face_side"],*src,uv),
                vals,{"archive_rectangle":ref,**hit[3]})

    def top_seam(self,loc,row,add):
        panel=self.panel_metrics.get(row["panel"])
        texture=row["texture_id"]
        pin=self.pin("1.21.11/assets/minecraft/textures/block/"+texture+".png")
        if not pin or not panel or panel[1]["texture_id"]!=texture:
            return
        facing=dict(zip(("TL","TR","BL","BR"),panel[1]["TL_TR_BL_BR"].split("|"),strict=True))
        seam=row["seam"]
        corners={"upper_horizontal":("TL","TR"),"lower_horizontal":("BL","BR"),
                 "left_vertical":("TL","BL"),"right_vertical":("TR","BR")}
        if seam not in corners:
            return
        pair_cells=corners[seam]
        ordinal=int(row["seam_pixel_index"])
        if not 0<=ordinal<16:
            return
        screen=((15,ordinal),(0,ordinal)) if seam.endswith("horizontal") else ((ordinal,15),(ordinal,0))
        refs={"panel":panel[0]}
        v={"seam_pixel_index":ordinal}
        pixels=[]
        for side,cell,(x,y) in zip(("first","second"),pair_cells,screen,strict=True):
            face=facing[cell]
            if (row[side+"_cell"],row[side+"_facing"])!=(cell,face):
                return
            anchor=self.corners.get((texture,face,"0","0"))
            if not anchor or anchor[1]["conditional_image_cw_deg"]!=row[side+"_assumed_image_cw_deg"]:
                return
            angle=int(anchor[1]["conditional_image_cw_deg"])
            ox,oy={0:(x,y),90:(y,15-x),180:(15-x,15-y),270:(15-y,x)}[angle]
            peers=[(r,c,t) for r,c,t in self.r05_points[texture,str(ox),str(oy)] if r[1]!=loc]
            if any(t!=row[side+"_RGBA"] for _,_,t in peers):
                return
            v.update({side+"_screen_x":x,side+"_screen_y":y,
                      side+"_original_png_x":ox,side+"_original_png_y":oy})
            refs[side+"_orientation"]=anchor[0]
            if peers:
                refs[side+"_corroborating_texel"]=[peers[0][0],peers[0][1]]
                v[side+"_RGBA"]=peers[0][2]
                pixels.append(tuple(map(int,peers[0][2].split("|"))))
        if len(pixels)==2:
            v["RGB_L1"]=sum(abs(a-b) for a,b in zip(pixels[0][:3],pixels[1][:3],strict=True))
            v["exact_match"]=int(pixels[0]==pixels[1])
        add("STATIC_PIXEL_PROJECTION",(*pin,row["panel"],seam,ordinal),v,refs)

    def source_face(self,row):
        """Return the exact existing definition for a versioned leaf, provider, element and direction."""
        paths=(
            ("leaf_original_source_model_path","leaf_original_source_model_git_blob_sha"),
            ("source_model_leaf_path","source_model_leaf_git_sha"),("leaf_model_path","leaf_model_SHA"),
            ("source_model_path","source_model_git_sha"),("source_path","source_blob_sha"),
            ("original_source_path","original_source_git_sha"),
        )
        pin=pair(self.e,row) or next((p for fields in paths if self.e.pinned(*(p:=subset(row,fields)))),None)
        if not pin:
            name=first(row,"model_id","original_model","source_model","model_template","template")
            h=first(row,"original_source_git_sha","source_sha","source_git_sha","model_git_blob_sha1","model_blob_sha1","template_sha")
            if name and h and self.e.pinned(*(p:=(model_path(name.removesuffix(".json")),h))):
                pin=p
            else:
                return
        if "/models/block/" not in pin[0]:
            return
        pfields=(
            ("provider_path","provider_sha"),("geometry_path","geometry_sha"),
            ("original_face_defining_path","original_face_defining_sha"),
            ("source_declaring_template_path","source_declaring_template_sha"),
            ("parent_template","parent_sha"),("source_geometry_owner_path","source_geometry_owner_git_sha"),
            ("geometry_parent_source_path","geometry_parent_git_blob_sha"),
            ("geometry_source_path","geometry_source_SHA"),("geometry_source_path","geometry_source_sha"),
        )
        provider=next((p for ks in pfields if any(p:=subset(row,ks))),None)
        direction=first(row,"face_direction","source_face_side","face_dir","direction","face_side","face","side","source_face","local_face")
        index=first(row,"element_index","source_element_index","original_element_index","element")
        if direction not in {"north","south","west","east","up","down"} or index is None:
            return
        if provider:
            if not self.e.pinned(*provider):
                return
            ctx=self.chain(pin)
            chosen=next((x for x in ctx if "elements" in x[2]),None)
            if not chosen or chosen[0]!=provider:
                return
        else:
            # A standalone archived reference with no claimed provider may only describe its own face.
            own=self.original(pin)
            if not own or "elements" not in own[1]:
                return
            chosen=(pin,*own)
        provider,ref,obj=chosen
        index=int(index)
        if not 0<=index<len(obj["elements"]):
            return
        el=obj["elements"][index]
        face=el["faces"].get(direction)
        if not face:
            return
        dims=[b-a for a,b in zip(el["from"],el["to"],strict=True)]
        uv=face.get("uv")
        def value_for(name,raw):
            return raw if not isinstance(raw,(list,dict)) else json.loads(encoded(raw))
        vals={}
        groups=(
            (("original_from","original_element_from","element_from","from_original","element_from_original","source_from"),el["from"]),
            (("original_to","original_element_to","element_to","to_original","element_to_original","source_to"),el["to"]),
            (("source_face_texture_slot","original_face_texture_ref","original_face_texture_reference","texture_slot_original","source_texture_slot","source_texture_ref","original_face_texture_slot","raw_texture_slot","texture_slot"),face.get("texture")),
            (("original_uv_key_present","source_explicit_uv_present","source_has_explicit_uv","original_UV_explicit_key_present","original_face_explicit_UV_key_present","face_original_UV_key_present","original_explicitUV","uv_explicit_in_original"),"uv" in face),
            (("original_explicit_uv_json","face_original_explicit_UV","original_face_UV","original_uv","declared_uv"),uv),
            (("element_rotation_original_JSON","original_element_rotation","element_rotation"),el.get("rotation")),
            (("source_uv_rotation","face_uv_rotation","face_rotation","face_original_rotation"),face.get("rotation",0)),
            (("source_cullface_key_present","original_cullface_key_present"),"cullface" in face),
            (("source_tintindex_key_present","original_tintindex_key_present"),"tintindex" in face),
            (("source_face_rotation_key_present","face_rotation_key_present"),"rotation" in face),
            (("original_cullface_value","face_original_cullface","source_face_cullface","face_cullface","cullface"),face.get("cullface")),
            (("original_tintindex_value","face_original_tintindex","face_tintindex","tintindex"),face.get("tintindex")),
            (("original_face_declaration",),face), (("source_zero_thickness_element","zero_thickness","element_zero_thickness","zero_thickness_element"),0 in dims),
            (("source_element_rotation_angle",),el.get("rotation",{}).get("angle",0)),
        )
        for fields,v in groups:
            vals.update({f:value_for(f,v) for f in fields if f in row})
        if uv is not None:
            for f in ("uv_reversed_u","uv_reverse_u","uv_x_reversed"):
                vals[f]=uv[0]>uv[2]
            for f in ("uv_reversed_v","uv_reverse_v","uv_y_reversed"):
                vals[f]=uv[1]>uv[3]
            if "original_explicit_uv" in row and isinstance(row["original_explicit_uv"],(bool,str)):
                vals["original_explicit_uv"]=("uv" in face) if str(row["original_explicit_uv"]).lower() in ("true","false") else uv
            for f in ("uv","source_explicit_uv"):
                if f in row:
                    vals[f]=("uv" in face) if str(row[f]).lower() in ("true","false") else uv
            vals.update(uv_reversed=uv[0]>uv[2] or uv[1]>uv[3])
        evidence={"original_face_model":ref}
        binding=self.texture_binding(pin,provider,direction,index)
        if binding:
            aliases,tex,_,refs=binding
            resource=tex[0].split("/textures/",1)[1].removesuffix(".png")
            vals.update(resolved_source_png_path=tex[0],resolved_original_texture_full_path=tex[0],
                         resolved_source_texture_path=tex[0],texture_alias_chain="->".join(aliases))
            for f in ("resolved_texture_path","resolved_texture","source_texture_path"):
                if f in row:
                    vals[f]=tex[0] if str(row[f]).startswith("1.21.11/") else (
                        "minecraft:"+resource if str(row[f]).startswith("minecraft:") else resource)
            evidence.update(refs)
        if len(vals) and face.get("texture") and provider:
            return (*pin,*provider,index,direction),vals,evidence

    @lru_cache(maxsize=8)
    def native_peer(self,sid,section):
        maps={
            (435,"table:alternate_sprite_model_binding"):(426,("sprite","model_resource","slot")),
            (435,"table:atlas_probe"):(428,("kind","requested","properties")),
            (435,"table:oak_chair_runtime_binding"):(431,("runtime_state",)),
            (528,"table:face"):(501,("case","rule_index","option_index","element_index","direction")),
            (528,"table:face_frame"):(496,("case","rule_index","option_index","element_index","direction","frame")),
        }
        dest=maps.get((sid,section))
        lookup={}
        if not dest:
            return lookup
        other,fields=dest
        by_key,locators,names=self.i.native_rows(sid,section)
        broad=defaultdict(list)
        for key,raw in by_key.items():
            rec=dict(zip(names,raw,strict=True))
            if "case" in fields:
                rec["case"]=rec["case_id"]
            broad[subset(rec,fields)].append(rec)
        refs=unique_index_cached(self.e,other,fields)
        for key,rows in broad.items():
            target=refs.get(key)
            if len(rows)!=1 or not target:
                continue
            ref,peer=target
            r=rows[0]
            comparable=set(names)&peer.keys()-{"png_asset_id"}
            if all(r[f]==peer[f] for f in comparable):
                # Check the exported native row via its PK, provenance and verbatim metrics.
                lookup[key]=(ref,peer,r,fields)
        return lookup

    def native_ledger_proof(self,sid,sec,loc,field,value):
        if sid not in (435,528) or not self.native_peer(sid,sec):
            return None
        _,locators,names=self.i.native_rows(sid,sec)
        if loc not in locators:
            return None
        key,raw=locators[loc]
        rec=dict(zip(names,raw,strict=True))
        peers=self.native_peer(sid,sec)
        fields=next(iter(peers.values()))[3]
        if "case" in fields:
            rec["case"]=rec["case_id"]
        hit=peers.get(subset(rec,fields))
        if hit:
            ref,peer,r,_=hit
            if all(rec[f]==r[f] for f in names) and field in peer and peer[field]==value:
                return ("NATIVE_LEDGER_EXPORT",[sid,sec,*key,field],{"original_native_row":[sid,sec,*key],"exported_row":ref})
        return None

    @lru_cache(maxsize=1)
    def comparison_bindings(self):
        db=self.i.native[528]
        apps=defaultdict(list)
        for row in db.execute("select * from application"):
            apps[row[0]].append(row)
        parts=defaultdict(list)
        for row in db.execute("select * from element"):
            parts[row[0],str(row[1]),str(row[2]),str(row[3])].append(row[4:])
        refs=defaultdict(dict)
        for case,r,o,role,path,h in db.execute("""
            select a.case_id,a.rule_index,a.option_index,a.role,b.path,h.digest
            from application_source a join asset b using(asset_id) join asset_hash h using(asset_id)
            where h.algorithm='GIT_BLOB_SHA1'"""):
            refs[case,r,o][role]=(path,h)
        return apps,parts,refs

    @lru_cache(maxsize=1)
    def uv_applications(self):
        d=self.i.native[435]
        bykey={}
        for r in d.execute("select * from comparison_application"):
            bykey[tuple(map(str,r[:3]))]=r
        f=defaultdict(list)
        for case,rule,opt,el,side,tid,uv,status,frames,du,dv,h in d.execute("select * from comparison_face"):
            f[case,str(rule),str(opt)].append((tid,uv,status,frames,h))
        return bykey,f

    def application_proofs(self,sid,loc,row,add):
        if sid in (170,175,493):
            apps,parts,refs=self.comparison_bindings()
            case=row.get("case",row.get("control"))
            selected=apps.get(case,())
            if sid==170:
                case,rule,model,parent,el=subset(row,("case","rule_index","model_key","provider_key","element_index"))
                if not (model in self.i.mod_models and parent in self.i.mod_models):
                    return
                valid=[]
                for app in selected:
                    _,r,o,_,mid,provider,*_=app
                    if (str(r),mid,provider)!=(rule,model,parent):
                        continue
                    provenance=refs[case,r,o]
                    if any(provenance.get(role)!=self.i.mod_models[k][2:4] for role,k in (("model",model),("provider",parent))):
                        continue
                    for local,zero,bbox,count in parts.get((case,rule,str(o),el),()):
                        valid.append((o,local,zero,bbox,count))
                if len(valid)!=1:
                    return
                o,local,zero,bbox,count=valid[0]
                dim=number_vector(bbox)
                widths=tuple(str(v.numerator) if v.denominator==1 else str(float(v)) for v in (dim[i+3]-dim[i] for i in range(3)))
                add("NATIVE_LEDGER_EXPORT",(case,rule,o,model,parent,el),
                    {"local_size":local,"zero_axes":zero,"assembly_bbox":bbox,"assembly_size":"|".join(widths),"faces":count},
                    {"comparison_element":[528,case,rule,o,el]})
            elif sid==175 and selected and all(a[3]==row["state"] for a in selected):
                db=self.i.native[528]
                case_row=db.execute("select block,applications,elements,faces,bbox,span_blocks,zero_thickness_elements "
                                    "from study_case where case_id=?",(case,)).fetchone()
                if case_row and case_row[0].split(":")[-1]==row["block"]:
                    _,n,els,faces,bbox,span,zero=case_row
                    add("NATIVE_LEDGER_EXPORT",(case,row["state_id"],row["state"]),
                        {"model_applications":n,"effective_elements":els,"effective_faces":faces,
                         "bbox":bbox,"width_height_depth_blocks":span,"zero_thickness_elements":zero},
                        {"comparison_case":[528,case]})
            elif sid==493:
                rule,opt=subset(row,("rule_index","option_index"))
                for app in selected:
                    _,r,o,conditions,model,provider,x,y,lock,w,_,els,fc,*_=app
                    if (str(r),str(o),conditions,model,provider)!=(
                        rule,opt,row["properties"],row["model_path"],row["geometry_provider"]):
                        continue
                    scope=refs[case,r,o]
                    expected={"model":(model,row["model_git_blob_sha1"]),"provider":(provider,row["provider_git_blob_sha1"]),
                              "state":subset(row,("state_path","state_git_blob_sha1"))}
                    if scope!=expected:
                        continue
                    add("NATIVE_LEDGER_EXPORT",(case,rule,opt,*expected.values()),
                        {"elements":els,"faces":fc,"x":x,"y":y,"uvlock":bool(lock),"weight":w},
                        {"comparison_application":[528,case,r,o]})
        elif sid==479:
            key=subset(row,("case","rule_index","option_index"))
            apps,faces=self.uv_applications()
            r=apps.get(key)
            if r and tuple(map(str,r[3:11]))==subset(row,("category","mod","state_id","state_sha",
                    "model_key","model_sha","provider_key","provider_sha")):
                cohort=faces[key]
                q={"x":r[11],"y":r[12],"uvlock":r[13],"face_instances":len(cohort),
                   "static_faces":sum(f[2]=="STATIC_RECT" for f in cohort),
                   "animated_faces":sum(f[2]=="ANIMATED_RECT" for f in cohort),
                   "zero_uv_faces":sum(f[2]=="ZERO_UV_AREA" for f in cohort),
                   "distinct_texture_ids":len({f[0] for f in cohort if f[0] is not None})}
                add("NATIVE_LEDGER_EXPORT",(*key,*r[3:11]),q,{"uv_application":[435,*key]})

    def retained_proofs(self,sid,loc,row,add):
        if sid in (426,428,431,496,501):
            match={426:(435,"table:alternate_sprite_model_binding",("sprite","model_resource","slot")),
                   428:(435,"table:atlas_probe",("kind","requested","properties")),
                   431:(435,"table:oak_chair_runtime_binding",("runtime_state",)),
                   496:(528,"table:face_frame",("case","rule_index","option_index","element_index","direction","frame")),
                   501:(528,"table:face",("case","rule_index","option_index","element_index","direction"))}[sid]
            native,sec,fields=match
            key=subset(row,fields)
            hit=self.native_peer(native,sec).get(key)
            if hit:
                vals={f:v for f,v in hit[2].items() if f in row}
                add("NATIVE_LEDGER_EXPORT",(native,sec,*key),vals,{"original_native_row":[native,sec,*key]})
        if sid==383:
            key=subset(row,("blockstate","source_sha","kind","variant_key"))
            opts=self.mod_archived_options().get(key,())
            for opt in opts:
                state,rule,num,model,x,y,lock,weight=opt
                if (model,str(x),str(y),str(bool(lock)).lower())==subset(row,("apply_model","rotation_x","rotation_y","uvlock")):
                    if sum(o[3:7]==opt[3:7] for o in opts)==1:
                        add("MOD_NATIVE_GEOMETRY",(state,*key,rule,num),
                            {"apply_model":model,"weight":weight},{"native_model_option":[192,state,rule,num]})
        if sid==145:
            key=subset(row,("model_key","model_id"))
            record=self.i.mod_models.get(key[0])
            path=self.mod_parent_keys().get(key[0],())
            if record and record[1]==key[1] and len(path) and path[0]==key[0]:
                add("MOD_NATIVE_GEOMETRY",(key[0],record[2],record[3]),{"depth":len(path)-1,"chain_keys":"|".join(path)},
                    {"native_lineage":[192,key[0]]})
        if sid in (1229,1232):
            other=1232 if sid==1229 else 1229
            cols=("wood","hinge","open","face","upper_model","lower_model",
                  "source_blockstate_sha","upper_template_sha","lower_template_sha","PNG_top_sha","PNG_bottom_sha","model_pattern_signature")
            key=subset(row,cols)
            m=self.seam_door(other).get(key)
            wood=key[0]
            p=(
               ("1.21.11/assets/minecraft/blockstates/"+wood+"_door.json",key[6]),
               (model_path("door_"+key[4]),key[7]),(model_path("door_"+key[5]),key[8]),
               ("1.21.11/assets/minecraft/textures/block/"+wood+"_door_top.png",key[9]),
               ("1.21.11/assets/minecraft/textures/block/"+wood+"_door_bottom.png",key[10]),
            )
            if m and all(self.e.pinned(*a) for a in p):
                fields=("face","source_columns","rgba_equal_column_pairs","both_nontransparent_column_pairs",
                        "RGB_L1_sum_visible_pairs","alpha_mismatch_column_pairs","alpha_mismatch_local_columns","model_pattern_signature")
                add("STATIC_PIXEL_PROJECTION",(*p,*key[:4]),{f:m[1][f] for f in fields},{"door_pattern_row":m[0]})
        if sid==1184:
            path=row["provided_path"]
            p=self.pin(path)
            m=self.pin(row["model_provided_path"])
            if p and m and m[1]==row["model_source_sha"] and row["kind"] in ("door","trapdoor"):
                ref=self.rot_instances().get((row["blockstate"],row["kind"],row["rule_key"],row["model_ref"],m[1]))
                if ref:
                    add("STATIC_RULE_OPTION",(*p,*m,row["rule_key"]),{"x_rot":ref[1]["block_x_rotation"],"y_rot":ref[1]["block_y_rotation"]},
                        {"independent_rotated_instance":ref[0]})
        if sid==912:
            self.side_seam(row,add)
        if sid==1108:
            peer=self.biome_refs().get(row["biome_id"])
            if peer:
                ref,r=peer
                vals={"clamped_reference_colormap_x":r["colormap_x"],"clamped_reference_colormap_y":r["colormap_y"],
                      "biome_foliage_override_defined":bool(r["foliage_override_rgb"])}
                if row["color_provider_mode"]=="biome_foliage":
                    vals["single_biome_reference_block_tint_rgb"]=r["foliage_biome_getter_selected_rgb"]
                pin=self.pin("1.21.11/assets/minecraft/textures/block/"+row["block_texture_id"]+".png")
                if pin and re.fullmatch("[0-9a-f]{40}",r["biome_json_git_blob_sha"]):
                    add("STATIC_PIXEL_PROJECTION",(*pin,row["biome_id"],r["biome_json_git_blob_sha"],row["color_provider_mode"]),
                        vals,{"archived_biome_source":ref})

    @lru_cache(maxsize=2)
    def seam_door(self,sid):
        cols=("wood","hinge","open","face","upper_model","lower_model","source_blockstate_sha","upper_template_sha","lower_template_sha",
              "PNG_top_sha","PNG_bottom_sha","model_pattern_signature")
        out={}
        metrics=("source_columns","rgba_equal_column_pairs","both_nontransparent_column_pairs","RGB_L1_sum_visible_pairs",
                 "alpha_mismatch_column_pairs","alpha_mismatch_local_columns")
        for ref,r in self.e.rows((sid,)):
            key=subset(r,cols)
            if key not in out:
                out[key]=(ref,r)
            elif out[key] and subset(out[key][1],metrics)!=subset(r,metrics):
                out[key]=None
        return out

    @lru_cache(maxsize=1)
    def biome_refs(self):
        return unique_index(self.e.rows((1101,)),lambda r:r["id"])

    @lru_cache(maxsize=1)
    def rot_instances(self):
        return unique_index_cached(self.e,1193,("blockstate","kind","properties","model_ref","model_source_sha"))

    @lru_cache(maxsize=1)
    def mod_archived_options(self):
        opts=defaultdict(list)
        for state,rule,opt,path,sha,kind,condition,model,x,y,lock,weight in self.i.mod.execute("""
            select s.id,o.rule_index,o.option_index,s.path,s.sha,s.kind,r.condition,m.resource_id,o.x,o.y,o.uvlock,o.weight
            from option o join state s on s.id=o.state_id join rule r on r.state_id=s.id and r.rule_index=o.rule_index
            join model m on m.model_key=o.model_key where s.source_id='AF' and s.kind='variants'"""):
            cond=",".join(k+"="+str(v).lower() for k,v in sorted(json.loads(condition or "{}").items()))
            opts[Path(path).stem,sha,kind,cond].append((state,rule,opt,model,x,y,lock,weight))
        return opts

    @lru_cache(maxsize=1)
    def mod_parent_keys(self):
        out=defaultdict(list)
        for model,pos,ancestor in self.i.mod.execute("select model_key,position,ancestor_key from lineage order by model_key,position"):
            out[model].append(ancestor)
        return out

    def side_seam(self,row,add):
        tex,world,sign,axis=subset(row,("texture_id","world_face","assumed_UV_CW_sign","seam_axis"))
        pin=self.pin("1.21.11/assets/minecraft/textures/block/"+tex+".png")
        if not pin or sign not in ("1","-1") or axis not in ("horizontal","vertical"):
            return
        nums=[]
        peers=[]
        texels=[]
        for face in (row["first_facing"],row["second_facing"]):
            orient=self.r05_sides.get((tex,world,face,sign))
            static=self.world_faces.get((tex,face,world))
            if not orient or not static:
                return
            ref,r=orient
            if subset(r,("source_local_face","declared_UV_rotation_deg"))!=subset(static[1],("local_source_face","local_face_uv_rotation_deg")):
                return
            angle=(int(r["declared_UV_rotation_deg"])*int(sign))%360
            nw={0:(0,0),90:(0,15),180:(15,15),270:(15,0)}[angle]
            if tuple(map(int,subset(r,("screen_NW_source_x","screen_NW_source_y"))))!=nw:
                return
            nums.append(angle)
            peers.extend((ref,static[0]))
        for i in range(16):
            screen=((15,i),(0,i)) if axis=="horizontal" else ((i,15),(i,0))
            rgbs=[]
            for angle,(x,y) in zip(nums,screen,strict=True):
                ox,oy={0:(x,y),90:(y,15-x),180:(15-x,15-y),270:(15-y,x)}[angle]
                found=self.r05_points.get((tex,str(ox),str(oy)),())
                colors={r[2] for r in found}
                if len(colors)!=1:
                    return
                rgbs.append(tuple(map(int,found[0][2].split("|"))))
                peers.append(found[0][0])
            texels.append(rgbs)
        total=sum(sum(abs(a-b) for a,b in zip(left[:3],right[:3],strict=True)) for left,right in texels)
        add("STATIC_PIXEL_PROJECTION",(*pin,world,sign,axis,row["first_facing"],row["second_facing"]),
            {"assumed_UV_CW_sign":sign,"pairs_per_edge":len(texels),"RGB_L1_sum_48_channels":total,"RGB_MAE":f"{total/48:.6f}",
             "exact_pairs":sum(left==right for left,right in texels)},{"edge_pairs":list(dict.fromkeys(peers))})

    def later_ledger_proofs(self,sid,loc,row,add):
        if "/vanilla_models/" in self.e.info[sid][0]:
            m=self.source_face(row)
            if m:
                add("GEOMETRY_CACHE",*m)
        if sid==2336 and row["block"]=="chiseled_bookshelf":
            other=self.shelf.get((row["facing"],str(int(row["occupancy_bits"]))))
            if other and other[1]["matching_rule_count"]==int(row["selected_count"]):
                ref,r=other
                pin=subset(self.shelf_source,("full_source_path","git_blob_sha"))
                if self.e.pinned(*pin) and row["source_sha"]==pin[1] and str(r["applied_y_rotation"])==row["rotation_y"]:
                    fields={"source_uvlock_true_applies":int(r["base_uvlock_declared"]),
                            "source_uvlock_key_absent_applies":len(r["slot_model_names"]),
                            "base_models":1,"active_overlays":len(r["slot_model_names"]),
                            "model_refs":"|".join([r["base_model"],*r["slot_model_names"]])}
                    add("STATIC_RULE_OPTION",(*pin,r["facing"],r["occupancy_mask_decimal"]),fields,{"shelf_original_row":ref})

    def archived_json_projection(self,sid,parts,obj):
        if len(parts)<3 or not parts[1].isdigit():
            return None
        if isinstance(obj,list):
            if not parts[0].isdigit():
                return None
        else:
            records=obj.get(parts[0])
            if not isinstance(records,list):
                return None
            entry=records[int(parts[1])]
            if not isinstance(entry,dict):
                return None
            suffix=parts[2:]
            pin=pair(self.e,entry)
            if pin is None:
                return None
            g=self.geometry(pin) if "/models/block/" in pin[0] else None
            projection={}
            ref=None
            match suffix:
                case ["analysis",field,*tail] if entry.get("expected_git_sha")==entry.get("git_sha_computed")==entry.get("connector_git_sha"):
                    source=entry.get("content")
                    if not isinstance(source,dict) or entry.get("errors"):
                        return None
                    if entry.get("type")=="BLOCK_MODEL_JSON":
                        archived=self.original(pin)
                        if not archived or encoded(source)!=encoded(archived[1]):
                            return None
                        ref={"source_json_record":archived[0]}
                        elems=source.get("elements",[])
                        faces=[f for el in elems for f in el["faces"].values()]
                        projection={"parent":source.get("parent"),"own_element_count":len(elems),"own_face_count":len(faces),
                                    "own_uv_explicit":sum("uv" in f for f in faces),"own_uv_implicit":sum("uv" not in f for f in faces),
                                    "own_texture_defs":source.get("textures",{}),"own_elements_key_explicit":"elements" in source,
                                    "ambientocclusion_explicit":"ambientocclusion" in source}
                        if field=="texture_slot_refs" and tail:
                            fact=entry["analysis"][field][int(tail[0])]
                            n,d=fact["element_index"],fact["direction"]
                            f=elems[n]["faces"][d]
                            if f.get("texture")!=fact["texture"]:
                                return None
                            check={"direction":d,"element_index":n,"texture":f["texture"],"uv":f.get("uv"),
                                   "uv_key_explicit":"uv" in f,"tintindex_explicit":"tintindex" in f,
                                   "cullface_explicit":"cullface" in f}
                            if len(tail)>=2 and tail[1] in check and fact[tail[1]]==check[tail[1]]:
                                return ("GEOMETRY_CACHE",[*pin,n,d,*tail[1:]],ref)
                    elif entry.get("type")=="BLOCKSTATE_JSON" and field=="choices" and len(tail)>=3:
                        a=entry["analysis"]["choices"][int(tail[0])]
                        kind=a["kind"]
                        rule=a["rule_index"]
                        option=a["alternative_index"]
                        condition=a["condition"]
                        if kind=="variants":
                            if rule!=list(source[kind]).index(condition):
                                return None
                            choices=source[kind][condition]
                        elif kind=="multipart":
                            data=source[kind][rule]
                            if condition!=data.get("when") and str(condition)!=encoded(data.get("when")):
                                return None
                            choices=data["apply"]
                        else:
                            return None
                        choices=choices if isinstance(choices,list) else [choices]
                        if len(choices)!=a["alternative_count"] or choices[option]!=a["apply"] or not self.pin(a["model_path"]):
                            return None
                        if tail[1]=="explicit" and tail[2] in ("x","y","uvlock","weight") and a["explicit"][tail[2]]==(tail[2] in choices[option]):
                            return ("STATIC_RULE_OPTION",[*pin,kind,rule,condition,option,*tail[1:]],{"source_blockstate_record":[sid,"records",int(parts[1])]})
                    suffix=suffix[1:]
                    entry=entry["analysis"]
                case [field,*tail] if g:
                    vals,chain,provider,ref=g
                    projection=dict(vals)
                    for alias,target in (("applied_elements","effective_element_applications"),("effective_elements","effective_element_applications"),
                        ("effective_element_count","effective_element_applications"),("applied_faces","effective_face_applications"),
                        ("effective_faces","effective_face_applications"),("effective_source_face_reference_count","effective_face_applications"),
                        ("source_explicit_uv_applied_faces","effective_original_explicitUV_faces"),("source_implicitUV_face_count","effective_original_implicitUV_faces"),
                        ("zero_thickness_element_count","effective_zero_thickness_element_applications"),
                        ("zero_thickness_elements","effective_zero_thickness_element_applications"),
                        ("rotated_elements","effective_rotated_element_applications")):
                        projection[alias]=vals[target]
                    own=chain[0][2]
                    projection["original_own_elements_declarations"]=own.get("elements",[])
                    if provider:
                        for fieldname,dirs in (("applied_element_from_to","face_directions"),("effective_geometry_elements","faces")):
                            projection[fieldname]=[
                                {"from": el["from"],"to":el["to"],"rotation":el.get("rotation"),
                                 "shade":el.get("shade"),dirs:list(el["faces"])} for el in provider[2]["elements"]]
                    if field=="parent_chain" and len(tail)>=2 and tail[1]=="original_parent":
                        member=entry[field][int(tail[0])]
                        member_pin=pair(self.e,member)
                        match_original=next((a for a in chain if a[0]==member_pin),None)
                        if match_original and match_original[2].get("parent")==member["original_parent"]:
                            return ("GEOMETRY_CACHE",[*pin,*member_pin,"parent"],ref)
                case _:
                    return None
            if ref and suffix[0] in projection:
                try:
                    if encoded(get_json_value(entry,suffix))==encoded(get_json_value(projection,suffix)):
                        return ("GEOMETRY_CACHE",[*pin,*suffix],ref)
                except (TypeError,KeyError,IndexError):
                    return None
        return None

    def json_proof(self,sid,parts):
        obj=self.e.obj(sid)
        archived=self.archived_json_projection(sid,parts,obj)
        if archived:
            return archived
        if isinstance(obj,dict) and len(parts)>=3 and parts[1].isdigit() and parts[0] in ("face_rows","source_faces","faces","records"):
            obj=self.e.obj(sid)
            parent=obj.get(parts[0],[])[int(parts[1])]
            if isinstance(parent,dict):
                m=self.source_face(parent)
                if m:
                    key,values,ref=m
                    field=parts[2]
                    if field in values and values[field] is not None and normal(parent.get(field))==normal(values[field]):
                        return ("GEOMETRY_CACHE",[*key,*parts[2:]],ref)
                    if sid==2828 and field in ("historical_derived_uv","independent_geometry_derived_UV"):
                        csvref=str(parent["historical_source_row"]-1)
                        r=self.e.table(2359)[1].get(csvref)
                        if r and r["source_sha"]==parent["original_source_git_sha"] and r["model"]==parent["original_model"] and r["element_index"]==str(parent["element_index"]) and r["face_dir"]==parent["face"]:
                            if m[1].get("source_has_explicit_uv") is False and json.loads(r["derived_geometric_uv"])==parent[field]:
                                return ("GEOMETRY_CACHE",[*key,*parts[2:]],{**ref,"historical_implicit_uv":[2359,csvref]})
        if len(parts)<4:
            return None
        if sid==2675 and parts[:2]==["bookshelf","entries"]:
            r=self.shelf_json["bookshelf"]["entries"][int(parts[2])]
            peer=self.shelf_table.get((r["facing"],str(r["occupancy_mask_decimal"])))
            pin=subset(self.shelf_source,("full_source_path","git_blob_sha"))
            if not peer or not self.e.pinned(*pin):
                return None
            ref,p=peer
            fields={"facing":p["facing"],"occupancy_mask_decimal":int(p["mask_decimal"]),
                    "occupancy_mask_binary":p["occupancy_bit_order_slot0_to_slot5"],
                    "matching_rule_count":int(p["model_count"]),"base_model":"minecraft:block/"+p["base_model"],
                    "base_uvlock_declared":p["body_uvlock"]=="true","applied_y_rotation":int(p["yaw_degrees"]),
                    "slot_model_names":["minecraft:block/"+p[f"slot{i}"] for i in range(6)]}
            if parts[3] in fields and r[parts[3]]==fields[parts[3]]:
                return ("STATIC_RULE_OPTION",[*pin,r["facing"],r["occupancy_mask_decimal"],*parts[3:]],{"historical_state":ref})
        return None


def first(row,*fields):
    return next((row[f] for f in fields if f in row and row[f] not in (None,"")),None)


def pair(e,row):
    hashes=set(sha_values(row))
    path_keys=ANCHOR_PATHS+("model_source_path","model_full_path","source_texture_path","full_path")
    for p in (row.get(k) for k in path_keys):
        if isinstance(p,str):
            if p.startswith("assets/"):
                p="1.21.11/"+p
            hit=[(p,h) for h in hashes if e.pinned(p,h)]
            if len(hit)==1:
                return hit[0]
    return None


@lru_cache(maxsize=32)
def unique_index_cached(e,sid,fields):
    return unique_index(e.rows((sid,)),lambda r:subset(r,fields))


def hold_reason(sid,sec,field,value,conflict,has_scope):
    if conflict:
        return "CONFLICTING_RETAINED_EVIDENCE"
    if UNKNOWN.search(str(value).strip('"')):
        return "UNSPECIFIED_OR_INCOMPLETE_RESEARCH_VALUE"
    if sid in (32,337,454,1992,2047,2316,2627,2737):
        return "ORIGINAL_BULK13_CANDIDATE_UNAVAILABLE"
    if field and re.search(r"(schema|revision|total|aggregate|scope|commit|overall|audit|entry|caption)",field,re.I):
        return "AGGREGATE_OR_DOCUMENT_METADATA_WITHOUT_SUBJECT"
    if field and re.search(r"(runtime|ingame|engine|condition|version|assum|sampled_from)",field,re.I):
        return "APPLICABILITY_OR_VERSION_NEEDS_CORROBORATION"
    if sec not in ("table","json","jsonl"):
        return "NATIVE_PRIMARY_KEY_OR_EVIDENCE_LINK_NEEDED"
    if sec in ("json","jsonl"):
        return "JSON_PARENT_OR_FIELD_LINK_NEEDED"
    return "INDEPENDENT_LEDGER_LINK_NEEDED" if has_scope else "ORIGINAL_SUBJECT_KEY_NEEDED"


def scan(base,checkpoint,workdir,refresh=()):
    e=Evidence(base)
    conn=sqlite3.connect(checkpoint,uri=True)
    if not conn.execute("select 1 from sqlite_schema where name='pending'").fetchone():
        conn.execute("attach database ? as original",(base.resolve().as_uri()+"?mode=ro&immutable=1",))
        conn.executescript("""
          create table pending as select source_id,section,locator,column_index,field,pointer,value,bulk11_status
            from original.org3bt_pending;
          create index pending_id on pending(source_id,section,locator);
        """)
        conn.execute("detach database original")
    require(conn.execute("select count(*) from pending").fetchone()==(PENDING,),"pending inventory size")
    conn.executescript("""create table if not exists reviewed(source_id integer primary key,seen integer,error text);
        create table if not exists decision(source_id integer,section text,locator text,column_index integer,pointer text,
        value text,bulk11_status text,rule text,subject text,evidence text,hold text);
        create index if not exists decision_by_address on decision(source_id,section,locator,column_index,pointer);""")
    x=Crosswalks(e,workdir)
    sources=list(conn.execute("select source_id,count(*) from pending group by 1 order by count(*) desc,source_id"))
    archive=ArchiveIndex(e,x.i,{s for s,_ in sources}) if not refresh else None
    if archive:
        print("archive index",len(archive.data),len(archive.checked),flush=True)
    for sid,n in sources:
        if refresh and sid not in refresh:
            continue
        if not refresh and conn.execute("select 1 from reviewed where source_id=?",(sid,)).fetchone():
            continue
        statements=[]
        errors=set()
        _,_,stage,fmt=e.info[sid]
        group=None
        proofs={}
        scope=False
        conflict=False
        for sec,loc,col,ptr,field,value,status in conn.execute("""select section,locator,column_index,pointer,field,
                value,bulk11_status from pending where source_id=? order by section,locator,column_index,pointer""",(sid,)):
            proof=None
            try:
                if fmt=="TABLE":
                    if (sec,loc)!=group:
                        group=(sec,loc)
                        proofs,scope,conflict={},False,False
                        row=e.table(sid)[1][loc]
                        scope=bool(pair(e,row))
                        proofs,conflict=x.rule_proofs(sid,loc,row)
                        fallback,other_conflict=archive.project(sid,loc) if archive and sid in archive.checked else ({},False)
                        proofs={**fallback,**proofs}
                        conflict|=other_conflict
                    if not UNKNOWN.search(str(value)) and e.table(sid)[1][loc][field]==value:
                        proof=proofs.get(field)
                elif fmt=="SQLITE":
                    proof=x.native_ledger_proof(sid,sec,loc,field,value)
                elif fmt=="JSON" and sec=="json":
                    parts=pointer_tokens(ptr)
                    if not UNKNOWN.search(str(value).strip('"')):
                        proof=x.json_proof(sid,parts)
                        if not proof and len(parts)>1 and archive and sid in archive.checked:
                            try:
                                parent=get_json_value(e.obj(sid),parts[:-1])
                                if isinstance(parent,dict):
                                    f,c=archive.project(sid,tuple(parts[:-1]))
                                    proof=f.get(parts[-1]); conflict=c
                            except (KeyError,IndexError,TypeError):
                                pass
            except (ValueError,TypeError,LookupError,AttributeError,ArithmeticError) as ex:
                errors.add(f"{type(ex).__name__}: {str(ex)[:100]}")
            if proof:
                r,key,ref=proof
                statements.append((sid,sec,loc,col,ptr,value,status,r,encoded(key),encoded(ref),None))
            else:
                reason=hold_reason(sid,sec,field,value,conflict if fmt=="TABLE" else False,scope)
                statements.append((sid,sec,loc,col,ptr,value,status,None,None,None,reason))
        with conn:
            if refresh:
                conn.execute("update reviewed set error=? where source_id=?",
                             (encoded(sorted(errors)) if errors else None,sid))
                conn.executemany("""update decision set rule=?,subject=?,evidence=?,hold=null where source_id=? and
                    section=? and locator=? and column_index is ? and pointer is ? and rule is null""",
                    ((r[7],r[8],r[9],*r[:5]) for r in statements if r[7] is not None))
            else:
                conn.executemany("insert into decision values(?,?,?,?,?,?,?,?,?,?,?)",statements)
                conn.execute("insert into reviewed values(?,?,?)",(sid,n,encoded(sorted(errors)) if errors else None))
        count=sum(item[7] is not None for item in statements)
        if count or errors:
            print(sid,stage,n,count,sorted(errors)[:3],flush=True)
    return e,conn


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("checkpoint",type=Path)
    p.add_argument("--refresh",type=int,nargs="+",default=[])
    a=p.parse_args()
    require(sqlite3.sqlite_version=="3.55.0" and sha(a.base)==BASE,"Bulk14 baseline hash and engine")
    e,c=scan(a.base,a.checkpoint,a.checkpoint.parent,a.refresh)
    print(c.execute("select count(*),count(rule) from decision").fetchone(),flush=True)
    out=a.checkpoint.with_suffix(".sources.json")
    checked=json.loads(out.read_text()) if a.refresh and out.exists() else {}
    checked.update({str(i):e.info[i][1] for i in sorted(e.checked)})
    out.write_text(encoded(checked)+"\n")


if __name__=="__main__":
    main()
