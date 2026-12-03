"""P05 bounded render-input bridge. No Blender render, production approval or game execution.
Uses pinned model/state/UV analyzers; unsupported input is never a partially READY case.
"""
import argparse, io, json, math, re, tempfile
from collections import Counter
from itertools import product
from pathlib import Path
from PIL import Image
import van001_model_domain as m
import van001_state_domain as s
import van001_state_combinations as sc
import van001_math_compare as mc
from van001_texture_trace import trace

class Hold(ValueError): pass
def require(ok,reason):
    if not ok: raise Hold(reason)
def exact(ok,reason):
    if not ok: raise ValueError(reason)
def digest(v):return m.sha(m.enc(v))
def resource(name,folder,ext):
    require(isinstance(name,str) and re.fullmatch(r"(?:[a-z0-9_.-]+:)?[a-z0-9_./-]+",name) is not None,"RESOURCE_SYNTAX")
    require(all(x not in ("",".","..") for x in name.split(":")[-1].split("/")),"RESOURCE_PATH")
    return m.resource(name,folder,ext)
def numeric(v,n):
    return isinstance(v,(list,tuple)) and len(v)==n and all(type(x) in (int,float) and math.isfinite(x) for x in v)
def camera(points,view):
    lo=[min(-.5,min(v[i] for v in points)) for i in range(3)]
    hi=[max(.5,max(v[i] for v in points)) for i in range(3)]
    center=[(a+b)/2 for a,b in zip(lo,hi)]
    sign=1 if view=="ISO_NE" else -1
    n=[sign/math.sqrt(3),sign/math.sqrt(3),1/math.sqrt(3)]
    right=[-sign/math.sqrt(2),sign/math.sqrt(2),0]
    up=[-sign/math.sqrt(6),-sign/math.sqrt(6),2/math.sqrt(6)]
    corners=list(product(*zip(lo,hi)))
    def extent(a):
        values=[sum(x*y for x,y in zip(p,a)) for p in corners]
        return max(values)-min(values)
    scale=1.125*max(1,extent(right),extent(up))
    return dict(view=view,center=center,direction=n,right=right,up=up,scale=scale,distance=4*scale,near=.01,far=16*scale+1,resolution=[256,256])
def blender(v):return [(v[0]-8)/16,-(v[2]-8)/16,(v[1]-8)/16]
def prepare(slot,lookup,*,material_loader=None,omit_exact_zero_area=False):
    group,path,key,view=(slot[k] for k in ("group","path","key","view"))
    cid=digest([group,path,key,view])
    exact(cid==slot["case_id"],"SLOT_ID_DRIFT")
    pins={}
    def pin(p):
        q=lookup(p)
        if q is not None:
            exact(q["path"]==p,"PIN_PATH_DRIFT")
            pins[p]=m.pin(q)
        return pins.get(p)
    def read(p):
        q=pin(p);require(q is not None,"SOURCE_MISSING")
        return json.loads(m.read(q))
    def option(o,ri,oi):
        require(isinstance(o,dict) and isinstance(o.get("model"),str),"OPTION")
        x,y,lock,w=o.get("x",0),o.get("y",0),o.get("uvlock",False),o.get("weight",1)
        require(type(x)==type(y)==int and x in (0,90,180,270) and y in (0,90,180,270) and type(lock)==bool and type(w)==int and w>0,"OPTION_TRANSFORM")
        return dict(path=resource(o["model"],"models",".json"),rule=ri,option=oi,x=x,y=y,uvlock=lock,weight=w)
    def valid_options(value):
        opts=sc.choices(value)
        require(bool(opts) and all(isinstance(o,dict) for o in opts),"OPTIONS")
        sc.weights(opts)
        return opts
    try:
        require(view in ("ISO_NE","ISO_SW"),"VIEW")
        if group=="MODEL":
            require(key=="canonical","MODEL_KEY")
            selected=[dict(path=path,rule=None,option=None,x=0,y=0,uvlock=False,weight=1)]
        elif group in ("STATE_OPTION","MULTIPART_ASSEMBLY"):
            require(view=="ISO_NE","STATE_VIEW")
            doc=read(path);defs=s.defs(doc)
            if group=="STATE_OPTION":
                require(isinstance(key,list) and len(key)==2 and all(type(i)==int and i>=0 for i in key),"OPTION_KEY")
                ri,oi=key;require(ri<len(defs),"RULE_INDEX")
                opts=valid_options(defs[ri][1]);require(oi<len(opts),"OPTION_INDEX")
                selected=[option(opts[oi],ri,oi)]
            else:
                require("multipart" in doc and isinstance(key,dict),"MULTIPART_KEY")
                props={};stats=Counter()
                for cond,value in defs:sc.domain(cond,props,stats)
                require(set(key)==set(props) and all(v in props[k] for k,v in key.items()),"ASSIGNMENT")
                hits=[i for i,(cond,_) in enumerate(defs) if sc.matches(cond,key)]
                exact(hits==slot["matched_rules"] and slot["canonical_option_index"]==0,"ASSEMBLY_SLOT_DRIFT")
                require(bool(hits),"EMPTY_ASSEMBLY")
                selected=[option(valid_options(defs[i][1])[0],i,0) for i in hits]
        else:raise Hold("UNSUPPORTED_SLOT_GROUP")
        faces=[];materials={};maxpos=maxuv=0.;objects=[];omitted=[]
        for instance,o in enumerate(selected):
            nodes,end,_=m.chain(o["path"],pin)
            require(bool(nodes) and end=="UNKNOWN","PARENT_"+end)
            provider=m.provider(nodes);require(provider is not None,"NO_PROVIDER")
            elements=dict(nodes)[provider]["elements"];require(bool(elements),"EMPTY_MODEL")
            # Fresh parse for the independent official-reference path.
            ref_elements=read(provider)["elements"]
            objects.append(dict(instance=instance,provider=provider,**o))
            for i,e in enumerate(elements):
                lo,hi=e.get("from"),e.get("to")
                require(numeric(lo,3) and numeric(hi,3) and all(a<=b for a,b in zip(lo,hi)),"ELEMENT_COORDINATES")
                rot=e.get("rotation")
                if rot is not None:
                    require(isinstance(rot,dict) and rot.get("axis") in ("x","y","z") and rot.get("angle") in (-45,-22.5,0,22.5,45) and numeric(rot.get("origin"),3) and type(rot.get("rescale",False))==bool,"ELEMENT_ROTATION")
                require(isinstance(e.get("faces"),dict),"FACES")
                for f,fd in sorted(e["faces"].items()):
                    require(f in mc.FACES and isinstance(fd,dict),"FACE")
                    require("tintindex" not in fd,"TINT_UNSUPPORTED")
                    require(fd.get("rotation",0) in (0,90,180,270) and type(fd.get("rotation",0))==int,"FACE_ROTATION")
                    if "uv" in fd:require(numeric(fd["uv"],4),"UV_FORMAT")
                    if "cullface" in fd:require(fd["cullface"] in mc.FACES,"CULLFACE")
                    raw=fd.get("texture")
                    tex=trace(nodes,raw,resource,lambda p:pin(p) is not None)
                    require(tex["resolution"]=="RESOLVED","TEXTURE_"+tex["reason"])
                    tp=tex["target_path"]
                    if material_loader is None:require(pin(tp+".mcmeta") is None,"ANIMATION_METADATA_UNSUPPORTED")
                    if tp not in materials and material_loader is not None:
                        materials[tp]=material_loader(tp,pin)
                    if tp not in materials:
                        rawpng=m.read(pin(tp))
                        with Image.open(io.BytesIO(rawpng)) as im:
                            require(im.format=="PNG" and im.width>0 and im.height>0,"TEXTURE_FORMAT")
                            rgba=im.convert("RGBA")
                            require(rgba.getchannel("A").getextrema()==(255,255),"NONOPAQUE_UNSUPPORTED")
                            materials[tp]=dict(path=tp,sha256=m.sha(rawpng),rgba_sha256=m.sha(rgba.tobytes()),size=list(rgba.size))
                    _,uv,xyz=s.candidate(e,f,o["x"],o["y"],o["uvlock"])
                    _,ruv,rxyz=s.reference(ref_elements[i],f,o["x"],o["y"],o["uvlock"])
                    ep=s.err(xyz,rxyz)/16;eu=s.err(uv,ruv);maxpos=max(maxpos,ep);maxuv=max(maxuv,eu)
                    exact(ep<=1e-6 and eu<=1e-6,"OFFICIAL_REFERENCE_MISMATCH")
                    require(all(0<=v<=1 for q in uv for v in q),"UV_OUTSIDE_UNSUPPORTED")
                    a,b,c=xyz[:3];ab=[v-u for u,v in zip(a,b)];ac=[v-u for u,v in zip(a,c)]
                    cross=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]]
                    if sum(v*v for v in cross)<=1e-18:
                        require(omit_exact_zero_area
                                and len(set(map(tuple,xyz)))<=2
                                and len(set(map(tuple,rxyz)))<=2,"DEGENERATE_FACE")
                        omitted.append(dict(instance=instance,element=i,face=f))
                        continue
                    faces.append(dict(instance=instance,element=i,face=f,texture=tp,vertices=[blender(v) for v in xyz],uv=[[u,1-v] for u,v in uv],declared_cullface=fd.get("cullface")))
        require(bool(faces),"NO_VISIBLE_GEOMETRY")
        return dict(case_id=cid,status="READY_BOUNDED_INPUT_ONLY",objects=objects,faces=faces,materials=materials,pins=pins,camera=camera([v for f in faces for v in f["vertices"]],view),max_position_error_blocks=maxpos,max_uv_error=maxuv,neighbor_culling=False,runtime_selection=False,render_executed=False,
                    **({"zero_area_declarations":omitted} if omit_exact_zero_area else {}))
    except Hold as exc:
        return dict(case_id=cid,status="HOLD",reason=str(exc),pins=pins,render_executed=False)
