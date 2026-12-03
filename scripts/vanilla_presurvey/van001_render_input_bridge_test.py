"""Original fixture only; no Minecraft asset reads. Exercise render input bridge."""
import argparse, copy, json, os, sys
from pathlib import Path
from PIL import Image
import van001_render_input_bridge as b
import van001_model_domain as m
import van001_math_compare as mc
import design_contract as c
def eq(ok,msg):
    if not ok:raise ValueError(msg)
def main(out):
    out.mkdir();root=out/"synthetic";root.mkdir()
    old=m.ROOT;m.ROOT=root
    pins={}
    def put(path,value):
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True)
        if isinstance(value,bytes):p.write_bytes(value)
        else:p.write_bytes(m.enc(value))
        raw=p.read_bytes();pins[path]=dict(path=path,git_blob=c.git_blob(raw),sha256=m.sha(raw),bytes=len(raw))
    def mp(name):return "assets/fixture/models/block/"+name+".json"
    def tp(name):return "assets/fixture/textures/block/"+name+".png"
    def sp(name):return "assets/fixture/blockstates/"+name+".json"
    def image(name,base,alpha=255):
        import io
        im=Image.new("RGBA",(8,8));im.putdata([(base+x*12,y*19,30+x*y,alpha) for y in range(8) for x in range(8)])
        buf=io.BytesIO();im.save(buf,format="PNG");put(tp(name),buf.getvalue())
    def element(lo,hi,tex):
        return {"from":lo,"to":hi,"faces":{f:{"texture":tex} for f in mc.FACES}}
    def slot(group,path,key,view="ISO_NE",**kw):
        return dict(case_id=b.digest([group,path,key,view]),group=group,path=path,key=key,view=view,**kw)
    try:
        image("a",20);image("b",90);image("alpha",50,128)
        base=element([0,0,0],[16,5,16],"#side")
        top=element([2,7,3],[11,12,13],"#top")
        top["faces"]["up"].update(uv=[2,1,12,14],rotation=90)
        top["rotation"]=dict(axis="y",angle=22.5,origin=[8,8,8],rescale=True)
        doc={"textures":{"side":"#all","top":"fixture:block/b","all":"fixture:block/a"},"elements":[base,top]}
        put(mp("base"),doc);put(mp("child"),{"parent":"fixture:block/base","textures":{"all":"fixture:block/b","top":"fixture:block/a"}})
        arm=element([12,6,1],[15,11,5],"#all");put(mp("arm"),{"textures":{"all":"fixture:block/a"},"elements":[arm]})
        put(sp("variants"),{"variants":{"facing=east":[{"model":"fixture:block/child","y":90,"uvlock":True,"weight":2},{"model":"fixture:block/arm","x":90,"y":270,"weight":1}]}})
        put(sp("multipart"),{"multipart":[{"apply":{"model":"fixture:block/child"}},{"when":{"OR":[{"north":"true"},{"east":"true"}]},"apply":[{"model":"fixture:block/arm","y":90,"uvlock":True},{"model":"fixture:block/arm","y":180}]}]})
        cases=[
            ("model_ne",slot("MODEL",mp("child"),"canonical"),12,1,2),
            ("model_sw",slot("MODEL",mp("child"),"canonical","ISO_SW"),12,1,2),
            ("variant_0",slot("STATE_OPTION",sp("variants"),[0,0]),12,1,2),
            ("variant_1",slot("STATE_OPTION",sp("variants"),[0,1]),6,1,1),
            ("multipart",slot("MULTIPART_ASSEMBLY",sp("multipart"),{"north":"true","east":"false"},matched_rules=[0,1],canonical_option_index=0),18,2,2),
            ("multipart_alt",slot("STATE_OPTION",sp("multipart"),[1,1]),6,1,1)]
        results={}
        for name,q,nf,no,nm in cases:
            a=b.prepare(q,pins.get);eq(a["status"]=="READY_BOUNDED_INPUT_ONLY",name+str(a))
            eq((len(a["faces"]),len(a["objects"]),len(a["materials"]))==(nf,no,nm),"case counts "+name)
            eq(a==b.prepare(q,pins.get),"repeat drift")
            eq(not a["render_executed"] and not a["runtime_selection"],"approval bypass")
            results[name]=a
        eq(results["model_ne"]["objects"][0]["provider"]==mp("base"),"parent provider")
        eq({f["texture"] for f in results["model_ne"]["faces"] if f["element"]==0}=={tp("b")},"inherited alias override")
        eq(results["variant_0"]["objects"][0]["uvlock"] and results["variant_0"]["objects"][0]["weight"]==2,"option identity")
        eq([(o["rule"],o["option"]) for o in results["multipart"]["objects"]]==[(0,0),(1,0)],"canonical multipart")
        eq(results["multipart_alt"]["objects"][0]["y"]==180,"alternate option")
        eq(results["model_ne"]["camera"]["direction"]!=results["model_sw"]["camera"]["direction"],"view")
        eq(results["model_ne"]["faces"]!=results["variant_0"]["faces"],"rotation effect")
        neg={}
        def hold(name,q,reason):
            a=b.prepare(q,pins.get);eq(a["status"]=="HOLD" and a["reason"]==reason and "faces" not in a,name+str(a));neg[name]=reason
        def model_hold(name,doc,reason):
            put(mp(name),doc);hold(name,slot("MODEL",mp(name),"canonical"),reason)
        model_hold("missing_parent",{"parent":"fixture:block/missing"},"PARENT_MISSING")
        model_hold("cycle",{"parent":"fixture:block/cycle"},"PARENT_CYCLE")
        model_hold("empty",{"elements":[]},"EMPTY_MODEL")
        model_hold("alias_cycle",{"textures":{"a":"#b","b":"#a"},"elements":[element([0,0,0],[4,4,4],"#a")]},"TEXTURE_ALIAS_CYCLE")
        model_hold("missing_texture",{"textures":{"a":"fixture:block/missing"},"elements":[element([0,0,0],[4,4,4],"#a")]},"TEXTURE_PNG_PATH_ABSENT")
        e=copy.deepcopy(base);e["faces"]["up"]["tintindex"]=0
        model_hold("tint",{"textures":{"side":"fixture:block/a"},"elements":[e]},"TINT_UNSUPPORTED")
        model_hold("alpha",{"textures":{"side":"fixture:block/alpha"},"elements":[base]},"NONOPAQUE_UNSUPPORTED")
        image("animated",30);put(tp("animated")+".mcmeta",{"animation":{}})
        model_hold("animation",{"textures":{"side":"fixture:block/animated"},"elements":[base]},"ANIMATION_METADATA_UNSUPPORTED")
        put(sp("empty"),{"multipart":[{"when":{"north":"true"},"apply":{"model":"fixture:block/child"}}]})
        hold("empty_assembly",slot("MULTIPART_ASSEMBLY",sp("empty"),{"north":"false"},matched_rules=[],canonical_option_index=0),"EMPTY_ASSEMBLY")
        hold("negative_index",slot("STATE_OPTION",sp("variants"),[0,-1]),"OPTION_KEY")
        def fatal(name,fn,reason):
            try:fn()
            except ValueError as exc:
                eq(reason in str(exc),name+str(exc));neg[name]=reason
            else:raise ValueError("accepted "+name)
        bad=dict(cases[0][1],case_id="0"*64)
        fatal("slot_id",lambda:b.prepare(bad,pins.get),"SLOT_ID_DRIFT")
        bad=dict(cases[4][1],matched_rules=[0])
        fatal("assembly_identity",lambda:b.prepare(bad,pins.get),"ASSEMBLY_SLOT_DRIFT")
        f=root/mp("base");raw=f.read_bytes();f.write_bytes(raw+b" ")
        fatal("source_tamper",lambda:b.prepare(cases[0][1],pins.get),"model dependency drift")
        f.write_bytes(raw)
        eq(len(results)==6 and len(neg)==13,"fixture denominator")
        summary=dict(status="PASS_BOUNDED_INPUT_BRIDGE",ready=len(results),negatives=neg,faces=sum(len(v["faces"]) for v in results.values()),loops=4*sum(len(v["faces"]) for v in results.values()),max_position_error_blocks=max(v["max_position_error_blocks"] for v in results.values()),max_uv_error=max(v["max_uv_error"] for v in results.values()),cases={k:dict(case_id=v["case_id"],faces=len(v["faces"]),instances=len(v["objects"]),materials=len(v["materials"]),input_sha256=b.digest(v),camera=v["camera"]) for k,v in results.items()},minecraft_renders=0,synthetic_renders=0,production_approved=False)
        (out/"report.json").write_bytes(m.enc(summary))
        (out/"input_records.json").write_bytes(m.enc(results))
        print("VAN001_P05_RENDER_INPUT "+m.enc(summary).decode(),flush=True)
    finally:m.ROOT=old
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=Path);main(p.parse_args().out)
