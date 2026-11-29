#!/usr/bin/env python3
"""P04 bounded independent preflight: original byte census, not research approval."""
import argparse, hashlib, io, itertools, json, math, subprocess, tempfile
from collections import Counter
from pathlib import Path
from PIL import Image
import PIL
import png
from van001_scope import main as regenerate
from van001_p04_hold import audit_holds
import van001_p04_dispatch as dispatch
from van001_plan_census import main as plan_regenerate
ROOT=Path("1.21.11/assets/minecraft")
D=Path("project/research_scope/vanilla/VAN001")
FACES=("down","up","north","south","west","east")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def sha(x):return hashlib.sha256(x).hexdigest()
def strict(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            require(k not in d,"duplicate key "+k);d[k]=v
        return d
    def invalid(x):raise ValueError("nonfinite "+x)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
def docs(p):return strict(p.read_bytes())
def path_id(p):return p.as_posix().removeprefix("1.21.11/")
def resource(s,folder,suffix):
    ns,sep,key=s.partition(":")
    if not sep:ns,key="minecraft",ns
    require(ns and key and all(x not in ("",".","..") for x in key.split("/")),"resource path")
    return "assets/"+ns+"/"+folder+"/"+key+suffix
def rows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def choices(v):return v if isinstance(v,list) else [v]
# Separate state evaluator: set algebra over indexed assignments, no calls to original matches().
def leaves(c):
    for k,v in c.items():
        if k in ("AND","OR"):
            for x in v:yield from leaves(x)
        else:yield k,v
def domain(c):
    props={}
    for p,v in c:
        values=set(v.split("|"))
        require(all(values) and all(not x.startswith("!") for x in values),"unsupported condition")
        if values.intersection({"true","false"}):values.update(("true","false"))
        props.setdefault(p,set()).update(values)
    return props
def matching(c,assignments):
    result=set(range(len(assignments)))
    for k,v in c.items():
        if k=="OR":
            selected=set().union(*(matching(x,assignments) for x in v))
        elif k=="AND":
            selected=set(range(len(assignments)))
            for child in v:selected.intersection_update(matching(child,assignments))
        else:
            allowed=frozenset(v.split("|"))
            selected={i for i,a in enumerate(assignments) if a.get(k) in allowed}
        result.intersection_update(selected)
    return result
def state_audit(scope,plan,writer,cfg):
    original_rules={(x["path"],x["rule"],x["option"]):x["option_sha256"] for x in rows(scope/"declared_options.jsonl")}
    original_states={(x["path"],canonical(x["key"])):(x["matched_rules"],x["option_count"]) for x in rows(scope/"syntactic_states.jsonl")}
    original_apps={(x["path"],canonical(x["state"]),x["rule"],x["option"]):x["model"] for x in rows(plan/"state_applications.jsonl")}
    actual_rules={};actual_states={};actual_apps={};trans=Counter();weights=Counter()
    for p in sorted((ROOT/"blockstates").glob("**/*.json")):
        doc=docs(p);path=path_id(p)
        if "variants" in doc:
            defs=list(doc["variants"].items());cases=[(i,[i]) for i in range(len(defs))]
            for selector,_ in defs:
                terms=[x.split("=") for x in selector.split(",") if x]
                require(all(len(x)==2 and all(x) for x in terms) and len({x[0] for x in terms})==len(terms),"variant syntax")
        else:
            defs=[(x.get("when",{}),x["apply"]) for x in doc["multipart"]]
            props=domain(kv for cond,_ in defs for kv in leaves(cond))
            keys=sorted(props);assign=[dict(zip(keys,v)) for v in itertools.product(*(sorted(props[k]) for k in keys))]
            hits=[matching(cond,assign) for cond,_ in defs]
            cases=[(a,[i for i,s in enumerate(hits) if ai in s]) for ai,a in enumerate(assign)]
        for ri,(_,v) in enumerate(defs):
            for oi,o in enumerate(choices(v)):
                x,y,lock=o.get("x",0),o.get("y",0),o.get("uvlock",False)
                require(type(x)==int and type(y)==int and x in (0,90,180,270) and y in (0,90,180,270) and type(lock)==bool,"rotation format")
                w=o.get("weight",1);require(type(w)==int and w>0,"weight")
                trans[(x,y,lock)]+=1;weights[w]+=1
                actual_rules[path,ri,oi]=sha(canonical(o).encode())
        for key,hits in cases:
            count=0
            for ri in hits:
                for oi,o in enumerate(choices(defs[ri][1])):
                    actual_apps[path,canonical(key),ri,oi]=resource(o["model"],"models",".json");count+=1
            actual_states[path,canonical(key)]=(hits,count)
    # Independent evaluator and locked plan use separate source parsers.
    for kind,actual,expected in (("STATE_OPTION",actual_rules,original_rules),("STATE_SYNTAX",actual_states,original_states),("STATE_APPLICATION",actual_apps,original_apps)):
        for ident in sorted(set(actual)|set(expected)):
            binding=dispatch.key(kind,list(ident),["1.21.11/"+ident[0]],cfg)
            writer.add(dispatch.record(binding,dispatch.bound(binding,actual[ident]) if ident in actual else None,dispatch.bound(binding,expected[ident]) if ident in expected else None))
    require(actual_rules==original_rules,"declared option mismatch")
    require(actual_states==original_states,"syntactic state mismatch")
    require(actual_apps==original_apps,"application ID/model mismatch")
    return dict(options=len(actual_rules),states=len(actual_states),applications=len(actual_apps),transform_groups=[dict(x=x,y=y,uvlock=u,count=n) for (x,y,u),n in sorted(trans.items())],weights=dict(sorted(weights.items())),registry_verified=False,weighted_runtime_verified=False)
# Independent leaf-first walk; source files reopened, no parsed analyzer data shared.
def model_audit(plan,writer,cfg):
    candidates={x["path"]:x for x in rows(plan/"model_candidates.jsonl")}
    declared=Counter();rotations=Counter();face_rotations=Counter();tints=0;alias=Counter();providers=Counter();mismatches=[]
    def chain(path):
        seen=set();docs_=[]
        while True:
            require(path not in seen,"parent cycle")
            seen.add(path)
            p=Path("1.21.11")/path
            if not p.is_file():return docs_,"MISSING_OR_BUILTIN"
            doc=docs(p);docs_.append((path,doc))
            if "parent" not in doc:return docs_,"END"
            path=resource(doc["parent"],"models",".json")
    for p in sorted((ROOT/"models/block").glob("**/*.json")):
        path=path_id(p);doc=docs(p)
        for el in doc.get("elements",[]):
            declared["elements"]+=1
            r=el.get("rotation")
            if r:rotations[(r.get("axis"),r.get("angle"),r.get("rescale",False))]+=1
            for f in el.get("faces",{}).values():
                declared["faces"]+=1;declared["explicit_uv" if "uv" in f else "implicit_uv"]+=1
                face_rotations[f.get("rotation",0)]+=1
        chain_,end=chain(path)
        provider=next(((q,v) for q,v in chain_ if "elements" in v),None)
        expected=candidates[path]
        if provider:
            q,v=provider;els=v["elements"];faces=[f for e in els for f in e.get("faces",{}).values()]
            actual=(q,len(els),len(faces),sum("uv" in f for f in faces))
            providers["DECLARED_PROVIDER"]+=1
            table={}
            for _,a in reversed(chain_):table.update(a.get("textures",{}))
            for f in faces:
                tints+=int("tintindex" in f)
                t=f["texture"];seen=set()
                while t.startswith("#") and t[1:] in table and t not in seen:
                    seen.add(t);t=table[t[1:]]
                if t.startswith("#"):status="ALIAS_CYCLE" if t in seen else "ALIAS_MISSING"
                else:status="DIRECT_PATH_PRESENT" if (Path("1.21.11")/resource(t,"textures",".png")).is_file() else "DIRECT_PATH_MISSING"
                alias[status]+=1
        else:
            actual=(None,0,0,0);providers["NO_PROVIDER"]+=1
        want=tuple(expected[k] for k in ("provider","elements","faces","explicit_uv"))
        dispatch.census_unit(writer,cfg,"MODEL_PROVIDER",path,["1.21.11/"+n for n,_ in chain_],list(actual),list(want),supported=provider is not None)
        if actual!=want:mismatches.append(dict(path=path,actual=actual,expected=want))
    require(not mismatches,"provider/count mismatch "+str(mismatches[:3]))
    require(len(candidates)==2390,"model denominator")
    return dict(models=len(candidates),declared=dict(declared),providers=dict(providers),element_rotations=[dict(axis=a,angle=b,rescale=c,count=n) for (a,b,c),n in sorted(rotations.items())],face_rotations=dict(sorted(face_rotations.items())),applied_face_texture_dispositions=dict(alias),applied_tinted_faces=tints,semantic_runtime_verified=False)
def pixel_audit(plan,writer,cfg):
    candidates={x["path"]:x for x in rows(plan/"texture_candidates.jsonl")}
    formats=Counter();frame_errors=[];counts=Counter();digest_rows=[]
    for p in sorted((ROOT/"textures/block").glob("**/*.png")):
        raw=p.read_bytes();path=path_id(p)
        with Image.open(io.BytesIO(raw)) as im:
            im.load();w,h=im.size;rgba=im.convert("RGBA").tobytes()
        pw,ph,pr,info=png.Reader(bytes=raw).asRGBA8()
        independent=b"".join(bytes(row) for row in pr)
        require((pw,ph,independent)==(w,h,rgba),"pixel decoder mismatch "+path)
        formats[(raw[24],raw[25],raw[28])]+=1
        x=candidates[path];require((w,h)==(x["width"],x["height"]),"dimension mismatch")
        counts["files"]+=1;counts["pixels"]+=w*h
        # Independently read metadata; compare candidate geometry and playback index count.
        meta=Path(str(p)+".mcmeta");a=docs(meta).get("animation") if meta.exists() else None
        if a is None:fw,fh=w,h;indices=[0]
        else:
            fw=a.get("width");fh=a.get("height")
            if fw is None and fh is None:fw=fh=min(w,h)
            elif fw is None:fw=w
            elif fh is None:fh=h
            require(type(fw)==int and type(fh)==int and fw>0 and fh>0 and w%fw==0 and h%fh==0,"frame dimensions")
            n=(w//fw)*(h//fh)
            indices=[v["index"] if isinstance(v,dict) else v for v in a.get("frames",[]) or range(n)]
            require(all(type(i)==int and 0<=i<n for i in indices),"frame indices")
            require(type(a.get("frametime",1))==int and a.get("frametime",1)>0,"frame duration")
            require(all(not isinstance(v,dict) or type(v.get("time",a.get("frametime",1)))==int and v.get("time",a.get("frametime",1))>0 for v in a.get("frames",[])),"frame override duration")
            counts["animated"]+=1
        n=(w//fw)*(h//fh)
        require((n,len(indices))==(x["source_frames"],x["playback_entries"]),"frame census mismatch "+path)
        for i in range(n):
            fx=(i%(w//fw))*fw;fy=(i//(w//fw))*fh
            aa=b"".join(rgba[(y*w+fx)*4:(y*w+fx+fw)*4] for y in range(fy,fy+fh))
            bb=b"".join(independent[(y*w+fx)*4:(y*w+fx+fw)*4] for y in range(fy,fy+fh))
            require(aa==bb,"frame pixel mismatch")
        counts["frames"]+=n;counts["playback_entries"]+=len(indices)
        paths=[str(p)]+([str(meta)] if meta.exists() else [])
        dispatch.census_unit(writer,cfg,"PNG_DECODE",path,paths,[w,h,sha(rgba)],[pw,ph,sha(independent)])
        dispatch.census_unit(writer,cfg,"PNG_FRAME_CENSUS",path,paths,[w,h,n,len(indices)],[x["width"],x["height"],x["source_frames"],x["playback_entries"]])
        digest_rows.append([path,sha(rgba),n,len(indices)])
    require(counts["files"]==1111,"PNG denominator")
    return dict(counts=dict(counts),formats=[dict(depth=d,color=c,interlace=i,count=n) for (d,c,i),n in sorted(formats.items())],rgba_ledger_sha256=sha(canonical(digest_rows).encode()),runtime_interpolation_verified=False)
# Fixture-only independent default-UV tables: literal expected values for asymmetric cuboid.
def default_uv(f,lo,hi):
    x,y,z=lo;X,Y,Z=hi
    return {"down":(x,16-Z,X,16-z),"up":(x,z,X,Z),"north":(16-X,16-Y,16-x,16-y),"south":(x,16-Y,X,16-y),"west":(z,16-Y,Z,16-y),"east":(16-Z,16-Y,16-z,16-y)}[f]
def geometry_fixture():
    lo=(2,3,5);hi=(9,11,14)
    expected={"down":(2,2,9,11),"up":(2,5,9,14),"north":(7,5,14,13),"south":(2,5,9,13),"west":(5,5,14,13),"east":(2,5,11,13)}
    require(all(default_uv(f,lo,hi)==expected[f] for f in FACES),"default UV fixture")
    # UV corner permutations tested against explicit asymmetric expected sequence.
    rect=(2,3,9,11);u,v,U,V=rect
    base=[(u,v),(u,V),(U,V),(U,v)]
    explicit=[[(2,3),(2,11),(9,11),(9,3)],[(2,11),(9,11),(9,3),(2,3)],[(9,11),(9,3),(2,3),(2,11)],[(9,3),(2,3),(2,11),(9,11)]]
    require(all([base[(i+j)%4] for i in range(4)]==x for j,x in enumerate(explicit)),"UV permutation fixture")
    # Exact 90-degree rotations, independent matrix vs repeated quarter-turn permutation.
    p=(2,3,5)
    def mat(axis,d):
        a=math.radians(d);c,s=math.cos(a),math.sin(a)
        return {"x":((1,0,0),(0,c,-s),(0,s,c)),"y":((c,0,s),(0,1,0),(-s,0,c)),"z":((c,-s,0),(s,c,0),(0,0,1))}[axis]
    def turn(axis,q):
        x,y,z=q
        return {"x":(x,-z,y),"y":(z,y,-x),"z":(-y,x,z)}[axis]
    for axis in "xyz":
        for d in (0,90,180,270):
            q=p
            for _ in range(d//90):q=turn(axis,q)
            a=tuple(sum(m*v for m,v in zip(row,p)) for row in mat(axis,d))
            require(max(abs(x-y) for x,y in zip(a,q))<=1e-6,"rotation fixture")
    # Negative controls demonstrate mismatch detection, not runtime source verification.
    require(default_uv("north",lo,hi)!=(0,0,16,16),"default UV negative")
    require(base!=explicit[1],"UV permutation negative")
    require(matching({"AND":[{"x":"a"},{"y":"b"}]},[{"x":"a","y":"c"}])==set(),"state negative")
    require(matching({"OR":[{"x":"a"},{"y":"b"}]},[{"x":"a","y":"c"}])=={0},"state positive")
    try:strict(b'{"x":1,"x":2}')
    except ValueError:pass
    else:raise AssertionError("duplicate JSON accepted")
    return dict(default_uv_faces=6,uv_permutations=4,quarter_turn_cases=12,negative_controls=4,scope="formula fixtures only; not game-derived independent UV-lock or mesh proof")
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    plan=json.loads((D/"EXECUTION_PLAN_V1.json").read_bytes())
    require(subprocess.check_output(["git","hash-object",str(D/"EXECUTION_PLAN_V1.json")],text=True).strip()=="0a6fa978c55678680e84cceeb7fc70ba18a84521","plan pin")
    with tempfile.TemporaryDirectory() as tmp:
        scope=Path(tmp)/"scope";p=Path(tmp)/"plan";regenerate(scope);plan_regenerate(p)
        require(json.loads((p/"summary.json").read_bytes())==plan["census"]["summary"],"plan regenerated")
        cfg=dispatch.census_config();writer=dispatch.Writer(out/"census_dispatch.jsonl")
        result=dict(status="BOUNDED_PREFLIGHT_ONLY",state=state_audit(scope,p,writer,cfg),model=model_audit(p,writer,cfg),pixels=pixel_audit(p,writer,cfg),fixtures=geometry_fixture(),environment=dict(pillow=PIL.__version__,pypng=png.__version__),uvlock_independently_verified=False,element_rescale_independently_verified=False,actual_mesh_verified=False,game_registry_verified=False)
        result["unsupported_dispositions"]=audit_holds(scope,p,out)
        for q in rows(out/"unsupported_holds.jsonl"):
            binding=dispatch.key("UNSUPPORTED_"+q["kind"],q["id"],[q["source_path"]],cfg)
            writer.add(dispatch.record(binding,dispatch.bound(binding,q["reason"]),None,supported=False))
        ds=writer.finish();require(ds["rows"]==7592+9193+19440+2390+2*1111+1362,"dispatch denominator")
        require(ds["counts"]=={"PASS":7592+9193+19440+2304+2*1111,"HOLD":86+1362},"dispatch disposition")
        ds.update(config=cfg,status="PARTIAL",scope="SOURCE_STRUCTURE_STATE_PNG_AND_KNOWN_HOLD_ONLY")
        (out/"census_dispatch_summary.json").write_text(canonical(ds)+"\n");print("VAN001_CENSUS_DISPATCH "+canonical(ds),flush=True)
    (out/"summary.json").write_text(canonical(result)+"\n")
    print("VAN001_P04_SUMMARY "+canonical(result),flush=True)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);main(ap.parse_args().out)
