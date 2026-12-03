"""Bounded objective metrics and explicitly unreviewed knowledge candidates."""
import io,json,math
from collections import Counter,defaultdict
from fractions import Fraction
from PIL import Image
import png
import design_contract as c
from van001_preflight import put,reader
import van001_model_domain as m
from van001_p04_writer import evidence
TERMS={
 "furniture":("FURNITURE","가구 기능 미확인","원본 구조만으로 기능적 가구 분류를 확정하지 않음"),
 "part":("PART","부품 역할 미확인","요소 또는 인스턴스는 기능적 부품과 동일하지 않음"),
 "style":("STYLE","디자인 스타일 미확인","수치만으로 미학적 스타일을 확정하지 않음"),
 "material":("MATERIAL","재질 의미 미확인","RGBA 값만으로 실제 재질을 확정하지 않음"),
 "inherit":("TECHNIQUE","상속 형상과 텍스처 슬롯 재사용","공통 제공자와 서로 다른 하위 슬롯 연결의 제한 후보"),
 "boundary":("OTHER","템플릿 단독 슬롯 미정의","하위 문맥이 없으면 텍스처 해석이 실패할 수 있음")}
A="assets/minecraft/models/block/acacia_slab.json"
B="assets/minecraft/models/block/andesite_slab.json"
T="assets/minecraft/models/block/slab.json"
ORDER=m.ORDER+("measurement","measurement_evidence","claim","claim_evidence","claim_relation","technique","technique_step")
def req(v,msg):c.require(v,msg)
def root_input(p,src,index):
    root=dict(source=m.pin(src[p]),typed_records=index.get(("MODEL",p),[]))
    req(len(root["typed_records"])==1 and root["typed_records"][0]["kind"]=="MODEL_PROVIDER","semantic provider proof")
    root["model_inputs"]=m.model_inputs(root,src)
    return root
def inputs(q,src,index):
    p=q["source"]["path"]
    return dict(model=root_input(p,src,index),technique=[root_input(v,src,index) for v in (A,B,T)] if p==A else [])
def model_q(q):
    return {**q,**q["semantic_inputs"]["model"]}
def pin_facts(root):
    pins=root["model_inputs"];p=root["source"]["path"]
    nodes,_,_=m.chain(p,pins.get);pv=m.provider(nodes);els=dict(nodes)[pv]["elements"] if pv else []
    v=root["typed_records"][0];h=m.sha(m.enc([pv,len(els),sum(len(e.get("faces",{})) for e in els),sum("uv" in f for e in els for f in e.get("faces",{}).values())]))
    req(v["id"]==p and v["actual_sha256"]==v["expected_sha256"]==h and v["status"]==("PASS" if pv else "HOLD") and dict(v["sources"])=={"1.21.11/"+n:pins[n]["git_blob"] for n,_ in nodes},"technique provider proof")
    targets=[m.resolve_path(nodes,f["texture"]) for e in els for f in e.get("faces",{}).values()]
    for t in targets:
        if t is not None:req(t in pins and bool(m.read(pins[t])),"technique texture pin")
    return dict(source=root["source"],chain=[pins[n] for n,_ in nodes],provider=pv,face_targets=targets,texture_pins=[pins[t] for t in sorted(set(v for v in targets if v is not None))],proof=v)
def technique_facts(q):
    rr=q["semantic_inputs"]["technique"]
    req([v["source"]["path"] for v in rr]==[A,B,T],"technique sample identity")
    a,b,t=map(pin_facts,rr)
    req(a["provider"]==b["provider"]==t["provider"]==T and len(a["face_targets"])==len(b["face_targets"])==len(t["face_targets"])==6,"shared provider")
    req(len(set(a["face_targets"]))==len(set(b["face_targets"]))==1 and None not in a["face_targets"]+b["face_targets"] and a["face_targets"]!=b["face_targets"] and all(v is None for v in t["face_targets"]),"texture replacement boundary")
    return [a,b,t]
def ratio(v):
    return [float(Fraction(str(x))/16) for x in v]
def geom(els):
    if not els:return None
    boxes=[tuple(Fraction(str(x)) for x in e["from"]+e["to"]) for e in els]
    inverted=sum(any(b[i]>b[i+3] for i in range(3)) for b in boxes)
    # Preserve oriented endpoints in model_element; only coordinate interval bounds here.
    lo=[min(min(b[i],b[i+3]) for b in boxes) for i in range(3)];hi=[max(max(b[i],b[i+3]) for b in boxes) for i in range(3)]
    ext=[b-a for a,b in zip(lo,hi)];rot=sum(e.get("rotation") is not None for e in els)
    axes={}
    # Declaration-box multiset symmetry around its own bounds; not a render/UV symmetry test.
    for i,axis in enumerate("xyz"):
        if rot or inverted:axes[axis]=None;continue
        reflected=[]
        for b in boxes:
            bb=list(b);bb[i]=lo[i]+hi[i]-b[i+3];bb[i+3]=lo[i]+hi[i]-b[i];reflected.append(tuple(bb))
        axes[axis]=Counter(boxes)==Counter(reflected)
    return dict(minimum=list(map(float,lo)),maximum=list(map(float,hi)),extent=list(map(float,ext)),extent_blocks=[float(v/16) for v in ext],elements=len(els),faces=sum(len(e.get("faces",{})) for e in els),rotated_elements=rot,inverted_endpoint_elements=inverted,degenerate_elements=sum(any(b[i]==b[i+3] for i in range(3)) for b in boxes),declaration_box_symmetry=axes)
def pixels(pin):
    raw=m.read(pin)
    with Image.open(io.BytesIO(raw)) as im:
        im.load();w,h=im.size;rgba=im.convert("RGBA").tobytes()
    pw,ph,pr,_=png.Reader(bytes=raw).asRGBA8()
    req((w,h,rgba)==(pw,ph,b"".join(bytes(x) for x in pr)),"dual decoder")
    pix=list(zip(*(iter(rgba),)*4));req(len(pix)==w*h,"pixel count")
    counts=Counter(a for r,g,b,a in pix);visible=[(r,g,b) for r,g,b,a in pix if a]
    luma=[299*r+587*g+114*b for r,g,b in visible]
    # Adjacent visible source-sheet pixels, not a perceptual material or tileability claim.
    pairs=[]
    for y in range(h):
        for x in range(w):
            i=y*w+x
            if x+1<w:pairs.append((i,i+1))
            if y+1<h:pairs.append((i,i+w))
    n=changed=0
    for a,b in pairs:
        if pix[a][3] and pix[b][3]:n+=1;changed+=int(pix[a][:3]!=pix[b][:3])
    return dict(width=w,height=h,pixels=w*h,rgba_sha256=m.sha(rgba),transparent=counts[0],opaque=counts[255],partial=w*h-counts[0]-counts[255],visible_rgb_unique=len(set(visible)),rgb_luma_proxy_1000_range=[min(luma),max(luma)] if luma else None,adjacent_visible_pairs=n,adjacent_rgb_changes=changed)
def expected(db,sid,aid,q,eid):
    mq=model_q(q);data=m.build(db,sid,aid,mq,eid);snap=m.snapshot_id(aid,q);stats=Counter()
    pins=mq["model_inputs"];nodes,_,_=m.chain(q["source"]["path"],pins.get);pv=m.provider(nodes);els=dict(nodes)[pv]["elements"] if pv else []
    objects={v["object_id"]:v for v in data["research_object"]};input_hash=m.sha(m.enc(q["semantic_inputs"]))
    def row(t,**kw):data[t].append(dict(snapshot_id=snap,**kw))
    def measure(oid,name,val,unit,coordinate,reason,status="PASS",kind="CALCULATED"):
        mid=snap+":"+oid+":"+name
        row("measurement",measurement_id=mid,object_id=oid,metric=name,method_version="semantic-structural-probe-v1",input_sha256=input_hash,context_key="MODEL_LOCAL_DECLARATION",unit=unit,coordinate_system=coordinate,evidence_class=kind,value_json=c.canonical(val) if val is not None else None,status=status,reason=reason)
        data["measurement_evidence"].append(dict(measurement_id=mid,evidence_id=eid,locator_detail=c.canonical(dict(source=objects[oid]["asset_path"],pointer=objects[oid]["json_pointer"],metric=name))))
    def claim(oid,term,statement,conditions,limits,kind="UNKNOWN",certainty="UNKNOWN",status="HOLD"):
        cid=snap+":"+oid+":"+term
        row("claim",claim_id=cid,object_id=oid,term_id=term,claim_key=term,revision=1,statement=statement,evidence_class=kind,certainty=certainty,review_status=status,conditions_json=c.canonical(conditions),limitations=limits)
        data["claim_evidence"].append(dict(claim_id=cid,evidence_id=eid,role="CONTEXT",locator_detail=c.canonical(dict(path=objects[oid]["asset_path"],pointer=objects[oid]["json_pointer"],source_pin=pins[objects[oid]["asset_path"]]))))
        return cid
    g=geom(els)
    if g:
        req(g["elements"]==len(data["geometry_instance"]) and g["faces"]==len(data["face_binding"]),"geometry census mismatch")
        measure("model","declared_geometry_metrics",g,"MC units and blocks","MC_BLOCK_0_16","DECLARED_ENDPOINT_INTERVAL_NOT_FINAL_RENDER")
        stats["geometry_measured"]=1;stats["rotated_model_symmetry_unknown"]=int(g["rotated_elements"]>0);stats["inverted_model_symmetry_unknown"]=int(g["inverted_endpoint_elements"]>0);stats["inverted_elements"]=g["inverted_endpoint_elements"]
    else:
        measure("model","declared_geometry_metrics",None,"MC units and blocks","MC_BLOCK_0_16","NO_NONEMPTY_PROVIDER_ELEMENTS","HOLD","UNKNOWN")
        stats["geometry_hold"]=1
    claim("model","furniture","가구 기능 분류 미확인",{"provider":pv},"원본 선언과 수치만으로 기능적 정체를 판단하지 않음")
    claim("model","style","디자인 스타일 미확인",{"provider":pv},"시각 관찰 및 비교 근거 미확보")
    for inst in data["geometry_instance"]:
        i=inst["instance_ordinal"];e=els[i];oid=inst["object_id"]
        delta=[float(Fraction(str(b))-Fraction(str(a))) for a,b in zip(e["from"],e["to"])]
        ext=list(map(abs,delta))
        measure(oid,"declared_element_dimensions",dict(signed_to_minus_from_mc=delta,inverted_axes=[a for a,v in zip("xyz",delta) if v<0],extent_mc=ext,extent_blocks=ratio(ext),face_count=len(e.get("faces",{})),rotation_declared=e.get("rotation") is not None),"MC units and blocks","MC_BLOCK_0_16","DECLARED_ELEMENT_NOT_SEMANTIC_PART")
        claim(oid,"part","기능적 부품 역할 미확인",{"element_ordinal":i},"요소 하나가 부품 하나라는 의미가 아님")
        stats["element_dimensions"]+=1
    # Only actual resolved face textures; don't infer material from the resource name.
    texids={b["texture_id"] for b in data["face_binding"] if b["texture_id"] is not None}
    for tid in sorted(texids):
        path=objects[tid]["asset_path"];v=pixels(pins[path])
        measure(tid,"source_sheet_pixel_metrics",v,"pixels and integer RGB proxy","PNG_TOP_LEFT_PIXEL","DUAL_DECODER_WHOLE_SHEET_NOT_PERCEPTUAL_STYLE")
        claim(tid,"material","재질 의미 미확인",{"scope":"source sheet"},"텍스처 색과 알파만으로 재질을 확정하지 않음")
        stats["texture_metrics"]+=1;stats["texture_pixels"]+=v["pixels"]
    if q["semantic_inputs"]["technique"]:
        a,b,t=technique_facts(q);cases=[a,b,t]
        ids=["p04-"+m.sha(m.enc(v)) for v in cases]
        cond=dict(provider=T,scope="두 하위 모델의 동일 제공자와 서로 다른 실제 PNG 연결",support_paths=[A,B],boundary=T)
        cid=claim("model","inherit","공통 형상 제공자를 상속하고 하위 슬롯을 지정하는 방식은 두 반 블록 원본에서 확인된 재사용 후보",cond,"두 하위 파일은 서로 다른 원본이지만 같은 형상 제공자를 공유한다. 독립 형상군 일반화 및 렌더 검증·검수·권리 승인은 없음.","INFERRED","ESTIMATED","PARTIAL")
        for v,ident,role in zip(cases,ids,("SUPPORT","SUPPORT","COUNTEREXAMPLE")):
            data["claim_evidence"].append(dict(claim_id=cid,evidence_id=ident,role=role,locator_detail=c.canonical(dict(source=v["source"],provider=v["provider"],context="COUNTEREXAMPLE_TO_UNCONDITIONAL_SLOT_RESOLUTION" if role=="COUNTEREXAMPLE" else "PINNED_DERIVED_SOURCE_FACTS_NOT_RAW_BODY"))))
        bid=claim("model","boundary","부모 템플릿 단독 문맥에서는 6개 면의 슬롯이 해석되지 않음",{"template":T},"하위 문맥을 생략해도 항상 텍스처가 해결된다는 주장에 대한 반례","CALCULATED","ESTIMATED","PARTIAL")
        data["claim_evidence"].append(dict(claim_id=bid,evidence_id=ids[2],role="SUPPORT",locator_detail="PINNED_TEMPLATE_CONTEXT"))
        data["claim_relation"].append(dict(claim_id=cid,related_claim_id=bid,relation="COUNTEREXAMPLE",reason="조건 없는 일반화 금지; 하위 슬롯을 지정해야 함"))
        tid=snap+":technique"
        data["technique"].append(dict(technique_id=tid,claim_id=cid,disposition="CANDIDATE",applicability_json=c.canonical(cond)))
        for i,(instruction,ev) in enumerate((("공통 형상 제공자의 요소와 면 슬롯 확인",ids[2]),("하위 모델의 parent 및 bottom/side/top 슬롯 확인",ids[0]),("별도 하위 모델의 슬롯 변경과 PNG 연결 대조",ids[1]))):
            data["technique_step"].append(dict(technique_id=tid,step_ordinal=i,instruction=instruction,conditions_json=c.canonical(cond),evidence_id=ev))
        stats.update(dict(technique_candidates=1,technique_support_sources=2,technique_boundary_sources=1))
    else:req(q["source"]["path"]!=A,"missing candidate context")
    stats.update(dict(semantic_units=1,unknown_claims=sum(v["certainty"]=="UNKNOWN" for v in data["claim"]),estimated_claims=sum(v["certainty"]=="ESTIMATED" for v in data["claim"]),confirmed_claims=0,provider_hold=int(pv is None)))
    return data,stats
def insert_semantic(db,root,sid,aid,q,eid):
    for term,(kind,label,definition) in TERMS.items():
        v=dict(term_id=term,term_kind=kind,label=label,definition=definition)
        if not c.rows(db,"SELECT 1 FROM semantic_term WHERE term_id=?",(term,)):put(db,"semantic_term",**v)
    if q["semantic_inputs"]["technique"]:
        for v in technique_facts(q):req(evidence(db,root,m.enc(v))=="p04-"+m.sha(m.enc(v)),"technique evidence")
    data,_=expected(db,sid,aid,q,eid)
    for t in ORDER:
        for v in data[t]:put(db,t,**v)
    audit_semantic(db,root,sid,aid,q,eid)
def audit_semantic(db,root,sid,aid,q,eid):
    data,stats=expected(db,sid,aid,q,eid);snap=m.snapshot_id(aid,q)
    for term,(kind,label,definition) in TERMS.items():
        req(c.one(db,"SELECT * FROM semantic_term WHERE term_id=?",(term,))==dict(term_id=term,term_kind=kind,label=label,definition=definition),"semantic term drift")
    for t in ORDER:
        want=data[t]
        if t=="measurement_evidence":sql="SELECT e.* FROM measurement_evidence e JOIN measurement m USING(measurement_id) WHERE m.snapshot_id=?"
        elif t in ("claim_evidence","claim_relation","technique"):sql="SELECT x.* FROM "+t+" x JOIN claim c USING(claim_id) WHERE c.snapshot_id=?"
        elif t=="technique_step":sql="SELECT x.* FROM technique_step x JOIN technique t USING(technique_id) JOIN claim c USING(claim_id) WHERE c.snapshot_id=?"
        else:sql="SELECT * FROM "+t+" WHERE snapshot_id=?"
        got=c.rows(db,sql,(snap,));req(len(want)==len(got),"semantic row count "+t)
        if want:
            keys=tuple(want[0])
            for v in want:
                if t=="model_element":
                    for k in ("from_x","from_y","from_z","to_x","to_y","to_z"):v[k]=float(v[k])
            def norm(v):return c.canonical({k:v[k] for k in keys})
            req(sorted(map(norm,want))==sorted(map(norm,got)),"semantic row mismatch "+t)
        stats["rows_"+t]+=len(want)
    if q["semantic_inputs"]["technique"]:
        for v in technique_facts(q):
            eid="p04-"+m.sha(m.enc(v));c.require_evidence(db,eid,reader(root))
            ev=c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(eid,))
            req(ev["rights_state"]=="UNKNOWN" and reader(root)(ev)==m.enc(v),"technique evidence mismatch")
    return stats
