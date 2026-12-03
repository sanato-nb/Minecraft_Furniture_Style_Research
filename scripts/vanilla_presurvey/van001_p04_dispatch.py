"""Per-unit P04 dispatch, bounded live oracles; never a render/production approval."""
import hashlib,json,math,platform,subprocess
from collections import Counter
from pathlib import Path
from functools import lru_cache
import van001_d1 as d
from van001_d4_exact import channel_status
from van001_d4_float import facing_float32
from van001_d4_vertex_float import vertices
from van001_texture_slots import resolve_slot

D=d.D
PIN_GPU=("llvmpipe (LLVM 20.1.2, 256 bits)","4.5 (Core Profile) Mesa 25.2.8-0ubuntu0.24.04.5")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def digest(v):return hashlib.sha256(d.canon(v).encode()).hexdigest()
def file_sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gitblob(p):
    raw=Path(p).read_bytes()
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
@lru_cache(None)
def source_pin(p):
    d.raw(p)
    return [p,d.T[p][0]]
def config(kind,env,files):
    require(gitblob(D/"SCOPE_LOCK_V1.json")=="f062658c88c404393befbe3cb7a796f6fb94a0f0","scope")
    require(gitblob(D/"EXECUTION_PLAN_V1.json")=="0a6fa978c55678680e84cceeb7fc70ba18a84521","plan")
    return dict(kind=kind,scope=gitblob(D/"SCOPE_LOCK_V1.json"),plan=gitblob(D/"EXECUTION_PLAN_V1.json"),environment=env,code={p:file_sha(p) for p in sorted(set(files+[str(Path(__file__).relative_to(Path.cwd())) if Path(__file__).is_absolute() else str(Path(__file__))]))})
def key(kind,ident,paths,cfg):
    return dict(kind=kind,id=ident,sources=[source_pin(p) for p in sorted(set(paths))],config_sha256=digest(cfg))
def decide(request,observed,expected,*,supported=True,environment_ok=True,legacy_hold=False):
    # Caller supplies current oracle values, never a precomputed PASS flag.
    if observed is not None and observed.get("binding")!=request:return "FAIL","EVIDENCE_ID_SOURCE_CONFIG_MISMATCH"
    if expected is not None and expected.get("binding")!=request:return "FAIL","REFERENCE_ID_SOURCE_CONFIG_MISMATCH"
    if observed is None or expected is None:return "HOLD","MISSING_INDEPENDENT_VALUE"
    if not supported:return "HOLD","UNSUPPORTED"
    if not environment_ok:return "HOLD","ENVIRONMENT_NOT_ADMITTED"
    if observed["value"]!=expected["value"]:return "FAIL","EXACT_MISMATCH"
    if legacy_hold:return "HOLD","HISTORICAL_EXACT_HOLD"
    return "PASS","EXACT_BOUNDED"
def bound(binding,value):return dict(binding=binding,value=value)
def record(binding,observed,expected,**kw):
    status,reason=decide(binding,observed,expected,**kw)
    return dict(**binding,status=status,reason=reason,actual_sha256=None if observed is None else digest(observed["value"]),expected_sha256=None if expected is None else digest(expected["value"]))
def self_test(binding):
    a=bound(binding,["north"]);b=bound(binding,["south"])
    other={**binding,"id":["other"]}
    wrong={**binding,"config_sha256":"wrong"}
    source={**binding,"sources":[["wrong","wrong"]]}
    cases=[(a,a,{},"PASS"),(a,b,{},"FAIL"),(a,None,{},"HOLD"),(None,a,{},"HOLD"),(a,a,{"supported":False},"HOLD"),(a,a,{"environment_ok":False},"HOLD"),(a,a,{"legacy_hold":True},"HOLD"),(bound(other,a["value"]),a,{},"FAIL"),(a,bound(wrong,a["value"]),{},"FAIL"),(a,bound(source,a["value"]),{},"FAIL"),(a,bound({"kind":"AGGREGATE"},a["value"]),{},"FAIL")]
    for o,e,k,w in cases:require(decide(binding,o,e,**k)[0]==w,"dispatch fixture "+w)
    return len(cases)
class Writer:
    def __init__(self,path):
        self.stream=path.open("w");self.hash=hashlib.sha256();self.count=Counter();self.ids=set()
    def add(self,row):
        k=d.canon([row["kind"],row["id"]]);require(k not in self.ids,"duplicate unit");self.ids.add(k)
        line=d.canon(row)+"\n";self.stream.write(line);self.hash.update(line.encode());self.count[row["status"]]+=1
    def finish(self):
        self.stream.close()
        return dict(rows=len(self.ids),counts=dict(self.count),ledger_sha256=self.hash.hexdigest())
def vertex_config(out):
    client=file_sha(out/"client.jar");require(client=="1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd","client")
    libs={p.name:file_sha(p) for p in sorted((out/"lib").rglob("*.jar"))};require(len(libs)==55,"libraries")
    env=dict(java=subprocess.check_output(["java","-version"],stderr=subprocess.STDOUT,text=True).strip(),python=platform.python_version(),client=client,libraries=libs)
    files=["scripts/vanilla_presurvey/"+p for p in ("van001_d4_vertices.py","van001_d4_vertex_float.py","van001_d4_float.py","Van001Vertices.java","Van001D4.java","van001_d1.py","van001_math_compare.py")]
    return config("POSITION_DIRECTION",env,files)
@lru_cache(None)
def state_option(path,ri,oi):
    j=d.doc(path);defs=list(j["variants"].values()) if "variants" in j else [v["apply"] for v in j["multipart"]]
    o=defs[ri];return (o if isinstance(o,list) else [o])[oi]
def vertex_unit(occ,geometry_key,actual,official,cfg):
    p,ri,oi,i,f=occ;o=state_option(p,ri,oi)
    nodes,_,_=d.chain(o["model"]);provider,elements=next((path,j["elements"]) for path,j in nodes if "elements" in j)
    x,y=o.get("x",0),o.get("y",0)
    require(tuple(geometry_key)==(provider,i,f,x,y) and f in elements[i]["faces"],"wrong representative geometry")
    binding=key("POSITION_DIRECTION",occ,[p]+[n for n,_ in nodes],cfg)
    # Calculate again from the original option and source chain, not a saved candidate.
    expected=vertices(elements[i],f,x,y);direction=facing_float32(expected)
    return record(binding,bound(binding,[actual,official]),bound(binding,[expected,direction]),supported=official!="NULL" or direction!="NULL")
def shader_config(ctx,pins):
    env=dict(renderer=ctx.info["GL_RENDERER"],gl_version=ctx.info["GL_VERSION"],python=platform.python_version(),shader_sha256=pins)
    files=["scripts/vanilla_presurvey/"+p for p in ("van001_d4_gpu.py","van001_d4_float.py","van001_d4_exact.py","van001_d4_mesh.py","van001_d1.py","van001_texture_slots.py","van001_c2_mesh.py","van001_combined_mesh.py","van001_state_mesh.py","van001_element_mesh.py")]
    return config("SHADER",env,files)
def shader_paths(path,cfg):
    return [path,path+".mcmeta"]+["1.21.11/"+p for p in cfg["environment"]["shader_sha256"]]
def shader_draw(path,i,j,k,aa,bb,got,actual_float,cfg):
    import numpy as np
    from van001_d4_float import mix_candidate,rgba_candidate
    binding=key("SHADER_DRAW",[path,i,j,k],shader_paths(path,cfg),cfg)
    candidate=mix_candidate(aa,bb,k);pred=rgba_candidate(candidate)
    ref=((1000-k)*aa+k*bb+500)//1000
    mismatch=pred!=got;legacy=ref!=got
    invalid_legacy=legacy&((((1000-k)*aa+k*bb)%1000!=500)|(got!=ref-1))
    env=cfg["environment"];ok=(env["renderer"],env["gl_version"])==PIN_GPU
    # Hash actual and independently computed bytes; the bitwise float target is a second draw.
    a=[hashlib.sha256(got.tobytes()).hexdigest(),hashlib.sha256(actual_float.tobytes()).hexdigest()]
    e=[hashlib.sha256(pred.tobytes()).hexdigest(),hashlib.sha256(candidate.tobytes()).hexdigest()]
    row=record(binding,bound(binding,a),bound(binding,e),environment_ok=ok,legacy_hold=bool(np.any(legacy)))
    if np.any(invalid_legacy):row.update(status="FAIL",reason="LOCKED_EXACT_NON_TIE_MISMATCH")
    row.update(channels=int(got.size),diagnostic_equal=int(np.count_nonzero(~mismatch)),legacy_hold_channels=int(np.count_nonzero(legacy)),legacy_exact_channels=int(np.count_nonzero(~legacy)),float_bits_equal=int(np.count_nonzero(candidate.view(np.uint32)==actual_float.view(np.uint32))))
    return row
def shader_sample(q,path,first,nextidx,chosen,refs,cfg):
    p,ri,oi,ei,f,si=q["id"];o=state_option(p,ri,oi);nodes,_,_=d.chain(o["model"])
    provider,elements=next((p,j["elements"]) for p,j in nodes if "elements" in j)
    fd=elements[ei]["faces"][f];raw=fd["texture"]
    slot=resolve_slot(nodes,raw);texture=d.resource(slot,"textures",".png") if slot else None
    require(texture==path and "tintindex" not in fd and si in (0,1,2),"sample source/format")
    binding=key("SHADER_UV_SAMPLE",q["id"],[p]+[n for n,_ in nodes]+shader_paths(path,cfg),cfg)
    w,h=q["size"]
    def xy(uv):return math.floor(uv[0]*w),math.floor((1-uv[1])*h)
    axy,rxy=xy(q["actual"]),xy(q["reference"])
    if axy!=rxy:
        return record(binding,bound(binding,list(axy)),bound(binding,list(rxy)))
    if not(0<=axy[0]<w and 0<=axy[1]<h):
        return record(binding,bound(binding,list(axy)),None,supported=False)
    x,y=axy;actual=[];expected=[];legacy=[]
    from van001_d4_float import mix_candidate,rgba_candidate
    for k,g in sorted(chosen.items()):
        a=refs[first][y,x];b=refs[nextidx][y,x]
        actual.extend(map(int,g[y,x]));expected.extend(map(int,rgba_candidate(mix_candidate(a,b,k))))
        legacy.extend(channel_status(int(a[ch]),int(b[ch]),k,int(g[y,x,ch])) for ch in range(4))
    env=cfg["environment"];ok=(env["renderer"],env["gl_version"])==PIN_GPU
    row=record(binding,bound(binding,actual),bound(binding,expected),environment_ok=ok,legacy_hold="HOLD" in legacy)
    if "FAIL" in legacy:row.update(status="FAIL",reason="LOCKED_EXACT_NON_TIE_MISMATCH")
    return row

def census_config():
    import PIL,png
    return config("SOURCE_CENSUS",dict(python=platform.python_version(),pillow=PIL.__version__,pypng=png.__version__),["scripts/vanilla_presurvey/"+p for p in ("van001_p04.py","van001_scope.py","van001_plan_census.py","van001_p04_hold.py","van001_d1.py")])
def census_unit(writer,cfg,kind,ident,paths,actual,expected,*,supported=True):
    binding=key(kind,ident,paths,cfg)
    row=record(binding,bound(binding,actual),bound(binding,expected),supported=supported)
    writer.add(row);return row
