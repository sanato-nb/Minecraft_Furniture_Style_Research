"""Compare raw-source official vertex helper chain with independent signed matrix candidate."""
import hashlib,json,math,subprocess,sys
from collections import Counter
from pathlib import Path
import van001_d1 as d
import van001_p04_dispatch as dispatch
import van001_math_compare as c
from van001_d4_float import facing_float32, f32
from van001_d4_vertex_float import vertices as float_vertices, matrix_fixture, self_test as float_self_test
def require(ok,msg):
    if not ok:raise ValueError(msg)
def candidate(e,f,x,y):
    ps=[]
    for p in c.corners(f,e["from"],e["to"]):
        r=e.get("rotation")
        if r:
            m=c.rot(r["axis"],r["angle"])
            if r.get("rescale",False):m=[[m[i][j]/max(abs(m[z][j]) for z in range(3)) for j in range(3)] for i in range(3)]
            origin=r["origin"];p=[a+b for a,b in zip(c.mv(m,[a-b for a,b in zip(p,origin)]),origin)]
        ps.append([(a+8)/16 for a in c.mv(c.state_matrix(x,y),[t-8 for t in p])])
    return ps
def main(out):
    out=out.resolve();require(d.T==d.tree("HEAD"),"source drift")
    for name,sha in (("SCOPE_LOCK_V1.json","f062658c88c404393befbe3cb7a796f6fb94a0f0"),("EXECUTION_PLAN_V1.json","0a6fa978c55678680e84cceeb7fc70ba18a84521")):
        require(subprocess.check_output(["git","hash-object",str(d.D/name)],text=True).strip()==sha,"lock drift")
    float_self_test()
    matrix_check=matrix_fixture(d.D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")
    old=json.loads((out/"summary.json").read_bytes());require(old["face_occurrences"]==73610,"prior denominator")
    old_raw=(out/"exact_facing_holds.jsonl").read_bytes()
    require(hashlib.sha256(old_raw).hexdigest()==old["exact_facing_audit"]["ledger_sha256"],"prior hold hash")
    old_holds={tuple(q["id"]):q for q in map(json.loads,old_raw.splitlines())}
    cases={};inputs=[];options=0
    for p in sorted(d.ROOT.glob("blockstates/**/*.json")):
        j=d.doc(p);defs=list(j["variants"].values()) if "variants" in j else [v["apply"] for v in j["multipart"]]
        for ri,v in enumerate(defs):
            for oi,o in enumerate(v if isinstance(v,list) else [v]):
                options+=1
                nodes,_,_=d.chain(o["model"]);pv=next(((q,j["elements"]) for q,j in nodes if "elements" in j),None)
                if pv is None:continue
                path,els=pv;x,y=o.get("x",0),o.get("y",0)
                for i,e in enumerate(els):
                    for f in e.get("faces",{}):
                        k=(path,i,f,x,y);occ=[str(p),ri,oi,i,f]
                        if k in cases:cases[k]["occurrences"].append(occ);continue
                        ident=str(len(cases));cases[k]=dict(id=ident,key=k,vertices=candidate(e,f,x,y),float_vertices=float_vertices(e,f,x,y),fused_vertices=float_vertices(e,f,x,y,True),occurrences=[occ],rotated="rotation" in e)
                        inputs.append("\t".join(map(str,[ident,str(p),ri,oi,path,i,f,x,y])))
    require(options==7592 and len(cases)==10832 and sum(len(v["occurrences"]) for v in cases.values())==73610,"denominator")
    require(set(old_holds)<=set(cases),"old holds orphan")
    infile=out/"vertex_inputs.tsv";infile.write_text("\n".join(inputs)+"\n")
    cp=":".join([str(out/"client.jar"),*map(str,sorted((out/"lib").rglob("*.jar")))])
    require(len(list((out/"lib").rglob("*.jar")))==55,"library count")
    subprocess.run(["javac","-cp",str(out)+":"+cp,"-d",str(out),"scripts/vanilla_presurvey/Van001Vertices.java"],check=True)
    proc=subprocess.run(["java","-cp",str(out)+":"+cp,"van001.Van001Vertices",str(infile)],capture_output=True,text=True,check=True)
    cfg=dispatch.vertex_config(out);dw=dispatch.Writer(out/"vertex_dispatch.jsonl");fixtures=0
    byid={q["id"]:q for q in cases.values()};seen=set();cnt=Counter();rows=[];maxerr=0.;negative=0;fc=Counter();float_rows=[];float_maxerr=0.
    for line in proc.stdout.splitlines():
        tag,ident,official,vs=line.split("\t");require(tag=="VERTEX" and ident not in seen,"unexpected/duplicate")
        seen.add(ident);q=byid[ident];k=q["key"];n=len(q["occurrences"]);raw=list(map(float,vs.split(",")));require(len(raw)==12 and all(math.isfinite(t) for t in raw),"nonfinite vertices")
        actual=[raw[i:i+3] for i in range(0,12,3)];err=max(abs(a-b) for v,w in zip(actual,q["vertices"]) for a,b in zip(v,w))
        maxerr=max(maxerr,err);geo=err<=1e-6;pred=facing_float32(q["vertices"]);same=facing_float32(actual)
        historical=old_holds.get(k);category=("old_null" if historical and historical["official_direction"]=="NULL" else "old_tie" if historical else "old_clear")
        actual32=[[f32(t) for t in v] for v in actual]
        for occ in q["occurrences"]:
            row=dispatch.vertex_unit(occ,k,actual32,official,cfg);dw.add(row)
            if not fixtures:fixtures=dispatch.self_test({a:row[a] for a in ("kind","id","sources","config_sha256")})
        fp=q["float_vertices"];ff=q["fused_vertices"]
        ferr=max(abs(a-b) for v,w in zip(actual32,fp) for a,b in zip(v,w));float_maxerr=max(float_maxerr,ferr)
        fdir=facing_float32(fp);fused_dir=facing_float32(ff)
        fc["total"]+=n
        fc["geometry_PASS" if ferr<=1e-6 else "geometry_FAIL"]+=n
        fc["exact_position_match" if fp==actual32 else "exact_position_mismatch"]+=n
        fc["exact_coordinate_components"]+=n*sum(a==b for v,w in zip(actual32,fp) for a,b in zip(v,w))
        fc["direction_match" if fdir==official else "direction_mismatch"]+=n
        fc["fused_direction_match" if fused_dir==official else "fused_direction_mismatch"]+=n
        fc["fused_exact_position_match" if ff==actual32 else "fused_exact_position_mismatch"]+=n
        fc[category+("_match" if fdir==official else "_mismatch")]+=n
        if pred!=official:fc["prior_mismatch_recovered" if fdir==official else "prior_mismatch_remaining"]+=n
        elif fdir!=official:fc["new_direction_regression"]+=n
        if official=="NULL":fc["null"]+=n
        if pred!=official or fdir!=official or fp!=actual32:
            float_rows.append(dict(id=list(k),source_blob=d.T[k[0]][0],occurrences=q["occurrences"],official_direction=official,previous_direction=pred,float_direction=fdir,fused_direction=fused_dir,official_vertices=actual32,float_vertices=fp,max_error=ferr,status="FAIL" if ferr>1e-6 or fdir!=official else "HOLD" if official=="NULL" else "PASS_BOUNDED"))
        cnt["geometry_PASS" if geo else "geometry_FAIL"]+=n
        cnt[category+"_total"]+=n
        cnt[category+("_direction_match" if pred==official else "_direction_mismatch")]+=n
        cnt["same_official_vertices_match" if same==official else "same_official_vertices_mismatch"]+=n
        if official=="NULL":cnt["official_null"]+=n
        if historical and historical["official_direction"]!=official:cnt["old_official_direction_changed"]+=n
        if q["rotated"]:cnt["rotated_faces"]+=n
        if geo and max(abs(a-b) for a,b in zip(actual[0],q["vertices"][2]))>1e-6:negative+=n
        if not geo or pred!=official or historical or official=="NULL":
            rows.append(dict(id=list(k),source_blob=d.T[k[0]][0],occurrences=q["occurrences"],geometry_status="PASS" if geo else "FAIL",max_error=err,official_direction=official,candidate_direction=pred,same_vertices_direction=same,old_category=category,old_direction=historical["official_direction"] if historical else None,status="FAIL" if not geo else "HOLD" if pred!=official or official=="NULL" else "PASS_BOUNDED"))
    require(seen==set(byid) and negative>0,"coverage/negative control")
    require(sum(cnt[k+"_total"] for k in ("old_null","old_tie","old_clear"))==73610,"category count")
    raw="".join(d.canon(q)+"\n" for q in rows).encode();(out/"vertex_review.jsonl").write_bytes(raw)
    result=dict(status="PARTIAL" if cnt["geometry_FAIL"] or any(cnt[k+"_direction_mismatch"] for k in ("old_null","old_tie","old_clear")) or cnt["official_null"] else "PASS_BOUNDED",counts=dict(cnt),unique_faces=len(seen),vertex_occurrences=73610*4,max_component_error=maxerr,negative_reordered_corner_occurrences=negative,official_output_sha256=hashlib.sha256(proc.stdout.encode()).hexdigest(),ledger_rows=len(rows),ledger_sha256=hashlib.sha256(raw).hexdigest(),limits="Java independently reads source option and model chain, invokes actual official corner, element matrix, pivot and state transform helpers and facing on resulting vertices. Python independent signed matrices. Unique geometry deduplicated by provider/element/face/x/y; UV and full baked quad/atlas/culling not invoked. Historical verdicts not overwritten.")
    require(fc["total"]==73610 and fc["prior_mismatch_recovered"]+fc["prior_mismatch_remaining"]==cnt["old_tie_direction_mismatch"],"float denominator")
    fr="".join(d.canon(q)+"\n" for q in float_rows).encode();(out/"vertex_float_review.jsonl").write_bytes(fr)
    fresult=dict(status="PARTIAL" if fc["direction_mismatch"] or fc["geometry_FAIL"] or fc["null"] or matrix_check["mismatches"] else "PASS_BOUNDED",counts=dict(fc),matrix_fixture=matrix_check,max_component_error=float_maxerr,ledger_rows=len(float_rows),ledger_sha256=hashlib.sha256(fr).hexdigest(),limits="Independent binary32 single-axis matrices and right-nested separate multiply-add; fused variant diagnostic only. No per-model fitting or official matrices fed to candidate. Same original pinned finite population, not full bake, UV, culling, or new source formats. Historical verdicts remain separate.")
    (out/"vertex_float_summary.json").write_text(d.canon(fresult)+"\n");print("VAN001_VERTEX_FLOAT "+d.canon(fresult),flush=True)
    (out/"vertex_summary.json").write_text(d.canon(result)+"\n");print("VAN001_VERTEX_REVIEW "+d.canon(result),flush=True)
    ds=dw.finish();require(ds["rows"]==73610 and ds["counts"]=={"PASS":73450,"HOLD":160},"per-unit direction disposition")
    ds.update(config=cfg,fixtures=fixtures,scope="POSITION_DIRECTION_ONLY",status="PARTIAL")
    (out/"vertex_dispatch_summary.json").write_text(d.canon(ds)+"\n");print("VAN001_VERTEX_DISPATCH "+d.canon(ds),flush=True)
    require(not cnt["geometry_FAIL"],"locked geometry tolerance failure")
if __name__=="__main__":main(Path(sys.argv[1]))
