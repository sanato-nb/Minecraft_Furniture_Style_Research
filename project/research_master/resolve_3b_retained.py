"""Extend the saved 3-B subject index with retained source correspondences."""
import argparse
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from organize_3b_bulk12 import encoded, pointer_tokens, require, sha
from organize_3b_final import canonical, meaningful, mpath
from subject_3b_index import SharedEvidence, SubjectIndex, canon_json

BASE = "945e9eae0bd8e1b76d8d5f13a9ec88041e5c836c2cb2ad3d7f450a45e6bb7d8d"
SIZE = 3301343232
PENDING = 173961
CONTRACTS = {
    "RETAINED_MODEL_DECLARATION": "Pinned model and linked original declaration or effective geometry.",
    "RETAINED_STATE_PROJECTION": "Pinned alternative, selector and retained static projection.",
    "RETAINED_OBSERVATION_SCOPE": "Exact scoped observation linked to an independent retained ledger.",
    "RETAINED_MOD_PROVIDER": "Release-pinned model and native geometry and texture provenance.",
}

def pick(row, *keys):
    return next((row[k] for k in keys if row.get(k) not in ("", None)), None)

def subset(r, *keys):
    return tuple(r[k] for k in keys)

def grouped(rows, key):
    out = defaultdict(list)
    for locator, row in rows.items():
        out[key(row)].append((locator, row))
    return out

def unique(rows):
    return rows[0] if len(rows) == 1 else None

def verify_base(base):
    require(sqlite3.sqlite_version == "3.55.0" and base.stat().st_size == SIZE and sha(base) == BASE,
            "Bulk18 size, SHA-256 and SQLite version")

class Retained:
    def __init__(self, index):
        self.idx = index
        self.e = index.e
        self.x = index.x
        self.l = index.ledgers
        self.table_indexes = {}
        self.by_path = {v[0]:k for k,v in self.e.info.items()}
        self.by_basename = defaultdict(list)
        for p,pin in index.vanilla.items():
            self.by_basename[Path(p).name].append(pin)
        self.native = self.x.i.mod

    def rows(self, sid):
        return self.e.table(sid)[1]

    def keyed(self, sid, *keys):
        k = sid, keys
        if k not in self.table_indexes:
            self.table_indexes[k] = grouped(self.rows(sid), lambda r: subset(r, *keys))
        return self.table_indexes[k]

    def model_pin(self, r):
        return self.idx.vanilla_asset(pick(r,"model_path","full_source_path","source_path"),
                                      pick(r,"model_sha","git_blob_sha","model_git_sha"))

    def evidence(self, kind, scope, roles, key, expected, refs, contract):
        return kind,scope,tuple(roles),key,expected,refs,contract

    def state_opt(self, r):
        leaf = self.model_pin(r)
        state = self.idx.vanilla_asset(r["blockstate_path"],pick(r,"blockstate_sha","blockstate_source_sha"))
        if not leaf or not state:
            return
        n, a = int(r["rule_index"]), int(r["alternative_index"])
        try:
            detail = self.l.state_options(state[2:],n)
        except IndexError:
            return
        if detail:
            ref,kind,condition,options = detail
            if a >= len(options):
                return
            raw = options[a]
            total = len(options)
        else:
            hits = self.l.d_old[(*state[2:],str(n),str(a),leaf[2])]
            hit = unique(hits)
            if not hit:
                return
            ref,row = hit
            kind = pick(row,"structure","rule_type")
            condition = row["variant_key"] if kind=="variants" else (
                json.loads(row["multipart_when"]) if row["multipart_when"] else None)
            raw = json.loads(row["original_apply"])
            total = int(row["choice_count"])
        if mpath(raw["model"]) != leaf[2]:
            return
        cond = pick(r,"rule_condition","condition","variant_key","multipart_when")
        if cond and not canonical(cond,condition):
            return
        return leaf,state,n,a,condition,raw,ref,total,kind

    def state_fields(self,sid,r):
        if sid == 1845:
            p = self.by_path.get(r["D_link_path"])
            if p is None or self.e.info[p][1] != r["D_link_blob_sha"]:
                return
            k = subset(r,"state_id","rule_index","alternative_index","model_path")
            headers = self.e.table(p)[0]
            joins = tuple(next((v for v in options if v in headers), "") for options in (
                ("state_id",),("rule_index","source_rule_index"),("alternative_index","choice_index"),("model_path",)))
            if not all(joins):
                return
            hit = unique(self.keyed(p,*joins)[k])
            if (not hit or pick(hit[1],"blockstate_path","blockstate_source_path") != r["blockstate_path"]
                or pick(hit[1],"model_sha","model_git_sha")!=r["model_git_sha"]
                or pick(hit[1],"blockstate_sha","blockstate_source_sha")!=r["blockstate_source_sha"]):
                return
            prior = [(p,hit[0])]
        else:
            prior = []
        opt = self.state_opt(r)
        if not opt:
            return
        leaf,state,n,a,cond,raw,ref,total,kind = opt
        fields = {"alternative_count":total,"raw_apply":canon_json(raw)}
        for field in ("x","y","uvlock","weight"):
            for suffix in ("_explicit","_present","_key_present"):
                fields[field+suffix] = field in raw
            if field in raw:
                for suffix in ("","_value","_value_if_present"):
                    fields[field+suffix] = raw[field]
        return self.evidence("state_alternative","retained_rule_and_ordinal",(("state",state),("model",leaf)),
                             (n,a,cond,r.get("state_id")),fields,[ref,*prior],"RETAINED_STATE_PROJECTION")

    def assembly(self,sid,r):
        other = {1888:1889,1914:1915,1938:1939,1962:1963}[sid]
        k = subset(r,"model_path","model_sha")
        leaf = self.model_pin(r)
        choices = self.keyed(other,"model_path","model_sha")[k]
        if not leaf or not choices:
            return
        scoped = {}
        refs = []
        for loc,row in choices:
            opt = self.state_opt(row)
            if not opt:
                return
            _,state,n,a,_,_,ref,_,_ = opt
            address = state[2],n,a
            if address in scoped:
                return
            scoped[address] = 1
            refs += [ref,(other,loc)]
        if {q[0] for q in scoped} != set(json.loads(r["blockstate_paths_json"])):
            return
        return self.evidence("model","retained_D_entry_coverage",(("leaf",leaf),),(sid,),
                             {"D_original_rule_choices":len(scoped)},refs,"RETAINED_STATE_PROJECTION")

    def feature_element(self,sid,idx,r):
        leaf = self.model_pin(r)
        provider = self.idx.vanilla_asset(r["provider_path"],r.get("provider_sha") or None)
        if not leaf or not provider:
            return
        g = self.x.geometry(leaf[2:])
        if not g or not g[2] or g[2][0] != provider[2:]:
            return
        n = r["element_index"]
        elems = g[2][2]["elements"]
        if n >= len(elems):
            return
        el = elems[n]
        dim = [abs(a-b) for a,b in zip(el["from"],el["to"],strict=True)]
        prior = unique(self.keyed(2012,"model_path","model_sha","provider_path","element_index")[
                           (leaf[2],leaf[3],provider[2],str(n))])
        if not prior or prior[1]["provider_sha"] not in ("",provider[3]):
            return
        fields = {"from_json":canon_json(el["from"]),"to_json":canon_json(el["to"]),
                  "axis_thickness_json":canon_json(dim),"face_count":len(el["faces"]),
                  "face_UV_explicit":sum("uv" in f for f in el["faces"].values()),
                  "thin_le_1":min(dim)<=1,"zero_thickness":0 in dim}
        if "rotation" in el:
            fields["rotation_json"] = canon_json(el["rotation"])
        fields = {k:v for k,v in fields.items() if canonical(prior[1][k],v)}
        return self.evidence("element","retained_feature_replay",(("leaf",leaf),("provider",provider)),
                             (n,),fields,[*g[3]["source_definitions"],(2012,prior[0])],"RETAINED_MODEL_DECLARATION")

    def typed_model(self,r):
        leaf = self.model_pin(r)
        if not leaf:
            return
        source = self.x.original(leaf[2:])
        if not source:
            return
        ref,obj = source
        direct = self.by_path.get(r["evidence_batch_path"])
        if direct is None:
            return
        archive = self.e.obj(direct)
        candidates = [a for rows in archive.values() if isinstance(rows,list) for a in rows
                      if isinstance(a,dict) and a.get("full_source_path")==leaf[2] and a.get("git_blob_sha")==leaf[3]
                      and a.get("original_json")==obj]
        if len(candidates)!=1:
            return
        elems = obj.get("elements",[])
        faces = [v for el in elems for v in el["faces"].values()]
        fields = {"original_parent":obj.get("parent"),"own_element_declarations":len(elems),
                  "own_face_declarations":len(faces),"own_explicit_uv":sum("uv" in v for v in faces),
                  "own_implicit_uv":sum("uv" not in v for v in faces)}
        return self.evidence("model","retained_own_model_declaration",(("leaf",leaf),),(),fields,
                             [ref,(direct,leaf[2])],"RETAINED_MODEL_DECLARATION")

    def vertex(self,sid,r):
        key = subset(r,"texture_id","property","variant_index","local_face")
        match = unique(self.keyed(683,"texture_id","property","variant_index","local_face")[key])
        slot = unique(self.keyed(688,"block","property","variant_index")[key[:3]])
        if not match or not slot:
            return
        fl,f = match
        sl,s = slot
        state = self.idx.vanilla_asset(s["source_json_path"],s["source_git_blob"])
        model = self.idx.vanilla_asset(mpath(f["model"]))
        if not state or not model or s["source_model"]!=f["model"] or f["R012_world_face"]!=r["world_face"]:
            return
        angles = subset(f,"x","y","z")
        if angles!=subset(s,"x","y","z"):
            return
        ml,matrix = unique(self.keyed(675,"x","y","z")[angles])
        coords = self.keyed(679,"face","vertex_index")
        if sid == 696:
            if r["source_model"] != f["model"]:
                return
            src,dst = subset(r,"source_local_vertex_index","canonical_world_vertex_index")
            if f["R012_world_vertex_to_source_vertex_mapping"].split(":")[int(dst)]!=src:
                return
            pl,p = unique(coords[r["local_face"],src])
            ql,q = unique(coords[r["world_face"],dst])
            origin = tuple(int(p["normalized_"+a]) for a in "xyz")
            world = tuple(int(q["normalized_"+a]) for a in "xyz")
            rotated = tuple(sum(v*(origin[j]-.5) for j,v in enumerate(map(int,matrix["matrix_row"+a].split(":"))))+.5
                            for a in "XYZ")
            if rotated != world:
                return
            fields = {"local_normalized_position":":".join(map(str,origin)),
                      "source_rotated_normalized_position":":".join(map(str,world))}
            refs = [(679,pl),(679,ql)]
            corners = (src,dst)
        else:
            fields = {"local_face":f["local_face"],"world_face":f["R012_world_face"],
                      "R012_UV_corners_changed_vs_R007":f["UV_corner_coordinates_changed"]}
            refs = []
            corners = ()
        return self.evidence("projected_face","retained_static_quad_coordinates",(("state",state),("model",model)),
                             (*key[1:],*corners),fields,[(683,fl),(675,ml),(688,sl),*refs],
                             "RETAINED_STATE_PROJECTION")

    def style(self,sid,r):
        geometry_sid,visual_sid = {1903:(1896,1901),1929:(1922,1927),1953:(1946,1951),
                                    1977:(1970,1975),2020:(2013,2018),2021:(2013,2018)}[sid]
        leaf = self.model_pin(r)
        if not leaf:
            return
        key = leaf[2:]
        got = unique(self.keyed(geometry_sid,"model_path","model_sha")[key])
        if not got:
            return
        gl,record = got
        geom = self.x.geometry(key)
        if not geom or not geom[2]:
            return
        provider = self.idx.vanilla_asset(*geom[2][0])
        if not provider or r["geometry_provider_path"]!=provider[2] or record["geometry_provider_path"]!=provider[2]:
            return
        if any(x not in ("",provider[3]) for x in (r["geometry_provider_sha"],record["geometry_provider_sha"])):
            return
        data = geom[0]
        fields = {}
        refs = [*geom[3]["source_definitions"],(geometry_sid,gl)]
        n = data["effective_element_applications"]
        faces = data["effective_face_applications"]
        thin = data["thin_le_1_elements"]
        zero = data["effective_zero_thickness_element_applications"]
        rot = data["effective_rotated_element_applications"]
        # Exact archived scoped summary templates. Values remain in their existing representation.
        phrase = r["F_structure_reason"]
        if sid in (1929,1953,1977):
            expected = f"원본 {n} 요소, bbox {data.get('bbox_extent')}, 얇은 요소 {thin}, 0두께 {zero}, 회전 {rot}. 원형 활용은 가설."
        elif sid in (2020,2021):
            expected = f"모델 {n} elements, {faces} faces, {thin} thin, {rot} rotation; Source/B/C 결합"
        else:
            expected = ""
        if phrase == expected and meaningful(phrase):
            fields["F_structure_reason"] = phrase
        visual = unique(self.keyed(visual_sid,"model_path","model_sha")[key])
        if sid in (1903,1929,1953,1977) and visual:
            vl,v = visual
            pngs = json.loads(r["source_PNG_paths_json"])
            if (pngs and all(isinstance(p,list) and len(p)==2 and self.idx.vanilla_asset(*p) for p in pngs)
                and pngs==json.loads(v["F_original_PNG_paths_sha_json"])
                and "FIRST_FRAME" in v["F_first_frame_direct_visual_observed"]
                and v["F_first_frame_direct_visual_observed"]==r["F_PNG_first_frame_observed"]
                and r["F_visual_vs_geometry"]==v["F_observed_first_PNG_note"]
                and set(map(tuple,pngs))==set(re.findall(r"(1\.21\.11/[^@\s]+\.png)@([0-9a-f]{40})",r["F_visual_vs_geometry"]))):
                fields["F_visual_vs_geometry"] = v["F_observed_first_PNG_note"]
                refs.append((visual_sid,vl))
        if sid==2021:
            f3 = unique(self.keyed(1992,"model_path","model_sha")[key])
            if f3:
                fl, archived = f3
                frames = json.loads(archived["PNG_path_sha_firstframe_json"])
                # The F3 result was identified in Bulk18. Here the later observation indicators
                # are checked against its archived scoped evidence, not re-identified there.
                if frames and all(self.idx.vanilla_asset(x["path"],x["sha"]) for x in frames) and (
                    archived["F3_source_visual_status"]=="FIRST_FRAME_PNG_VISUAL_LINK_VERIFIED"):
                    if r["F_PNG_first_frame_observed"]=="YES_ORIGINAL_PNG_CONTACT_VISUALLY_SCREENED":
                        fields["F_PNG_first_frame_observed"] = r["F_PNG_first_frame_observed"]
                    if r["F3_source_observed"]=="YES_8_CONTACT_SHEETS_ALL_PNG":
                        fields["F3_source_observed"] = r["F3_source_observed"]
                    fields["F3_linked_PNG_count"] = len(frames)
                    fields["F3_visual_type"] = archived["F3_visual_vs_geometry_type"]
                    refs.append((1992,fl))
        return self.evidence("model","retained_F_entry_geometry_and_texture",(("leaf",leaf),("provider",provider)),
                             (sid,),fields,refs,"RETAINED_OBSERVATION_SCOPE")

    def mod_face(self,sid,r):
        if sid == 97:
            row = self.native.execute("select model_key from model where resource_id=? and path=? and sha=?",
                                      subset(r,"model_id","source_path","verified_original_sha")).fetchall()
            if not unique(row):
                return
            mid = row[0][0]
            pin = self.idx.mods.get(mid)
            if not pin or r["source_sha_status"]!="PASS":
                return
            own = self.native.execute("select count(*) from element where provider_key=?",(mid,)).fetchone()[0]
            faces = self.native.execute("select count(*) from face where provider_key=?",(mid,)).fetchone()[0]
            prow = self.native.execute("""select ancestor_key from lineage where model_key=? and position=1""",(mid,)).fetchone()
            fields = {}
            if own>0:
                fields.update(own_elements=own,own_faces=faces)
            elif prow:
                fields.update(own_elements=0,own_faces=0)
            if prow:
                ref,path,h = self.native.execute("select resource_id,path,sha from model where model_key=?",prow).fetchone()
                if (path,h)==subset(r,"parent_model_path","parent_tree_sha"):
                    fields.update(original_parent=ref,parent_model_path=path,parent_tree_sha=h)
            return self.evidence("model","native_mod_authored_model",(("leaf",pin),),(mid,),
                                 fields,[(192,"model",mid),(192,"lineage",mid)],"RETAINED_MOD_PROVIDER")
        if sid==170:
            key = subset(r,"model_key","provider_key","case","rule_index","element_index")
            mid,provider,case,rule,i = key
            leaf = self.idx.mods.get(mid)
            prov = self.idx.mods.get(provider)
            if not leaf or not prov:
                return
            option = self.native.execute("""select 1 from sample_option s join option o using(state_id,rule_index,option_index)
                  where s.sample_id=? and s.rule_index=? and o.model_key=?""",(case,rule,mid)).fetchone()
            if not option or (case,rule,provider,i) not in self.x.mod_case_opts:
                return
            faces = self.x.mod_faces[provider,i]
            if not faces:
                return
            slots = sorted({s for _,s in faces})
            fields = {"faces":len(faces),"texture_slots":"|".join(slots)}
            return self.evidence("element","native_mod_static_case",(("leaf",leaf),("provider",prov)),
                                 (case,rule,i),fields,[(192,"sample_part",case,rule,i),(192,"face",provider,i)],
                                 "RETAINED_MOD_PROVIDER")
        # Legacy face rows are verified by BOTH leaf and provider blobs, and the leaf's resolved native slot.
        leaf_resource = "another_furniture:block/"+r["leaf"]
        row = self.native.execute("select model_key from model where resource_id=? and sha=?",
                                  (leaf_resource,r["leaf_sha"])).fetchall()
        if not unique(row):
            return
        mid = row[0][0]
        geom = self.x.mod_geometry.get(mid)
        if not geom or geom[0] is None:
            return
        provider = geom[0]
        p,q = self.idx.mods.get(mid),self.idx.mods.get(provider)
        if not p or not q or q[3]!=pick(r,"template_sha","parent_sha"):
            return
        if sid==368 and p[0]!="release@"+r["source_sha_pinned"]:
            return
        i = r["element_index"]
        slot = r["raw_slot"]
        resolved = self.native.execute("""select t.resource_id,t.sha from model_slot s join texture t on s.texture_id=t.id
                     where s.model_key=? and s.slot=?""",(mid,slot)).fetchone()
        if not resolved or resolved[0]!=pick(r,"texture_ref","resolved_texture"):
            return
        if sid==300 and resolved[1]!=r["original_png_sha"]:
            return
        uv = "|".join(r[x] for x in ("uv_u1","uv_v1","uv_u2","uv_v2")) if sid==300 else r["original_uv"]
        hits = self.native.execute("""select direction,uv,uv_rotation from face where provider_key=?
                                  and element_index=? and slot=? and uv_declared=1""",(provider,i,slot)).fetchall()
        # UV and slot can legitimately be shared by different directions. No choice is made between them.
        hit = unique([(d,u,rt) for d,u,rt in hits if u==uv])
        if not hit or hit[0]!=r["face"] or str(hit[2])!=pick(r,"face_uv_rotation","original_uv_rotation"):
            return
        d,u,rt=hit
        vals = [float(x) for x in u.split("|")]
        override = self.native.execute("select 1 from model_slot where model_key=? and slot=?",(provider,slot)).fetchone()
        chain = slot+">"+resolved[0]
        fields = {"face":d,"uv_reversed":str(int(vals[0]>vals[2] or vals[1]>vals[3])),
                  "uv_zero_area":str(int(vals[0]==vals[2] or vals[1]==vals[3]))}
        if sid==368:
            # A direct one-step alias is confirmed by the current source/native slot binding.
            if r["slot_resolution_chain"]==chain:
                fields["slot_resolution_chain"]=chain
            if mid!=provider and r["slot_resolution_chain"]==chain and r["override_used"]=="1" and (
                override is None or self.native.execute("select texture_id from model_slot where model_key=? and slot=?",
                    (mid,slot)).fetchone()!=self.native.execute("select texture_id from model_slot where model_key=? and slot=?",
                    (provider,slot)).fetchone()):
                fields["override_used"]="1"
        return self.evidence("local_face","native_mod_provider_uv",(("leaf",p),("provider",q)),
                             (i,d),fields,[(192,"model",mid),(192,"face",provider,i,d),(192,"model_slot",mid,slot)],
                             "RETAINED_MOD_PROVIDER")

    def context_choice(self,r):
        leaf = self.model_pin(r)
        state = self.idx.vanilla_asset(r["blockstate_path"],r["blockstate_sha"])
        p = self.by_path.get(r["prior_D_rules_file"])
        if not leaf or not state or not p or self.e.info[p][1]!=r["prior_D_rules_sha"]:
            return
        cols=self.e.table(p)[0]
        names=tuple(next((name for name in variants if name in cols),"") for variants in (
            ("blockstate_path","source_blockstate_path"),("blockstate_sha","source_blockstate_sha"),
            ("rule_index","source_rule_index"),("alternative_index","choice_index"),("model_path",)))
        if not all(names):
            return
        key=(*state[2:],r["rule_index"],r["alternative_index"],leaf[2])
        hit=unique(self.keyed(p,*names)[key])
        if not hit:
            return
        loc,prior=hit
        item=pick(prior,"raw_apply","original_apply","apply_json")
        variant=prior.get("variant_key","")
        multipart=pick(prior,"multipart_when_json","multipart_when") or ""
        if not item or variant!=r["variant_key"] or multipart!=r["multipart_when"]:
            return
        raw=json.loads(item)
        if json.loads(r["raw_apply"])!=raw or mpath(raw["model"])!=leaf[2]:
            return
        refs=[(p,loc)]
        direct=self.state_opt(r)
        if direct:
            if direct[5]!=raw:
                return
            refs.append(direct[6])
        return self.evidence("state_alternative","retained_context_raw_apply",(("state",state),("model",leaf)),
                             (r["rule_kind"],*key[2:4],variant,multipart),{"raw_apply":r["raw_apply"]},refs,
                             "RETAINED_STATE_PROJECTION")

    def door(self,sid,r):
        instances=self.keyed(1193,"state_id")
        if sid==1194:
            found=instances[r["state_id"]]
            if not found or len({p["model_index"] for _,p in found})!=len(found):
                return
            if sorted(int(p["model_index"]) for _,p in found)!=list(range(len(found))):
                return
            count=len(found)
            # This is the retained expected-model contract, equated with the archived
            # instance count only on rows explicitly marked as correctly covered.
            if r["model_count_correct"]!="true" or r["models"]!=str(count):
                return
            picks=found
            fields={"expected_models":count}
            selector=r["state_id"]
        else:
            lower=unique(instances[r["lower_state_id"]])
            upper=unique(instances[r["upper_state_id"]])
            if not lower or not upper:
                return
            l,u=lower[1],upper[1]
            if l["model_ref"]!=r["lower_model"] or u["model_ref"]!=r["upper_model"] or l["blockstate"]!=u["blockstate"]:
                return
            if l["block_y_rotation"]!=r["lower_y_rotation"] or u["block_y_rotation"]!=r["upper_y_rotation"]:
                return
            ends=("world_x_min","world_z_min","world_x_max","world_z_max")
            xz=subset(l,*ends)==subset(u,*ends)
            v=l["world_y_max"]=="16" and u["world_y_min"]=="0"
            rotation=l["block_y_rotation"]==u["block_y_rotation"]
            fields={"lower_top_local_y":l["world_y_max"],"upper_bottom_local_y":u["world_y_min"],
                    "rotation_match":rotation,"xz_footprint_match":xz,"vertical_contact_at_block_boundary":v,
                    "source_geometry_pair_aligned":xz and rotation and v}
            picks=[lower,upper]
            selector=r["pair_key"]
        first=picks[0][1]
        block=self.idx.vanilla_asset("1.21.11/assets/minecraft/blockstates/"+first["blockstate"]+".json")
        modelp=[self.idx.vanilla_asset(mpath(p["model_ref"]),p["model_source_sha"]) for _,p in picks]
        if not block or not all(modelp):
            return
        detail=self.l.state(block[2:]) or self.x.original(block[2:])
        if not detail or "variants" not in detail[1]:
            return
        for _,q in picks:
            option=detail[1]["variants"].get(q["properties"])
            opts=option if isinstance(option,list) else [option]
            if not any(isinstance(opt,dict) and opt.get("model")==q["model_ref"] and
                       str(opt.get("y",0))==q["block_y_rotation"] for opt in opts):
                return
        return self.evidence("state_assembly","retained_door_geometry_coverage",
                             (("state",block),*((str(n),pin) for n,pin in enumerate(modelp))),
                             (selector,),fields,[detail[0],*((1193,l) for l,_ in picks)],
                             "RETAINED_STATE_PROJECTION")

    def grass_row(self,r):
        archive=self.e.obj(1044)["colormap"]
        p=self.idx.vanilla_asset(archive["path"],archive["git_blob_sha1"])
        item=unique(self.keyed(1042,"source_path","git_blob_sha1")[archive["path"],archive["git_blob_sha1"]])
        if not p or not item or archive["width"]!=archive["height"] or not archive["white_exactly_when_x_greater_than_y"]:
            return
        n=archive["width"]
        if (archive["region_exceptions"]!=0 or archive["rgba_pixel_count"]!=n*n
            or archive["white_rgb_count"]!=n*(n-1)//2 or archive["nonwhite_rgb_count"]!=n*(n+1)//2):
            return
        y=int(r["y"])
        if not 0<=y<n:
            return
        fields={"pixels":n,"white_x_greater_y":n-y-1,"nonwhite_x_less_equal_y":y+1,
                "white_region_exception_count":0,"nonwhite_region_exception_count":0}
        return self.evidence("texture_scanline","retained_colormap_region_audit",(("png",p),),(y,),fields,
                             [(1042,item[0]),(1044,"colormap")],"RETAINED_OBSERVATION_SCOPE")

    def replay_style(self,r):
        k = subset(r,"model_path","model_sha")
        hit = unique(self.keyed(2020,"model_path","model_sha")[k])
        actual = self.style(2020,hit[1]) if hit else None
        if not actual or "F_structure_reason" not in actual[4]:
            return
        old=actual[4]["F_structure_reason"]
        numeric = r"\d+"
        expected=(int(v) for v in re.findall(numeric,old))
        n,f,thin,rot=expected
        phrase=r["F_structure_reason"]
        if phrase not in (old,f"원본 {n} elements, {f} faces, {thin} thin, {rot} rotated"):
            return
        kind,scope,roles,key,_,refs,contract=actual
        return self.evidence(kind,scope,roles,key,{"F_structure_reason":phrase},[*refs,(2020,hit[0])],contract)

    def png_crosswalk(self,r):
        if r["asset_type"]!="BLOCK_TEXTURE_PNG" or r["PNG_C_RGBA_match"]!="PASS":
            return
        p=self.idx.vanilla_asset(r["source_path"],r["source_git_sha_expected"])
        if not p or p[3]!=r["source_git_sha_direct_computed"]:
            return
        dims=r["PNG_dimension"].split("x")
        if len(dims)!=2:
            return
        refs=[]
        triples=set()
        for sid in (1545,1571,1581):
            for loc,prior in self.keyed(sid,"png_path","png_sha")[p[2:]]:
                if ([prior["width"],prior["height"]]!=dims or prior["rgba_sha256"]!=r["PNG_RGBA_sha256"]
                    or prior["mode"]!=r["PNG_original_mode"]):
                    continue
                triples.add(subset(prior,"opaque_pixels","transparent_pixels","partial_alpha_pixels"))
                refs.append((sid,loc))
        if len(triples)!=1:
            return
        values=next(iter(triples))
        if sum(map(int,values))!=int(dims[0])*int(dims[1]):
            return
        batch=self.by_path.get(r["G_batch_path"])
        if not batch:
            return
        self.e.raw(batch)
        return self.evidence("texture","retained_C_and_G_pixel_totals",(("png",p),),(),
                             {"PNG_alpha_pixels":"/".join(values)},[*(refs), (batch,p[2])],
                             "RETAINED_OBSERVATION_SCOPE")

    def b_geometry_status(self,r):
        p=self.model_pin(r)
        if not p:
            return
        chain=self.x.chain(p[2:])
        if not chain:
            return
        def ledger_list(value):
            return json.loads(value) if value.startswith("[") else value.split(";")
        expected=list(zip(ledger_list(r["parent_chain_paths"]),ledger_list(r["parent_chain_shas"]),strict=True))
        if expected!=[item[0] for item in chain]:
            return
        provider=next((pin for pin,_,obj in chain if "elements" in obj),None)
        if provider:
            q=self.idx.vanilla_asset(*provider)
            if not q or provider!=subset(r,"geometry_provider_path","geometry_provider_sha"):
                return
            if chain[0][0]==provider:
                status="own"
            else:
                status="inherited"
            roles=(("leaf",p),("provider",q))
        elif not r["geometry_provider_path"] and not r["geometry_provider_sha"]:
            status="no_elements"
            roles=(("leaf",p),)
        else:
            return
        return self.evidence("model","retained_B_source_geometry_status",roles,(),
                             {"source_geometry_status":status,"source_geometry_state":status},
                             [ref for _,ref,_ in chain],"RETAINED_MODEL_DECLARATION")

    def resolve(self,sid,r):
        if sid in (1844,1845,1889,1915,1939,1963):
            return self.state_fields(sid,r)
        if sid in (1888,1914,1938,1962):
            return self.assembly(sid,r)
        if sid==2136:
            return self.png_crosswalk(r)
        if sid in (1452,1466,1480,1494):
            return self.b_geometry_status(r)
        if sid==1040:
            return self.grass_row(r)
        if sid in (1189,1194):
            return self.door(sid,r)
        if sid in (696,698):
            return self.vertex(sid,r)
        if sid==2572:
            return self.typed_model(r)
        if sid in (1903,1929,1953,1977,2020,2021):
            return self.style(sid,r)
        if sid in (97,170,300,368):
            return self.mod_face(sid,r)
        if sid==1998:
            return self.context_choice(r)
        if sid in (1999,2000):
            return self.feature_element(sid,None,r)
        return None

SOURCES = (97,170,300,368,696,698,1040,1189,1194,1452,1466,1480,1494,1844,1845,1888,1889,1903,1914,1915,1929,1938,1939,1953,1962,1963,
           1977,1998,1999,2000,2020,2021,2136,2572)

def decisions(base, catalog, sources):
    e = SharedEvidence(base)
    idx = SubjectIndex(e,catalog)
    c = idx.c
    with c:
        c.execute("""create table if not exists retained_outcome(
          source_id integer, section text, locator text, column_index integer, pointer text,
          disposition text not null, candidate_count integer not null, primary key(source_id,section,locator,column_index,pointer))""")
    rules = Retained(idx)
    for sid in sources:
        if c.execute("select 1 from checkpoint where rule='retained-correspondence' and source_id=?",(sid,)).fetchone():
            continue
        fields, old = e.table(sid) if sid not in (1998,1999,2000) else (None,e.obj(sid))
        cache = {}
        totals = Counter()
        with c:
            for sec,loc,col,ptr,field,value in list(c.execute("""
                 select section,locator,column_index,pointer,field,value from decisions
                 where source_id=? and hold is not null order by section,locator,column_index,pointer""",(sid,))):
                if ptr:
                    tokens = pointer_tokens(ptr)
                    if len(tokens)!=3 or tokens[0] not in ("D_choices","elements","styles"):
                        continue
                    key = tuple(tokens[:2])
                    r = old[key[0]][int(key[1])]
                    field = tokens[-1]
                    require(r[field]==json.loads(value),("archived JSON value",sid,ptr))
                elif sec=="table":
                    key = loc
                    r = old[loc]
                    require(r[field]==value and fields[col]==field,("archived table value",sid,loc,field))
                else:
                    continue
                totals["reviewed"] += 1
                if key not in cache:
                    cache[key] = rules.replay_style(r) if ptr and tokens[0]=="styles" else rules.resolve(sid,r)
                proof = cache[key]
                address = sid,sec,loc,col,ptr
                status = "no_pinned_counterpart"
                n = 0
                if proof:
                    kind,scope,roles,subkey,attrs,refs,label = proof
                    if field in attrs and meaningful(attrs[field]) and meaningful(value):
                        n = 1
                        status = "retained_value_disagrees"
                        matches = (json.loads(value)==attrs[field]) if ptr else canonical(value,attrs[field])
                        if matches:
                            node = idx.node(kind,scope,roles,subkey)
                            prior = c.execute("""select distinct subject from target_field
                                where (source_id,section,locator,column_index,pointer)=(?,?,?,?,?)""",
                                (sid,sec,loc,-1 if col is None else col,ptr or "")).fetchall()
                            if prior and prior != [(node,)]:
                                # Keep the prior scoped claim in the reused index. It still requires reconciliation.
                                status = "existing_subject_scope_requires_reconciliation"
                            else:
                                record = c.execute("select kind,version,namespace,scope,canonical_key from subject where id=?",
                                                   (node,)).fetchone()
                                idx.observed(node,{field:attrs[field]},refs)
                                idx.target(node,address,field)
                                c.execute("""update decisions set contract=?,subject_key=?,evidence=?,hold=null,details=null,need=null
                                    where source_id=? and section=? and locator=? and column_index is ? and pointer is ?""",
                                    (label,encoded([*record[:4],json.loads(record[4]),field]),
                                     encoded({"references":sorted({tuple(x) for x in refs},key=encoded)}),*address))
                                status = "accepted"
                c.execute("insert into retained_outcome values(?,?,?,?,?,?,?)",(*address,status,n))
                totals[status]+=1
            c.execute("insert into checkpoint values(?,?,?,?)",
                      ("retained-correspondence",sid,e.info[sid][1],totals["reviewed"]))
        print(sid,dict(totals),flush=True)
    idx.c.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline",type=Path)
    p.add_argument("index",type=Path)
    p.add_argument("--source",type=int,nargs="+",default=SOURCES)
    a=p.parse_args()
    verify_base(a.baseline)
    decisions(a.baseline,a.index,a.source)

if __name__=="__main__":
    main()
