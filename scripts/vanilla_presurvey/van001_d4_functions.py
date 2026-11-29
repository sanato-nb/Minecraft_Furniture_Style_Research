#!/usr/bin/env python3
"""Official pure facing/winding and tick methods on fixed original input occurrences."""
import hashlib,json,subprocess,sys,math
from pathlib import Path
from collections import Counter
import van001_d1 as d
from van001_d4_float import DIRECTIONS, facing_float32, facing_self_test
from van001_d4_exact import facing_status, ledger as write_hold_ledger, self_test
import van001_math_compare as c
from van001_official_oracle import get
D=d.D
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def main(out):
    self_test();facing_self_test()
    out.mkdir(parents=True,exist_ok=True);assert d.T==d.tree("HEAD")
    s=json.loads((D/"SCOPE_LOCK_V1.json").read_bytes())["source"]
    m=json.loads(get("https://piston-meta.mojang.com/v1/packages/"+s["metadata_sha1"]+"/1.21.11.json",s["metadata_sha1"]))
    data=get(s["official_client_url"],s["official_client_sha1"],s["official_client_size"]);assert hashlib.sha256(data).hexdigest()==s["official_client_sha256"]
    jar=out/"client.jar";jar.write_bytes(data);libs=[]
    for x in m["libraries"]:
        a=x.get("downloads",{}).get("artifact")
        if not a or "natives-" in x["name"]:continue
        p=out/"lib"/a["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(get(a["url"],a["sha1"],a.get("size")));libs.append(str(p))
    cp=":".join([str(jar),*libs])
    expected={};keys={};counts=Counter();face_rows=[];occurrences={}
    dirs={f:c.mv(c.B[f],[0,0,1]) for f in c.FACES}
    for p in sorted(d.ROOT.glob("blockstates/**/*.json")):
        j=d.doc(p);defs=list(j["variants"].values()) if "variants" in j else [v["apply"] for v in j["multipart"]]
        for ri,v in enumerate(defs):
            for oi,o in enumerate(v if isinstance(v,list) else [v]):
                counts["options"]+=1;nodes,_,_=d.chain(o["model"]);pv=next(((q,j["elements"]) for q,j in nodes if "elements" in j),None)
                if pv is None:continue
                path,els=pv;x,y=o.get("x",0),o.get("y",0);a=c.state_matrix(x,y)
                for i,e in enumerate(els):
                    for f in e.get("faces",{}):
                        counts["faces"]+=1;k=(path,i,f,x,y)
                        occurrence=[str(p),ri,oi,i,f]
                        if k in keys:
                            expected[keys[k]]["occurrences"]+=1;occurrences[keys[k]].append(occurrence);continue
                        ident=str(len(expected));keys[k]=ident;rot=e.get("rotation")
                        ps=[]
                        for p0 in c.corners(f,e["from"],e["to"]):
                            if rot is not None:
                                R=c.rot(rot["axis"],rot["angle"]);origin=rot["origin"]
                                if rot.get("rescale",False):
                                    R=[[R[i][j]/max(abs(R[z][j]) for z in range(3)) for j in range(3)] for i in range(3)]
                                p0=[q+t for q,t in zip(c.mv(R,sub(p0,origin)),origin)]
                            ps.append([(t+8)/16 for t in c.mv(a,[z-8 for z in p0])])
                        normal=cross(sub(ps[1],ps[0]),sub(ps[2],ps[0]));length=math.sqrt(sum(v*v for v in normal))
                        if length<=1e-12:wanted=["NULL"]
                        else:
                            dots={f:sum(x*y for x,y in zip(normal,v))/length for f,v in dirs.items()};mx=max(dots.values());wanted=[f for f,v in dots.items() if mx-v<=1e-6]
                        wind=rot is None and wanted!=["NULL"]
                        order=None
                        if wind:
                            assert len(wanted)==1
                            lo=[min(p[j] for p in ps) for j in range(3)];hi=[max(p[j] for p in ps) for j in range(3)]
                            wanted_points=c.corners(wanted[0],lo,hi)
                            order=",".join(str(11*(ps.index(list(v))+1)) for v in wanted_points)
                        expected[ident]=dict(wanted=wanted,order=order,occurrences=1,rotated=rot is not None,key=list(k),vertices=ps)
                        occurrences[ident]=[occurrence]
                        face_rows.append(ident+"\t"+str(int(wind))+"\t"+",".join(str(t) for v in ps for t in v))
    assert counts["options"]==7592 and counts["faces"]==73610
    faces=out/"faces.tsv";faces.write_text("\n".join(face_rows)+"\n")
    ledger=[json.loads(l) for l in (D/"PREFLIGHT_P04_D1_ANIMATION.jsonl").read_text().splitlines()];ledger=[x for x in ledger if x["interpolate"]]
    ticks={};tick_rows=[]
    for rec in ledger:
        p=rec["path"];a=d.doc(p+".mcmeta")["animation"];seq=a.get("frames") or list(range(rec["frames"]))
        seq=[(x["index"],x.get("time",a.get("frametime",1))) if isinstance(x,dict) else (x,a.get("frametime",1)) for x in seq]
        assert sum(t for _,t in seq)==rec["total_ticks"]
        expanded=[(i,e,idx,1000*e//dt) for i,(idx,dt) in enumerate(seq) for e in range(dt)];expanded.append(expanded[0]);ticks[p]=expanded
        tick_rows.append(p+"\t"+",".join(f"{i}:{t}" for i,t in seq))
    tp=out/"ticks.tsv";tp.write_text("\n".join(tick_rows)+"\n")
    subprocess.run(["javac","-cp",cp,"-d",str(out),"scripts/vanilla_presurvey/Van001D4.java"],check=True)
    proc=subprocess.run(["java","-cp",str(out)+":"+cp,"van001.Van001D4",str(faces),str(tp)],capture_output=True,text=True)
    print(proc.stderr,flush=True)
    if proc.returncode:print(proc.stdout[-3000:],flush=True);raise SystemExit(proc.returncode)
    seen=set();seen_t=set();hold=[];cnt=Counter();float_counts=Counter();float_examples=[];direction_order_verified=False
    for line in proc.stdout.splitlines():
        q=line.split("\t")
        if q[0]=="DIRECTION_ORDER":
            assert not direction_order_verified and tuple(q[1:])==DIRECTIONS
            direction_order_verified=True
        elif q[0]=="FACE":
            _,i,f,order=q;assert i not in seen;seen.add(i);v=expected[i];n=v["occurrences"]
            predicted=facing_float32(v["vertices"])
            category="null" if f=="NULL" else ("tie" if len(v["wanted"])>1 else "clear")
            float_counts[category+"_total"]+=n
            float_counts[category+("_match" if predicted==f else "_mismatch")]+=n
            if predicted!=f and len(float_examples)<64:
                float_examples.append(dict(id=v["key"],predicted=predicted,official=f,occurrences=n))
            status=facing_status(v["wanted"],f)
            assert status!="FAIL",(i,v,f)
            if status=="HOLD":
                key=v["key"]
                hold.append(dict(id=key,provider_blob=d.T[key[0]][0],candidate_directions=v["wanted"],official_direction=f,vertices=v["vertices"],occurrences=occurrences[i],status=status,reason="DEGENERATE_OFFICIAL_NULL" if f=="NULL" else "NEAR_TIE_NO_INDEPENDENT_UNIQUE_DIRECTION"))
            if f=="NULL":cnt["degenerate_null_occurrences"]+=n
            elif len(v["wanted"])>1:cnt["direction_tie_occurrences"]+=n
            else:cnt["unambiguous_facing_occurrences"]+=n
            if v["order"] is not None:
                assert order==v["order"],(i,v,order)
                cnt["winding_occurrences"]+=n;cnt["winding_reordered_occurrences"]+=n*int(order!="11,22,33,44")
        elif q[0]=="TICK":
            _,p,t,i,e,idx,k=q;t=int(t);assert (p,t) not in seen_t;seen_t.add((p,t))
            assert tuple(map(int,(i,e,idx,k)))==ticks[p][t],(p,t,q,ticks[p][t])
        else:raise ValueError(line)
    assert seen==set(expected) and len(seen_t)==sum(map(len,ticks.values()))
    assert cnt["degenerate_null_occurrences"]==160 and sum(cnt[k] for k in ("degenerate_null_occurrences","direction_tie_occurrences","unambiguous_facing_occurrences"))==73610
    result=dict(status="PASS_BOUNDED_TICK_FACING_WINDING",unique_geometry_faces=len(seen),face_occurrences=73610,counts=dict(cnt),tick_textures=len(ticks),tick_checks=len(seen_t),cycle_wrap_checks=len(ticks),verified_libraries=len(libs),official_output_sha256=hashlib.sha256(proc.stdout.encode()).hexdigest(),limits="Actual official tick invoked with CPU-only state and null GPU resources, progress expression transcribed from bytecode, not RenderPass execution. Official facing and winding invoked on independently calculated vertices; ties not forced to a unique direction; winding only nonrotated nondegenerate faces with marker payload, not complete baked quad or culling.")
    held=sum(len(q["occurrences"]) for q in hold)
    assert held==cnt["direction_tie_occurrences"]+cnt["degenerate_null_occurrences"]
    assert len({tuple(o) for q in hold for o in q["occurrences"]})==held
    result["exact_facing_audit"]=dict(total=73610,PASS=73610-held,HOLD=held,FAIL=0,unique_held_geometry=len(hold),ledger_sha256=write_hold_ledger(out/"exact_facing_holds.jsonl",hold),status="PARTIAL" if held else "PASS")
    assert direction_order_verified and sum(float_counts[k+"_total"] for k in ("null","tie","clear"))==73610
    result["float_facing_diagnostic"]=dict(counts=dict(float_counts),direction_order=list(DIRECTIONS),examples=float_examples,status="DIAGNOSTIC_ONLY",limits="Independent float32 normal and strict direction selection on the SAME precomputed vertices submitted to Java. Not independent official full float vertex construction, actual baked quad, or runtime culling. Historical exact HOLD unchanged.")
    (out/"summary.json").write_text(d.canon(result)+"\n");print("VAN001_D4_FUNCTIONS "+d.canon(result),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
