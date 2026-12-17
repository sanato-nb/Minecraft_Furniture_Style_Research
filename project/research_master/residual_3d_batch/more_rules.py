"""Reusable rules for archived source declarations and vanilla state projections."""
import hashlib
import json
from functools import cache
from io import BytesIO

from review_3d_residual import canonical,git_blob

PATHS=("path","source_path","full_source_path","model_path","blockstate_path",
       "original_source_path","leaf_path","original_model_path")
PINS=("expected_sha","expected_git_sha","source_sha","sha","git_blob_sha","model_git_sha",
      "blockstate_sha","original_source_git_sha","original_model_git_sha","git_blob_sha1","model_sha","leaf_sha")
BODIES=("full_json","source_json","full_source_JSON","original_JSON","original_json","raw_json",
        "source","original","content","data","raw","original_text","source_text","raw_json_text","json_text")
NATIVE="1.21.11/assets/minecraft/"

def pointer(part):
    return str(part).replace("~","~0").replace("/","~1")

def walk(node,ptr=""):
    yield ptr,node
    if isinstance(node,dict):
        for k,v in node.items():
            yield from walk(v,ptr+"/"+pointer(k))
    elif isinstance(node,list):
        for i,v in enumerate(node):
            yield from walk(v,ptr+f"/{i}")

def pins(record):
    if not isinstance(record,dict):
        return
    for pathkey,shakey in zip(("blockstate_path","model_path","leaf_path","provider_path"),
                               ("blockstate_sha","model_git_sha","leaf_sha","provider_sha"),strict=True):
        path,sha=record.get(pathkey),record.get(shakey)
        if valid(path,sha):
            yield path,sha
    path=next((record[k] for k in PATHS if isinstance(record.get(k),str) and record[k].startswith(NATIVE)),None)
    sha=next((record[k] for k in PINS if isinstance(record.get(k),str) and len(record[k])==40),None)
    if valid(path,sha):
        yield path,sha

def valid(path,sha):
    return (isinstance(path,str) and path.startswith(NATIVE) and path.endswith(".json")
            and all(c not in ("","..",".") for c in path.split("/"))
            and isinstance(sha,str) and len(sha)==40 and all(c in "0123456789abcdef" for c in sha))

def same_json(a,b):
    return canonical(a)==canonical(b)

class MoreRules:
    @cache
    def native_doc(self,path,sha):
        if not valid(path,sha):
            return None
        raw=self.pinned_original(path,sha)
        return (json.loads(raw),[path,sha]) if raw is not None else self.g_inputs()[0].get((path,sha))


    def retained_texture_metrics(self,sid):
        # Both original texture analyzers use the same statistic formulae.
        from analyze_vanilla_100 import LABELS,pxstats
        for loc,r in self.rows_for(sid):
            sha=r["sha256"]
            data=self.asset(sha)
            if data is None or r["edition"]!="Java":
                continue
            name=r["texture_id"]
            version=r["game_version"]
            if r["source_path"]!="assets/minecraft/textures/block/"+name+".png" or r["source_branch"]!=version:
                continue
            LABELS.setdefault(name,r["family"])
            metrics,_=pxstats(name,data,version)
            self.apply_values(sid,loc,r,metrics,[[r["source_path"],sha],["retained_texture_metric_contract"]],"retained_png_metrics")

    def mod_png_ledger(self,sid):
        from measure import decode_png,pixel_metrics
        for loc,r in self.rows_for(sid):
            sha=r["computed_sha"]
            raw=self.asset(sha)
            if raw is None and r["source_id"].startswith("MC"):
                raw=self.original(r["minecraft"],r["pinned_path"].removeprefix("assets/minecraft/"))
            if raw is None or hashlib.sha256(raw).hexdigest()!=r["content_sha256"]:
                continue
            image,frames,depth,color=decode_png(raw)
            if hashlib.sha256(image.tobytes()).hexdigest()!=r["rgba8_sha256"]:
                continue
            w,h=image.size
            values=dict(width=w,height=h,bit_depth=depth,png_color_type=color,png_frames=frames,png_bytes=len(raw),
                        pixels_per_u=w/16,pixels_per_v=h/16)
            self.apply_values(sid,loc,r,values,[[r["pinned_path"],sha],[sid,loc]],"mod_png_header")

    def support_pixels(self,sid):
        from PIL import Image
        from measure import pixel_metrics
        textures=self.unique(self.table(445)[1],lambda r:r["texture_id"])
        dimensions=self.unique(self.table(453)[1],lambda r:r["texture_id"])
        for loc,r in self.rows_for(sid):
            hit=textures.get(r["texture_id"])
            dims=dimensions.get(r["texture_id"])
            if not hit or not dims or not r["pixel_box"]:
                continue
            tloc,tex=hit
            dloc,frame=dims
            if (r["resource_id"],tex["computed_sha"])!=(tex["resource_id"],frame["source_sha"]):
                continue
            raw=self.asset(tex["computed_sha"])
            if raw is None and tex["source_id"].startswith("MC"):
                raw=self.original(tex["minecraft"],tex["pinned_path"].removeprefix("assets/minecraft/"))
            if raw is None or r["frame"]!="0":
                continue
            with Image.open(BytesIO(raw)) as src:
                image=src.convert("RGBA")
            if image.size!=(int(r["frame_width"]),int(r["frame_height"])):
                continue
            x0,y0,x1,y1=map(int,r["pixel_box"].split("|"))
            if not (0<=x0<x1<=image.width and 0<=y0<y1<=image.height):
                continue
            crop=image.crop((x0,y0,x1,y1))
            if hashlib.sha256(crop.tobytes()).hexdigest()!=r["rgba_sha256"]:
                continue
            stats=pixel_metrics(crop)
            values=dict(zip(("transparent","partial_alpha","opaque","visible_rgb","dominant_rgba"),stats,strict=True))
            self.apply_values(sid,loc,r,values,[[445,tloc],[453,dloc],[tex["pinned_path"],tex["computed_sha"]]],"retained_uv_support_pixels")

    def raw_state_rows(self,sid):
        for loc,r in self.rows_for(sid):
            ref=(r["blockstate_path"],r["blockstate_sha"])
            hit=self.native_doc(*ref)
            if not hit:
                continue
            body,src=hit
            rule,alt=int(r["rule_index"]),int(r.get("alternative_index",r.get("option_index")))
            if r["rule_type"]=="variants" and "variants" in body:
                # CSV indices are checked against the chosen variant key, which
                # is stable even when object order differs in archived JSON.
                raw=body["variants"].get(r["variant_key"])
            elif r["rule_type"]=="multipart" and 0<=rule<len(body.get("multipart",[])):
                part=body["multipart"][rule]
                if not same_json(part.get("when"),json.loads(r["multipart_when_json"] or "null")):
                    continue
                raw=part["apply"]
            else:
                continue
            options=raw if isinstance(raw,list) else [raw]
            if not 0<=alt<len(options) or not isinstance(options[alt],dict):
                continue
            opt=options[alt]
            if opt.get("model")!=r["model_ref"] or str(len(options))!=r.get("alternative_count",r.get("options_in_rule")):
                continue
            if same_json(opt,json.loads(r["raw_apply"])):
                self.apply_values(sid,loc,r,{"raw_apply":r["raw_apply"]},[src],"exact_blockstate_apply")

    def vanilla_elements(self,sid):
        for loc,r in self.rows_for(sid):
            leaf,provider=(r["leaf_path"],r["leaf_sha"]),(r["provider_path"],r["provider_sha"])
            hit=self.model_context(leaf,provider)
            if not hit:
                continue
            _,doc,proof=hit
            i=int(r["element_index"])
            elements=doc.get("elements",[])
            if not 0<=i<len(elements):
                continue
            item=elements[i]
            if not all(same_json(item[k],json.loads(r["raw_"+k])) for k in ("from","to","faces")):
                continue
            a,b=item["from"],item["to"]
            faces=item["faces"]
            values=dict(raw_faces=r["raw_faces"],negative_axes="".join(k for k,x,y in zip("xyz",a,b) if x>y),
                        zero_thickness_axes="".join(k for k,x,y in zip("xyz",a,b) if x==y),
                        outside_0_16=any(not 0<=x<=16 for x in a+b),face_count=len(faces),
                        face_cullface_values=";".join(f"{k}:{v['cullface']}" for k,v in faces.items() if "cullface" in v),
                        cullface_refs=sum("cullface" in v for v in faces.values()),inherited=leaf!=provider,
                        rotation_present="rotation" in item)
            self.apply_values(sid,loc,r,values,proof,"pinned_geometry_element")

    def mod_chair_faces(self,sid):
        models,faces,_=self.mod_data()
        for loc,r in self.rows_for(sid):
            m=models.get(r["model_key"])
            if not m:
                continue
            ml,m=m
            hit=models.get(m["geometry_source_key"])
            if not hit:
                continue
            pl,p=hit
            if (m["source_hash"],m["model_id"],p["source_hash"],p["model_id"])!=(
                    r["model_sha"],r["model_ref"],r["parent_sha"],r["parent_ref"]):
                continue
            hit=faces.get((p["model_key"],r["element_index"],r["direction"]))
            if not hit or hit[1]["texture_slot"]!=r["texture_slot"]:
                continue
            fl,f=hit
            self.apply_values(sid,loc,r,{"direction":f["direction"]},[[149,ml],[149,pl],[144,fl]],"mod_chair_face")

    def archive_json(self,sid):
        rows=json.loads(self.blob(sid))
        eligible={(loc,ptr):(contract,field,role,typ,digest) for loc,ptr,contract,field,role,typ,digest in
            self.db.execute("""select a.loc,a.ptr,a.contract,a.field,a.role,a.typ,a.raw_hash
                from queue q join prev.address_state a using(sid,sec,loc,col,ptr)
                left join candidates c using(sid,sec,loc,col,ptr)
                left join prev.literal l using(sid,sec,loc,col,ptr)
                left join prev.prior_member p using(sid,sec,loc,col,ptr)
                left join prev.member m using(sid,sec,loc,col,ptr)
                where q.sid=? and q.sec='json' and a.outcome=? and c.sid is null
                and l.sid is null and p.sid is null and m.sid is null""",(sid,"domain_definition_unverified"))}
        for base,record in walk(rows):
            if not isinstance(record,dict):
                continue
            candidates=[(p,s) for p,s in pins(record)]
            if not candidates:
                continue
            for field in BODIES:
                body=record.get(field)
                if not isinstance(body,dict):
                    continue
                for path,sha in dict.fromkeys(candidates):
                    raw=self.pinned_original(path,sha)
                    if raw is None or not same_json(body,json.loads(raw)):
                        continue
                    prefix=base+"/"+pointer(field)
                    for suffix,val in walk(body):
                        if isinstance(val,(dict,list)) or val is None or val=="":
                            continue
                        ptr=prefix+suffix
                        item=eligible.pop(("",ptr),None)
                        if item is None:
                            continue
                        contract,fieldname,role,typ,digest=item
                        text=canonical(val)
                        if hashlib.sha256(canonical(text).encode()).digest()!=digest:
                            raise ValueError(f"JSON value hash mismatch {sid}{ptr}")
                        self.rows.append((sid,"json","",-1,ptr,fieldname,contract,text,
                            canonical(["pinned_json_declaration",sid,ptr,role,typ]),text,
                            canonical([[path,sha,suffix],[sid,ptr]]),self.batch))
                    break

    def assemble_jsonl(self,sid):
        targets=defaultdict_dict(self.db.execute("""select a.loc,a.ptr,a.contract,a.field,a.role,a.typ,a.raw_hash
            from queue q join prev.address_state a using(sid,sec,loc,col,ptr)
            left join candidates c using(sid,sec,loc,col,ptr)
            left join prev.literal l using(sid,sec,loc,col,ptr)
            left join prev.prior_member p using(sid,sec,loc,col,ptr)
            left join prev.member m using(sid,sec,loc,col,ptr)
            where q.sid=? and q.sec='jsonl' and a.outcome='domain_definition_unverified'
              and c.sid is null and l.sid is null and p.sid is null and m.sid is null""",(sid,)))
        if not targets:
            return
        for index,line in enumerate(self.blob(sid).splitlines(),1):
            loc=str(index)
            if loc not in targets:
                continue
            record=json.loads(line)
            path,sha=record["blockstate_path"],record["blockstate_sha"]
            # Rule indices depend on order in the actual pinned source bytes.
            raw=self.pinned_original(path,sha)
            if not valid(path,sha) or raw is None:
                continue
            source=json.loads(raw)
            prop=record["property_combination"]
            state=dict(term.split("=",1) for term in prop.split(",") if term)
            structure=record["structure"]
            if structure=="variants" and "variants" in source:
                rules=[apply if dict(t.split("=",1) for t in key.split(",") if t)==state else None
                       for key,apply in source["variants"].items()]
            elif structure=="multipart" and "multipart" in source:
                rules=[part["apply"] if condition(part.get("when",{}),state) else None
                       for part in source["multipart"]]
            else:
                continue
            matches=[i for i,v in enumerate(rules) if v is not None]
            groups=record["simultaneous_model_groups"]
            if matches!=record["matched_rules"] or matches!=[g["rule_index"] for g in groups]:
                continue
            accepted={"/structure":structure}
            total=0
            ok=True
            for gi,g in enumerate(groups):
                raw=rules[g["rule_index"]]
                options=raw if isinstance(raw,list) else [raw]
                dst=g["alternatives"]
                if len(options)!=len(dst):
                    ok=False
                    break
                total+=len(options)
                for ai,(src,out) in enumerate(zip(options,dst,strict=True)):
                    if src["model"]!=out["model_ref"] or out["choice_index"]!=ai:
                        ok=False
                        break
                    prefix=f"/simultaneous_model_groups/{gi}/alternatives/{ai}/"
                    for field in ("x","y","uvlock","weight"):
                        accepted[prefix+field+"_explicit"]=field in src
                        accepted[prefix+field]=src.get(field)
            if not ok:
                continue
            accepted["/model_option_count"]=total
            self.emit_scalar_rows(sid,"jsonl",loc,record,targets[loc],accepted,[[path,sha,prop]],"pinned_blockstate_assembly")

    def emit_scalar_rows(self,sid,sec,loc,record,targets,accepted,proof,rule):
        original=dict(walk(record))
        for ptr in accepted.keys() & targets.keys():
            val=accepted[ptr]
            if ptr not in original or not same_json(val,original[ptr]):
                continue
            contract,field,role,typ,digest=targets[ptr]
            text=canonical(val)
            if hashlib.sha256(canonical(text).encode()).digest()!=digest:
                raise ValueError(f"Scalar hash mismatch at {sid}:{loc}{ptr}")
            self.rows.append((sid,sec,loc,-1,ptr,field,contract,text,
                              canonical([rule,sid,sec,loc,ptr,role,typ]),text,canonical(proof),self.batch))

def defaultdict_dict(rows):
    grouped={}
    for loc,ptr,*item in rows:
        grouped.setdefault(loc,{})[ptr]=item
    return grouped

def condition(expr,state):
    if not isinstance(expr,dict):
        raise ValueError("Unknown blockstate condition structure")
    for key,value in expr.items():
        if key=="OR" and not any(condition(e,state) for e in value):
            return False
        if key=="AND" and not all(condition(e,state) for e in value):
            return False
        if key not in {"OR","AND"}:
            if key not in state or not isinstance(value,str):
                return False
            negate=value.startswith("!")
            allowed=value.removeprefix("!").split("|")
            if (state[key] in allowed)==negate:
                return False
    return True

JAR_SHA={"1.21.11":"ba2df812c2d12e0219c489c4cd9a5e1f0760f5bd",
         "1.21.1":"30c73b1c5da787909b2f73340419fdf13b9def88"}

class ArchivedRules:
    @cache
    def official_jar(self,version):
        import zipfile
        path=self.assets.parent/(version+".jar")
        if not path.is_file():
            return None
        if hashlib.sha1(path.read_bytes()).hexdigest()!=JAR_SHA[version]:
            raise ValueError(f"Wrong official {version} archive")
        return zipfile.ZipFile(path)

    @cache
    def original(self,version,path):
        jar=self.official_jar(version)
        if jar is None:
            return None
        try:
            return jar.read("assets/minecraft/"+path)
        except KeyError:
            return None

    def pinned_original(self,path,sha):
        first=self.asset(sha)
        if first:
            return first
        if path.startswith(NATIVE):
            body=self.original("1.21.11",path.removeprefix(NATIVE))
        else:
            return None
        if body and (git_blob(body) if len(sha)==40 else hashlib.sha256(body).hexdigest())==sha:
            return body
        return None

    @cache
    def glaze(self,texture):
        from PIL import Image
        expected={"black_glazed_terracotta":"214ce8ca46c60a42b8863655b3895aca839c7ef7cfa511a192dc1974a0ca2758",
                  "white_glazed_terracotta":"cb1ebf9f3f3e93009ff4cab1b2b2b70d41fd87caa40c71942ae51996d12498b4"}
        sha=expected.get(texture)
        if not sha:
            return None
        path=f"textures/block/{texture}.png"
        data=self.original("1.21.11",path)
        if data is None or hashlib.sha256(data).hexdigest()!=sha:
            return None
        with Image.open(BytesIO(data)) as png:
            image=png.convert("RGBA")
        return (image,[[path,sha],[JAR_SHA["1.21.11"]]]) if image.size==(16,16) else None

    def glaze_seams(self,sid):
        # Recompute the exact local coordinates and compare the retained
        # static projection hypotheses under the original declared rotation.
        for loc,r in self.rows_for(sid):
            hit=self.glaze(r["texture_id"])
            if not hit:
                continue
            im,proof=hit
            if "seam_pixel_index" in r:
                j=int(r["seam_pixel_index"])
                if not 0<=j<16:
                    continue
                axis="horizontal" if r["seam"].endswith("horizontal") else "vertical"
                a,b,sa,sb=sample_edge(im,axis,int(r["first_assumed_image_cw_deg"]),int(r["second_assumed_image_cw_deg"]),j)
                v={"seam_pixel_index":j,"RGB_L1":rgb_l1(a,b),"exact_match":int(a==b)}
                for name,pixel,screen,source in zip(("first","second"),(a,b),edge_positions(axis,j),(sa,sb),strict=True):
                    v.update({f"{name}_screen_x":screen[0],f"{name}_screen_y":screen[1],
                              f"{name}_original_png_x":source[0],f"{name}_original_png_y":source[1],
                              f"{name}_RGBA":"|".join(map(str,pixel))})
            elif "tl_image_cw" in r:
                a,b,c,d=(int(r[k+"_image_cw"]) for k in ("tl","tr","bl","br"))
                h1,h2,v1,v2=(edge_summary(im,axis,p,q) for axis,p,q in
                    (("horizontal",a,b),("horizontal",c,d),("vertical",a,c),("vertical",b,d)))
                v=dict(mean_four_edge_rgb_mae=f"{sum(x[0] for x in (h1,h2,v1,v2))/192:.6f}",
                       exact_matching_full_rgb_pairs_out_of_64=sum(x[1] for x in (h1,h2,v1,v2)),
                       top_horizontal_mae=f"{h1[0]/48:.6f}",bottom_horizontal_mae=f"{h2[0]/48:.6f}",
                       left_vertical_mae=f"{v1[0]/48:.6f}",right_vertical_mae=f"{v2[0]/48:.6f}")
            else:
                ref=r["texture_id"]
                world=r["world_face"]
                sign=int(r["assumed_UV_CW_sign"])
                rotations=self.glaze_side_rotations(ref)
                if rotations is None or sign not in {-1,1}:
                    continue
                mapping,refs=rotations
                if (world,r["first_facing"]) not in mapping or (world,r["second_facing"]) not in mapping:
                    continue
                d,e=(sign*mapping[world,r[k]]%360 for k in ("first_facing","second_facing"))
                l1,eq=edge_summary(im,r["seam_axis"],d,e)
                v=dict(RGB_L1_sum_48_channels=l1,RGB_MAE=f"{l1/48:.6f}",exact_pairs=eq,pairs_per_edge=16,
                       assumed_UV_CW_sign=sign)
                proof=[*proof,*refs]
            self.apply_values(sid,loc,r,v,proof,"pinned_static_glaze_projection")

    @cache
    def glaze_side_rotations(self,tex):
        from review_3d_residual_followup import normal
        paths=(f"blockstates/{tex}.json",f"models/block/{tex}.json","models/block/template_glazed_terracotta.json")
        blobs=[self.original("1.21.11",p) for p in paths]
        if any(x is None for x in blobs):
            return None
        states,leaf,root=map(json.loads,blobs)
        if (leaf.get("parent"),leaf.get("textures",{}).get("pattern"))!=(
                "minecraft:block/template_glazed_terracotta","minecraft:block/"+tex):
            return None
        el=root["elements"][0]
        if (el["from"],el["to"])!=([0,0,0],[16,16,16]):
            return None
        mapping={}
        for name,option in states["variants"].items():
            facing=name.removeprefix("facing=")
            for direction in ("north","east","south","west"):
                f=el["faces"][direction]
                if f["uv"]!=[0,0,16,16] or option.get("x",0) or option.get("uvlock",False):
                    return None
                world=normal(direction,0,option.get("y",0))
                mapping[world,facing]=f.get("rotation",0)
        return mapping,[[path,git_blob(raw)] for path,raw in zip(paths,blobs,strict=True)]

    def bookshelf_options(self,sid):
        raw=self.original("1.21.11","blockstates/chiseled_bookshelf.json")
        if raw is None:
            return
        data=json.loads(raw)["multipart"]
        labels=("top_left","top_mid","top_right","bottom_left","bottom_mid","bottom_right")
        for loc,r in self.rows_for(sid):
            facing=r["facing"]
            mask=int(r["mask_decimal"])
            if not 0<=mask<64:
                continue
            state={"facing":facing,**{f"slot_{i}_occupied":str(bool(mask&(1<<i))).lower() for i in range(6)}}
            applies=[rule["apply"] for rule in data if condition(rule.get("when",{}),state)]
            if len(applies)!=7 or any(not isinstance(x,dict) for x in applies):
                continue
            body=[x for x in applies if x["model"]=="minecraft:block/chiseled_bookshelf"]
            if len(body)!=1 or any(str(opt.get("y",0))!=r["yaw_degrees"] for opt in applies):
                continue
            overlay=[x for x in applies if x!=body[0]]
            slots={}
            for i,name in enumerate(labels):
                occupancy="occupied" if mask&(1<<i) else "empty"
                expected=f"chiseled_bookshelf_{occupancy}_slot_{name}"
                if sum(x["model"]=="minecraft:block/"+expected for x in overlay)==1:
                    slots[f"slot{i}"]=expected
            if len(slots)!=6:
                continue
            uvlock={x.get("uvlock") for x in overlay}
            values=dict(model_count=7,base_model="chiseled_bookshelf",body_uvlock=body[0].get("uvlock"),**slots)
            if len(uvlock)==1:
                values["overlay_uvlock"]="unspecified" if uvlock=={None} else next(iter(uvlock))
            self.apply_values(sid,loc,r,values,[["blockstates/chiseled_bookshelf.json",git_blob(raw),JAR_SHA["1.21.11"]]],
                              "pinned_bookshelf_multipart_selection")

    def runtime_records(self,sid):
        import lzma,re,math
        from review_fifth import RESOURCE,SIDES
        version="1.21.1" if sid==538 else "1.21.11"
        meta=json.loads(self.blob(548))["captures"][version]
        raw=lzma.decompress(self.blob(sid))
        rows=self.table(sid)[1]
        self.blob(553)
        if hashlib.sha256(raw).hexdigest()!=meta["sha256"] or len(rows)!=meta["rows"]:
            raise ValueError("Runtime capture does not agree with retained receipt")
        if len({(r["kind"],r["case"],r["key"]) for _,r in rows})!=len(rows):
            raise ValueError("Nonunique runtime capture keys")
        for loc,r in self.rows_for(sid):
            kind,case,key,value=(r[f] for f in ("kind","case","key","value"))
            valid=False
            if kind=="BLOCK" and key=="registry":
                valid=bool(RESOURCE.fullmatch(value))
            elif kind in {"BLOCK","ITEM"} and key=="particle":
                valid=bool(RESOURCE.fullmatch(value))
            elif kind=="BLOCK" and key=="emission":
                valid=value.isdecimal() and 0<=int(value)<=15
            elif kind=="BLOCK" and key=="properties":
                fields=value.split(";")
                valid=all(re.fullmatch(r"[a-z0-9_]+=[a-z0-9_.-]+",f) for f in fields) and (
                    len(fields)==len({f.split("=")[0] for f in fields}))
            elif kind=="BLOCK" and key in {"outline","collision"}:
                if value=="EMPTY":
                    valid=True
                else:
                    try:
                        boxes=[tuple(map(float,box.split(","))) for box in value.split(";")]
                    except ValueError:
                        boxes=[]
                    valid=bool(boxes) and all(len(b)==6 and all(map(math.isfinite,b)) and
                        all(a<=c for a,c in zip(b[:3],b[3:])) for b in boxes)
            elif kind=="CULL" and key in SIDES:
                valid=bool(re.fullmatch(r"air=(true|false);stone=(true|false)",value))
            elif kind=="SPRITE" and key=="id":
                valid=bool(RESOURCE.fullmatch(value))
            elif kind=="SPRITE" and key=="frame_count":
                valid=value.isdecimal() and int(value)>0
            elif kind=="ITEM" and key=="registry":
                valid=bool(RESOURCE.fullmatch(value)) or value=="NOT_REGISTERED"
            if valid:
                self.apply_values(sid,loc,r,{"value":value},[[548,version,meta["sha256"]],[553],[sid,loc]],
                                  "retained_runtime_record")

def edge_positions(axis,j):
    if axis=="horizontal":
        return (15,j),(0,j)
    if axis=="vertical":
        return (j,15),(j,0)
    raise ValueError(f"Unknown edge axis {axis}")

def unrotate(point,angle):
    x,y=point
    return {0:(x,y),90:(y,15-x),180:(15-x,15-y),270:(15-y,x)}[angle]

def sample_edge(image,axis,a,b,j):
    p,q=edge_positions(axis,j)
    p,q=unrotate(p,a),unrotate(q,b)
    return image.getpixel(p),image.getpixel(q),p,q

def rgb_l1(a,b):
    return sum(abs(x-y) for x,y in zip(a[:3],b[:3],strict=True))

def edge_summary(image,axis,a,b):
    pairs=[sample_edge(image,axis,a,b,j)[:2] for j in range(16)]
    return sum(rgb_l1(p,q) for p,q in pairs),sum(p==q for p,q in pairs)

class ProjectionRules:
    @cache
    def official_chain(self,path,sha=None):
        if not path.startswith(NATIVE+"models/"):
            return None
        chain=[]
        seen=set()
        while path:
            if path in seen:
                return None
            seen.add(path)
            data=self.original("1.21.11",path.removeprefix(NATIVE))
            if data is None:
                return None
            digest=git_blob(data)
            if not chain and sha and digest!=sha:
                return None
            doc=json.loads(data)
            chain.append((path,digest,doc))
            parent=doc.get("parent")
            path=self.resource(parent,"models") if isinstance(parent,str) else None
            if parent and path is None:
                return None
        return chain

    def resolve_original_face(self,leaf,provider,texture):
        chain=self.official_chain(*leaf)
        if not chain or next(((p,s) for p,s,d in chain if "elements" in d),None)!=provider:
            return None
        slots={}
        for p,_,doc in chain:
            for slot,value in doc.get("textures",{}).items():
                slots.setdefault(slot,(value,p))
        result=self.resolve(slots,texture[1:]) if texture.startswith("#") else (
            "resolved",texture if ":" in texture else "minecraft:"+texture,"")
        if result is None:
            return None
        status,result,aliases=result
        return status,result,aliases,[[p,s,JAR_SHA["1.21.11"]] for p,s,_ in chain]

    def geometry_recount(self,sid):
        for loc,r in self.rows_for(sid):
            chain=self.official_chain(r["path"],r["sha"])
            if not chain:
                continue
            provider=next(((p,s,d) for p,s,d in chain if "elements" in d),None)
            if provider is None or provider[:2]!=(r["provider_path"],r["provider_sha"]):
                continue
            values={"parents":len(chain),"chain_depth":len(chain)}
            expected=[{"path":p,"sha":s,"parent":doc.get("parent")} for p,s,doc in chain]
            if r.get("parent_chain_json") and same_json(json.loads(r["parent_chain_json"]),expected):
                values["parent_chain_json"]=r["parent_chain_json"]
            elements=provider[2]["elements"]
            faces=[face for element in elements for face in element.get("faces",{}).values()]
            values.update(elements=len(elements),faces=len(faces),explicit_uv=sum("uv" in f for f in faces),
                          implicit_uv=sum("uv" not in f for f in faces))
            self.apply_values(sid,loc,r,values,[[p,s,JAR_SHA["1.21.11"]] for p,s,_ in chain],"official_model_geometry_recount")

    def vanilla_state_projection(self,sid):
        from review_3d_residual_followup import normal
        for loc,r in self.rows_for(sid):
            block=r.get("blockstate",r.get("wood","")+"_trapdoor")
            raw=self.original("1.21.11",f"blockstates/{block}.json")
            if raw is None or r.get("source_blockstate_sha",git_blob(raw))!=git_blob(raw):
                continue
            key=r.get("variant_key",r.get("key"))
            key="" if key=="(default)" else key
            option=json.loads(raw).get("variants",{}).get(key)
            if not isinstance(option,dict):
                continue
            expected=r.get("variant_model","minecraft:block/"+r.get("model",""))
            if option.get("model")!=expected:
                continue
            path=self.resource(expected,"models")
            chain=self.official_chain(path,r.get("leaf_sha")) if path else None
            if not chain:
                continue
            provider=next(((p,s,d) for p,s,d in chain if "elements" in d),None)
            if provider is None:
                continue
            p,sha,doc=provider
            if "source_blockstate_sha" in r:
                if sha!=r["template_sha"] or not p.endswith("/"+r["model_template"]+".json"):
                    continue
                values={"rotation_x":option.get("x",0),"rotation_y":option.get("y",0)}
            else:
                if sha!=r["user_template_git_blob_sha1"] or not p.endswith("/"+r["parent_template"]+".json"):
                    continue
                idx=int(r["element_index"])
                if not 0<=idx<len(doc["elements"]):
                    continue
                e=doc["elements"][idx]
                side=r["local_face"]
                f=e["faces"].get(side)
                if f is None or "rotation" in e:
                    continue
                yaw=option.get("y",0)
                if option.get("x",0)!=int(r["state_x_deg"]) or yaw!=int(r["state_y_deg"]):
                    continue
                values=dict(uvlock=option.get("uvlock",False),local_face=side,
                            projected_face_after_blockstate_y=normal(side,0,yaw),
                            face_uv_rotation_deg=f.get("rotation",0),
                            local_cullface=f.get("cullface",""),
                            projected_cullface_after_blockstate_y=normal(f["cullface"],0,yaw) if "cullface" in f else "")
                for field in ("from","to"):
                    values.update({field+"_"+k:v for k,v in zip("xyz",e[field],strict=True)})
                uv=f.get("uv")
                if uv is None and e["from"]==[0,0,0] and e["to"]==[16,16,16]:
                    uv=[0,0,16,16]
                    values["uv_source"]="inferred_full_cube"
                if uv:
                    values.update(model_uv=" ".join(map(str,uv)),uv_x_reversed=uv[0]>uv[2],uv_y_reversed=uv[1]>uv[3])
            self.apply_values(sid,loc,r,values,[[f"blockstates/{block}.json",git_blob(raw)],
                              *[[p,s,JAR_SHA["1.21.11"]] for p,s,_ in chain]],"source_state_model_projection")

    def mod_state_rule_count(self,sid):
        for loc,r in self.rows_for(sid):
            raw=self.asset(r["source_sha"])
            if raw is None:
                continue
            doc=json.loads(raw)
            kinds=[doc[k] for k in ("variants","multipart") if k in doc]
            if len(kinds)!=1:
                continue
            self.apply_values(sid,loc,r,{"json_rule_count":len(kinds[0])},
                              [[r["source_path"],r["source_sha"]]],"pinned_mod_state_rule_count")

class AdditionalRules:
    def old_prior_faces(self,sid):
        if sid!=483:
            raise ValueError("This lineage schema is specific to the retained prior face ledger")
        self.prior_face_links()

    def explicit_uv_png(self,sid):
        from PIL import Image
        import math
        for loc,r in self.rows_for(sid):
            leaf=(r["model_full_source_path"],r["model_git_blob_sha"])
            chain=self.official_chain(*leaf)
            if not chain:
                continue
            provider=next(((p,s,d) for p,s,d in chain if "elements" in d),None)
            if not provider or provider[1]!=r["geometry_source_git_blob_sha"] or not provider[0].endswith(
                    "/"+r["geometry_source_model"]):
                continue
            ix=int(r["element_index"])
            if not 0<=ix<len(provider[2]["elements"]):
                continue
            face=provider[2]["elements"][ix].get("faces",{}).get(r["face_side"])
            if not face or "uv" not in face or not same_json(json.loads(r["original_explicit_UV"]),face["uv"]):
                continue
            slot=self.resolve_original_face(leaf,provider[:2],face["texture"])
            if not slot or slot[0]!="resolved" or self.resource(slot[1],"textures")!=r["source_PNG_path"]:
                continue
            png=self.pinned_original(r["source_PNG_path"],r["PNG_git_blob_sha"])
            if png is None:
                continue
            with Image.open(BytesIO(png)) as img:
                image=img.convert("RGBA")
            u,v,b,d=face["uv"]
            w,h=image.size
            box=(math.floor(min(u,b)*w/16),math.floor(min(v,d)*h/16),
                 math.ceil(max(u,b)*w/16),math.ceil(max(v,d)*h/16))
            x0,y0,x1,y1=box
            if not (0<=x0<x1<=w and 0<=y0<y1<=h):
                continue
            crop=image.crop(box)
            pixels=list(crop.get_flattened_data())
            values={"original_explicit_UV":r["original_explicit_UV"],"source_rect_width_pixels":x1-x0,
                    "source_rect_height_pixels":y1-y0,"source_rect_sampled_pixels":len(pixels),
                    "alpha0":sum(x[3]==0 for x in pixels),"alpha255":sum(x[3]==255 for x in pixels),
                    "alpha_partial":sum(0<x[3]<255 for x in pixels),"source_rect_distinct_RGBA":len(set(pixels)),
                    "UV_u_axis_reversed":u>b,"UV_v_axis_reversed":v>d}
            self.apply_values(sid,loc,r,values,[*slot[3],[r["source_PNG_path"],r["PNG_git_blob_sha"]]],
                              "pinned_model_face_source_crop")

    def mod_face_crop(self,sid):
        from PIL import Image
        from fractions import Fraction
        models,faces,_=self.mod_data()
        for loc,r in self.rows_for(sid):
            m=self.mod_by_sha().get(("AF",r["leaf_sha"]))
            p=self.mod_by_sha().get(("AF",r["parent_sha"]))
            if not m or not p or m[1]["geometry_source_key"]!=p[1]["model_key"]:
                continue
            hit=faces.get((p[1]["model_key"],r["element_index"],r["face"]))
            if not hit or hit[1]["uv_declared"]!="1" or hit[1]["texture_slot"]!=r["raw_slot"] or not r["original_uv"]:
                continue
            uv=tuple(map(Fraction,r["original_uv"].split("|")))
            if uv!=tuple(map(Fraction,hit[1]["uv"].split("|"))) or not r["png_sha"]:
                continue
            # Check the effective texture slot through the pinned leaf and provider.
            leaf,pdoc=self.asset(r["leaf_sha"]),self.asset(r["parent_sha"])
            if leaf is None or pdoc is None or json.loads(leaf).get("parent")!=p[1]["model_id"]:
                continue
            slots={k:(v,p[1]["path"]) for k,v in json.loads(pdoc).get("textures",{}).items()}
            slots.update({k:(v,m[1]["path"]) for k,v in json.loads(leaf).get("textures",{}).items()})
            rawslot=r["raw_slot"]
            resolved=self.resolve(slots,rawslot[1:]) if rawslot.startswith("#") else None
            if not resolved or resolved[0]!="resolved" or resolved[1]!=r["png_name"]:
                continue
            data=self.asset(r["png_sha"])
            if data is None:
                continue
            with Image.open(BytesIO(data)) as src:
                image=src.convert("RGBA")
            a,b,c,d=uv
            w,h=image.size
            axs=(min(a,c)*w/16,min(b,d)*h/16,max(a,c)*w/16,max(b,d)*h/16)
            if any(x.denominator!=1 for x in axs):
                continue
            x0,y0,x1,y1=map(int,axs)
            if not 0<=x0<x1<=w or not 0<=y0<y1<=h:
                continue
            crop=list(image.crop((x0,y0,x1,y1)).get_flattened_data())
            visible=[p for p in crop if p[3]>0]
            values=dict(pixel_x0=x0,pixel_y0=y0,pixel_x1=x1,pixel_y1=y1,rect_texels=len(crop),
                        visible_texels=len(visible),transparent_texels=len(crop)-len(visible),
                        partial_alpha_texels=sum(p[3]<255 for p in visible),visible_rgba_colors=len(set(visible)),
                        integer_pixel_uv=True,inside_png_bounds=True)
            if visible:
                values.update({f"mean_visible_{k}":round(sum(p[i] for p in visible)/len(visible),2)
                               for i,k in enumerate("rgb")})
            self.apply_values(sid,loc,r,values,[[149,m[0]],[149,p[0]],[144,hit[0]],[r["png_name"],r["png_sha"]]],
                              "mod_face_pinned_source_crop")

    def c_scope_rollup(self,sid):
        source=self.unique(self.table(1572)[1],lambda r:(r["source_path"],r["git_blob_sha"]))
        self.blob(1512)
        aliases={"C_applied_faces":"C_applied_faces","C_explicit_UV_faces":"C_explicit_uv_faces",
                 "C_no_UV_key_faces":"C_implicit_uv_key_absent_faces","C_png_bound_faces":"C_bound_png_face_refs",
                 "C_template_unbound_faces":"C_template_unbound_face_refs"}
        for loc,r in self.rows_for(sid):
            if r["C_scope_sha"] not in (self.sources[1572],self.sources[1512]):
                continue
            hit=source.get((r["model_path"],r["model_git_sha"]))
            if not hit or (r["C_entry"],r["C_source_evidence_path"])!=(hit[1]["C_assignment"],hit[1]["C_evidence_path"]):
                continue
            sl,src=hit
            vals={k:src[v] for k,v in aliases.items() if k in r}
            self.apply_values(sid,loc,r,vals,[[1572,sl,self.sources[1572]],[1512,self.sources[1512]]],
                              "scope_rollup_citation_by_model_sha")

class DedupRules:
    def exact_merges(self):
        # Require both rows to have passed this run. Keep existing components
        # and literal relations intact, even when the copies are byte-identical.
        with self.db:
            self.db.execute("""create table if not exists merge_proof(
                sid integer, sec text, loc text, col integer, ptr text,
                rs integer, re text, rl text, rc integer, rp text, proof text,
                primary key(sid,sec,loc,col,ptr)
            ) without rowid""")
            self.db.execute("delete from merge_proof")
            left,right=1308,2506
            if self.blob(left)==self.blob(right) and "v4계승" in self.paths[right]:
                self.mark_exact_copies(left,right,"table",0,canonical(
                    ["explicit_v4_inheritance",self.paths[left],self.paths[right],self.sources[left]]))
            self.state_split()
            self.db.execute("""update decisions as d set (rs,re,rl,rc,rp,outcome)
                =(p.rs,p.re,p.rl,p.rc,p.rp,'equivalent_proved')
                from merge_proof p where (p.sid,p.sec,p.loc,p.col,p.ptr)=(d.sid,d.sec,d.loc,d.col,d.ptr)""")

    def state_split(self):
        split=1630
        full=1623
        required=(split,full,*range(1624,1630))
        if any(not (self.blobs/str(sid)).is_file() for sid in required):
            return
        manifest=json.loads(self.blob(split))
        canonical_bytes=self.blob(full)
        if (manifest["source_canonical_path"],manifest["source_canonical_git_blob_sha"])!=(
                self.paths[full],self.sources[full]):
            raise ValueError("State assembly split has a different canonical source")
        chunks=[]
        for sid,part in zip(range(1624,1630),manifest["parts"],strict=True):
            raw=self.blob(sid)
            if (part["path"],part["blob_sha"],part["states"],part["content_bytes"])!=(
                    self.paths[sid],self.sources[sid],len(raw.splitlines()),len(raw)):
                raise ValueError(f"State assembly shard receipt differs at {sid}")
            chunks.append((sid,raw))
        if b"".join(raw for _,raw in chunks)!=canonical_bytes:
            raise ValueError("State assembly shard concatenation differs from canonical bytes")
        offset=0
        for sid,raw in chunks:
            proof=canonical(["state_assembly_byte_split",self.sources[split],self.sources[full],self.sources[sid],offset])
            self.mark_exact_copies(full,sid,"jsonl",offset,proof)
            offset+=len(raw.splitlines())

    def mark_exact_copies(self,root,copy,sec,offset,proof):
        self.db.execute("""
            insert into merge_proof
            select x.sid,x.sec,x.loc,x.col,x.ptr,r.sid,r.sec,r.loc,r.col,r.ptr,?
            from candidates x join candidates r on
              (r.sid,r.sec,r.loc,r.col,r.ptr)=(?,x.sec,cast(cast(x.loc as integer)+? as text),x.col,x.ptr)
            join decisions xd on (xd.sid,xd.sec,xd.loc,xd.col,xd.ptr)=(x.sid,x.sec,x.loc,x.col,x.ptr)
            join decisions rd on (rd.sid,rd.sec,rd.loc,rd.col,rd.ptr)=(r.sid,r.sec,r.loc,r.col,r.ptr)
            join prev.address_state xa on (xa.sid,xa.sec,xa.loc,xa.col,xa.ptr)=(x.sid,x.sec,x.loc,x.col,x.ptr)
            join prev.address_state ra on (ra.sid,ra.sec,ra.loc,ra.col,ra.ptr)=(r.sid,r.sec,r.loc,r.col,r.ptr)
            where x.sid=? and x.sec=? and x.raw=r.raw and x.contract=r.contract and x.field is r.field
                and xa.role=ra.role and xa.typ=ra.typ
                and xd.outcome='verified_single_logical_scope' and rd.outcome='verified_single_logical_scope'
        """,(proof,root,offset,copy,sec))

class IntegratedReferenceRules:
    @cache
    def mod_reference_db(self):
        import sqlite3,lzma
        db=sqlite3.connect(":memory:")
        db.deserialize(lzma.decompress(self.blob(192)))
        return db

    def mod_nonface_counts(self,sid):
        db=self.mod_reference_db()
        data={r[0]:r[1:] for r in db.execute("""
          select t.id,t.resource_id,t.minecraft,t.source_id,t.path,t.sha,
              count(s.slot) filter (where s.face_count=0)
          from texture t left join model_slot s on t.id=s.texture_id group by t.id
        """)}
        for loc,r in self.rows_for(sid):
            key=int(r["texture_id"])
            hit=data.get(key)
            if hit and tuple(v or "" for v in hit[:-1])==tuple(r[f] for f in
                    ("resource_id","minecraft","source_id","path","source_sha")):
                self.apply_values(sid,loc,r,{"non_face_slot_count":hit[-1]},[[192,"texture",key,self.sources[192]],
                                  [192,"model_slot",key]],"mod_resolved_nonface_slot_census")

    def uv_exception_counts(self,sid):
        from fractions import Fraction
        from collections import Counter
        db=self.mod_reference_db()
        declarations={}
        values=Counter()
        totals=Counter()
        texture={r[0]:r[1:] for r in db.execute("select id,resource_id,path from texture")}
        for tid,provider,ix,side,uv,declared,path,sha,n in db.execute("""
            select v.texture_id,v.provider_key,v.element_index,v.direction,v.uv,
                   v.uv_declared,m.path,m.sha,count(*)
            from effective_face_texture v join model m on m.model_key=v.provider_key
            where v.texture_id is not null group by 1,2,3,4
        """):
            totals[tid]+=n
            if not declared:
                # A partial census cannot certify a group's count.
                continue
            if sha not in declarations:
                body=self.asset(sha)
                declarations[sha]=json.loads(body,parse_float=Fraction) if body else None
            doc=declarations[sha]
            if not doc:
                continue
            face=doc["elements"][ix]["faces"][side]
            rect=tuple(map(Fraction,uv.split("|")))
            if tuple(face.get("uv",()))!=rect:
                continue
            values[(tid,rect)]+=n
        verified=Counter()
        for (tid,rect),n in values.items():
            verified[tid]+=n
        for loc,r in self.rows_for(sid):
            tid=int(r["texture_id"])
            h=texture.get(tid)
            if not h or h[0]!=r["resource_id"] or not r["uv"] or totals[tid]!=verified[tid]:
                continue
            rect=tuple(map(Fraction,r["uv"].split("|")))
            count=values[tid,rect]
            if not count:
                continue
            a,b,c,d=rect
            inside=all(0<=x<=16 for x in rect)
            genuine=(r["reason"]=="ZERO_UV_AREA" and inside and (a==c or b==d) or
                     r["reason"]=="OUTSIDE_TEXTURE_UV" and not inside)
            if genuine:
                self.apply_values(sid,loc,r,{"uv":r["uv"],"face_instances":count},
                                  [[192,"effective_face_texture",tid,self.sources[192]]],
                                  "pinned_explicit_uv_exception_census")
