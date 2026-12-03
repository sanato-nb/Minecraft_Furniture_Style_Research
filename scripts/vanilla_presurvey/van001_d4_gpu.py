#!/usr/bin/env python3
"""Execute pinned official GLSL on isolated EGL OpenGL, compare independent CPU RGBA8."""
import hashlib,io,json,struct,sys,math
from pathlib import Path
from collections import Counter,defaultdict
import moderngl,numpy as np,png
from PIL import Image
import van001_d1 as d
import van001_p04_dispatch as dispatch
from van001_d4_float import mix_candidate, rgba_candidate, mix_self_test
from van001_d4_exact import channel_status, ledger as write_hold_ledger, self_test
def main(out):
    self_test();mix_self_test()
    root=d.ROOT/"shaders";prefix="assets/minecraft/shaders/"
    prior=json.loads((d.D/"PREFLIGHT_P04_D3B_EVIDENCE.json").read_bytes())["result"]
    pins={x["path"]:x["sha256"] for x in prior["shader_candidates"]}
    def shader(name):
        raw=d.raw(str(root/name));assert hashlib.sha256(raw).hexdigest()==pins[prefix+name];return raw.decode()
    include=shader("include/animation_sprite.glsl").replace("#version 330","")
    def expand(name):return shader(name).replace("#moj_import <minecraft:animation_sprite.glsl>",include)
    ctx=moderngl.create_standalone_context(require=330,backend="egl")
    cfg=dispatch.shader_config(ctx,pins);draw_writer=dispatch.Writer(out/"shader_draw_dispatch.jsonl");sample_writer=dispatch.Writer(out/"shader_sample_dispatch.jsonl");fixtures=0;dispatch_channels=Counter()
    prog=ctx.program(vertex_shader=expand("core/animate_sprite.vsh"),fragment_shader=expand("core/animate_sprite_interpolate.fsh"))
    prog["CurrentSprite"].value=0;prog["NextSprite"].value=1;prog["SpriteAnimationInfo"].binding=0
    # Orthographic [0,1] to [-1,1] projection, identity sprite matrix; explicit zero padding, mip 0.
    projection=np.array([[2,0,0,-1],[0,2,0,-1],[0,0,1,0],[0,0,0,1]],dtype="f4")
    ubo=ctx.buffer(projection.T.tobytes()+np.eye(4,dtype="f4").tobytes()+struct.pack("ffii",0.,0.,0,0));ubo.bind_to_uniform_block(0)
    vao=ctx.vertex_array(prog,[]);ctx.disable(moderngl.BLEND|moderngl.DEPTH_TEST|moderngl.CULL_FACE)
    mesh=json.loads((out/"mesh.json").read_bytes());raw=(out/"samples.jsonl").read_bytes();assert hashlib.sha256(raw).hexdigest()==mesh["sample_sha256"]
    bypath=defaultdict(list)
    for line in raw.splitlines():q=json.loads(line);bypath[q["path"]].append(q)
    ledger=[json.loads(l) for l in (d.D/"PREFLIGHT_P04_D1_ANIMATION.jsonl").read_text().splitlines()]
    ledger=[x for x in ledger if x["interpolate"]];assert len(ledger)==23
    exact_rows=[];sample_holds=[];float_counts=Counter();float_examples=[];float_digest=hashlib.sha256()
    counts=Counter();digest=hashlib.sha256();negative=0;maxerr=0;per=[];sample_ids=set()
    for rec in ledger:
        p=rec["path"];source=d.raw(p);a=d.doc(p+".mcmeta")["animation"];assert a["interpolate"]
        with Image.open(io.BytesIO(source)) as im:im=im.convert("RGBA");W,H=im.size
        rw,rh,rows,_=png.Reader(bytes=source).asRGBA8();rows=[bytes(r) for r in rows];assert (W,H)==(rw,rh)
        w,h=rec["frame_size"];n=(W//w)*(H//h);frames=[];refs=[]
        for idx in range(n):
            x=idx%(W//w)*w;y=idx//(W//w)*h
            c=im.crop((x,y,x+w,y+h)).tobytes()
            ref=b"".join(row[x*4:(x+w)*4] for row in rows[y:y+h]);assert c==ref
            frames.append(ctx.texture((w,h),4,c,dtype="f1"));frames[-1].filter=(moderngl.NEAREST,moderngl.NEAREST);frames[-1].repeat_x=frames[-1].repeat_y=False
            refs.append(np.frombuffer(ref,dtype=np.uint8).reshape(h,w,4))
        seq=a.get("frames") or list(range(n));seq=[(x["index"],x.get("time",a.get("frametime",1))) if isinstance(x,dict) else (x,a.get("frametime",1)) for x in seq]
        assert len(seq)==rec["entries"] and sum(t for _,t in seq)==rec["total_ticks"]
        # Candidate tick progress floor(1000*t/duration); actual game producer not asserted until bytecode inspection.
        # All distinct consecutive frame pairs, every thousandth progress occurring in declared intervals.
        jobs=set()
        for i,(idx,dt) in enumerate(seq):
            nxt=seq[(i+1)%len(seq)][0]
            for tick in range(dt):jobs.add((idx,nxt,(1000*tick)//dt))
        first,nextidx=seq[0][0],seq[1%len(seq)][0]
        jobs.update((first,nextidx,k) for k in (0,125,500,875,1000))
        target=ctx.texture((w,h),4,dtype="f1");fb=ctx.framebuffer([target]);fb.use();ctx.viewport=(0,0,w,h)
        float_target=ctx.texture((w,h),4,dtype="f4");float_fb=ctx.framebuffer([float_target])
        chosen={};local=Counter()
        for i,j,k in sorted(jobs):
            fb.use();frames[i].use(0);frames[j].use(1);vao.render(moderngl.TRIANGLES,vertices=6,first=k*8)
            got=np.frombuffer(fb.read(components=4,alignment=1),dtype=np.uint8).reshape(h,w,4)
            # GL texture row order is unchanged here: first uploaded row sampled at v=0,
            # readback first row is v=0. No implicit sRGB or premultiply in this fixture.
            aa=refs[i].astype(np.int32);bb=refs[j].astype(np.int32)
            numer=(1000-k)*aa+k*bb
            ref=(numer+500)//1000
            # Same official program, second draw into float RGBA32F target to isolate conversion.
            float_fb.use();vao.render(moderngl.TRIANGLES,vertices=6,first=k*8)
            actual_float=np.frombuffer(float_fb.read(components=4,alignment=1,dtype="f4"),dtype=np.float32).reshape(h,w,4)
            assert np.all(np.isfinite(actual_float))
            row=dispatch.shader_draw(p,i,j,k,aa,bb,got,actual_float,cfg);draw_writer.add(row)
            dispatch_channels.update({a:row[a] for a in ("channels","diagnostic_equal","legacy_hold_channels","legacy_exact_channels","float_bits_equal")})
            if not fixtures:fixtures=dispatch.self_test({a:row[a] for a in ("kind","id","sources","config_sha256")})
            candidate=mix_candidate(aa,bb,k);pred=rgba_candidate(candidate)
            rounded_shader=rgba_candidate(actual_float)
            different=pred!=got;ties=numer%1000==500;old=got!=ref
            fc=Counter(total=got.size,candidate_equal=int(np.count_nonzero(~different)),candidate_different=int(np.count_nonzero(different)),old_hold=int(np.count_nonzero(old)),old_hold_reproduced=int(np.count_nonzero(old&~different)),previous_equal_regressions=int(np.count_nonzero(~old&different)),tie_total=int(np.count_nonzero(ties)),tie_candidate_different=int(np.count_nonzero(ties&different)),non_tie_candidate_different=int(np.count_nonzero(~ties&different)),float_bit_equal=int(np.count_nonzero(candidate.view(np.uint32)==actual_float.view(np.uint32))),rgba32f_round_equal=int(np.count_nonzero(rounded_shader==got)))
            float_counts.update(fc)
            for yy,xx,ch in np.argwhere(different):
                row=dict(id=[p,i,j,k,int(xx),int(yy),int(ch)],a=int(aa[yy,xx,ch]),b=int(bb[yy,xx,ch]),candidate=int(pred[yy,xx,ch]),actual=int(got[yy,xx,ch]),old_hold=bool(old[yy,xx,ch]))
                float_digest.update((d.canon(row)+"\n").encode())
                if len(float_examples)<64:float_examples.append(row)
            delta=np.abs(got.astype(np.int32)-ref);err=int(delta.max());maxerr=max(maxerr,err)
            assert err<=1,(p,i,j,k,err)
            # Non-tie values must match exact nearest UNORM; only exact half ties may differ by 1.
            assert not np.any((delta!=0)&(numer%1000!=500)),(p,i,j,k,"non-tie mismatch")
            for yy,xx,ch in np.argwhere(delta!=0):
                a0,b0=int(aa[yy,xx,ch]),int(bb[yy,xx,ch])
                actual=int(got[yy,xx,ch]);expected=int(ref[yy,xx,ch])
                status=channel_status(a0,b0,k,actual)
                assert status=="HOLD"
                exact_rows.append(dict(id=[p,i,j,k,int(xx),int(yy),int(ch)],source_blob=d.T[p][0],metadata_blob=d.T[p+".mcmeta"][0],current=a0,next=b0,numerator=int(numer[yy,xx,ch]),expected=expected,actual=actual,status=status,reason="HALF_TIE_RGBA8_EXACT_MISMATCH"))
            local["draws"]+=1;local["pixels"]+=w*h;local["channel_half_tie_differences"]+=int(np.count_nonzero(delta))
            if k and i!=j:negative+=int(np.count_nonzero(np.any(got!=refs[i],axis=2)))
            digest.update((p+str((i,j,k))).encode()+got.tobytes())
            if (i,j)==(first,nextidx) and k in (0,125,500,875,1000):chosen[k]=got.copy()
        assert set(chosen)=={0,125,500,875,1000}
        for q in bypath.pop(p,[]):
            ident=tuple(q["id"]);assert ident not in sample_ids;sample_ids.add(ident)
            assert q["size"]==[w,h] and q["frame"]==first
            def xy(uv):return math.floor(uv[0]*w),math.floor((1-uv[1])*h)
            axy,rxy=xy(q["actual"]),xy(q["reference"]);assert axy==rxy and 0<=axy[0]<w and 0<=axy[1]<h
            x,y=axy
            held=[]
            for k,g in chosen.items():
                num=(1000-k)*refs[first][y,x].astype(np.int32)+k*refs[nextidx][y,x].astype(np.int32)
                for ch in range(4):
                    st=channel_status(int(refs[first][y,x,ch]),int(refs[nextidx][y,x,ch]),k,int(g[y,x,ch]))
                    assert st!="FAIL"
                    if st=="HOLD":held.append([p,first,nextidx,k,x,y,ch])
            sample_writer.add(dispatch.shader_sample(q,p,first,nextidx,chosen,refs,cfg))
            if held:sample_holds.append(dict(id=q["id"],status="HOLD",channel_ids=held,reason="SAMPLED_HALF_TIE_EXACT_MISMATCH"))
            local["samples"]+=1;local["sample_progress_checks"]+=5
        counts.update(local);per.append(dict(path=p,**local))
        float_fb.release();float_target.release();fb.release();target.release()
        for t in frames:t.release()
    assert not bypath and len(sample_ids)==mesh["sample_rows"] and negative>0
    assert counts["samples"]+mesh["counts"].get("ANIMATION_INTERPOLATED_HOLD_NO_CENTER",0)==2946
    result=dict(status="PASS_BOUNDED_OFFICIAL_SHADER",shader_sha256=pins,renderer=ctx.info["GL_RENDERER"],gl_version=ctx.info["GL_VERSION"],textures=len(ledger),counts=dict(counts),max_channel_error=maxerr,step_negative_pixel_differences=negative,output_sha256=digest.hexdigest(),per_texture=per,limits="Actual official vertex/fragment GLSL via import expansion, explicit RGBA8 nearest mip0 zero padding isolated EGL; candidate quantized tick schedule, not runtime producer/atlas/mipmap/driver equivalence; 5 progress values per original UV sample, no full game render.")
    assert len(exact_rows)==counts["channel_half_tie_differences"]
    ids={tuple(q["id"]) for q in exact_rows}
    assert all(tuple(i) in ids for q in sample_holds for i in q["channel_ids"])
    result["exact_channel_audit"]=dict(total=4*counts["pixels"],PASS=4*counts["pixels"]-len(exact_rows),HOLD=len(exact_rows),FAIL=0,ledger_sha256=write_hold_ledger(out/"exact_channel_holds.jsonl",exact_rows),status="PARTIAL" if exact_rows else "PASS")
    result["exact_uv_sample_audit"]=dict(total=counts["samples"],PASS=counts["samples"]-len(sample_holds),HOLD=len(sample_holds),ledger_sha256=write_hold_ledger(out/"exact_sample_holds.jsonl",sample_holds))
    assert float_counts["total"]==4*counts["pixels"] and float_counts["old_hold"]==len(exact_rows)
    assert float_counts["candidate_equal"]+float_counts["candidate_different"]==float_counts["total"]
    result["float_diagnostic"]=dict(counts=dict(float_counts),mismatch_sha256=float_digest.hexdigest(),examples=float_examples,status="DIAGNOSTIC_ONLY",limits="Candidate fitted on historical HOLD rows, all channels rechecked; second float framebuffer draw is not a guaranteed internal intermediate of the UNORM draw. No exact policy or old verdict changed.")
    draws=draw_writer.finish();samples=sample_writer.finish()
    assert draws["rows"]==4702 and samples["rows"]==2946 and dispatch_channels["channels"]==4814848
    assert dispatch_channels["legacy_hold_channels"]==len(exact_rows)
    assert not draws["counts"].get("FAIL") and not samples["counts"].get("FAIL")
    same=(cfg["environment"]["renderer"],cfg["environment"]["gl_version"])==dispatch.PIN_GPU
    if same:assert samples["counts"]=={"PASS":2307,"HOLD":639}
    else:assert draws["counts"]=={"HOLD":4702} and samples["counts"]=={"HOLD":2946}
    ds=dict(status="PARTIAL",config=cfg,environment_admitted=same,draws=draws,samples=samples,channels=dict(dispatch_channels),fixtures=fixtures,scope="ISOLATED_SHADER_AND_SAMPLED_UV_ONLY")
    (out/"shader_dispatch_summary.json").write_text(d.canon(ds)+"\n");print("VAN001_SHADER_DISPATCH "+d.canon(ds),flush=True)
    (out/"summary.json").write_text(d.canon(result)+"\n");print("VAN001_D4_GPU "+d.canon(result),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
