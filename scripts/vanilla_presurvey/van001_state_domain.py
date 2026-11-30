"""P02 isolated declared state-option transforms. No registry selection or render approval."""
import json,math
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
import design_contract as c
from van001_preflight import put
import van001_model_domain as m
import van001_math_compare as mc
D=Path("project/research_scope/vanilla/VAN001")
ORDER=m.ORDER[:9]+("state_definition","state_rule","state_option","state_application")+m.ORDER[9:]
def req(v,s):c.require(v,s)
def defs(doc):
    req(("variants" in doc)!=("multipart" in doc),"state format")
    return list(doc["variants"].items()) if "variants" in doc else [(q.get("when",{}),q["apply"]) for q in doc["multipart"]]
def options(doc):
    for ri,(cond,v) in enumerate(defs(doc)):
        for oi,o in enumerate(v if isinstance(v,list) else [v]):yield ri,oi,cond,o
def state_inputs(q,src,index):
    doc=json.loads(m.read(q["source"]));out={}
    for ri,oi,cond,o in options(doc):
        path=m.resource(o["model"],"models",".json")
        req(path in src,"state model absent")
        if path not in out:
            root={"source":m.pin(src[path]),"typed_records":index.get(("MODEL",path),[])}
            req(len(root["typed_records"])==1,"model provider proof missing")
            root["model_inputs"]=m.model_inputs(root,src)
            out[path]=root
    return out
@lru_cache(None)
def references():
    ft={};st={};et={}
    for name,h in (("PREFLIGHT_P04_B1_OFFICIAL.tsv","9b853998fab6aa25d6e625ec7ff04878124ce4f2"),("PREFLIGHT_P04_B3_OFFICIAL.tsv","61d4140642b5d0a9b9dc001636646adadf25f8c0")):
        raw=(D/name).read_bytes()
        req(c.git_blob(raw)==h,"official table drift "+name)
        for line in raw.decode().splitlines():
            q=line.split("\t")
            if q[0]=="FACE" and "B1" in name:
                _,f,r,j,p,u=q;ft[f,int(r),int(j)]=(mc.parse(p),mc.parse(u))
            elif q[0]=="STATE" and "B1" in name:
                _,x,y,f,a,b=q;st[int(x),int(y),f]=tuple(mc.tr([mc.parse(v)[i:i+3] for i in range(0,9,3)]) for v in (a,b))
            elif q[0]=="ELEMENT" and "B3" in name:
                _,axis,angle,scale,origin,raw,point=q;vals=mc.parse(raw);et[axis,float(angle),scale=="true"]=mc.tr([vals[i:i+3] for i in range(0,9,3)])
    req(len(ft)==len(st)==96 and len(et)==30,"official fixture count")
    return ft,st,et
def around(matrix,v,origin):return [t+o for t,o in zip(mc.mv(matrix,[a-b for a,b in zip(v,origin)]),origin)]
def candidate(e,f,x,y,lock):
    fd=e["faces"][f];rect,uv=m.candidate_uv(e,f,fd);a=mc.state_matrix(x,y)
    tr,_=m.matrix_and_bbox(e);p=[around(a,around(tr["matrix"],v,tr["origin"]),[8,8,8]) for v in mc.corners(f,e["from"],e["to"])]
    if lock:
        uv=[[t+.5 for t in mc.mv(mc.locked_matrix(a,f),[u-.5,v-.5,0])[:2]] for u,v in uv]
    return rect,uv,p
def reference(e,f,x,y,lock):
    ft,st,et=references();fd=e["faces"][f];lo,hi=e["from"],e["to"];r=fd.get("rotation",0)
    base=[ft[f,r,j] for j in range(4)]
    points=[[lo[i] if t==(2,3,5)[i] else hi[i] for i,t in enumerate(p)] for p,u in base]
    def proj(v):
        a,b,c=v
        return {"down":(a,16-c),"up":(a,c),"north":(16-a,16-b),"south":(a,16-b),"west":(c,16-b),"east":(16-c,16-b)}[f]
    xy=list(map(proj,points));rect=fd.get("uv",[min(v[0] for v in xy),min(v[1] for v in xy),max(v[0] for v in xy),max(v[1] for v in xy)])
    mini=[min(u[i] for _,u in base) for i in range(2)]
    a,b=st[x,y,f];rot=e.get("rotation");uv=[];pos=[]
    for p,u in zip(points,[u for _,u in base]):
        if rot:p=around(et[rot["axis"],float(rot["angle"]),rot.get("rescale",False)],p,rot["origin"])
        pos.append(around(a,p,[8,8,8]))
        v=[(rect[0] if u[0]==mini[0] else rect[2])/16-.5,(rect[1] if u[1]==mini[1] else rect[3])/16-.5,0]
        if lock:v=mc.mv(b,v)
        uv.append([v[0]+.5,v[1]+.5])
    return list(rect),uv,pos
def err(a,b):return max(abs(x-y) for p,q in zip(a,b,strict=True) for x,y in zip(p,q,strict=True))
def build(db,sid,aid,q,eid):
    path=q["source"]["path"];doc=json.loads(m.read(q["source"]));raw_options=list(options(doc));pins=q["state_model_inputs"]
    ev={}
    for row in q["typed_records"]:
        k=row["kind"];i=row["id"]
        if k in ("STATE_OPTION","MESH_UV_CULLFACE","POSITION_DIRECTION","UNSUPPORTED_OPTION"):
            key=(k,*i[1:]);req(key not in ev,"duplicate oracle key");ev[key]=row
    expected_options=set();expected_faces=set();expected_unsupported=set();used=set();all_data=[];stats=Counter()
    for ri,oi,cond,o in raw_options:
        key=(ri,oi);expected_options.add(("STATE_OPTION",*key));proof=ev["STATE_OPTION",*key]
        digest=m.sha(m.enc(m.sha(m.enc(o))))
        req(proof["id"]==[path,ri,oi] and proof["status"]=="PASS" and proof["actual_sha256"]==proof["expected_sha256"]==digest and proof["sources"]==[["1.21.11/"+path,q["source"]["git_blob"]]],"option oracle mismatch")
        model=m.resource(o["model"],"models",".json");used.add(model);root=pins[model]
        rq={**root,"unit":{**q["unit"],"unit_id":q["unit"]["unit_id"]+f":option:{ri}:{oi}"}}
        data=m.build(db,sid,aid,rq,eid);snap=m.snapshot_id(aid,rq)
        # Each declared option has an isolated snapshot; not a selected runtime application.
        data["analysis_snapshot"][0]["analyzer_version"]="state-option-transform-probe-v1"
        x,y,lock=o.get("x",0),o.get("y",0),o.get("uvlock",False);w=o.get("weight",1)
        req(type(x)==type(y)==int and x in (0,90,180,270) and y in (0,90,180,270) and type(lock)==bool and type(w)==int and w>0,"option transform")
        stats["options"]+=1;stats["rotated_options"]+=int(bool(x or y));stats["uvlock_options"]+=int(lock)
        def add(table,**kw):data[table].append(dict(snapshot_id=snap,**kw))
        def obj(oid,kind,ptr,context):
            add("research_object",object_id=oid,object_kind=kind,object_key=path+"#"+ptr+context,asset_release=sid,asset_path=path,json_pointer=ptr)
            add("object_evidence",object_id=oid,evidence_id=eid,evidence_class="CALCULATED",locator_detail=c.canonical(dict(path=path,git_blob=q["source"]["git_blob"],sha256=q["source"]["sha256"],pointer=ptr,context=context,kind="PINNED_STATE_OPTION",oracle=proof)))
        variant="variants" in doc
        ptr=("/variants/"+cond.replace("~","~0").replace("/","~1")) if variant else f"/multipart/{ri}/apply"
        val=defs(doc)[ri][1]
        if isinstance(val,list):ptr+="/"+str(oi)
        obj("state","STATE","","")
        obj("state-option","APPLICATION",ptr,":declared-option")
        add("state_definition",object_id="state",state_form="VARIANTS" if variant else "MULTIPART",raw_properties_json=c.canonical({k:v for k,v in doc.items() if k not in ("variants","multipart")}))
        add("state_rule",state_id="state",rule_ordinal=ri,rule_form="VARIANT" if variant else "MULTIPART",condition_json=c.canonical(cond))
        add("state_option",state_id="state",rule_ordinal=ri,option_ordinal=oi,model_raw=o["model"],model_id="model",resolution="RESOLVED",x_rotation=x,y_rotation=y,uvlock=int(lock),weight=w)
        add("state_application",object_id="state-option",state_id="state",rule_ordinal=ri,option_ordinal=oi,assignment_json="null",selection_context="DECLARED_OPTION_PROBE_NOT_RUNTIME_SELECTION",transform_json=c.canonical(dict(x=x,y=y,uvlock=lock,weight=w,matrix=mc.state_matrix(x,y),origin=[8,8,8])),selection_status="UNRESOLVED")
        modelrow=next(v for v in data["model_definition"] if v["object_id"]=="model")
        pv=modelrow["provider_id"]
        if pv is None:
            k=("UNSUPPORTED_OPTION",ri,oi);expected_unsupported.add(k)
            req(ev[k]["status"]=="HOLD" and not data["face_binding"],"unsupported option lost")
            stats["provider_hold"]+=1
        else:
            stats["provider_resolved"]+=1
        objects={v["object_id"]:v for v in data["research_object"]};elements={v["object_id"]:v for v in data["model_element"]}
        faces={v["object_id"]:v for v in data["model_face"]};instances={v["object_id"]:v for v in data["geometry_instance"]}
        by_instance={k:[] for k in instances};source_cache={}
        for b in data["face_binding"]:
            inst=instances[b["instance_id"]];e_row=elements[b["element_id"]];f=faces[b["face_id"]]["direction"];i=e_row["ordinal"];p=objects[b["element_id"]]["asset_path"]
            if p not in source_cache:source_cache[p]=json.loads(m.read(root["model_inputs"][p]))
            e=source_cache[p]["elements"][i];rect,uv,pos=candidate(e,f,x,y,lock);rr,eu,ep=reference(e,f,x,y,lock)
            error=max(err(uv,eu),err(pos,ep)/16)
            req(rect==rr and error<=1e-6,"state candidate vs official fixture mismatch")
            k=("MESH_UV_CULLFACE",ri,oi,i,f);vkey=("POSITION_DIRECTION",ri,oi,i,f);expected_faces.update((k,vkey))
            mesh,vertex=ev[k],ev[vkey]
            source_pins={"1.21.11/"+path:q["source"]["git_blob"]}
            source_pins.update(dict(root["typed_records"][0]["sources"]))
            for oracle in (mesh,vertex):
                req(oracle["id"][0]=="1.21.11/"+path and dict(oracle["sources"])==source_pins and oracle["status"] in ("PASS","HOLD"),"face evidence identity")
            b.update(context_key="STATE_DECLARED_OPTION",transformed_uv_json=c.canonical(uv),transform_method="STATE_XY_FACE_UVLOCK_TOP_LEFT_NORMALIZED",uv_status="HOLD" if b["resolution"]!="RESOLVED" or "HOLD" in (mesh["status"],vertex["status"]) else "PARTIAL")
            # Preserve the original P04 decision and hashes; new numeric candidates are tolerance checked, not hash-identical to Blender.
            by_instance[inst["object_id"]].append(dict(face=f,position=pos,reference_position=ep,reference_uv=eu,error=error,mesh_oracle=mesh,vertex_oracle=vertex))
            stats["faces"]+=1;stats["face_"+b["uv_status"]]+=1;stats["mesh_"+mesh["status"]]+=1
            if lock and (x or y):
                _,unlocked,_=candidate(e,f,x,y,False)
                stats["lock_changes_faces"]+=int(err(uv,unlocked)>1e-6)
        for inst in instances.values():
            e_row=elements[inst["element_id"]];p=objects[inst["element_id"]]["asset_path"]
            if p not in source_cache:source_cache[p]=json.loads(m.read(root["model_inputs"][p]))
            e=source_cache[p]["elements"][e_row["ordinal"]];tr,_=m.matrix_and_bbox(e);a=mc.state_matrix(x,y)
            points=[around(a,around(tr["matrix"],v,tr["origin"]),[8,8,8]) for v in product(*zip(e["from"],e["to"]))]
            tr.update(state_rotation=[x,y],state_matrix=a,state_origin=[8,8,8],uvlock=lock,faces=by_instance[inst["object_id"]])
            inst.update(assembly_id="state-option",assembly_kind="APPLICATION",transform_json=c.canonical(tr),bbox_json=c.canonical([list(map(min,zip(*points))),list(map(max,zip(*points)))]))
        all_data.append(data)
    req(used==set(pins),"extra model input")
    req(set(ev)==expected_options|expected_faces|expected_unsupported,"state option/face denominator mismatch")
    return all_data,stats
def insert_state(db,sid,aid,q,eid):
    data,_=build(db,sid,aid,q,eid)
    for group in data:
        for table in ORDER:
            for row in group[table]:put(db,table,**row)
    audit_state(db,sid,aid,q,eid)
def audit_state(db,sid,aid,q,eid):
    data,stats=build(db,sid,aid,q,eid)
    for group in data:
        snap=group["analysis_snapshot"][0]["snapshot_id"]
        for table in ORDER:
            want=group[table];got=c.rows(db,"SELECT * FROM "+table+" WHERE snapshot_id=?",(snap,))
            req(len(got)==len(want),"state domain count "+table)
            if want:
                keys=tuple(want[0])
                for row in want:
                    if table=="model_element":
                        for k in ("from_x","from_y","from_z","to_x","to_y","to_z"):row[k]=float(row[k])
                def norm(row):return c.canonical({k:row[k] for k in keys})
                req(sorted(map(norm,got))==sorted(map(norm,want)),"state domain mismatch "+table)
            stats["rows_"+table]+=len(want)
    stats["state_units"]+=1
    return stats
