"""P02 PNG/frame/declared playback writer, not runtime animation approval."""
import bisect,io,itertools,json
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from PIL import Image
import png
import design_contract as c
import van001_model_domain as m
from van001_preflight import put
D=Path("project/research_scope/vanilla/VAN001")
ORDER=("analysis_snapshot","research_object","object_evidence","texture_definition","texture_frame","reference_edge","measurement","measurement_evidence")
def req(v,s):c.require(v,s)
@lru_cache(None)
def historical():
    raw=(D/"PREFLIGHT_P04_D1_ANIMATION.jsonl").read_bytes()
    req(c.git_blob(raw)=="04deead16fada54de7c234603b1ed6573faafc73","D1 pin")
    rr={q["path"].removeprefix("1.21.11/"):q for q in map(json.loads,raw.splitlines())}
    req(len(rr)==54,"D1 denominator");return rr
def inputs(q,src,index):
    p=q["source"]["path"].removesuffix(".mcmeta")
    req(p in src and p.endswith(".png"),"paired PNG")
    return dict(pins={v:m.pin(src[v]) for v in (p,p+".mcmeta") if v in src},proofs=[v for v in index["TEXTURE",p] if v["kind"] in ("PNG_DECODE","PNG_FRAME_CENSUS")])
def alpha(raw):
    a=raw[3::4];z=a.count(0);o=a.count(255)
    return dict(transparent=z,opaque=o,partial=len(a)-z-o)
def alpha_class(a):return "PARTIAL" if a["partial"] else "BINARY" if a["transparent"] else "OPAQUE"
def schedule(a,w,h):
    if a is None:return w,h,[(0,None)],False
    fw=a.get("width",w if "height" in a else min(w,h));fh=a.get("height",h if "width" in a else min(w,h))
    req(type(fw)==type(fh)==int and fw>0 and fh>0 and w%fw==h%fh==0,"frame dimensions")
    n=w//fw*h//fh;default=a.get("frametime",1);seq=a.get("frames") or list(range(n))
    seq=[(v["index"],v.get("time",default)) if isinstance(v,dict) else (v,default) for v in seq]
    interp=a.get("interpolate",False)
    req(type(interp)==bool and type(default)==int and default>0 and all(type(i)==type(t)==int and 0<=i<n and t>0 for i,t in seq),"schedule declaration")
    return fw,fh,seq,interp
def build(db,sid,aid,q,eid):
    path=q["source"]["path"];p=path.removesuffix(".mcmeta");meta=p+".mcmeta";inp=q["texture_inputs"];pins=inp["pins"]
    req(pins[path]==q["source"] and p in pins and set(pins)<={p,meta},"input pins")
    raw=m.read(pins[p]);md=json.loads(m.read(pins[meta])) if meta in pins else None
    req(md is None or isinstance(md,dict),"metadata")
    a=md.get("animation") if md is not None else None
    req(a is None or isinstance(a,dict),"animation")
    with Image.open(io.BytesIO(raw)) as img:
        img.load();mode=img.mode;im=img.convert("RGBA")
    w,h=im.size;pw,ph,pr,_=png.Reader(bytes=raw).asRGBA8();rows=[bytes(v) for v in pr];rgba=b"".join(rows)
    req((w,h,im.tobytes())==(pw,ph,rgba),"dual decoder")
    fw,fh,seq,interp=schedule(a,w,h);n=w//fw*h//fh
    values={"PNG_DECODE":[w,h,m.sha(rgba)],"PNG_FRAME_CENSUS":[w,h,n,len(seq)]}
    req(len(inp["proofs"])==2 and {v["kind"] for v in inp["proofs"]}==set(values),"PNG proof coverage")
    for v in inp["proofs"]:
        digest=m.sha(m.enc(values[v["kind"]]))
        req(v["id"]==p and dict(v["sources"])=={"1.21.11/"+k:s["git_blob"] for k,s in pins.items()} and v["status"]=="PASS" and v["actual_sha256"]==v["expected_sha256"]==digest,"P04 PNG digest")
    if path==p:req([v for v in q["typed_records"] if v["kind"] in values]==inp["proofs"],"own proof")
    out=defaultdict(list);stats=Counter();snap=m.snapshot_id(aid,q)
    at=c.one(db,"SELECT * FROM research_attempt WHERE scope_id=? AND attempt_id=?",(sid,aid))
    def row(t,**kw):out[t].append(dict(snapshot_id=snap,**kw))
    def obj(oid,kind,src,ptr,detail):
        row("research_object",object_id=oid,object_kind=kind,object_key=src+"#"+ptr,asset_release=sid,asset_path=src,json_pointer=ptr)
        row("object_evidence",object_id=oid,evidence_id=eid,evidence_class="CALCULATED",locator_detail=c.canonical(dict(path=src,git_blob=pins[src]["git_blob"],sha256=pins[src]["sha256"],pointer=ptr,detail=detail)))
    def metric(oid,name,value,unit,coordinate,reason):
        mid=snap+":"+oid+":"+name
        row("measurement",measurement_id=mid,object_id=oid,metric=name,method_version="png-frame-census-v1",input_sha256=m.sha(m.enc(pins)),context_key="PINNED_DECLARATION",unit=unit,coordinate_system=coordinate,evidence_class="CALCULATED",value_json=c.canonical(value),status="PASS",reason=reason)
        out["measurement_evidence"].append(dict(measurement_id=mid,evidence_id=eid,locator_detail=c.canonical(dict(source=path,metric=name,texture=p))))
    def edge(oid,kind,target,detail):
        row("reference_edge",edge_id=oid+":paired",from_object_id=oid,edge_kind=kind,declared_reference=target,declared_namespace="minecraft",target_release=sid,target_path=target,resolution="RESOLVED",detail=detail)
    row("analysis_snapshot",scope_id=sid,attempt_id=aid,input_sha256=at["input_sha256"],analyzer_version="png-frame-census-v1",config_sha256=json.loads(at["environment_json"])["identity"]["config_sha256"])
    if path==meta:
        obj("sidecar","OTHER",meta,"",dict(metadata_keys=sorted(md),paired_png=p))
        edge("sidecar","OTHER",p,"PAIRED_PNG_SOURCE_NOT_RUNTIME")
        metric("sidecar","sidecar_declaration",md,"json","NOT_APPLICABLE","PINNED_METADATA_ONLY")
        stats.update(dict(sidecar_units=1,animated_sidecar_units=int(a is not None)))
        return out,stats
    obj("texture","TEXTURE",p,"",dict(oracle=inp["proofs"],rgba_sha256=m.sha(rgba)))
    row("texture_definition",object_id="texture",width=w,height=h,color_mode=mode,animation_json=c.canonical(a) if a is not None else None,sidecar_release=sid if md is not None else None,sidecar_path=meta if md is not None else None)
    if md is not None:
        edge("texture","SIDECAR",meta,c.canonical(pins[meta]))
        metric("texture","sidecar_declaration",md,"json","NOT_APPLICABLE","PINNED_METADATA_ONLY")
    hashes=[];classes=Counter();total_alpha=Counter()
    for i in range(n):
        y,x=divmod(i,w//fw);x*=fw;y*=fh
        candidate=im.crop((x,y,x+fw,y+fh)).tobytes();reference=b"".join(v[x*4:(x+fw)*4] for v in rows[y:y+fh])
        req(candidate==reference,"frame RGBA")
        hsh=m.sha(reference);hashes.append(hsh);av=alpha(reference);total_alpha.update(av);classes[alpha_class(av)]+=1
        oid="frame:"+str(i)
        obj(oid,"FRAME",p,"/pixel-frame/"+str(i),dict(x=x,y=y,width=fw,height=fh,rgba_sha256=hsh,locator_kind="DERIVED_PIXEL_RECT_NOT_JSON_POINTER"))
        row("texture_frame",object_id=oid,texture_id="texture",frame_ordinal=i,x=x,y=y,width=fw,height=fh,rgba_sha256=hsh)
        metric(oid,"alpha_pixel_counts",av,"pixels","PNG_TOP_LEFT_PIXEL","DUAL_DECODER_FRAME_RGBA")
    req(dict(total_alpha)==alpha(rgba),"alpha partition")
    metric("texture","alpha_pixel_counts",alpha(rgba),"pixels","PNG_TOP_LEFT_PIXEL","DUAL_DECODER_RGBA")
    metric("texture","rgba_sha256",m.sha(rgba),"sha256","PNG_TOP_LEFT_PIXEL","DUAL_DECODER_RGBA")
    entries=[];tick=0
    for ordinal,(i,t) in enumerate(seq):
        entries.append(dict(ordinal=ordinal,frame_index=i,frame_id="frame:"+str(i),duration_ticks=t,start_tick=tick if t is not None else None,end_tick=tick+t if t is not None else None))
        if t is not None:tick+=t
    expanded=[]
    if a is not None:
        req(0<tick<=1000000,"timeline cap")
        expanded=[i for i,t in seq for _ in range(t)];ends=list(itertools.accumulate(t for i,t in seq))
        req(all(v==seq[bisect.bisect_right(ends,j)][0] for j,v in enumerate(expanded)),"schedule intervals")
        derived=dict(dimensions=[w,h],frame_size=[fw,fh],frames=n,entries=len(seq),total_ticks=tick,interpolate=interp,alpha=alpha_class(alpha(rgba)),frame_alpha_classes=dict(classes),metadata_keys=sorted(md),frame_digest=m.sha(m.enc(hashes)),schedule_digest=m.sha(m.enc(expanded)),frame_pixels=fw*fh*n,explicit_frames="frames" in a,first_index=seq[0][0],nondefault_durations=sum(t!=a.get("frametime",1) for i,t in seq))
        old=historical()[p];req(all(old[k]==v for k,v in derived.items()),"D1 animation mismatch "+p)
        stats.update(dict(D1_animation_match=1,animation_ticks=tick))
    else:req(p not in historical(),"historical animation missing")
    metric("texture","declared_playback_schedule",dict(entries=entries,cycle_ticks=tick if a is not None else None,interpolate_declared=interp,explicit_frames=a is not None and "frames" in a,frame_size=[fw,fh],frame_digest=m.sha(m.enc(hashes)) if a is not None else hashes[0],schedule_digest=m.sha(m.enc(expanded)) if a is not None else None),"ticks","SOURCE_FRAME_INDEX","METADATA_SCHEDULE_NOT_GAME_RUNTIME")
    stats.update(dict(png_units=1,animated_png=int(a is not None),static_png=int(a is None),metadata_only_png=int(md is not None and a is None),source_frames=n,playback_entries=len(seq),pixels=w*h,interpolate_declared=int(interp),explicit_frames=int(a is not None and "frames" in a),repeated_playback_entries=len(seq)-len({i for i,t in seq}),alpha_transparent=alpha(rgba)["transparent"],alpha_opaque=alpha(rgba)["opaque"],alpha_partial=alpha(rgba)["partial"]))
    return out,stats
def insert_texture(db,sid,aid,q,eid):
    data,_=build(db,sid,aid,q,eid)
    for t in ORDER:
        for v in data[t]:put(db,t,**v)
    audit_texture(db,sid,aid,q,eid)
def audit_texture(db,sid,aid,q,eid):
    data,stats=build(db,sid,aid,q,eid);snap=m.snapshot_id(aid,q)
    for t in ORDER:
        want=data[t]
        got=c.rows(db,"SELECT e.* FROM measurement_evidence e JOIN measurement m USING(measurement_id) WHERE m.snapshot_id=?",(snap,)) if t=="measurement_evidence" else c.rows(db,"SELECT * FROM "+t+" WHERE snapshot_id=?",(snap,))
        req(len(want)==len(got),"texture row count "+t)
        if want:
            keys=tuple(want[0]);req(all(set(v)==set(keys) for v in want),"row shape")
            def norm(v):return c.canonical({k:v[k] for k in keys})
            req(sorted(map(norm,want))==sorted(map(norm,got)),"texture data mismatch "+t)
        stats["rows_"+t]+=len(want)
    return stats
