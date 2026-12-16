"""Incremental semantic review. Usage: python review_3d_residual.py BASE CHECKPOINT OUTPUT PNG_DIR."""
import hashlib
import io
import json
import re
import sqlite3
import sys
from collections import defaultdict
from functools import cache
from pathlib import Path

KEY = "sid,sec,loc,col,ptr"
PENDING = "domain_definition_unverified"
MODEL = re.compile(r"1\.21\.11/assets/minecraft/models/.+\.json")
SHA = re.compile(r"[0-9a-f]{40}")
SIDES = {"down", "up", "north", "south", "east", "west"}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False)


def git_blob(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def readonly(path):
    return Path(path).resolve().as_uri() + "?immutable=1"


class Review:
    def __init__(self, base, checkpoint, output):
        self.base = sqlite3.connect(readonly(base), uri=True)
        self.db = sqlite3.connect(output, uri=True)
        self.db.execute("attach ? as prev", (readonly(checkpoint),))
        self.db.executescript(f"""
        create table if not exists candidates(
            sid integer,sec text,loc text,col integer,ptr text,field text,contract text,
            raw text,scope text,value text,evidence text,batch text,primary key({KEY})
        ) without rowid;
        create table if not exists batches(name text primary key, rows integer);
        create table if not exists receipt(key text primary key,value text);
        """)
        self.pending = {}
        self.rows = []
        self.sources = dict(self.db.execute("select sid,blob from prev.source_registry"))
        identity = tuple(self.db.execute("select value from receipt where key='baseline'"))
        baseline = canonical([Path(checkpoint).stat().st_size, self.sources[1575], 880028, 2453111])
        if identity and identity != ((baseline,),):
            raise ValueError("Different checkpoint")
        with self.db:
            self.db.execute("insert or ignore into receipt values ('baseline',?)", (baseline,))

    @cache
    def table(self, sid):
        blob, = self.base.execute("select git_blob from source where id=?", (sid,)).fetchone()
        assert blob == self.sources[sid], sid
        header, = self.base.execute(
            "select fields from extraction_section where source_id=? and section='table'", (sid,)
        ).fetchone()
        names = json.loads(header)
        assert len(set(names)) == len(names), sid
        return names, [(loc, dict(zip(names, json.loads(payload), strict=True)))
                       for loc, payload in self.base.execute(
            "select locator,payload from source_record where source_id=? and section='table'", (sid,))]

    def target(self, sid):
        self.pending[sid] = {(loc, field): (col, contract, raw_hash, role, typ)
            for loc, col, field, contract, raw_hash, role, typ in self.db.execute(
                """select a.loc,a.col,a.field,a.contract,a.raw_hash,a.role,a.typ
                   from prev.address_state a
                   left join prev.held h using(sid,sec,loc,col,ptr)
                   left join prev.literal l using(sid,sec,loc,col,ptr)
                   left join prev.prior_member p using(sid,sec,loc,col,ptr)
                   left join prev.member m using(sid,sec,loc,col,ptr)
                   where a.sid=? and a.sec='table' and a.col>=0 and a.ptr='' and a.outcome=?
                   and h.sid is null and l.sid is null and p.sid is null and m.sid is null""", (sid,PENDING))}

    def emit(self, sid, loc, field, raw, scope, value, evidence):
        target = self.pending[sid].get((loc, field))
        if target is None:
            return
        col, contract, digest, role, typ = target
        assert self.table(sid)[0][col] == field
        assert hashlib.sha256(canonical(raw).encode()).digest() == digest, (sid, loc, field)
        self.rows.append((sid, "table", loc, col, "", field, contract, canonical(raw),
                          canonical([*scope, role, typ]), canonical(value), canonical(evidence), self.batch))

    def run(self, name, func):
        if self.db.execute("select 1 from batches where name=?", (name,)).fetchone():
            return
        self.batch = name
        self.rows = []
        func()
        with self.db:
            self.db.executemany("insert into candidates values(?,?,?,?,?,?,?,?,?,?,?,?)", self.rows)
            self.db.execute("insert into batches values(?,?)", (name, len(self.rows)))
        print(name, len(self.rows), flush=True)

    def native(self):
        """Keep consistent archived source definitions, preferring exact text pins."""
        models = defaultdict(dict)
        def walk(obj, path):
            if isinstance(obj, list):
                for i, value in enumerate(obj):
                    yield from walk(value, (*path, i))
            if isinstance(obj, dict):
                name = next((obj[k] for k in ("path","full_source_path","source_path","model_path")
                             if isinstance(obj.get(k),str) and MODEL.fullmatch(obj[k])), None)
                sha = next((obj[k] for k in ("sha","git_blob_sha","git_blob_sha1","git_sha","model_sha")
                            if isinstance(obj.get(k),str) and SHA.fullmatch(obj[k])), None)
                if name and sha:
                    for k in ("source","original_json","original","raw","data","json_text","raw_json",
                              "original_text","source_json_text","source_text"):
                        body = obj.get(k)
                        exact = isinstance(body,str) and git_blob(body.encode()) == sha
                        if exact:
                            body = json.loads(body)
                        if isinstance(body,dict) and (
                            "parent" in body or "elements" in body or "textures" in body or "display" in body
                        ):
                            yield (name, sha), body, (*path, k), exact
                for k, value in obj.items():
                    if isinstance(value, (dict,list)):
                        yield from walk(value, (*path, k))
        # These retained JSON archives contain original model objects and/or byte-pinned text.
        for sid, blob, loc, payload in self.base.execute("""
            select s.id,s.git_blob,r.locator,r.payload from source s join source_record r on r.source_id=s.id
            where r.section='json' and s.stage like '1-2%' and
            (upper(s.path) like '%SOURCE%' or upper(s.path) like '%ORIGINAL%' or upper(s.path) like '%CACHE%')
        """):
            if self.sources.get(sid) != blob:
                continue
            for pin, body, ptr, exact in walk(json.loads(payload), ()):
                key = canonical(body)
                witness = [sid, loc, ptr, exact]
                variants = models[pin]
                if key not in variants or exact and not variants[key][1][-1]:
                    variants[key] = (body, witness)
        self.models = {pin: next(iter(options.values())) for pin, options in models.items() if len(options)==1}
        print("consistent model pins", len(self.models), flush=True)

    @staticmethod
    def leaf(row):
        return row["leaf_path"], row["leaf_sha"]

    @cache
    def context(self, model_sid):
        _, rows = self.table(model_sid)
        result = self.unique(rows, self.leaf)
        return result

    @staticmethod
    def unique(rows, key):
        found = {}
        collisions = set()
        for loc, row in rows:
            k = key(row)
            if k in found:
                collisions.add(k)
            found[k] = loc, row
        return {k: v for k, v in found.items() if k not in collisions}

    @staticmethod
    def resource(ref, kind):
        ns, sep, tail = ref.partition(":")
        if not sep:
            ns, tail = "minecraft", ns
        return f"1.21.11/assets/{ns}/{kind}/{tail}" + (".json" if kind == "models" else ".png")

    @cache
    def model_chain(self, model_sid, leaf):
        witness = self.context(model_sid).get(leaf)
        if not witness:
            return None
        loc, r = witness
        chain = [(p["path"], p["sha"]) for p in json.loads(r["parent_chain"])]
        if not chain or chain[0] != leaf or len(chain) != len(set(chain)):
            return None
        documents = [self.models.get(p) for p in chain]
        if any(d is None for d in documents):
            return None
        for index, (doc, _) in enumerate(documents):
            parent = doc.get("parent")
            expected = chain[index+1][0] if index+1<len(chain) else None
            if (self.resource(parent,"models") if isinstance(parent,str) else None) != expected:
                return None
        geometry = next((pin for pin, (doc, _) in zip(chain, documents) if "elements" in doc), None)
        if geometry != (r["geometry_path"], r["geometry_sha"]):
            return None
        slots = {}
        for pin, (doc, _) in zip(chain, documents):
            for slot, raw in doc.get("textures", {}).items():
                slots.setdefault(slot, (raw, pin[0]))
        return geometry, slots, [[model_sid,loc],*[w for _,w in documents]]

    @staticmethod
    def resolve(slots, name):
        chain = []
        while name not in chain:
            chain.append(name)
            if name not in slots:
                return "missing_slot", "", "|".join(chain)
            raw, _ = slots[name]
            if not isinstance(raw,str) or not raw:
                return None
            if not raw.startswith("#"):
                return "resolved", raw if ":" in raw else "minecraft:"+raw, "|".join(chain)
            name = raw[1:]
        return None

    def c_entry(self, face_sid, model_sid, png_sid, slot_sid):
        self.target(face_sid)
        self.target(slot_sid)
        _, png_rows = self.table(png_sid)
        png = self.unique(png_rows, lambda r:r["png_path"])
        _, rows = self.table(face_sid)
        for loc, row in self.unique(rows,lambda r:(self.leaf(r),r["element_index"],r["direction"])).values():
            leaf = self.leaf(row)
            geo = row["geometry_path"],row["geometry_sha"]
            model = self.context(model_sid).get(leaf)
            native = self.models.get(geo)
            direction = row["direction"]
            if not model or not native or direction not in SIDES or geo != (
                model[1]["geometry_path"],model[1]["geometry_sha"]
            ):
                continue
            i = int(row["element_index"])
            elements = native[0].get("elements", [])
            if not 0 <= i < len(elements):
                continue
            elem = elements[i]
            face = elem.get("faces",{}).get(direction)
            if not face or face.get("texture")!=row["face_texture"] or any(
                elem.get(k)!=json.loads(row["element_"+k]) for k in ("from","to")
            ):
                continue
            scope = ["1.21.11","leaf_applied_static_face",leaf,geo,i,direction]
            witness = [[model_sid,model[0]],native[1]]
            uv = face.get("uv")
            if row["uv_type"]=="explicit_source" and isinstance(uv,list) and len(uv)==4 and (
                all(type(v) in (int,float) for v in uv) and uv==json.loads(row["original_uv"])
            ):
                flags = (uv[0]>uv[2],uv[1]>uv[3])
            elif row["uv_type"]=="implicit_source_absent" and "uv" not in face and row["original_uv"]=="":
                flags = (False,False)
            else:
                flags = None
            if flags is not None:
                for field,value in zip(("uv_x_reversed","uv_y_reversed"),flags):
                    if row[field]==str(value):
                        self.emit(face_sid,loc,field,row[field],[*scope,"declared_uv_order",row["uv_type"],field],
                                  value,["original_face_uv_order",witness,uv])
            model_chain = self.model_chain(model_sid,leaf)
            if not model_chain or not row["face_texture"].startswith("#"):
                continue
            resolved = self.resolve(model_chain[1],row["face_texture"][1:])
            if not resolved:
                continue
            status, ref, slots = resolved
            if (ref, slots, status)!=(row["resolved_texture"],row["slot_chain"],row["texture_status"]):
                continue
            png_record = png.get(self.resource(ref,"textures")) if ref else None
            if status=="resolved" and (not png_record or row["png_path"]!=png_record[1]["png_path"] or
                                      not SHA.fullmatch(png_record[1]["png_sha"])):
                continue
            for field in ("texture_status","slot_chain"):
                self.emit(face_sid,loc,field,row[field],[*scope,"texture_application",field],row[field],
                          ["parent_slot_trace",model_chain[2],native[1],None if not png_record else
                           [png_sid,png_record[0],png_record[1]["png_sha"]]])
        for loc,row in self.unique(self.table(slot_sid)[1],lambda r:(self.leaf(r),r["slot"])).values():
            leaf = self.leaf(row)
            model_chain = self.model_chain(model_sid,leaf)
            slot = row["slot"]
            if not model_chain or model_chain[1].get(slot)!=(row["raw_value"],row["defining_source_path"]):
                continue
            result = self.resolve(model_chain[1],slot)
            if result != (row["status"],row["resolved_texture"],row["slot_chain"]):
                continue
            for field in ("slot","raw_value","resolved_texture","slot_chain"):
                if row[field]:
                    self.emit(slot_sid,loc,field,row[field],["1.21.11","effective_model_slot",leaf,slot,field],
                              row[field],["parent_slot_trace",model_chain[2],row["defining_source_path"]])

    def applications(self, sid, spec):
        self.target(sid)
        def key(r):
            return tuple(r[f] for f in spec)
        for loc,r in self.unique(self.table(sid)[1],key).values():
            lp,ls,gp,gs,idx,face = key(r)
            leaf,geo = (lp,ls),(gp,gs)
            if leaf not in self.models or geo not in self.models or face not in SIDES:
                continue
            seen = set()
            current = leaf
            refs = []
            while current not in seen and current in self.models:
                seen.add(current)
                doc,witness = self.models[current]
                refs.append(witness)
                if "elements" in doc:
                    break
                parent = doc.get("parent")
                if not isinstance(parent,str):
                    break
                path = self.resource(parent,"models")
                if path not in self.by_path:
                    break
                current = self.by_path[path]
            if current!=geo or "elements" not in doc or not 0<=int(idx)<len(doc["elements"]):
                continue
            el=doc["elements"][int(idx)]
            definition=el.get("faces",{}).get(face)
            if not definition:
                continue
            scope=["1.21.11","leaf_applied_static_face",leaf,geo,int(idx),face]
            fields={
                "source_element_from": ("declared_element_from",el.get("from"),"json"),
                "source_element_to": ("declared_element_to",el.get("to"),"json"),
                "source_element_rotation": ("declared_element_rotation",el.get("rotation"),"json"),
                "original_rotation": ("declared_element_rotation",el.get("rotation"),"json"),
                "source_texture_ref": ("declared_texture_ref",definition.get("texture"),"text"),
                "source_uv_key_present": ("declared_uv_key_present","uv" in definition,"bool"),
                "source_uv_original_json": ("declared_uv",definition.get("uv"),"json"),
                "source_cullface_key_present": ("declared_cullface_key_present","cullface" in definition,"bool"),
                "source_tint_index_key_present": ("declared_tint_key_present","tintindex" in definition,"bool"),
                "source_declared_face_is_inherited": ("inherited",leaf!=geo,"bool"),
                "original_zero_thickness": ("zero_thickness",any(a==b for a,b in zip(el["from"],el["to"],strict=True)),"bool"),
            }
            for field,(meaning,value,kind) in fields.items():
                if field not in r or r[field]=="":
                    continue
                raw=r[field]
                actual=json.loads(raw) if kind in ("json","bool") else raw
                if canonical(actual)==canonical(value):
                    self.emit(sid,loc,field,raw,[*scope,meaning],value,["original_geometry",refs])

    def glass(self, png_dir):
        from PIL import Image
        self.target(830)
        ledgers = self.unique(self.table(832)[1],lambda r:(r["item_id"],r["texture_id"]))
        pixels = self.unique(self.table(830)[1],lambda r:(r["item_id"],r["texture_id"],r["x"],r["y"]))
        for key,(loc,r) in ledgers.items():
            filepath=png_dir/Path(r["project_copy_path"]).name
            raw=filepath.read_bytes()
            if git_blob(raw)!=r["git_blob_sha"] or hashlib.sha256(raw).hexdigest()!=r["observed_sha256"]:
                raise ValueError(filepath)
            with Image.open(io.BytesIO(raw)) as im:
                assert im.size==(int(r["width"]),int(r["height"]))
                image=im.convert("RGBA")
            for y in range(image.height):
                for x in range(image.width):
                    entry=pixels.get((*key,str(x),str(y)))
                    if not entry:
                        continue
                    address,row=entry
                    rgba=image.getpixel((x,y))
                    expected=[*map(str,rgba),"#"+"".join(f"{n:02X}" for n in rgba)]
                    if row["provenance"]!="mirror_source_png_pillow_decoded" or [
                        row[f] for f in ("r","g","b","a","rgba_hex")
                    ]!=expected:
                        continue
                    for field,value in zip(("r","g","b","a","rgba_hex"),expected,strict=True):
                        scope=["1.21.11","decoded_source_png_pixel",r["project_copy_path"],r["git_blob_sha"],x,y,field]
                        self.emit(830,address,field,row[field],scope,value,["png_decode",832,loc,r["observed_sha256"]])

    def png_metrics(self):
        """Compare full decoded rasters at the same path, blob, decode mode, and RGBA hash."""
        groups = defaultdict(list)
        for sid in (1521,1532,1545,1558,1571,1581,2075,2128,2224,2237,2249,2261):
            self.target(sid)
            def pin(r):
                return (r.get("png_path",r.get("source_path",r.get("path"))),
                        r.get("png_sha",r.get("git_blob_sha",r.get("expected_git_blob_sha"))))
            for k,(loc,r) in self.unique(self.table(sid)[1],pin).items():
                path,sha=k
                if not isinstance(path,str) or not path.startswith("1.21.11/assets/") or (
                    not isinstance(sha,str) or not SHA.fullmatch(sha)
                ):
                    continue
                if sid==2075 and (r["png_decode"]!="PASS_FULL_RASTER_RGBA" or r["git_blob_sha_computed"]!=sha):
                    continue
                if sid>=2128 and r.get("pillow_full_decode")!="PASS":
                    continue
                rgba=r.get("rgba_sha256","")
                if not re.fullmatch("[0-9a-f]{64}",rgba):
                    continue
                try:
                    w,h=(int(r[f]) for f in ("width","height"))
                    counts=tuple(int(r[f]) for f in (
                        "opaque_pixels","transparent_pixels","partial_alpha_pixels","unique_alpha_values"))
                except (KeyError,ValueError):
                    continue
                if min(w,h)<=0 or sum(counts[:3])!=w*h or not 1<=counts[3]<=256:
                    continue
                groups[k].append((sid,loc,r,[rgba,w,h,*counts,r["mode"]]))
        for k,rows in groups.items():
            if len(rows)<2 or len({canonical(m) for _,_,_,m in rows})!=1:
                continue
            refs=[[sid,loc] for sid,loc,_,_ in rows]
            for sid,loc,r,m in rows:
                for f in ("mode","unique_alpha_values"):
                    self.emit(sid,loc,f,r[f],["1.21.11","whole_png_decode",k,m[0],f],r[f],
                              ["corroborated_raster_decode",refs,m])

    def first_frame_projections(self):
        fields=("width","height","first_frame_visible_pixels","first_frame_transparent_pixels",
                "first_frame_partial_alpha_pixels","first_frame_unique_RGB","dominant_RGB")
        def pin(r):
            return r["png_path"],r["png_sha"]
        for observed,decoded in ((1925,1926),(1949,1950),(1973,1974)):
            self.target(observed)
            self.target(decoded)
            left = self.unique(self.table(observed)[1],pin)
            right = self.unique(self.table(decoded)[1],pin)
            if left.keys()!=right.keys() or any(
                any(l[f]!=right[k][1][f] for f in fields) for k,(_,l) in left.items()
            ):
                continue
            for k,(loc,row) in left.items():
                rloc,other=right[k]
                if not SHA.fullmatch(k[1]) or not k[0].startswith("1.21.11/assets/"):
                    continue
                if (row["image_evidence_status"],other["image_evidence_status"])!=(
                    "PNG_FIRST_FRAME_CONTACT_SHEET_VISUALLY_OBSERVED","PIXELS_DECODED_VISUAL_REVIEW_PENDING"
                ):
                    continue
                refs=[[observed,loc],[decoded,rloc]]
                for f in fields[2:]:
                    for sid,address in ((observed,loc),(decoded,rloc)):
                        self.emit(sid,address,f,row[f],["1.21.11","F_first_raster_decoded_metrics",decoded,k,f],
                                  row[f],["full_metric_projection_keep_visual_status_distinct",refs])

    def f_geometry(self):
        fields=("element_count","face_count","UV_explicit","UV_key_absent","bbox_min_json","bbox_max_json",
                "bbox_extent_json","zero_elements","thin_elements","rotated_elements","inverted_elements","outside_elements")
        def key(r):
            return r["model_path"],r["model_sha"],r["geometry_provider_path"],r["geometry_provider_sha"]
        groups=defaultdict(list)
        for sid in (1896,1903,1922,1929,1946,1953,1970,1977,2013,2020,2021):
            self.target(sid)
            for k,(loc,r) in self.unique(self.table(sid)[1],key).items():
                groups[k].append((sid,loc,r))
        for k,rows in groups.items():
            leaf,geo=k[:2],k[2:]
            if leaf not in self.models or geo not in self.models:
                continue
            current=leaf
            refs=[]
            seen=set()
            while current not in seen and current in self.models:
                seen.add(current)
                doc,ref=self.models[current]
                refs.append(ref)
                if "elements" in doc:
                    break
                parent=doc.get("parent")
                if not isinstance(parent,str) or self.resource(parent,"models") not in self.by_path:
                    break
                current=self.by_path[self.resource(parent,"models")]
            elements=doc.get("elements")
            if current!=geo or not elements:
                continue
            faces=[f for e in elements for f in e.get("faces",{}).values()]
            intervals=[list(zip(e["from"],e["to"],strict=True)) for e in elements]
            extents=[[abs(a-b) for a,b in axes] for axes in intervals]
            low=[min(min(axes[i]) for axes in intervals) for i in range(3)]
            high=[max(max(axes[i]) for axes in intervals) for i in range(3)]
            n_uv=sum("uv" in f for f in faces)
            values=(len(elements),len(faces),n_uv,len(faces)-n_uv,low,high,
                    [b-a for a,b in zip(low,high,strict=True)],
                    sum(0 in e for e in extents),sum(min(e)<=1 for e in extents),
                    sum(bool(e.get("rotation")) for e in elements),
                    sum(any(b<a for a,b in axes) for axes in intervals),
                    sum(any(min(a,b)<0 or max(a,b)>16 for a,b in axes) for axes in intervals))
            for sid,loc,r in rows:
                for f,val in zip(fields,values,strict=True):
                    if r[f] in ("","N/A"):
                        continue
                    actual=json.loads(r[f])
                    if actual==val:
                        self.emit(sid,loc,f,r[f],["1.21.11","F_leaf_applied_unrotated_geometry",leaf,geo,f],
                                  val,["native_elements_recalculation",refs])

    def mod_elements(self):
        for sid in (146,150):
            self.target(sid)
        key=lambda r:(r["source_key"],r["element_index"])
        parts=self.unique(self.table(146)[1],key)
        catalog=self.unique(self.table(149)[1],lambda r:r["model_key"])
        faces=defaultdict(list)
        for loc,r in self.table(144)[1]:
            faces[key(r)].append((loc,r))
        for k,(loc,r) in self.unique(self.table(150)[1],key).items():
            if k[0] not in catalog or k not in faces:
                continue
            catloc,model=catalog[k[0]]
            fs=faces[k]
            if len({p["direction"] for _,p in fs})!=len(fs) or int(r["face_count"])!=len(fs):
                continue
            a,b=([float(n) for n in r[f].split("|")] for f in ("source_from","source_to"))
            lo,hi=[min(x,y) for x,y in zip(a,b,strict=True)],[max(x,y) for x,y in zip(a,b,strict=True)]
            dims=[y-x for x,y in zip(lo,hi,strict=True)]
            base=[model[f] for f in ("mod","minecraft","path","source_hash")]
            scope=["mod_declared_element",base,int(k[1])]
            proof=["C_source_coordinates_and_face_rows",[149,catloc],[150,loc],[[144,i] for i,_ in fs]]
            values={"raw_bbox":lo+hi,"raw_size":dims,"face_count":len(fs),
                    "zero_axes":"".join(axis for axis,d in zip("xyz",dims) if d==0),
                    "reversed_axes":"".join(axis for axis,x,y in zip("xyz",a,b) if x>y)}
            def equal(raw,value):
                if isinstance(value,list):
                    import math
                    v=[float(t) for t in raw.split("|")]
                    return len(v)==len(value) and all(math.isclose(a,b,abs_tol=1e-8) for a,b in zip(v,value))
                return str(value)==raw
            if k in parts:
                partloc,part=parts[k]
                for f,meaning,value in (
                    ("size","raw_size",dims),
                    ("center","raw_aabb_center",[(x+y)/2 for x,y in zip(lo,hi)]),
                    ("texture_slots","distinct_declared_face_texture_refs","|".join(sorted({p["texture_slot"] for _,p in fs}))),
                ):
                    if equal(part[f],value):
                        self.emit(146,partloc,f,part[f],[*scope,meaning],value,proof)
            for f,value in values.items():
                if r[f] and equal(r[f],value):
                    self.emit(150,loc,f,r[f],[*scope,f],value,proof)

    def mod_state_domains(self):
        import itertools
        import math
        self.target(153)
        self.target(160)
        def key(r):
            return r["mod"],r["state_id"]
        rule_rows=defaultdict(list)
        for loc,r in self.table(163)[1]:
            rule_rows[key(r)].append((loc,r))
        domains_rows=self.unique(self.table(160)[1],lambda r:(*key(r),r["property"]))
        def leaves(condition):
            for prop,val in condition.items():
                if prop in ("AND","OR"):
                    for member in val:
                        yield from leaves(member)
                else:
                    yield prop,val
        for k,(loc,s) in self.unique(self.table(153)[1],key).items():
            rr=sorted(rule_rows[k],key=lambda lr:int(lr[1]["rule_index"]))
            if [int(r["rule_index"]) for _,r in rr]!=list(range(int(s["rule_count"]))) or (
                sum(int(r["options"]) for _,r in rr)!=int(s["option_count"])
            ):
                continue
            kind=s["kind"]
            if kind not in ("multipart","variants") or any(r["kind"]!=kind for _,r in rr):
                continue
            rules=[json.loads(r["condition"]) for _,r in rr]
            domains=defaultdict(set)
            per_rule=[]
            for rule in rules:
                seen=set()
                for prop,val in leaves(rule):
                    domains[prop].update(val.removeprefix("!").split("|"))
                    seen.add(prop)
                per_rule.append(seen)
            scope=["mod_blockstate_syntactic_observed_domain",k,s["path"],s["source_sha"],kind]
            refs=["source_rule_ordinals",[153,loc],[[163,l] for l,_ in rr]]
            for prop,vals in domains.items():
                entry=domains_rows.get((*k,prop))
                if entry:
                    ploc,p=entry
                    for f,val in (("observed_values","|".join(sorted(vals))),
                                  ("rules_using_property",sum(prop in x for x in per_rule))):
                        if p[f]==str(val):
                            self.emit(160,ploc,f,p[f],[*scope,prop,f],val,refs)
            props=sorted(domains)
            variants=0
            gaps=overlaps=multi=0
            if kind=="variants":
                variants=math.prod(len(domains[p]) for p in props)
                if variants>100000 or any(not set(r)<=domains.keys() for r in rules):
                    continue
                coverage=defaultdict(int)
                for r in rules:
                    for combo in itertools.product(*([r[p]] if p in r else sorted(domains[p]) for p in props)):
                        coverage[combo]+=1
                gaps=variants-len(coverage)
                overlaps=sum(n>1 for n in coverage.values())
            else:
                multi=math.prod(2 if domains[p]<={"true","false"} else len(domains[p]) for p in props)
            for f,val in (("observed_properties","|".join(props)),("multipart_assignments",multi),
                          ("variant_observed_domain_assignments",variants),("variant_observed_domain_gaps",gaps),
                          ("variant_observed_domain_overlaps",overlaps)):
                if s[f] and s[f]==str(val):
                    self.emit(153,loc,f,s[f],[*scope,f],val,refs)

    def sample_faces(self):
        sid=475
        self.target(sid)
        def option(r):
            return tuple(r[f] for f in ("case","rule_index","option_index","model_key","provider_key"))
        handoff=self.unique(self.table(479)[1],option)
        state_options=self.unique(self.table(164)[1],lambda r:tuple(
            r[f] for f in ("mod","state_id","rule_index","option_index","model_key")))
        states=self.unique(self.table(153)[1],lambda r:(r["mod"],r["state_id"]))
        models=self.unique(self.table(149)[1],lambda r:r["model_key"])
        faces=self.unique(self.table(144)[1],lambda r:(r["source_key"],r["element_index"],r["direction"]))
        elements=self.unique(self.table(150)[1],lambda r:(r["source_key"],r["element_index"]))
        for loc,r in self.unique(self.table(sid)[1],lambda r:(*option(r),r["element_index"],r["direction"])).values():
            op=option(r)
            if op not in handoff or r["provider_key"] not in models:
                continue
            hk,h=handoff[op]
            sk=h["mod"],h["state_id"]
            ok=(*sk,r["rule_index"],r["option_index"],r["model_key"])
            if sk not in states or ok not in state_options:
                continue
            stateloc,state=states[sk]
            oloc,o=state_options[ok]
            mloc,model=models[r["provider_key"]]
            if (h["state_sha"],h["model_sha"],h["provider_sha"])!=(
                state["source_sha"],o["model_source_sha"],model["source_hash"]
            ):
                continue
            ek=r["provider_key"],r["element_index"]
            fk=(*ek,r["direction"])
            if fk not in faces or ek not in elements:
                continue
            floc,f=faces[fk]
            eloc,element=elements[ek]
            scope=["sample_static_state_applied_face",model["minecraft"],h["mod"],h["state_id"],
                   h["state_sha"],r["case"],r["rule_index"],r["option_index"],
                   o["model_path"],h["model_sha"],model["path"],h["provider_sha"],int(r["element_index"]),r["direction"],
                   r["resource_id"],r["texture_sha"]]
            proof=["C_face_and_D_option_with_1_5_handoff",[144,floc],[150,eloc],[149,mloc],[164,oloc],[153,stateloc],[479,hk]]
            checked={"state_rotation_x":o["x"],"state_rotation_y":o["y"],"state_uvlock":o["uvlock"],
                     "direction":f["direction"],"cullface":f["cullface"],
                     "local_size":element["raw_size"],"zero_thickness_axes":element["zero_axes"],
                     "uv_rotation":f["uv_rotation"]}
            if f["uv_declared"]=="1" and f["uv"] and f["uv"]==r["uv"]:
                u0,v0,u1,v1=map(float,f["uv"].split("|"))
                checked.update(uv_method="EXPLICIT",u_reversed=str(int(u0>u1)),v_reversed=str(int(v0>v1)))
            for field,val in checked.items():
                if val and r[field]==val:
                    self.emit(sid,loc,field,r[field],[*scope,field],val,proof)

    def finish(self):
        # Block equal scopes with conflicting values, and never move an existing component.
        with self.db:
            self.db.execute("drop table if exists decisions")
            self.db.execute("""create table decisions(
                sid integer,sec text,loc text,col integer,ptr text,rs integer,re text,rl text,rc integer,rp text,
                outcome text,primary key(sid,sec,loc,col,ptr)) without rowid""")
            self.db.execute("""
                insert into decisions
                with consistent as (select scope from candidates group by scope having count(distinct value)=1),
                ranked as (
                    select c.*, first_value(sid) over w rs, first_value(sec) over w re, first_value(loc) over w rl,
                        first_value(col) over w rc, first_value(ptr) over w rp, row_number() over w n
                    from candidates c join consistent using(scope)
                    window w as (partition by scope order by sid,sec,loc,col,ptr)
                )
                select sid,sec,loc,col,ptr,rs,re,rl,rc,rp,
                       case when n=1 then 'verified_single_logical_scope' else 'equivalent_proved' end
                from ranked
            """)
            self.db.execute("""create view if not exists new_review as
                select d.*,c.field,c.contract,c.raw,c.scope,c.value,c.evidence,c.batch
                from decisions d join candidates c using(sid,sec,loc,col,ptr)""")
            bad,=self.db.execute("""select count(*) from decisions d
                left join prev.address_state a using(sid,sec,loc,col,ptr)
                left join prev.held h using(sid,sec,loc,col,ptr)
                join decisions r on (r.sid,r.sec,r.loc,r.col,r.ptr)=(d.rs,d.re,d.rl,d.rc,d.rp)
                where a.outcome is not ? or h.sid is not null or r.outcome!='verified_single_logical_scope'
                """,(PENDING,)).fetchone()
            assert bad==0,bad
        print(self.db.execute("select batch,outcome,count(*) from new_review group by 1,2").fetchall(),flush=True)


def main():
    base, checkpoint, output, png_dir = sys.argv[1:]
    review = Review(base,checkpoint,output)
    review.native()
    pins = defaultdict(list)
    for pin in review.models:
        pins[pin[0]].append(pin)
    review.by_path = {path: options[0] for path,options in pins.items() if len(options)==1}
    for batch in [(1519,1520,1521,1522),(1529,1531,1532,1534),(1542,1543,1545,1547),
                  (1555,1556,1558,1560),(1575,1579,1581,1583)]:
        review.run(f"C_entry_{batch[0]}",lambda:review.c_entry(*batch))
    review.run("v50_applications",lambda:review.applications(2514,(
        "leaf_full_source_path","leaf_git_blob_sha","geometry_source_path","geometry_source_git_sha",
        "source_element_index","source_face_side")))
    review.run("v53_applications",lambda:review.applications(2591,(
        "source_path","source_sha","geometry_source_path","geometry_source_sha","element_index","face_side")))
    review.run("TEX05_R001_pixels",lambda:review.glass(Path(png_dir)))
    review.run("C_G_whole_png_metrics",review.png_metrics)
    review.run("F_first_frame_metric_projections",review.first_frame_projections)
    review.run("F_geometry_metrics",review.f_geometry)
    review.run("mod_c_element_values",review.mod_elements)
    review.run("mod_d_observed_domains",review.mod_state_domains)
    review.run("mod_sample_static_face",review.sample_faces)
    review.finish()


if __name__=="__main__":
    main()
