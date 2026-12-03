"""P02 state syntax and all candidate applications. No registry or runtime RNG approval."""
import json,itertools,re
from collections import Counter,defaultdict
import design_contract as c
import van001_model_domain as m
from van001_preflight import put
from van001_state_domain import defs,options
ORDER=("analysis_snapshot","research_object","object_evidence","model_definition","state_definition","state_rule","state_option","state_application","reference_edge","measurement","measurement_evidence")
def req(v,s):c.require(v,s)
def choices(v):return v if isinstance(v,list) else [v]
def domain(cond,props,stats):
    req(isinstance(cond,dict),"condition object")
    for k,v in cond.items():
        if k in ("AND","OR"):
            req(isinstance(v,list) and bool(v),"logical condition")
            stats[k]+=1
            for child in v:domain(child,props,stats)
        else:
            req(isinstance(v,str) and re.fullmatch(r"[a-zA-Z0-9_]+(?:[|][a-zA-Z0-9_]+)*",v),"unsupported predicate")
            vals=set(v.split("|"))
            if vals & {"true","false"}:vals.update(("true","false"))
            props.setdefault(k,set()).update(vals)
def matches(cond,a):
    return all(any(matches(x,a) for x in v) if k=="OR" else all(matches(x,a) for x in v) if k=="AND" else a.get(k) in v.split("|") for k,v in cond.items())
def cases(doc,stats):
    dd=defs(doc)
    if "variants" in doc:
        for ri,(selector,_) in enumerate(dd):
            terms=[v.split("=") for v in selector.split(",") if v]
            req(all(len(v)==2 and all(v) for v in terms) and len({v[0] for v in terms})==len(terms),"variant selector")
            yield ri,[ri],dict(terms)
    else:
        props={}
        for cond,_ in dd:domain(cond,props,stats)
        keys=sorted(props);n=1
        for k in keys:n*=len(props[k])
        req(len(keys)<20 and n<=16384,"state domain cap")
        for vals in itertools.product(*(sorted(props[k]) for k in keys)):
            a=dict(zip(keys,vals));yield a,[i for i,(cond,_) in enumerate(dd) if matches(cond,a)],a
def weights(opts):
    values=[o.get("weight",1) for o in opts]
    req(all(type(v)==int and v>0 for v in values),"weight")
    total=sum(values);start=0;result=[]
    for v in values:
        result.append(dict(weight=v,total_weight=total,interval_start=start,interval_end=start+v));start+=v
    return result
def self_test():
    doc={"multipart":[{"when":{"AND":[{"a":"true"},{"OR":[{"b":"x"},{"b":"y"}]}]},"apply":{"model":"a"}},{"when":{"b":"y"},"apply":{"model":"b"}}]}
    cc=list(cases(doc,Counter()))
    req(len(cc)==4 and [h for _,h,_ in cc]==[[],[1],[0],[0,1]],"AND OR empty fixture")
    req(weights([{"weight":2},{},{"weight":3}])==[dict(weight=2,total_weight=6,interval_start=0,interval_end=2),dict(weight=1,total_weight=6,interval_start=2,interval_end=3),dict(weight=3,total_weight=6,interval_start=3,interval_end=6)],"weight fixture")
    req(list(cases({"variants":{"":{},"facing=north,powered=true":{}}},Counter()))==[(0,[0],{}),(1,[1],{"facing":"north","powered":"true"})],"variant fixture")
    return 3
def inputs(q,src,index):
    doc=json.loads(m.read(q["source"]));pins={};proofs={}
    def lookup(p):
        if p not in src:return None
        pins[p]=m.pin(src[p]);return pins[p]
    for _,_,_,o in options(doc):
        p=m.resource(o["model"],"models",".json")
        if p in proofs:continue
        nodes,_,_=m.chain(p,lookup);req(nodes,"missing option model source")
        rr=index.get(("MODEL",p),[]);req(len(rr)==1 and rr[0]["kind"]=="MODEL_PROVIDER","provider proof")
        proofs[p]=rr[0]
    return dict(pins=pins,proofs=proofs)
def build(db,sid,aid,q,eid):
    path=q["source"]["path"];doc=json.loads(m.read(q["source"]));variant="variants" in doc;dd=defs(doc)
    inp=q["combination_inputs"];pins=inp["pins"];used=set();proof_used=set()
    def lookup(p):
        if p in pins:used.add(p);return pins[p]
        return None
    snap=m.snapshot_id(aid,q);out=defaultdict(list);stats=Counter();at=c.one(db,"SELECT * FROM research_attempt WHERE scope_id=? AND attempt_id=?",(sid,aid))
    def row(t,**kw):out[t].append(dict(snapshot_id=snap,**kw))
    def obj(oid,kind,p,ptr,context,detail):
        row("research_object",object_id=oid,object_kind=kind,object_key=p+"#"+ptr+context,asset_release=sid,asset_path=p,json_pointer=ptr)
        pin=q["source"] if p==path else pins[p]
        row("object_evidence",object_id=oid,evidence_id=eid,evidence_class="CALCULATED",locator_detail=c.canonical(dict(path=p,git_blob=pin["git_blob"],sha256=pin["sha256"],pointer=ptr,context=context,detail=detail)))
    ev={}
    for v in q["typed_records"]:
        if v["kind"] not in ("STATE_OPTION","STATE_SYNTAX","STATE_APPLICATION"):continue
        k=(v["kind"],*v["id"][1:]);req(k not in ev,"duplicate state oracle");ev[k]=v
    checked=set()
    def prove(kind,key,value):
        k=(kind,*key);req(k not in checked and k in ev,"state oracle identity")
        v=ev[k];h=m.sha(m.enc(value));req(v["id"]==[path,*key] and v["sources"]==[["1.21.11/"+path,q["source"]["git_blob"]]] and v["status"]=="PASS" and v["actual_sha256"]==v["expected_sha256"]==h,"state oracle mismatch")
        checked.add(k);return v
    row("analysis_snapshot",scope_id=sid,attempt_id=aid,input_sha256=at["input_sha256"],analyzer_version="state-combination-syntax-v1",config_sha256=json.loads(at["environment_json"])["identity"]["config_sha256"])
    obj("state","STATE",path,"","",{"form":"VARIANTS" if variant else "MULTIPART"})
    row("state_definition",object_id="state",state_form="VARIANTS" if variant else "MULTIPART",raw_properties_json=c.canonical({k:v for k,v in doc.items() if k not in ("variants","multipart")}))
    models={};model_rows={}
    def mid(p):return "model:"+p
    def add_model(p):
        if p in models:return models[p]
        nodes,end,_=m.chain(p,lookup);req(nodes,"model source absent")
        pv=m.provider(nodes);els=dict(nodes)[pv]["elements"] if pv else []
        v=inp["proofs"][p];proof_used.add(p);h=m.sha(m.enc([pv,len(els),sum(len(e.get("faces",{})) for e in els),sum("uv" in f for e in els for f in e.get("faces",{}).values())]))
        req(v["id"]==p and v["kind"]=="MODEL_PROVIDER" and v["actual_sha256"]==v["expected_sha256"]==h and v["status"]==("PASS" if pv else "HOLD") and dict(v["sources"])=={"1.21.11/"+n:pins[n]["git_blob"] for n,_ in nodes},"provider oracle mismatch")
        for i in range(len(nodes)-1,-1,-1):
            mp,j=nodes[i];provider=m.provider(nodes[i:]);resolution="RESOLVED" if provider else end
            rec=dict(object_id=mid(mp),parent_raw=j.get("parent"),model_format="JAVA_BLOCK_JSON",elements_declared=int("elements" in j),declared_element_count=len(j["elements"]) if "elements" in j else None,raw_properties_json=c.canonical({k:v for k,v in j.items() if k not in ("parent","elements","textures")}),provider_id=mid(provider) if provider else None,resolution=resolution)
            if mp in model_rows:req(model_rows[mp]==rec,"inconsistent shared model")
            else:
                model_rows[mp]=rec
                obj(mid(mp),"MODEL",mp,"","",dict(role="STATE_REFERENCE_DECLARATION_ONLY"))
                row("model_definition",**rec)
                if "parent" in j:
                    target=m.resource(j["parent"],"models",".json")
                    resolved=target in pins
                    row("reference_edge",edge_id=mid(mp)+":parent",from_object_id=mid(mp),edge_kind="PARENT",declared_reference=j["parent"],declared_namespace=target.split("/")[1],target_release=sid if resolved else None,target_path=target if resolved else None,resolution="RESOLVED" if resolved else end,detail="PINNED_PARENT_REFERENCE")
        models[p]=pv;return pv
    option_map={}
    for ri,(cond,vs) in enumerate(dd):
        row("state_rule",state_id="state",rule_ordinal=ri,rule_form="VARIANT" if variant else "MULTIPART",condition_json=c.canonical(cond));stats["rules"]+=1
        opts=choices(vs);ws=weights(opts)
        stats["multi_option_rules"]+=int(len(opts)>1);stats["nonuniform_weight_rules"]+=int(len({v["weight"] for v in ws})>1)
        for oi,o in enumerate(opts):
            proof=prove("STATE_OPTION",(ri,oi),m.sha(m.enc(o)));target=m.resource(o["model"],"models",".json");pv=add_model(target)
            x,y,lock=o.get("x",0),o.get("y",0),o.get("uvlock",False)
            req(type(x)==type(y)==int and x in (0,90,180,270) and y in (0,90,180,270) and type(lock)==bool,"rotation")
            ptr=("/variants/"+cond.replace("~","~0").replace("/","~1")) if variant else f"/multipart/{ri}/apply"
            if isinstance(vs,list):ptr+="/"+str(oi)
            row("state_option",state_id="state",rule_ordinal=ri,option_ordinal=oi,model_raw=o["model"],model_id=mid(target),resolution="RESOLVED",x_rotation=x,y_rotation=y,uvlock=int(lock),weight=ws[oi]["weight"])
            row("reference_edge",edge_id=f"option:{ri}:{oi}",from_object_id="state",edge_kind="STATE_MODEL",declared_reference=o["model"],declared_namespace=target.split("/")[1],target_release=sid,target_path=target,resolution="RESOLVED",detail=c.canonical(dict(pointer=ptr,rule=ri,option=oi,target_pin=pins[target],provider=pv,provider_status=inp["proofs"][target]["status"],oracle=proof)))
            option_map[ri,oi]=(o,target,pv,ptr,ws[oi])
            stats["options"]+=1;stats["provider_hold_options"]+=int(pv is None);stats["weighted_options"]+=int(ws[oi]["weight"]!=1)
    for key,hits,assignment in cases(doc,stats):
        ks=c.canonical(key);num=sum(len(choices(dd[ri][1])) for ri in hits);proof=prove("STATE_SYNTAX",(ks,),[hits,num])
        cid="case:"+m.sha(m.enc(key));form="VARIANT_DECLARATION" if variant else "MULTIPART_SYNTHETIC"
        caseptr="/variants/"+dd[key][0].replace("~","~0").replace("/","~1") if variant else "/multipart"
        obj(cid,"ASSEMBLY",path,caseptr,":"+cid,dict(key=key,form=form,assignment=assignment,oracle=proof))
        mid_measure=snap+":"+cid
        val=dict(key=key,assignment=assignment,form=form,matched_rules=hits,option_count=num,empty_match=not hits,registry_verified=False)
        row("measurement",measurement_id=mid_measure,object_id=cid,metric="syntactic_state_case",method_version="state-combination-syntax-v1",input_sha256=q["source"]["sha256"],context_key=cid,unit="declaration",coordinate_system="NOT_APPLICABLE",evidence_class="CALCULATED",value_json=c.canonical(val),status="PASS",reason="P04_SYNTACTIC_CASE_HASH_MATCH_NOT_RUNTIME")
        out["measurement_evidence"].append(dict(measurement_id=mid_measure,evidence_id=eid,locator_detail=c.canonical(dict(path=path,key=key,oracle=proof))))
        stats["cases"]+=1;stats["empty_cases"]+=int(not hits);stats["multi_rule_cases"]+=int(len(hits)>1)
        for ri in hits:
            for oi in range(len(choices(dd[ri][1]))):
                o,target,pv,ptr,w=option_map[ri,oi];ap=prove("STATE_APPLICATION",(ks,ri,oi),target);oid=f"{cid}:{ri}:{oi}"
                obj(oid,"APPLICATION",path,ptr,":"+oid,dict(case_id=cid,oracle=ap))
                row("state_application",object_id=oid,state_id="state",rule_ordinal=ri,option_ordinal=oi,assignment_json=c.canonical(assignment),selection_context=cid,transform_json=c.canonical(dict(x=o.get("x",0),y=o.get("y",0),uvlock=o.get("uvlock",False),weight=w,model_path=target,provider=pv,scope="DECLARED_CANDIDATE_NOT_RUNTIME_SELECTION")),selection_status="UNRESOLVED")
                stats["applications"]+=1;stats["provider_hold_applications"]+=int(pv is None)
    req(checked==set(ev) and used==set(pins) and proof_used==set(inp["proofs"]),"coverage mismatch")
    stats["state_units"]=1;stats["variant_files"]=int(variant);stats["multipart_files"]=int(not variant);stats["unique_models_within_snapshot"]=len(models);stats["P04_hashes"]=len(checked);stats["fixture_checks"]=self_test()
    return out,stats
def insert_combinations(db,sid,aid,q,eid):
    data,_=build(db,sid,aid,q,eid)
    for t in ORDER:
        for v in data[t]:put(db,t,**v)
    audit_combinations(db,sid,aid,q,eid)
def audit_combinations(db,sid,aid,q,eid):
    data,stats=build(db,sid,aid,q,eid);snap=m.snapshot_id(aid,q)
    for t in ORDER:
        want=data[t];got=c.rows(db,"SELECT e.* FROM measurement_evidence e JOIN measurement m USING(measurement_id) WHERE m.snapshot_id=?",(snap,)) if t=="measurement_evidence" else c.rows(db,"SELECT * FROM "+t+" WHERE snapshot_id=?",(snap,))
        req(len(want)==len(got),"combination row count "+t)
        if want:
            keys=tuple(want[0]);req(all(set(v)==set(keys) for v in want),"row shape")
            def norm(v):return c.canonical({k:v[k] for k in keys})
            req(sorted(map(norm,want))==sorted(map(norm,got)),"combination data mismatch "+t)
        stats["rows_"+t]+=len(want)
    return stats
