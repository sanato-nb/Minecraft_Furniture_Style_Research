"""Inspect the fixed applicability census against verified original declarations."""
import argparse
from collections import Counter, defaultdict
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import png
import van001_original_preflight as original
import van001_model_domain as model
import van001_texture_trace as trace
import van001_texture_domain as texture
import van001_state_domain as state

def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def run(args):
    original.require(digest(args.jar)==original.JAR,"official source archive")
    original.require(digest(args.scope)==original.SCOPE,"scope archive")
    original.require(digest(args.baseline)=="832498dda7085813ee994dbbe892a8b370f087a590e1b82cc9220a41f13556a4","baseline archive")
    with ZipFile(args.jar) as jar,ZipFile(args.scope) as locked,ZipFile(args.baseline) as baseline:
        pins={r["path"]:r for r in map(json.loads,locked.open("source_scope.jsonl"))}
        slots=list(map(json.loads,locked.open("render_slots.jsonl")))
        rows=list(map(json.loads,baseline.open("slots.jsonl")))
        original.require(len(rows)==15284 and [s["case_id"] for s in slots]==[r["case_id"] for r in rows],"locked slot order")
        cache={}
        def read(path):
            raw=jar.read(path)
            original.require(sha256(raw).hexdigest()==pins[path]["sha256"] and len(raw)==pins[path]["bytes"],"source drift "+path)
            return raw
        def doc(path):
            if path not in cache:cache[path]=json.loads(read(path))
            return cache[path]
        chain_cache={}
        def chain(path):
            if path in chain_cache:return chain_cache[path]
            visited=set();result=[];p=path
            while p and p in pins:
                original.require(p not in visited,"model chain cycle")
                visited.add(p);j=doc(p);result.append((p,j))
                p=model.resource(j["parent"],"models",".json") if "parent" in j else None
            chain_cache[path]=(result,p)
            return result,p
        parents=defaultdict(set)
        used_by_state=defaultdict(set)
        for p,pin in pins.items():
            if "/models/block/" in p and p.endswith(".json"):
                j=doc(p)
                if "parent" in j:parents[model.resource(j["parent"],"models",".json")].add(p)
            if "/blockstates/" in p and p.endswith(".json"):
                for _,_,_,o in state.options(doc(p)):
                    used_by_state[model.resource(o["model"],"models",".json")].add(p)
        def instances(slot):
            path,key=slot["path"],slot["key"]
            if slot["group"]=="MODEL":return [path]
            j=doc(path)
            if slot["group"]=="STATE_OPTION":
                ri,oi=key
                value=state.defs(j)[ri][1]
                options=[value[oi] if isinstance(value,list) else value]
            else:
                rules=j["multipart"]
                original.require([i for i,r in enumerate(rules) if original.matches(r.get("when",{}),key)]==slot["matched_rules"],"multipart selection")
                options=[rules[i]["apply"] for i in slot["matched_rules"]]
                options=[v[0] if isinstance(v,list) else v for v in options]
            return [model.resource(v["model"],"models",".json") for v in options]
        tex_cache={}
        def material(p):
            if p in tex_cache:return tex_cache[p]
            w,h,pixels,_=png.Reader(bytes=read(p)).asRGBA8()
            px=[bytes(r) for r in pixels]
            md=doc(p+".mcmeta") if p+".mcmeta" in pins else {}
            anim=md.get("animation")
            fw,fh,sched,interpolate=texture.schedule(anim,w,h)
            index=sched[0][0];y,x=divmod(index,w//fw)
            raw=b"".join(r[x*fw*4:(x+1)*fw*4] for r in px[y*fh:(y+1)*fh])
            result=(md,int(interpolate),texture.alpha(raw),index,len(sched))
            tex_cache[p]=result
            return result
        matrix=defaultdict(Counter)
        chosen=defaultdict(Counter)
        rows_out=[]
        target_paths=defaultdict(set)
        for slot,row in zip(slots,rows,strict=True):
            reason=row["status"]
            if reason=="READY_BOUNDED_INPUT_ONLY":continue
            overlaps=set();specific=set();refs=set()
            for p in instances(slot):
                nodes,miss=chain(p)
                provider=next(((n,j) for n,j in nodes if "elements" in j),None)
                if not provider:
                    overlaps.add("NO_PROVIDER")
                    classification=("UNPINNED_PARENT" if miss else
                        "REFERENCED_BY_BLOCKSTATE_NO_GEOMETRY" if p in used_by_state else
                        "PARENT_OF_MODEL_NO_GEOMETRY" if p in parents else "NO_GEOMETRY_NO_BLOCKSTATE_OR_CHILD")
                    if reason=="NO_PROVIDER":
                        specific.add(classification);refs.add(p)
                    continue
                n,j=provider
                partial_faces=0
                for e in j["elements"]:
                    lo,hi=e.get("from"),e.get("to")
                    inversion=original.bridge.numeric(lo,3) and original.bridge.numeric(hi,3) and any(a>b for a,b in zip(lo,hi))
                    if inversion or not(original.bridge.numeric(lo,3) and original.bridge.numeric(hi,3)):
                        overlaps.add("ELEMENT_COORDINATES")
                        if reason=="ELEMENT_COORDINATES":
                            refs.add(n)
                            specific.add("INVERTED_ENDPOINTS" if inversion else "MALFORMED_ENDPOINTS")
                    if lo and hi and (min(lo)<0 or max(hi)>16):
                        overlaps.add("EXTENDS_BLOCK")
                    for direction,fd in e["faces"].items():
                        if not inversion and any(lo[a]==hi[a] for a in {"east":(1,2),"west":(1,2),"down":(0,2),
                                 "up":(0,2),"north":(0,1),"south":(0,1)}[direction]):
                            overlaps.add("DEGENERATE_FACE")
                            if reason=="DEGENERATE_FACE":
                                specific.add("ZERO_AREA_FACE_DECLARED_ON_THIN_ELEMENT" if sum(a==b for a,b in zip(lo,hi))==1
                                             else "ZERO_AREA_MULTIPLE_AXES");refs.add(n)
                        if "tintindex" in fd:
                            overlaps.add("TINT_UNSUPPORTED")
                            if reason=="TINT_UNSUPPORTED":
                                specific.add("DECLARED_TINT_INDEX_"+str(fd["tintindex"]));refs.add(p)
                        out=trace.trace(nodes,fd["texture"],original.bridge.resource,lambda path:path in pins)
                        if out["reason"]=="SLOT_UNDECLARED":
                            overlaps.add("TEXTURE_SLOT_UNDECLARED")
                            if reason=="TEXTURE_SLOT_UNDECLARED":
                                specific.add("PARENT_WITH_UNBOUND_SLOT" if p in parents else "UNBOUND_SLOT_NO_FURTHER_CHILD")
                                if p in used_by_state:specific.add("REFERENCED_BY_BLOCKSTATE")
                                if not fd["texture"].startswith("#"):specific.add("BARE_FACE_TOKEN")
                                refs.add(p)
                        if out["resolution"]!="RESOLVED":
                            continue
                        tp=out["target_path"]
                        m=doc(tp+".mcmeta") if tp+".mcmeta" in pins else {}
                        if m and (set(m)!={"animation"} or not isinstance(m["animation"],dict)):
                            overlaps.add("METADATA_UNSUPPORTED")
                            if reason=="METADATA_UNSUPPORTED":
                                specific.add("SIDECAR_KEYS:"+",".join(sorted(m)));refs.add(tp)
                        m,interp,alpha,index,k=material(tp)
                        if interp:
                            overlaps.add("INTERPOLATION_UNSUPPORTED")
                            if reason=="INTERPOLATION_UNSUPPORTED":
                                specific.add("FIRST_DECLARED_FRAME_ZERO" if index==0 else "FIRST_DECLARED_FRAME_NONZERO");refs.add(tp)
                        if alpha["partial"]:
                            partial_faces+=1
                            overlaps.add("PARTIAL_ALPHA_SORTING_UNSUPPORTED")
                            if reason=="PARTIAL_ALPHA_SORTING_UNSUPPORTED":
                                refs.add(tp)
                if reason=="PARTIAL_ALPHA_SORTING_UNSUPPORTED" and partial_faces:
                    specific.add("ONE_PARTIAL_FACE_IN_MODEL" if partial_faces==1 else "MULTIPLE_PARTIAL_FACES_IN_MODEL")
            original.require(reason in overlaps and specific,"unexplained hold "+slot["case_id"])
            for k in overlaps:matrix[reason][k]+=1
            for k in specific:chosen[reason][k]+=1
            target_paths[reason].update(refs)
            rows_out.append(dict(case_id=slot["case_id"],status=reason,source_refs=sorted(refs),
                                 details=sorted(specific),overlap=sorted(overlaps)))
        result=dict(first_counts=dict(Counter(r["status"] for r in rows)),held_examined=len(rows_out),
                    observed=dict(chosen),overlap=dict(matrix),
                    distinct_source_refs={k:len(v) for k,v in target_paths.items()}, unchanged_slot_order=True)
        if args.candidate:
            candidate=list(map(json.loads,args.candidate.read_text().splitlines()))
            original.require([r["case_id"] for r in candidate]==[r["case_id"] for r in rows],"candidate slot order")
            transitions=Counter((a["status"],b["status"]) for a,b in zip(rows,candidate,strict=True) if a["status"]!=b["status"])
            original.require(transitions=={("INTERPOLATION_UNSUPPORTED","READY_BOUNDED_INPUT_ONLY"):288},
                             "unexpected first-frame candidate transition")
            result.update(candidate_counts=dict(Counter(r["status"] for r in candidate)),candidate_regressions=0,
                          candidate_only_ready=288)
        args.out.mkdir(parents=True,exist_ok=True)
        dest=args.out/"held-summary.json"
        dest.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        (args.out/"held-rows.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in rows_out))
        print(dest.read_text())


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("jar","scope","baseline","out"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--candidate",type=Path)
    run(parser.parse_args())
