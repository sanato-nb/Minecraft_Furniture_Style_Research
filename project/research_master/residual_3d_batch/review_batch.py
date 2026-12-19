"""Resume 3-D residual checks against pinned, previously collected evidence."""
import argparse
import hashlib
import json
import math
import sqlite3
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path

from review_3d_residual import canonical, git_blob
from review_fifth import FifthReview, vector
from more_rules import MoreRules,ArchivedRules,ProjectionRules,AdditionalRules,DedupRules,IntegratedReferenceRules

REVISION = "9575d24af9f6e15aadb568cd7ce0d88a47bdd2bc"
PENDING = "domain_definition_unverified"
BASE_COUNTS = {"1-1":72617,"1-2":210405,"1-3":44564,"1-4":31215,"1-5":2993}
KEY = "sid,sec,loc,col,ptr"
STABLE = ("verified","merged","verified_scope","verified_single_logical_scope")
BASE_TOTAL = 3289980
BASE_RELATIONS = 2389176
COMPONENT = "incomplete_prior_component_or_unresolved_prior_scope"

class Batch(IntegratedReferenceRules,DedupRules,AdditionalRules,ProjectionRules,ArchivedRules,MoreRules,FifthReview):
    def __init__(self, before, output, blobs, assets, retry_tag=None):
        super().__init__(before, output, blobs)
        self.assets = assets
        self.retry_tag = retry_tag
        if retry_tag and not retry_tag.replace("-","").replace("_","").isalnum():
            raise ValueError("Use an alphanumeric retry tag with optional hyphens or underscores")
        self.db.executescript("""
            create table if not exists queue(
                sid integer, sec text, loc text, col integer, ptr text,
                stage text, contract text, field text, evidence_type text,
                primary key(sid,sec,loc,col,ptr)
            ) without rowid;
            create table if not exists attempts(
                rule text, sid integer, eligible integer, emitted integer, state text, detail text,
                primary key(rule,sid)
            ) without rowid;
            create table if not exists scheduled(
                rule text,sid integer,sec text,loc text,col integer,ptr text,
                primary key(rule,sid,sec,loc,col,ptr)
            ) without rowid;
            create table if not exists retained_literal(
                sid integer,sec text,loc text,col integer,ptr text,rs integer,re text,rl text,rc integer,rp text,
                primary key(sid,sec,loc,col,ptr)
            ) without rowid;
        """)
        with self.db:
            total = self.db.execute("select count(*) from prev.residual_3d_decision").fetchone()[0]
            if total != 518234:
                raise ValueError(f"Expected integrated Fifth checkpoint, got {total} residual records")
            self.db.execute("insert or ignore into receipt values('next_base_revision',?)",(REVISION,))
            self.db.execute("""
                insert or ignore into queue
                select a.sid,a.sec,a.loc,a.col,a.ptr,substr(s.stage,1,3),a.contract,a.field,s.format
                from prev.address_state a join prev.source_registry s using(sid)
                left join prev.held h using(sid,sec,loc,col,ptr)
                where a.outcome in (?,?) and h.sid is null
            """,(PENDING,COMPONENT))
            counts = dict(self.db.execute("select stage,count(*) from queue group by stage"))
            if counts != BASE_COUNTS:
                raise ValueError(f"Unexpected baseline residual distribution: {counts}")

    def target(self, sid):
        super().target(sid)
        self.literal_targets={}
        for loc,col,field,contract,digest,role,typ,*root in self.db.execute("""
            select a.loc,a.col,a.field,a.contract,a.raw_hash,a.role,a.typ,
                   v.rep_sid,v.rep_sec,v.rep_loc,v.rep_col,v.rep_ptr
            from prev.address_state a join prev.literal l using(sid,sec,loc,col,ptr)
            join prev.address_representative v using(sid,sec,loc,col,ptr)
            join queue q using(sid,sec,loc,col,ptr)
            where a.sid=? and a.sec='table' and a.ptr='' and a.outcome=?
                  and (a.sid,a.sec,a.loc,a.col,a.ptr)=(v.rep_sid,v.rep_sec,v.rep_loc,v.rep_col,v.rep_ptr)
        """,(sid,PENDING)):
            self.pending[sid][loc,field]=(col,contract,digest,role,typ)
            self.literal_targets[loc,field]=tuple(root)
        for loc, field in self.db.execute("select loc,field from candidates where sid=? and sec='table'",(sid,)):
            self.pending[sid].pop((loc,field),None)

    def emit(self, sid, loc, field, raw, scope, value, evidence):
        before=len(self.rows)
        super().emit(sid,loc,field,raw,scope,value,evidence)
        root=self.literal_targets.get((loc,field))
        if root and len(self.rows)>before:
            row=self.rows[-1]
            self.db.execute("insert into retained_literal values(?,?,?,?,?,?,?,?,?,?)",(*row[:5],*root))

    def mod_template_batch(self,sid):
        models,faces,elements=self.mod_data()
        for loc,r in self.rows_for(sid):
            model=self.mod_by_sha().get(("AF",r["template_sha"]))
            if not model:
                continue
            ml,m=model
            k=m["model_key"],r["element_index"]
            hit=faces.get((*k,r["face"]))
            el=elements.get(k)
            if hit and el and hit[1]["texture_slot"]==r["face_texture_ref"]:
                fl,f=hit
                eloc,e=el
                self.apply_values(sid,loc,r,{"face":f["direction"],"element_rotated":int(Fraction(e["angle"])!=0)},
                                  [[149,ml],[144,fl],[150,eloc]],"mod_template_pinned_geometry")

    def sample_options(self,sid):
        # Fifth already validates case, state option, leaf and provider pins.
        self.samples()

    def rows_for(self,sid):
        header,rows=self.table(sid)
        return ((loc,row) for loc,row in rows if loc in self.requested_locations)

    def apply_values(self,sid,loc,row,expected,proof,scope):
        values = {field:value for field,value in expected.items() if (loc,field) in self.pending[sid]}
        self.emit_checked(sid,loc,row,values,[scope,sid,loc],proof)

    def batch_name(self,name,sid):
        return f"{name}/{sid}" if self.retry_tag is None else f"{name}/{sid}/{self.retry_tag}"

    def run_task(self, name, sid, fields, evaluator):
        batch=self.batch_name(name,sid)
        if self.db.execute("select 1 from batches where name=?",(batch,)).fetchone():
            return
        allowed = set(fields)
        with self.db:
            self.db.executemany("""
                insert or ignore into scheduled
                select ?,sid,sec,loc,col,ptr from queue where sid=? and sec='table' and field=?
            """,((name,sid,field) for field in allowed))
        queue=list(self.db.execute("""
            select q.loc,q.field from queue q
            left join candidates c using(sid,sec,loc,col,ptr)
            where q.sid=? and q.sec='table' and c.sid is null
        """,(sid,)))
        count=sum(field in allowed for _,field in queue)
        if not count:
            return
        self.requested_locations={loc for loc,field in queue if field in allowed}
        def execute():
            self.target(sid)
            self.pending[sid]={k:v for k,v in self.pending[sid].items() if k[1] in allowed}
            evaluator(sid)
            self.db.execute("insert or replace into attempts values(?,?,?,?,?,?)",
                            (name,sid,count,len(self.rows),"checked","exact match required"))
        try:
            self.run(batch,execute)
        except FileNotFoundError as exc:
            self.db.rollback()
            with self.db:
                self.db.execute("insert or replace into attempts values(?,?,?,?,?,?)",
                                (name,sid,count,0,"missing_source",Path(exc.filename).name))

    @cache
    def json_docs(self):
        return self.g_inputs()[0]

    def model_context(self,leaf,provider=None):
        model=self.b_models().get(leaf)
        if not model:
            return None
        ml,m=model
        geo=(m["geometry_provider_path"],m["geometry_provider_sha"])
        if provider and provider!=geo:
            return None
        doc=self.native_doc(*geo)
        if doc is None:
            return None
        return m,doc[0],[[1394,ml],doc[1]]

    def geometry_catalog(self,sid):
        docs=self.json_docs()
        for loc,r in self.rows_for(sid):
            leaf=(r["full_source_path"],r["git_blob_sha"])
            hit=self.model_context(leaf)
            if not hit or leaf not in docs:
                continue
            _,provider,proof=hit
            leaf_doc,leaf_ref=docs[leaf]
            if not provider.get("elements"):
                continue
            status="own" if "elements" in leaf_doc else "inherited"
            if status=="own" and (r["geometry_provider_path"],r["geometry_provider_sha"])!=leaf:
                continue
            if status=="inherited" and not self.leaf_slots(leaf):
                continue
            self.apply_values(sid,loc,r,{"source_geometry_status":status},[*proof,leaf_ref],"archive_geometry_status")

    def vanilla_face(self,sid):
        aliases=[
            ("leaf_source_path","leaf_git_sha","geometry_source_path","geometry_source_git_sha","original_face_side"),
            ("model_path","model_sha","provider_path","provider_sha","face_direction"),
            ("model_source_path","model_source_sha","geometry_source_path","geometry_source_sha","face_side"),
            ("source_path","source_sha","geometry_source_path","geometry_source_sha","face_side"),
            ("source_model_path","model_git_sha","parent_model_path","parent_sha","face"),
        ]
        header=self.table(sid)[0]
        lp,ls,pp,ps,side=next(spec for spec in aliases if set(spec)<=set(header))
        for loc,r in self.rows_for(sid):
            leaf=r[lp],r[ls]
            geo=(r[pp],r[ps]) if r[pp] else leaf
            hit=self.model_context(leaf,geo)
            if not hit:
                continue
            _,body,proof=hit
            ix=int(r["element_index"])
            direction=r[side]
            els=body.get("elements",[])
            if not 0<=ix<len(els):
                continue
            e=els[ix]
            f=e.get("faces",{}).get(direction)
            if f is None:
                continue
            if "face_raw_json" in r and canonical(json.loads(r["face_raw_json"]))!=canonical(f):
                continue
            if "face_texture_original" in r and r["face_texture_original"]!=f.get("texture"):
                continue
            values={side:direction,"texture_slot":f.get("texture"),"tintindex":f.get("tintindex"),
                    "element_zero_thickness":any(a==b for a,b in zip(e["from"],e["to"],strict=True)),
                    "source_uv_status":"absent_UNVERIFIED_implicit_candidate" if "uv" not in f else "explicit"}
            for field,key in (("element_from","from"),("element_to","to"),("element_rotation_source","rotation")):
                if r.get(field) and canonical(json.loads(r[field]))==canonical(e.get(key)):
                    values[field]=r[field]
            texture=f.get("texture")
            resolved=self.resolve_original_face(leaf,geo,texture) if texture else None
            if not resolved and texture:
                resolved=self.resolve_face(leaf,texture)
            if resolved and resolved[0]=="resolved":
                _,res,chain,refs=resolved
                values.update(texture_alias_chain=chain,resolved_source_texture_path=self.resource(res,"textures"),
                              texture_resolved_original_path=self.resource(res,"textures"))
                proof=[*proof,*refs]
            self.apply_values(sid,loc,r,values,proof,"source_model_provider_face")

    @cache
    def mod_by_sha(self):
        return self.unique(self.mod_data()[0].values(),lambda r:(r["mod"],r["source_hash"]))

    def mod_face_batch(self,sid):
        models,faces,elements=self.mod_data()
        for loc,r in self.rows_for(sid):
            leaf_sha=r.get("leaf_sha",r.get("source_leaf_sha"))
            provider_sha=r.get("parent_sha",r.get("parent_template_sha"))
            mod="HC" if "hockeycraft" in self.paths[sid].lower() else "AF"
            leaf=self.mod_by_sha().get((mod,leaf_sha))
            parent=self.mod_by_sha().get((mod,provider_sha))
            if not leaf or not parent:
                continue
            ll,m=leaf
            pl,p=parent
            if not m["model_id"].endswith(":block/"+r["leaf"]) or m["geometry_source_key"]!=p["model_key"]:
                continue
            side=r["face"]
            ix=r["element_index"]
            face=faces.get((p["model_key"],ix,side))
            if face is None:
                continue
            fl,f=face
            slot=r.get("raw_slot",r.get("texture_slot",r.get("source_raw_slot")))
            if slot!=f["texture_slot"]:
                continue
            values={"face":f["direction"],"raw_slot":f["texture_slot"],
                    "face_uv_rotation":f["uv_rotation"]}
            if r.get("parent")==p["model_id"].split("/")[-1]:
                values["parent"]=r["parent"]
            for field in ("original_uv","uv"):
                if f["uv_declared"]=="1" and r.get(field) and vector(r[field])==vector(f["uv"]):
                    values[field]=r[field]
            self.apply_values(sid,loc,r,values,[[149,ll],[149,pl],[144,fl]],"mod_pinned_face")

    def asset(self,digest):
        path=self.assets/digest
        if not path.is_file():
            return None
        body=path.read_bytes()
        actual=git_blob(body) if len(digest)==40 else hashlib.sha256(body).hexdigest()
        if actual!=digest:
            raise ValueError(f"Asset SHA mismatch: {digest}")
        return body

    def png_frames(self,sid):
        from io import BytesIO
        from PIL import Image
        for loc,r in self.rows_for(sid):
            sha=r.get("source_git_sha",r.get("original_PNG_git_sha"))
            body=self.asset(sha)
            if body is None:
                continue
            with Image.open(BytesIO(body)) as src:
                image=src.convert("RGBA")
            w,h=image.size
            if w<=0 or h%w or hashlib.sha256(image.tobytes()).hexdigest()!=r.get("source_RGBA_SHA256",r.get("original_RGBA_SHA256")):
                continue
            pixels=list(image.crop((0,0,w,w)).getdata())
            frame=bytes(c for pixel in pixels for c in pixel)
            if hashlib.sha256(frame).hexdigest()!=r.get("first_frame_sha256",r.get("first_frame_RGBA_SHA256")):
                continue
            visible=[p for p in pixels if p[3]]
            expected=dict(full_width=w,full_height=h,first_frame_width=w,first_frame_height=w,
                          alpha_covered=round(len(visible)/(w*w),5),
                          partly_transparent_pixels=sum(0<p[3]<255 for p in pixels),approx_frame_count=h//w)
            expected.update(full_dimensions=f"{w}x{h}",first_frame_dimensions=f"{w}x{w}",
                            first_frame_alpha_coverage=expected["alpha_covered"],partial_alpha_pixels=expected["partly_transparent_pixels"])
            if visible and r.get("avg_visible_RGB") and json.loads(r["avg_visible_RGB"])==[round(sum(p[i] for p in visible)/len(visible),1) for i in range(3)]:
                expected["avg_visible_RGB"]=r["avg_visible_RGB"]
            self.apply_values(sid,loc,r,expected,[[r.get("path",r.get("original_PNG_path")),sha],[sid,loc]],"png_first_frame_recount")

    def state_variants(self,sid):
        for loc,r in self.rows_for(sid):
            if r["kind"]!="variants":
                continue
            hit=self.state_options().get((r["name"],r["source_sha"],r["variant_key"],r["model"]))
            if not hit:
                continue
            archive,i,j,option=hit
            self.apply_values(sid,loc,r,{"rotation_x":option["x"],"rotation_y":option["y"],"uvlock":option["uvlock"]},
                              [[archive,f"/rows/{i}/source_applies/{j}"]],"exact_archived_state_option")

    @cache
    def state_options(self):
        records=[]
        for sid,path in self.paths.items():
            if "ORIGINAL_STATE_V" not in path or not path.endswith(".json") or not (self.blobs/str(sid)).is_file():
                continue
            for i,r in enumerate(json.loads(self.blob(sid)).get("rows",[])):
                sha=r.get("prior_sha")
                if not sha or r.get("error") or r.get("A_direct_bytes_read") is not True or (
                    sha!=r.get("original_computed_git_sha") or sha!=r.get("original_returned_sha")):
                    continue
                if r.get("kind_actual")!="variants" or r.get("applies_actual")!=len(r.get("source_applies",[])):
                    continue
                for j,option in enumerate(r["source_applies"]):
                    fields={"key","model","x","y","uvlock"}
                    if fields<=option.keys():
                        records.append(((r["blockstate"],sha,option["key"],option["model"]),(sid,i,j,option)))
        return {key:entry for _,(key,entry) in self.unique(enumerate(records),lambda rec:rec[0]).values()}

    def choose(self):
        rules=[]
        for sid,n in self.db.execute("select sid,count(*) from queue where sec='table' group by sid").fetchall():
            if not (self.blobs/str(sid)).is_file():
                continue
            fields={f for (f,) in self.db.execute("select distinct field from queue where sid=? and sec='table'",(sid,))}
            path=self.paths[sid]
            header=set(self.table(sid)[0]) if ".csv" in path or ".tsv" in path else set()
            if "MODEL_GEOMETRY_RECOUNT" in path and {"path","sha","provider_path","provider_sha"}<=header:
                rules.append((n,"geometry_recount",sid,fields & {"parent_chain_json","parents","chain_depth","elements","faces","explicit_uv","implicit_uv"}))
            if sid in (757,1217):
                rules.append((n,"vanilla_state_projection",sid,fields - {"prior_R004_alpha0_UV_count","new_mask_alpha0_UV_recheck"}))
            if "CONNECTION_RULES" in path and {"source_sha","source_path","json_rule_count"}<=header:
                rules.append((n,"mod_state_rule_count",sid,fields & {"json_rule_count"}))
            if "non_face_slot_count" in fields and {"texture_id","source_sha","resource_id","minecraft","source_id","path"}<=header:
                rules.append((n,"mod_nonface_counts",sid,{"non_face_slot_count"}))
            if "UV_EXCEPTIONS" in path and {"texture_id","resource_id","reason","uv","face_instances"}<=header:
                rules.append((n,"uv_exception_counts",sid,fields & {"uv","face_instances"}))
            if sid==483:
                rules.append((n,"old_prior_faces",sid,fields & {"direction","uv"}))
            if {"model_full_source_path","model_git_blob_sha","geometry_source_git_blob_sha","source_PNG_path","original_explicit_UV"}<=header:
                rules.append((n,"explicit_uv_png",sid,fields & {"original_explicit_UV","source_rect_width_pixels",
                    "source_rect_height_pixels","source_rect_sampled_pixels","alpha0","alpha255","alpha_partial",
                    "source_rect_distinct_RGBA","UV_u_axis_reversed","UV_v_axis_reversed"}))
            if {"leaf_sha","parent_sha","png_name","png_sha","raw_slot","original_uv","rect_texels","inside_png_bounds"}<=header:
                rules.append((n,"mod_face_crop",sid,fields & {"pixel_x0","pixel_y0","pixel_x1","pixel_y1",
                    "rect_texels","visible_texels","transparent_texels","partial_alpha_texels","visible_rgba_colors",
                    "mean_visible_r","mean_visible_g","mean_visible_b","integer_pixel_uv","inside_png_bounds"}))
            if {"model_path","model_git_sha","C_entry","C_scope_sha","C_source_evidence_path","C_png_bound_faces"}<=header:
                rules.append((n,"c_scope_rollup",sid,fields & {"C_applied_faces","C_explicit_UV_faces","C_no_UV_key_faces",
                    "C_png_bound_faces","C_template_unbound_faces"}))
            if sid in (538,539):
                rules.append((n,"runtime_records",sid,{"value"}))
            if any(k in path for k in ("TOP_SEAM_PIXEL_COORDS","TOP_FACING_2X2_512_COMBINATIONS","SIDE_EDGE_PAIRWISE")):
                rules.append((n,"glaze_seams",sid,fields))
            if "BLOCKSTATE_256_SELECTIONS" in path and {"facing","mask_decimal","yaw_degrees","base_model"}<=header:
                rules.append((n,"bookshelf_options",sid,fields))
            if {"texture_id","family","game_version","source_url","sha256","visible_pixels","median_rgb"}<=header:
                rules.append((n,"retained_texture_metrics",sid,fields & {
                    "pixels_total","visible_pixels","visible_pct","fully_opaque_pct","mean_alpha","unique_rgb_visible",
                    "dominant_rgb","dominant_pct_visible","median_rgb","mean_luma","luma_std","mean_saturation",
                    "adjacent_horizontal_delta","adjacent_vertical_delta","direction_ratio_vertical_over_horizontal",
                    "left_right_seam_delta","top_bottom_seam_delta","shannon_entropy_colors_bits"}))
            if {"computed_sha","rgba8_sha256","pinned_path","content_sha256","png_color_type"}<=header:
                rules.append((n,"mod_png_ledger",sid,fields & {"width","height","bit_depth","png_color_type","png_frames","png_bytes","pixels_per_u","pixels_per_v"}))
            if {"texture_id","original_status","frame_width","dominant_rgba","rgba_sha256","pixel_box"}<=header:
                rules.append((n,"support_pixels",sid,fields & {"transparent","partial_alpha","opaque","visible_rgb","dominant_rgba"}))
            if "raw_apply" in fields and {"blockstate_path","blockstate_sha","rule_type","variant_key","raw_apply"}<=header:
                rules.append((n,"raw_state_rows",sid,{"raw_apply"}))
            if {"leaf_path","leaf_sha","provider_path","provider_sha","raw_from","raw_to","raw_faces","element_index"}<=header:
                rules.append((n,"vanilla_elements",sid,fields & {"raw_faces","negative_axes","zero_thickness_axes","outside_0_16","face_count",
                    "face_cullface_values","cullface_refs","inherited","rotation_present"}))
            if {"model_key","model_ref","model_sha","parent_ref","parent_sha","element_index","direction","texture_slot"}<=header:
                rules.append((n,"mod_chair_faces",sid,fields & {"direction"}))
            if {"template_sha","element_index","face","face_texture_ref"}<=header:
                rules.append((n,"mod_template_batch",sid,fields & {"face","element_rotated"}))
            if sid==475:
                rules.append((n,"sample_options",sid,fields & {"state_rotation_x","state_rotation_y","state_uvlock"}))
            if "MODEL_GEOMETRY_ALL_" in path:
                rules.append((n,"geometry_catalog",sid,{"source_geometry_status"}))
            if ("FACE" in path or "POTTED" in path or "BINDINGS" in path) and self.table_header_matches(sid):
                rules.append((n,"vanilla_face",sid,fields & {"face","face_direction","face_side","original_face_side",
                    "texture_slot","tintindex","element_zero_thickness","source_uv_status","element_from","element_to",
                    "element_rotation_source","texture_alias_chain","resolved_source_texture_path","texture_resolved_original_path"}))
            if "furniture_mods/v" in path and self.mod_header_matches(sid):
                rules.append((n,"mod_face_batch",sid,fields & {"face","raw_slot","face_uv_rotation","parent","uv","original_uv"}))
            if ("FIRST_FRAME_PIXEL_AUDIT" in path or "F3_PNG_FIRST_FRAME_" in path):
                rules.append((n,"png_frames",sid,fields & {"full_width","full_height","first_frame_width","first_frame_height",
                        "alpha_covered","partly_transparent_pixels","approx_frame_count","avg_visible_RGB","full_dimensions","first_frame_dimensions","first_frame_alpha_coverage","partial_alpha_pixels"}))
            if "blockstates_applied_models" in path:
                rules.append((n,"state_variants",sid,fields & {"rotation_x","rotation_y","uvlock"}))
        return choices_by_yield(rules,self.db)

    def table_header_matches(self,sid):
        name=self.paths[sid]
        if "vanilla_models/" not in name or ".csv" not in name:
            return False
        header=set(self.table(sid)[0])
        return "element_index" in header and any(set(spec)<=header for spec in (
            ("leaf_source_path","leaf_git_sha","geometry_source_path","geometry_source_git_sha","original_face_side"),
            ("model_path","model_sha","provider_path","provider_sha","face_direction"),
            ("model_source_path","model_source_sha","geometry_source_path","geometry_source_sha","face_side"),
            ("source_path","source_sha","geometry_source_path","geometry_source_sha","face_side"),
            ("source_model_path","model_git_sha","parent_model_path","parent_sha","face")))

    def mod_header_matches(self,sid):
        name=self.paths[sid]
        if ".csv" not in name or not any(x in name.lower() for x in ("face","uv")):
            return False
        h=set(self.table(sid)[0])
        return {"leaf","face","element_index","leaf_sha","parent_sha"}<=h

    def literal_citations(self):
        # Read both ends of the pre-existing, approved literal mapping.
        # A newly checked canonical address may support checking its copies.
        results=self.db.execute("""
            select q.sid,q.loc,q.col,q.field,a.contract,a.role,a.typ,a.raw_hash,
                   l.rs,l.rl,l.rc,n.raw,v.rep_sid,v.rep_sec,v.rep_loc,v.rep_col,v.rep_ptr
            from queue q join prev.address_state a using(sid,sec,loc,col,ptr)
            join prev.literal l using(sid,sec,loc,col,ptr)
            join prev.address_representative v using(sid,sec,loc,col,ptr)
            join candidates n on (n.sid,n.sec,n.loc,n.col,n.ptr)=(l.rs,l.re,l.rl,l.rc,l.rp)
            left join candidates duplicate using(sid,sec,loc,col,ptr)
            where q.sec='table' and l.re='table' and q.ptr='' and l.rp='' and (q.sid,q.loc,q.col)!=(l.rs,l.rl,l.rc)
                and a.outcome=? and duplicate.sid is null and q.field=n.field
                and (v.rep_sid,v.rep_sec,v.rep_loc,v.rep_col,v.rep_ptr)=(l.rs,l.re,l.rl,l.rc,l.rp)
        """,(PENDING,)).fetchall()
        additions=[]
        for sid,loc,col,field,contract,role,typ,digest,rs,rl,rc,raw,*root in results:
            if not (self.blobs/str(sid)).is_file():
                continue
            header,rows=self.table(sid)
            row=self.row_index(sid).get(loc)
            if not row or header[col]!=field or canonical(row[field])!=raw or hashlib.sha256(raw.encode()).digest()!=digest:
                continue
            k=(sid,"table",loc,col,"")
            proof=[[rs,"table",rl,rc,"",self.sources[rs]],[sid,loc,col,self.sources[sid]]]
            self.rows.append((*k,field,contract,raw,canonical(["verified_literal_citation",*k,role,typ]),
                              raw,canonical(proof),self.batch))
            additions.append((*k,*root))
        self.db.executemany("insert into retained_literal values(?,?,?,?,?,?,?,?,?,?)",additions)

    @cache
    def row_index(self,sid):
        return dict(self.table(sid)[1])

    def finish_run(self):
        self.finalize()
        self.exact_merges()
        with self.db:
            self.db.execute("drop table if exists remaining")
            self.db.execute("create index if not exists scheduled_address on scheduled(sid,sec,loc,col,ptr)")
            self.db.execute("""
                create table remaining as select q.*,
                    case
                      when a.outcome!=? then 'prior_component_needs_resolution'
                      when c.sid is not null then 'conflicting_scope'
                      when q.evidence_type not in ('TABLE','JSON','JSONL') then 'native_snapshot_rule_or_source_needed'
                      when exists(select 1 from attempts t where t.sid=q.sid and t.state='missing_source')
                        then 'required_pinned_evidence_file_missing'
                      when exists(select 1 from scheduled t where (t.sid,t.sec,t.loc,t.col,t.ptr)=(q.sid,q.sec,q.loc,q.col,q.ptr))
                        then 'scheduled_rule_could_not_prove_value_or_applicability'
                      when q.sec in ('json','jsonl') then 'requires_matching_pinned_document_and_field_projection'
                      else 'requires_field_specific_evidence_rule' 
                    end reason
                from queue q join prev.address_state a using(sid,sec,loc,col,ptr)
                left join decisions d using(sid,sec,loc,col,ptr)
                left join candidates c using(sid,sec,loc,col,ptr)
                where d.sid is null
            """,(PENDING,))

def choices_by_yield(rules, db):
    estimates=[]
    for _,name,sid,fields in rules:
        count=sum(f in fields for (f,) in db.execute("select field from queue where sid=? and sec='table'",(sid,)))
        if count:
            estimates.append((count,name,sid,fields))
    return sorted(estimates,key=lambda r:(-r[0],r[1],r[2]))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("before","output","blobs","assets"):
        parser.add_argument(arg,type=Path)
    parser.add_argument("--retry-tag",help="Recheck unresolved addresses after adding pinned inputs")
    args=parser.parse_args()
    job=Batch(**vars(args))
    for n,rule,sid,fields in job.choose():
        job.run_task(rule,sid,fields,getattr(job,rule))
    for sid,n in job.db.execute("select sid,count(*) from queue where sec='json' group by sid order by 2 desc").fetchall():
        if job.paths[sid].endswith(".json") and (job.blobs/str(sid)).is_file():
            job.run(job.batch_name("archive_json",sid),lambda:job.archive_json(sid))
    for sid,n in job.db.execute("select sid,count(*) from queue where sec='jsonl' group by sid order by 2 desc").fetchall():
        if "STATE_ASSEMBLY" in job.paths[sid] and (job.blobs/str(sid)).is_file():
            job.run(job.batch_name("assemble_jsonl",sid),lambda:job.assemble_jsonl(sid))
    job.run("existing_literal_citations",job.literal_citations)
    # Revisit approved literal copies whenever new rules add root decisions.
    while True:
        count=job.db.execute("select count(*) from candidates").fetchone()[0]
        job.run(f"existing_literal_citations/{count}",job.literal_citations)
        if job.db.execute("select count(*) from candidates").fetchone()[0]==count:
            break
    job.finish_run()
