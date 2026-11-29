#!/usr/bin/env python3
"""D5C: actual isolated GL texture*vertexColor for all fixed Tint sample IDs.
The official terrain multiplication expression is used, not the complete terrain pipeline.
"""
import hashlib,io,json,math,sys
from collections import Counter
from pathlib import Path
import moderngl,numpy as np,png
from PIL import Image
import van001_d1 as d
def main(out):
    old=json.loads((d.D/"PREFLIGHT_P04_D5_EVIDENCE.json").read_bytes())
    mesh=json.loads((out/"mesh.json").read_bytes());raw=(out/"samples.jsonl").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==mesh["samples_sha256"]==old["mesh"]["samples_sha256"]
    shader=d.raw(str(d.ROOT/"shaders/core/terrain.fsh")).decode()
    assert "* vertexColor;" in shader and "vec4 color =" in shader
    # Explicitly scoped no-fog, unit-light, nearest-sampler color product fixture.
    ctx=moderngl.create_standalone_context(require=330,backend="egl")
    prog=ctx.program(vertex_shader="""#version 330
void main(){vec2 p=vec2((gl_VertexID==1)?3.0:-1.0,(gl_VertexID==2)?3.0:-1.0);gl_Position=vec4(p,0,1);}
""",fragment_shader="""#version 330
uniform sampler2D source;
uniform vec2 uv;
uniform vec4 vertexColor;
out vec4 fragColor;
void main(){fragColor=texture(source,uv)*vertexColor;}
""")
    prog["source"].value=0;vao=ctx.vertex_array(prog,[])
    ctx.disable(moderngl.BLEND|moderngl.DEPTH_TEST|moderngl.CULL_FACE)
    target=ctx.texture((1,1),4,dtype="f1");fb=ctx.framebuffer([target]);fb.use();ctx.viewport=(0,0,1,1)
    table={(q["state"],q["tintindex"],q["texture"]):q for q in old["tint"]["details"]}
    ledger={}
    for p in sorted(d.D.glob("PREFLIGHT_P04_D5_RESIDUAL_*.jsonl")):
        for l in p.read_text().splitlines():
            q=json.loads(l);key=tuple(q["id"]);assert key not in ledger;ledger[key]=q
    assert len(ledger)==2405
    cache={};counts=Counter();draws=Counter();negative=Counter();digest=hashlib.sha256();rows=[]
    def redstone(power):
        # Transcribed official bytecode egb.a(int[]) float32 intermediates.
        f=np.float32(power)/np.float32(15)
        r=f*np.float32(.6)+np.float32(.4 if power else .3)
        g=np.clip(f*f*np.float32(.7)-np.float32(.5),np.float32(0),np.float32(1))
        b=np.clip(f*f*np.float32(.6)-np.float32(.7),np.float32(0),np.float32(1))
        return (255<<24)|(int(r*np.float32(255))<<16)|(int(g*np.float32(255))<<8)|int(b*np.float32(255))
    for l in raw.splitlines():
        q=json.loads(l);key=tuple(q["id"]);prior=ledger[key]
        if q["status"] not in ("TINT_RAW_ORIGINAL","TINT_RAW_REPLACEMENT"):continue
        assert prior["status"]=="HOLD_TINT_PROVIDER_RAW_TEXEL_PASS"
        state,ri,oi,_,_,_=key;group=table[state,q["tintindex"],q["texture"]];mode=group["mode"]
        p=q["texture"];frame=q["frame"];w,h=q["size"];ck=(p,frame,w,h)
        if ck not in cache:
            data=d.raw(p)
            with Image.open(io.BytesIO(data)) as im:im=im.convert("RGBA");W,H=im.size
            rw,rh,rr,_=png.Reader(bytes=data).asRGBA8();rr=[bytes(r) for r in rr];assert (W,H)==(rw,rh)
            fy,fx=divmod(frame,W//w);x,y=fx*w,fy*h
            a=im.crop((x,y,x+w,y+h)).tobytes();b=b"".join(rr[j][4*x:4*(x+w)] for j in range(y,y+h));assert a==b
            tex=ctx.texture((w,h),4,a,dtype="f1");tex.filter=(moderngl.NEAREST,moderngl.NEAREST);tex.repeat_x=tex.repeat_y=False
            cache[ck]=(tex,b)
        tex,b=cache[ck];tex.use(0);u,v=q["actual"];U,V=q["reference"]
        x,y=math.floor(U*w),math.floor((1-V)*h);assert (x,y)==(math.floor(u*w),math.floor((1-v)*h)) and 0<=x<w and 0<=y<h
        pixel=b[4*(y*w+x):4*(y*w+x)+4]
        if mode=="OFFICIAL_NO_WORLD_FALLBACK":colors=[("no_world",group["no_world_argb"])]
        elif mode=="NO_REGISTERED_PROVIDER_STATIC":colors=[("identity_fixture",0xffffffff)]
        else:
            assert mode=="STATE_REQUIRED_HOLD"
            if group["provider"]=="c":
                doc=d.doc(state);selector=list(doc["variants"])[ri];age=int(selector.split("=",1)[1])
                assert 0<=age<=7 and q["model"].endswith("stage"+str(age))
                colors=[("age="+str(age),(255<<24)|(age*32<<16)|((255-age*8)<<8)|(age*4))]
            else:
                assert group["provider"]=="f"
                colors=[("power="+str(i),redstone(i)) for i in range(16)]
        for condition,color in colors:
            rgba=((color>>16)&255,(color>>8)&255,color&255,(color>>24)&255)
            prog["uv"].value=(u,1-v);prog["vertexColor"].value=tuple(v/255 for v in rgba)
            vao.render(moderngl.TRIANGLES,vertices=3)
            got=fb.read(components=4,alignment=1);ref=bytes((a*c+127)//255 for a,c in zip(pixel,rgba))
            assert got==ref,(key,condition,list(got),list(ref))
            draws[mode]+=1;negative[mode]+=int(got!=pixel)
            digest.update(d.canon([key,condition,color]).encode()+got)
        counts[mode]+=1
        rows.append(dict(id=list(key),mode=mode,conditions=len(colors),status="PASS_BOUNDED_COLOR_PRODUCT" if mode=="OFFICIAL_NO_WORLD_FALLBACK" else "HOLD_PROVIDER_SEMANTICS_COLOR_PRODUCT_PASS"))
    assert counts==Counter(old["tint"]["counts"]) and len(rows)==1749 and len({tuple(q["id"]) for q in rows})==1749
    assert negative["OFFICIAL_NO_WORLD_FALLBACK"]>0 and negative["STATE_REQUIRED_HOLD"]>0 and negative["NO_REGISTERED_PROVIDER_STATIC"]==0
    result=dict(status="PASS_BOUNDED_TINT_COLOR_PRODUCT",sample_counts=dict(counts),draws=dict(draws),identity_negative_differences=dict(negative),texture_frames=len(cache),output_sha256=digest.hexdigest(),terrain_sha256=hashlib.sha256(shader.encode()).hexdigest(),renderer=ctx.info["GL_RENDERER"],gl_version=ctx.info["GL_VERSION"],limits="Isolated RGBA8 texture*vertexColor product, nearest, no lighting/fog/alpha-cutout/blending/atlas; official no-world values pinned from D5. State colors transcribed, not direct provider calls. Identity candidate for static unregistered groups not live lookup. Only no-world fallback sample promoted to bounded pass; other provider semantics HOLD.")
    (out/"summary.json").write_text(d.canon(result)+"\n");(out/"tint_dispositions.jsonl").write_text("".join(d.canon(q)+"\n" for q in rows));print("VAN001_D5C_COLOR "+d.canon(result),flush=True)
    for q in rows:print("VAN001_D5C_ROW "+d.canon(q),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
