"""P02: locked queue registration and bounded real typed writer trial, NOT 11-B execution."""
import argparse,hashlib,json,os,platform,sqlite3,subprocess,tempfile,time
from collections import Counter,defaultdict
from contextlib import closing
from pathlib import Path
from mcfr import research_db as dbapi
import design_contract as c
from van001_preflight import put,reader,reject,NOW,p01,schema_rows
from van001_p04_writer import evidence
from van001_model_domain import insert_model,audit_model,snapshot_id,model_inputs,ORDER
from van001_state_domain import insert_state,audit_state,state_inputs,ORDER as STATE_ORDER
from van001_texture_domain import insert_texture,audit_texture,inputs as texture_inputs,ORDER as TEXTURE_ORDER
from van001_state_combinations import insert_combinations,audit_combinations,inputs as combination_inputs,ORDER as COMBINATION_ORDER
from van001_render_domain import insert_render,audit_render,inputs as render_inputs,case_row
from van001_semantic_domain import insert_semantic,audit_semantic,inputs as semantic_inputs,ORDER as SEMANTIC_ORDER,TERMS
from van001_integrated_audit import audit as audit_integrated
from van001_scope import main as scope_census
from van001_dispatch_audit import main as audit_dispatch
D=Path("project/research_scope/vanilla/VAN001")
DBD=Path("project/design/research_db/DBD001")
SID="van001-queue-writer-preflight-v1"; MAX=16
PROBES=("SOURCE-0001","MODEL-0001","TEXTURE-0001","STATE-0001")
GEOMETRY_PROBES=("MODEL-0010",)
PROFILES={"baseline":PROBES,"geometry":GEOMETRY_PROBES,"state":("STATE-0001",),"texture":("TEXTURE-0001","TEXTURE-0009","TEXTURE-0013"),"combinations":("STATE-0001","STATE-0007","STATE-0014"),"render":("RENDER-0083",),"semantic":("SEMANTIC-0001","SEMANTIC-0010"),"integrated":("MODEL-0001","TEXTURE-0001","STATE-0001","SEMANTIC-0001")}
LANES=("SOURCE","MODEL","TEXTURE","STATE","RENDER","SEMANTIC")
def enc(q):return c.canonical(q).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(p):return c.git_blob(p.read_bytes())
def req(v,m):c.require(v,m)
def load(p):return json.loads(p.read_bytes())
def rows(p):return list(map(json.loads,p.read_bytes().splitlines()))
def checked_rows(p,meta):
    raw=p.read_bytes()
    req(sha(raw)==meta["sha256"],"locked ledger "+str(p))
    rr=list(map(json.loads,raw.splitlines()))
    req(len(rr)==meta["rows"],"locked ledger row count "+str(p))
    return rr
def register_queue_positions(source,slots,queue,models,plan):
    """Derive ordered unit identities from the locked ledgers without opening SQLite."""
    src={q["path"]:q for q in source}
    ids={"SOURCE":[q["path"] for q in source],"MODEL":[q["path"] for q in models],"TEXTURE":sorted(p for p,q in src.items() if q["kind"] in ("png_block","mcmeta_block")),"STATE":sorted(p for p,q in src.items() if q["kind"]=="blockstate" and q["disposition"]=="CORE"),"RENDER":[q["case_id"] for q in slots],"SEMANTIC":[q["path"] for q in models]}
    req({k:len(v) for k,v in ids.items()}=={"SOURCE":10308,"MODEL":2390,"TEXTURE":1210,"STATE":1168,"RENDER":15284,"SEMANTIC":2390},"lane denominator")
    render={q["case_id"]:q["path"] for q in slots}
    units={};batches={}
    for ordinal,b in enumerate(queue):
        lane=b["lane"];names=ids[lane][b["start"]:b["start"]+b["count"]]
        req(len(names)==b["count"] and sha(enc(names))==b["unit_ids_sha256"],"batch membership")
        batch=b["batch_id"];req(batch not in batches,"duplicate batch");batches[batch]=dict(**b,ordinal=ordinal,units=[])
        for i,name in enumerate(names):
            uid=f"{batch}:{i:04d}"
            q=dict(unit_id=uid,lane=lane,batch=batch,ordinal=i,global_ordinal=b["start"]+i,key=name,source_path=render[name] if lane=="RENDER" else name)
            req((lane,name) not in units,"duplicate lane unit");units[lane,name]=q;batches[batch]["units"].append(q)
    req(len(units)==32750 and len(batches)==275,"queue total")
    req(list(batches)==[b["batch_id"] for b in queue] and Counter(b["lane"] for b in queue)==plan["batches"]["lanes"],"queue order")
    return src,batches,units

def prepare(root,inputs,probes=PROBES):
    req(probes in PROFILES.values(),"unknown isolated probe profile")
    root.mkdir(parents=True,exist_ok=True)
    plan=load(D/"EXECUTION_PLAN_V1.json");lock=load(D/"SCOPE_LOCK_V1.json")
    req(blob(D/"PREFLIGHT_P04_DISPATCH_CLOSURE.json")=="a5c4cbb1d41402cb79e417df167d546c1207950d","closure drift")
    closure=load(D/"PREFLIGHT_P04_DISPATCH_CLOSURE.json")
    req(closure["status"]=="PASS" and closure["research_11B"]=="BLOCKED","preflight gate")
    p01(root/"plan");scope_census(root/"scope")
    summary=plan["census"]["summary"]
    source=checked_rows(root/"scope/source_scope.jsonl",summary["locked_ledgers"]["source"])
    slots=checked_rows(root/"scope/render_slots.jsonl",summary["locked_ledgers"]["render"])
    queue=checked_rows(root/"plan/batch_queue.jsonl",summary["ledgers"]["batch_queue"])
    models=checked_rows(root/"plan/model_candidates.jsonl",summary["ledgers"]["model_candidates"])
    src,batches,units=register_queue_positions(source,slots,queue,models,plan)
    # Re-audit the exact completed P04 artifact set. No aggregate PASS reused.
    audit_dispatch(inputs,root/"dispatch_audit.json")
    audit=load(root/"dispatch_audit.json");req(audit==closure["audit"],"prior audit drift")
    uv=inputs/"uv";us=load(uv/"uv_dispatch_summary.json");raw=(uv/"uv_dispatch.jsonl").read_bytes()
    req(us==closure["uv"] and sha(raw)==us["ledger_sha256"],"UV evidence drift")
    cfgs={};index=defaultdict(list);all_ids=set();counts=Counter()
    files=[("census","census_dispatch","census_dispatch_summary",None),("vertex","vertex_dispatch","vertex_dispatch_summary",None),("shader","shader_draw_dispatch","shader_dispatch_summary","draws"),("shader","shader_sample_dispatch","shader_dispatch_summary","samples"),("uv","uv_dispatch","uv_dispatch_summary",None)]
    for folder,name,summary_name,sub in files:
        sm=load(inputs/folder/(summary_name+".json"));cfg=sm["config"];ch=sha(enc(cfg));cfgs[ch]=cfg
        m=sm[sub] if sub else sm;rr=rows(inputs/folder/(name+".jsonl"))
        req(len(rr)==m["rows"] and sha((inputs/folder/(name+".jsonl")).read_bytes())==m["ledger_sha256"],"typed ledger")
        for q in rr:
            k=q["kind"];ident=q["id"];unique=(k,c.canonical(ident))
            req(unique not in all_ids and q["config_sha256"]==ch and q["status"] in ("PASS","HOLD","FAIL"),"typed identity")
            all_ids.add(unique);counts[k]+=1
            for p,h in q["sources"]:req(p.startswith("1.21.11/") and src[p.removeprefix("1.21.11/")]["git_blob"]==h,"typed source")
            if k=="MODEL_PROVIDER":lane,path="MODEL",ident
            elif k in ("PNG_DECODE","PNG_FRAME_CENSUS"):lane,path="TEXTURE",ident
            elif k=="SHADER_DRAW":lane,path="TEXTURE",ident[0].removeprefix("1.21.11/")
            elif k=="UNSUPPORTED_RENDER_SLOT":lane,path="RENDER",ident
            elif k in ("STATE_OPTION","STATE_SYNTAX","STATE_APPLICATION","POSITION_DIRECTION","MESH_UV_CULLFACE","SHADER_UV_SAMPLE","UNSUPPORTED_OPTION","UNSUPPORTED_TEXEL_SAMPLE"):lane,path="STATE",ident[0].removeprefix("1.21.11/")
            else:raise ValueError("unmapped "+k)
            req((lane,path) in units,"unmapped unit "+str((lane,path)))
            owner=units[lane,path]
            req(any(p=="1.21.11/"+owner["source_path"] for p,h in q["sources"]),"evidence not owned by exact unit")
            index[lane,path].append(q)
    req(len(all_ids)==197067,"typed population")
    # Every actual typed record belongs to exactly one fixed queue unit.
    req(sum(map(len,index.values()))==len(all_ids),"typed assignment")
    code=[Path(__file__),Path("scripts/vanilla_presurvey/van001_model_domain.py"),Path("scripts/vanilla_presurvey/van001_state_domain.py"),Path("scripts/vanilla_presurvey/van001_texture_domain.py"),Path("scripts/vanilla_presurvey/van001_state_combinations.py"),Path("scripts/vanilla_presurvey/van001_render_domain.py"),Path("scripts/vanilla_presurvey/van001_semantic_domain.py"),Path("scripts/vanilla_presurvey/van001_integrated_audit.py"),Path("scripts/vanilla_presurvey/van001_render_generate.py"),Path(".github/workflows/van001-p02-render-writer.yml"),D/"PREFLIGHT_P04_D1_ANIMATION.jsonl",D/"PREFLIGHT_P04_B1_OFFICIAL.tsv",D/"PREFLIGHT_P04_B3_OFFICIAL.tsv",Path("scripts/vanilla_presurvey/van001_texture_slots.py"),Path("scripts/vanilla_presurvey/van001_texture_trace.py"),Path("scripts/vanilla_presurvey/van001_texture_trace_audit.py"),Path("scripts/vanilla_presurvey/van001_math_compare.py"),Path("scripts/vanilla_presurvey/van001_preflight.py"),Path("scripts/vanilla_presurvey/van001_p04_writer.py"),Path("scripts/vanilla_presurvey/van001_dispatch_audit.py"),Path("scripts/vanilla_presurvey/van001_state_mesh_pin.py"),DBD/"schema_proposal.sql",DBD/"design_contract.py",Path("src/mcfr/research_db.py"),Path(".github/workflows/van001-p02-queue-writer.yml")]+sorted(Path("src/mcfr").glob("research_schema*.sql"))
    identity=dict(scope=blob(D/"SCOPE_LOCK_V1.json"),plan=blob(D/"EXECUTION_PLAN_V1.json"),closure=blob(D/"PREFLIGHT_P04_DISPATCH_CLOSURE.json"),queue_sha256=summary["ledgers"]["batch_queue"]["sha256"],code={p.resolve().relative_to(Path.cwd().resolve()).as_posix():sha(p.read_bytes()) for p in code},python=platform.python_version(),sqlite=sqlite3.sqlite_version,pillow=__import__("PIL").__version__,pypng=__import__("png").__version__,config_sha256=sha(enc(cfgs)),typed_ledger_hashes={**{k:v["ledger_sha256"] for k,v in audit["ledgers"].items()},"uv_dispatch":us["ledger_sha256"]},probe_batches=list(probes),max_checkpoint=MAX,max_batches=4,stop_minutes=35,approval="PREFLIGHT_ONLY")
    return src,batches,units,index,cfgs,identity,counts
def payload(unit,src,index,cfgs,profile="baseline",render=None):
    path=unit["source_path"];s=src[path];p=Path("1.21.11")/path
    raw=p.read_bytes();req(not p.is_symlink() and len(raw)==s["bytes"] and c.git_blob(raw)==s["git_blob"] and sha(raw)==s["sha256"],"source drift")
    lane,key=unit["lane"],unit["key"];rr=index.get((lane,key),[])
    # This result is specifically a source-integrity / P04 evidence ingestion check, not full lane research.
    if lane=="SOURCE":status,reason="PASS","SOURCE_INTEGRITY_ONLY"
    elif not rr:status,reason="HOLD","NO_INDEPENDENT_P04_RECORD"
    elif any(q["status"]=="FAIL" for q in rr):status,reason="FAIL","INDEPENDENT_FAIL"
    elif any(q["status"]=="HOLD" for q in rr):status,reason="HOLD","INDEPENDENT_HOLD_PRESERVED"
    else:status,reason="PASS","BOUNDED_TYPED_EVIDENCE_ONLY"
    result=dict(unit=unit,source=dict(path=path,git_blob=s["git_blob"],sha256=s["sha256"],bytes=s["bytes"]),status=status,reason=reason,typed_records=rr,config_ids=sorted({q["config_sha256"] for q in rr}),check_counts=dict(Counter(q["status"] for q in rr)))
    if lane=="MODEL":result["model_inputs"]=model_inputs(result,src)
    if lane=="STATE" and profile in ("state","integrated"):result["state_model_inputs"]=state_inputs(result,src,index)
    if lane=="TEXTURE" and profile in ("texture","integrated"):result["texture_inputs"]=texture_inputs(result,src,index)
    if lane=="STATE" and profile in ("combinations","integrated"):result["combination_inputs"]=combination_inputs(result,src,index)
    if lane=="RENDER" and profile=="render":result["render_inputs"]=render[unit["key"]]
    if lane=="SEMANTIC" and profile in ("semantic","integrated"):result["semantic_inputs"]=semantic_inputs(result,src,index)
    return result
def schema_kind(k):
    if k.startswith("model_"):return "model"
    if k.startswith("png_"):return "texture"
    if k.startswith("mcmeta_"):return "texture_sidecar"
    if k in ("blockstate","item_definition"):return k
    return None
def resource_id(path,k):
    _,ns,folder,rest=path.split("/",3)
    return ns+":"+rest.removesuffix(".json" if k in ("model","blockstate","item_definition") else ".png.mcmeta" if k=="texture_sidecar" else ".png")
def initialize(root,src,batches,units,cfgs,identity,render=None):
    req(not root.exists(),"existing fixture");root.mkdir(parents=True)
    dbapi.initialize(root/"fixture.sqlite")
    with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db:
        baseline=schema_rows(db);old_id=dbapi.db_identity(db)
        c.apply_proposal(db,(DBD/"schema_proposal.sql").read_text())
        after=schema_rows(db);req(all(x in after for x in baseline) and dbapi.db_identity(db)==old_id,"v4 compatibility")
        amap=load(DBD/"area_map.json");names={x["name"] for x in after}
        req(len(amap["areas"])==14 and all(set(x["entities"])<=names for x in amap["areas"]),"area map")
        with dbapi.write_transaction(db):
            plan=evidence(db,root,enc(identity));draft=evidence(db,root,enc({"draft":True}))
            inventory=evidence(db,root,enc(list(src.values())))
            oracle=evidence(db,root,enc(cfgs))
            assets=[]
            for p,q in src.items():
                k=schema_kind(q["kind"])
                if k:assets.append(dict(source_path=p,kind=k,resource_id=resource_id(p,k),hash_algorithm="GIT_BLOB_SHA1",digest=q["git_blob"],byte_count=q["bytes"]))
            rel=load(D/"SCOPE_LOCK_V1.json")["source"]["official_client_sha256"]
            req(dbapi.register_release(db,dict(release_key=SID,profile="vanilla",target_id="minecraft",version="1.21.11",minecraft_version="1.21.11",loader="vanilla",pin_algorithm="SHA256",pin_digest=rel,source="isolated queue preflight"),assets)==len(assets),"asset register")
            dbapi.create_run(db,SID,SID,"REVALIDATE",None)
            put(db,"research_scope",scope_id=SID,run_id=SID,revision=1,manifest_evidence_id=draft,plan_evidence_id=plan,manifest_sha256=sha(enc({"draft":True})),plan_sha256=sha(enc(identity)),lifecycle="DRAFT")
            ords={}
            for i,(p,q) in enumerate(src.items()):
                ords[p]=i;fields=dict(scope_id=SID,source_ordinal=i,included=int(q["disposition"]=="CORE"),reason=q["reason"])
                if schema_kind(q["kind"]):fields.update(asset_release=SID,asset_path=p)
                else:
                    put(db,"unregistered_source",release_key=SID,source_path=p,format=q["kind"],content_sha256=q["sha256"],byte_count=q["bytes"],support_state="UNREVIEWED",evidence_id=inventory)
                    fields.update(unregistered_release=SID,unregistered_path=p)
                put(db,"scope_source",**fields)
            for batch,b in batches.items():
                cfg=dict(batch={k:v for k,v in b.items() if k!="units"},approval="PREFLIGHT_ONLY",checkpoint_max=MAX,oracle_config_evidence=oracle)
                ih=sha(enc([identity,cfg]))
                put(db,"research_task",scope_id=SID,task_id=batch,task_kind=b["lane"],ordinal=b["ordinal"],input_sha256=ih,tool_version="queue-writer-preflight-v1",config_json=c.canonical(cfg))
                for q in b["units"]:
                    uid=q["unit_id"]
                    put(db,"scope_unit",scope_id=SID,unit_id=uid,unit_kind=q["lane"],unit_key=q["key"],source_ordinal=ords[q["source_path"]],required=1,definition_json=c.canonical(q))
                    put(db,"validation_requirement",scope_id=SID,requirement_id=uid,unit_id=uid,task_id=batch,check_kind="BOUNDED_QUEUE_INGEST",mandatory=1,expected_json=c.canonical({"unit":q,"source_blob":src[q["source_path"]]["git_blob"],"approval":"PREFLIGHT_ONLY"}),reference_evidence_id=oracle)
            if render is not None:
                for key,v in render.items():put(db,"render_case",**case_row(SID,units["RENDER",key],v["slot"],load(D/"EXECUTION_PLAN_V1.json")))
            raw=enc({"scope_fingerprint":c.scope_fingerprint(db,SID)});mid=evidence(db,root,raw)
            db.execute("UPDATE research_scope SET manifest_evidence_id=?,manifest_sha256=?,lifecycle='LOCKED',locked_at=?,approved_by=? WHERE scope_id=?",(mid,sha(raw),NOW,"isolated-preflight-not-11B",SID))
        req(db.execute("SELECT count(*) FROM scope_unit").fetchone()[0]==32750 and db.execute("SELECT count(*) FROM research_task").fetchone()[0]==275,"locked scope counts")
        return dict(v4_compatible=True,area_map=14,tables=sum(x["type"]=="table" for x in after),assets=len(assets),unregistered=len(src)-len(assets))
def next_batch(db,batches):
    # Isolated probes never advance the ordered research queue.
    done={x["task_id"] for x in c.rows(db,"SELECT task_id FROM research_attempt WHERE scope_id=? AND lifecycle='FINISHED' AND attempt_id='queue:'||task_id",(SID,))}
    return next((b for b in batches if b not in done),None)
def start(db,batches,batch,identity,*,probe=False):
    req(batch in batches,"unknown batch")
    req(tuple(identity["probe_batches"]) in PROFILES.values(),"unknown isolated probe profile")
    req(probe and batch in identity["probe_batches"] or (not probe and batch==next_batch(db,batches)),"dependency/order barrier")
    req(identity["approval"]=="PREFLIGHT_ONLY","operation forbidden")
    # Probe mode intentionally does NOT mark the real research queue completed.
    aid="probe:"+batch if probe else "queue:"+batch
    req(probe,"real research disabled until all gates pass")
    with dbapi.write_transaction(db):
        task=c.one(db,"SELECT * FROM research_task WHERE scope_id=? AND task_id=?",(SID,batch))
        put(db,"research_attempt",scope_id=SID,task_id=batch,attempt_id=aid,attempt_no=1,input_sha256=task["input_sha256"],lifecycle="RUNNING",started_at=NOW,environment_json=c.canonical({"identity":identity,"mode":"ISOLATED_PROBE"}))
    return aid
def read_pos(db,root,aid,want):
    read=reader(root);pos=c.validate_checkpoint(db,SID,aid,read)
    start=0
    for cp in c.rows(db,"SELECT * FROM task_checkpoint WHERE scope_id=? AND attempt_id=? ORDER BY batch_no",(SID,aid)):
        end=cp["next_position"];req(0<end-start<=MAX and end<=len(want),"checkpoint cap")
        ev=c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(cp["result_evidence_id"],))
        req(read(ev)==enc(want[start:end]),"checkpoint payload")
        for q in want[start:end]:
            uid=q["unit"]["unit_id"];actual=c.one(db,"SELECT * FROM validation_result WHERE scope_id=? AND result_id=?",(SID,uid))
            req(actual["attempt_id"]==aid and actual["requirement_id"]==uid and actual["status"]==q["status"] and actual["actual_json"]==c.canonical(q) and actual["evidence_id"]==ev["evidence_id"],"result payload")
            if q["unit"]["lane"]=="MODEL":audit_model(db,SID,aid,q,ev["evidence_id"])
            if "state_model_inputs" in q:audit_state(db,SID,aid,q,ev["evidence_id"])
            if "texture_inputs" in q:audit_texture(db,SID,aid,q,ev["evidence_id"])
            if "combination_inputs" in q:audit_combinations(db,SID,aid,q,ev["evidence_id"])
            if "render_inputs" in q:audit_render(db,root,SID,aid,q,ev["evidence_id"])
            if "semantic_inputs" in q:audit_semantic(db,root,SID,aid,q,ev["evidence_id"])
        start=end
    req(pos==start and db.execute("SELECT count(*) FROM validation_result WHERE scope_id=? AND attempt_id=?",(SID,aid)).fetchone()[0]==pos,"cursor")
    return pos
def write(db,root,aid,want,start,end,provided,inject=False):
    req(0<=start<end<=len(want) and end-start<=MAX,"checkpoint size")
    req(provided==want[start:end],"input/evidence collision")
    with dbapi.write_transaction(db):
        pos=read_pos(db,root,aid,want)
        if end<=pos:
            previous=0;matched=False
            for cp in c.rows(db,"SELECT next_position FROM task_checkpoint WHERE scope_id=? AND attempt_id=? ORDER BY batch_no",(SID,aid)):
                if (previous,cp["next_position"])==(start,end):matched=True
                previous=cp["next_position"]
            req(matched,"retry not exact committed interval")
            return False
        req(start==pos,"gap/overlap")
        eid=evidence(db,root,enc(provided))
        for q in provided:
            uid=q["unit"]["unit_id"]
            put(db,"validation_result",scope_id=SID,result_id=uid,requirement_id=uid,attempt_id=aid,status=q["status"],actual_json=c.canonical(q),evidence_id=eid,independent_reference=int(q["unit"]["lane"]=="SOURCE" or bool(q["typed_records"])),reason=q["reason"])
            if q["unit"]["lane"]=="MODEL":insert_model(db,SID,aid,q,eid)
            if "state_model_inputs" in q:insert_state(db,SID,aid,q,eid)
            if "texture_inputs" in q:insert_texture(db,SID,aid,q,eid)
            if "combination_inputs" in q:insert_combinations(db,SID,aid,q,eid)
            if "render_inputs" in q:insert_render(db,root,SID,aid,q,eid)
            if "semantic_inputs" in q:insert_semantic(db,root,SID,aid,q,eid)
        if inject:raise ValueError("injected rollback")
        req(c.append_checkpoint(db,SID,aid,end,eid,reader(root),committed_at=NOW),"append")
    return True
def main(out,inputs,profile="baseline"):
    started=time.monotonic()
    probes=PROFILES[profile]
    req(not out.exists(),"output exists");out.mkdir(parents=True)
    src,batches,units,index,cfgs,identity,typed=prepare(out/"census",inputs,probes)
    expected_units=sum(len(batches[b]["units"]) for b in probes)
    expected_checkpoints=sum((len(batches[b]["units"])+MAX-1)//MAX for b in probes)
    render=None
    if profile=="render":
        plan=load(D/"EXECUTION_PLAN_V1.json")["census"]["summary"]
        slots={v["case_id"]:v for v in checked_rows(out/"census/scope/render_slots.jsonl",plan["locked_ledgers"]["render"])}
        geom={v["case_id"]:v for v in checked_rows(out/"census/plan/render_candidates.jsonl",plan["ledgers"]["render_candidates"])}
        manifest=load(inputs/"render/manifest.json");selected={v["key"] for batch in probes for v in batches[batch]["units"]}
        req(len(manifest)==2 and set(manifest)<=selected and len(selected)==128,"render probe coverage")
        render={k:render_inputs(slots[k],geom[k],manifest,src) for k in sorted(selected)}
        identity["render_manifest_sha256"]=sha(enc(manifest))
    root=out/"store";schema=initialize(root,src,batches,units,cfgs,identity,render)
    if profile=="render":
        import shutil
        shutil.copytree(inputs/"render",root/"incoming_render")
    summaries={};controls=Counter();used=0
    with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db:
        req(reject(lambda:start(db,batches,"MODEL-0001",identity,probe=False)),"dependency barrier");controls["dependency_barrier"]+=1
        req(reject(lambda:start(db,batches,"SOURCE-0001",identity,probe=False)),"operation barrier");controls["operation_barrier"]+=1
        for batch in probes:
            req(used<4 and time.monotonic()-started<35*60,"job budget")
            used+=1;aid=start(db,batches,batch,identity,probe=True);want=[payload(q,src,index,cfgs,profile,render) for q in batches[batch]["units"]]
            first=min(MAX,len(want))
            req(write(db,root,aid,want,0,first,want[:first]),"first commit")
            before=c.logical_db_digest(db)
            end=min(first+MAX,len(want))
            req(reject(lambda:write(db,root,aid,want,first,end,want[first:end],True)) and c.logical_db_digest(db)==before,"rollback");controls["rollback"]+=1
            req(not write(db,root,aid,want,0,first,want[:first]) and c.logical_db_digest(db)==before,"retry");controls["idempotent"]+=1
            # A suffix of a committed chunk is not the same checkpoint replay.
            req(reject(lambda:write(db,root,aid,want,1,first,want[1:first])) and c.logical_db_digest(db)==before,"partial replay accepted");controls["partial_replay_rejected"]+=1
            bad=json.loads(enc(want[:first]));bad[0]["source"]["sha256"]="0"*64
            req(reject(lambda:write(db,root,aid,want,0,first,bad)),"collision");controls["collision"]+=1
            req(reject(lambda:write(db,root,aid,want,0,MAX+1,want[:MAX+1])),"cap");controls["cap"]+=1
            req(reject(lambda:write(db,root,aid,want,end,min(end+MAX,len(want)),want[end:min(end+MAX,len(want))])),"gap");controls["gap"]+=1
            for i in range(first,len(want),MAX):
                req(time.monotonic()-started<35*60,"stop budget")
                end=min(i+MAX,len(want));req(write(db,root,aid,want,i,end,want[i:end]),"batch")
            req(read_pos(db,root,aid,want)==len(want),"final cursor")
            with dbapi.write_transaction(db):db.execute("UPDATE research_attempt SET lifecycle='FINISHED',ended_at=? WHERE scope_id=? AND attempt_id=?",(NOW,SID,aid))
            summaries[batch]=dict(units=len(want),typed_records=sum(len(q["typed_records"]) for q in want),statuses=dict(Counter(q["status"] for q in want)),typed_statuses=dict(Counter(r["status"] for q in want for r in q["typed_records"])),checkpoints=db.execute("SELECT count(*) FROM task_checkpoint WHERE attempt_id=?",(aid,)).fetchone()[0],last_position=len(want))
        req(next_batch(db,batches)=="SOURCE-0001","probe advanced actual queue");controls["probe_isolation"]+=1
        req(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok" and not db.execute("PRAGMA foreign_key_check").fetchall(),"integrity")
        req(not c.rows(db,"SELECT 1 FROM evidence_item WHERE rights_state<>'UNKNOWN'"),"rights")
        req(db.execute("SELECT count(*) FROM validation_result").fetchone()[0]==expected_units and db.execute("SELECT count(*) FROM task_checkpoint").fetchone()[0]==expected_checkpoints,"write counts")
        req(not c.rows(db,"SELECT 1 FROM validation_result v JOIN validation_requirement q USING(scope_id,requirement_id) WHERE q.task_id NOT IN ("+",".join("?" for _ in probes)+")",probes),"unselected writes")
        domain=Counter();state_domain=Counter();texture_domain=Counter();combination_domain=Counter();render_domain=Counter();semantic_domain=Counter();integrated_domain=Counter()
        if profile=="integrated":
            rr=c.rows(db,"SELECT * FROM validation_result ORDER BY result_id")
            totals=Counter()
            for v in rr:
                q=json.loads(v["actual_json"]);aid=v["attempt_id"];eid=v["evidence_id"]
                if q["unit"]["lane"]=="MODEL":
                    z=audit_model(db,SID,aid,q,eid);domain.update(z);totals.update({t:z[t] for t in ORDER})
                for name,fn,order,stats in (("state_model_inputs",audit_state,STATE_ORDER,state_domain),("combination_inputs",audit_combinations,COMBINATION_ORDER,combination_domain),("texture_inputs",audit_texture,TEXTURE_ORDER,texture_domain),("semantic_inputs",audit_semantic,SEMANTIC_ORDER,semantic_domain)):
                    if name in q:
                        z=fn(db,root,SID,aid,q,eid) if name=="semantic_inputs" else fn(db,SID,aid,q,eid)
                        stats.update(z);totals.update({t:z["rows_"+t] for t in order})
            for t,n in totals.items():req(c.one(db,"SELECT count(*) AS n FROM "+t)["n"]==n,"integrated domain total "+t)
            integrated_domain.update(audit_integrated(db,root,SID,rr))
            before=c.logical_db_digest(db)
            # A change local to one domain must be detected across the same-asset snapshots.
            def tamper():
                with dbapi.write_transaction(db):
                    s=c.one(db,"SELECT snapshot_id FROM analysis_snapshot WHERE attempt_id='probe:SEMANTIC-0001' ORDER BY snapshot_id LIMIT 1")["snapshot_id"]
                    db.execute("UPDATE model_definition SET parent_raw='wrong:integration' WHERE snapshot_id=? AND object_id='model'",(s,))
                    audit_integrated(db,root,SID,rr)
            req(reject(tamper) and c.logical_db_digest(db)==before,"cross-domain tamper accepted");controls["integrated_tamper_rejected"]+=1
            req(c.one(db,"SELECT count(*) AS n FROM semantic_term")["n"]==len(TERMS),"term count")
        elif profile=="semantic":
            sr=c.rows(db,"SELECT * FROM validation_result ORDER BY result_id")
            for v in sr:semantic_domain.update(audit_semantic(db,root,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"]))
            req(len(sr)==128 and all(v["status"]=="HOLD" for v in sr) and semantic_domain["technique_candidates"]==1 and all(semantic_domain[k]>0 for k in ("geometry_measured","geometry_hold","element_dimensions","texture_metrics","unknown_claims")),"semantic coverage")
            for table in SEMANTIC_ORDER:req(c.one(db,"SELECT count(*) AS n FROM "+table)["n"]==semantic_domain["rows_"+table],"extra semantic rows")
            req(c.one(db,"SELECT count(*) AS n FROM semantic_term")["n"]==len(TERMS),"term count")
            req(not c.rows(db,"SELECT 1 FROM claim WHERE certainty='CONFIRMED' OR review_status='PASS'") and not c.rows(db,"SELECT 1 FROM technique WHERE disposition<>'CANDIDATE'"),"semantic promotion")
            tid=c.one(db,"SELECT technique_id FROM technique")["technique_id"]
            req(reject(lambda:c.approval_guard(db,tid,reader(root))),"candidate approval bypass");controls["technique_approval_rejected"]+=1
            req(all(not c.claim_rights_allowed(db,v["claim_id"],None) for v in c.rows(db,"SELECT claim_id FROM claim")),"rights bypass");controls["semantic_rights_barrier"]+=1
            before=c.logical_db_digest(db)
            for table,update,where in (("measurement","value_json='{}'","metric='declared_geometry_metrics' AND status='PASS'"),("measurement","value_json='{}'","metric='source_sheet_pixel_metrics'"),("claim","statement='tamper'","term_id='part'"),("claim","certainty='CONFIRMED',review_status='PASS',reviewer='tamper',reviewed_at='tamper',evidence_class='INFERRED'","term_id='part'"),("technique_step","instruction='tamper'","1=1"),("claim_evidence","role='CONTEXT'","role='COUNTEREXAMPLE'")):
                if table in ("technique_step","claim_evidence"):
                    query="SELECT c.snapshot_id FROM "+table+" x "+("JOIN technique t USING(technique_id) " if table=="technique_step" else "")+"JOIN claim c USING(claim_id) WHERE "+where+" ORDER BY c.snapshot_id LIMIT 1"
                else:query="SELECT snapshot_id FROM "+table+" WHERE "+where+" ORDER BY snapshot_id LIMIT 1"
                snap=c.one(db,query)["snapshot_id"]
                v=next(v for v in sr if snapshot_id(v["attempt_id"],json.loads(v["actual_json"]))==snap)
                def mutation():
                    with dbapi.write_transaction(db):
                        scope=("technique_id IN (SELECT technique_id FROM technique JOIN claim USING(claim_id) WHERE snapshot_id=?)" if table=="technique_step" else "claim_id IN (SELECT claim_id FROM claim WHERE snapshot_id=?)" if table=="claim_evidence" else "snapshot_id=?")
                        db.execute("UPDATE "+table+" SET "+update+" WHERE "+scope+" AND ("+where+")",(snap,))
                        audit_semantic(db,root,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"])
                req(reject(mutation) and c.logical_db_digest(db)==before,"semantic mutation accepted")
                controls["semantic_domain_tamper_rejected"]+=1
        elif profile=="render":
            rr=c.rows(db,"SELECT * FROM validation_result ORDER BY result_id")
            for v in rr:render_domain.update(audit_render(db,root,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"]))
            req(len(rr)==128 and render_domain["generated"]==2 and render_domain["zero_geometry"]>0 and render_domain["accuracy_hold"]==128,"render coverage")
            req(c.one(db,"SELECT count(*) AS n FROM render_output")["n"]==c.one(db,"SELECT count(*) AS n FROM render_case")["n"]==128,"render rows")
            before=c.logical_db_digest(db)
            def mutate_case():
                with dbapi.write_transaction(db):db.execute("UPDATE render_case SET width=1")
            req(reject(mutate_case) and c.logical_db_digest(db)==before,"locked case mutation accepted");controls["render_case_tamper_rejected"]+=1
            def mutate_output():
                with dbapi.write_transaction(db):db.execute("UPDATE render_output SET reason='tamper'")
            req(reject(mutate_output) and c.logical_db_digest(db)==before,"immutable output mutation accepted");controls["render_output_tamper_rejected"]+=1
            v=next(v for v in rr if json.loads(v["actual_json"])["render_inputs"]["generated"])
            q=json.loads(v["actual_json"]);pngid="render-png-"+q["render_inputs"]["generated"]["png_sha256"]
            ev=c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(pngid,));f=root/ev["locator"];raw=f.read_bytes()
            try:
                f.write_bytes(raw+b"tamper")
                req(reject(lambda:audit_render(db,root,SID,v["attempt_id"],q,v["evidence_id"])),"PNG tamper accepted")
            finally:f.write_bytes(raw)
            audit_render(db,root,SID,v["attempt_id"],q,v["evidence_id"]);req(c.logical_db_digest(db)==before,"PNG restore drift");controls["render_png_tamper_rejected"]+=1
        elif profile=="combinations":
            cr=c.rows(db,"SELECT * FROM validation_result ORDER BY result_id")
            for v in cr:combination_domain.update(audit_combinations(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"]))
            req(len(cr)==192 and all(combination_domain[k]>0 for k in ("variant_files","multipart_files","multi_rule_cases","multi_option_rules","OR")),"combination coverage")
            for table in COMBINATION_ORDER:req(c.one(db,"SELECT count(*) AS n FROM "+table)["n"]==combination_domain["rows_"+table],"extra combination rows")
            before=c.logical_db_digest(db)
            for table,update,where in (("state_rule","condition_json='null'","1=1"),("state_option","weight=weight+1","1=1"),("state_application","selection_status='SELECTED'","1=1"),("state_application","assignment_json='null'","1=1"),("reference_edge","detail='tamper'","edge_kind='STATE_MODEL'"),("measurement","value_json='{}'","metric='syntactic_state_case'")):
                snap=c.one(db,"SELECT snapshot_id FROM "+table+" WHERE "+where+" ORDER BY snapshot_id LIMIT 1")["snapshot_id"]
                v=next(v for v in cr if snapshot_id(v["attempt_id"],json.loads(v["actual_json"]))==snap)
                def mutation():
                    with dbapi.write_transaction(db):
                        db.execute("UPDATE "+table+" SET "+update+" WHERE snapshot_id=? AND ("+where+")",(snap,))
                        audit_combinations(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"])
                req(reject(mutation) and c.logical_db_digest(db)==before,"combination mutation accepted")
                controls["combination_domain_tamper_rejected"]+=1
        elif profile=="texture":
            tr=c.rows(db,"SELECT * FROM validation_result ORDER BY result_id")
            for v in tr:texture_domain.update(audit_texture(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"]))
            req(len(tr)==192 and texture_domain["png_units"]+texture_domain["sidecar_units"]==192 and all(texture_domain[k]>0 for k in ("animated_png","static_png","metadata_only_png","explicit_frames","interpolate_declared","repeated_playback_entries")),"texture coverage")
            for table in TEXTURE_ORDER:req(c.one(db,"SELECT count(*) AS n FROM "+table)["n"]==texture_domain["rows_"+table],"extra texture rows")
            before=c.logical_db_digest(db)
            for table,update,where in (("texture_definition","width=width+1","1=1"),("texture_frame","rgba_sha256='"+("0"*64)+"'","1=1"),("measurement","value_json='{}'","metric='declared_playback_schedule'"),("measurement","value_json='{}'","metric='alpha_pixel_counts'"),("reference_edge","detail='tamper'","edge_kind='SIDECAR'")):
                snap=c.one(db,"SELECT snapshot_id FROM "+table+" WHERE "+where+" ORDER BY snapshot_id LIMIT 1")["snapshot_id"]
                v=next(v for v in tr if snapshot_id(v["attempt_id"],json.loads(v["actual_json"]))==snap)
                def mutation():
                    with dbapi.write_transaction(db):
                        db.execute("UPDATE "+table+" SET "+update+" WHERE snapshot_id=? AND ("+where+")",(snap,))
                        audit_texture(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"])
                req(reject(mutation) and c.logical_db_digest(db)==before,"texture mutation accepted")
                controls["texture_domain_tamper_rejected"]+=1
        elif profile=="state":
            state_rows=c.rows(db,"SELECT * FROM validation_result WHERE attempt_id='probe:STATE-0001' ORDER BY result_id")
            for v in state_rows:state_domain.update(audit_state(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"]))
            req(len(state_rows)==64 and state_domain["options"]>0 and state_domain["uvlock_options"]>0 and state_domain["lock_changes_faces"]>0,"state probe not exercised")
            for table in STATE_ORDER:req(c.one(db,"SELECT count(*) AS n FROM "+table)["n"]==state_domain["rows_"+table],"extra state domain rows")
            before=c.logical_db_digest(db)
            for table,update,where in (("state_option","y_rotation=(y_rotation+90)%360","1=1"),("state_option","uvlock=1-uvlock","uvlock=1"),("face_binding","transformed_uv_json='[[999,999],[999,999],[999,999],[999,999]]'","1=1"),("geometry_instance","transform_json='{}'","1=1")):
                snap=c.one(db,"SELECT snapshot_id FROM "+table+" WHERE "+where+" ORDER BY snapshot_id LIMIT 1")["snapshot_id"]
                v=next(v for v in state_rows if snap.startswith(snapshot_id(v["attempt_id"],json.loads(v["actual_json"]))+":option:"))
                def mutation():
                    with dbapi.write_transaction(db):
                        db.execute("UPDATE "+table+" SET "+update+" WHERE snapshot_id=?",(snap,))
                        audit_state(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"])
                req(reject(mutation) and c.logical_db_digest(db)==before,"state mutation accepted")
                controls["state_domain_tamper_rejected"]+=1
        else:
            # Verify domain rows for exactly the selected model units, including tamper rejection.
            model_rows=c.rows(db,"SELECT v.* FROM validation_result v JOIN validation_requirement q USING(scope_id,requirement_id) JOIN research_task t USING(scope_id,task_id) WHERE t.task_kind='MODEL' ORDER BY v.result_id")
            domain=Counter()
            for v in model_rows:domain.update(audit_model(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"]))
            req(len(model_rows)==64 and c.one(db,"SELECT count(*) AS n FROM analysis_snapshot")["n"]==64,"model domain denominator")
            if profile=="geometry":
                req(domain["model_element"]>0 and domain["model_face"]>0,"geometry path not exercised")
                req(c.one(db,"SELECT count(*) AS n FROM research_object WHERE object_kind='MODEL' AND object_id='model' AND asset_path='assets/minecraft/models/block/cube.json'")["n"]==1,"cube probe absent")
            for table in ORDER:req(c.one(db,"SELECT count(*) AS n FROM "+table)["n"]==domain[table],"extra domain rows")
            req(domain["root_models"]==64 and domain["root_inherited"]>0 and domain["resolved_face_bindings"]>0,"inheritance/binding not exercised")
            before=c.logical_db_digest(db)
            def tamper():
                with dbapi.write_transaction(db):
                    v=model_rows[0];q=json.loads(v["actual_json"]);snap=snapshot_id(v["attempt_id"],q)
                    db.execute("UPDATE model_definition SET parent_raw='wrong:tamper' WHERE snapshot_id=? AND object_id='model'",(snap,))
                    audit_model(db,SID,v["attempt_id"],q,v["evidence_id"])
            req(reject(tamper) and c.logical_db_digest(db)==before,"domain tamper accepted");controls["domain_tamper_rejected"]+=1
            if profile=="geometry":
                e=c.one(db,"SELECT snapshot_id,object_id FROM model_element ORDER BY snapshot_id,object_id LIMIT 1")
                f=c.one(db,"SELECT snapshot_id,object_id FROM model_face ORDER BY snapshot_id,object_id LIMIT 1")
                for table,row,update in (("model_element",e,"from_x=from_x+100"),("model_face",f,"declared_uv_json='[123,124,125,126]'")):
                    def domain_mutation():
                        with dbapi.write_transaction(db):
                            db.execute("UPDATE "+table+" SET "+update+" WHERE snapshot_id=? AND object_id=?",(row["snapshot_id"],row["object_id"]))
                            v=next(v for v in model_rows if snapshot_id(v["attempt_id"],json.loads(v["actual_json"]))==row["snapshot_id"])
                            audit_model(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"])
                    req(reject(domain_mutation) and c.logical_db_digest(db)==before,"geometry/UV mutation accepted")
                    controls["geometry_tamper_rejected"]+=1
            for table,update in (("model_definition","provider_id=NULL,resolution='UNKNOWN'"),("face_binding","transformed_uv_json='[[0,0],[0,0],[0,0],[0,0]]'"),("face_binding","texture_id=NULL,resolution='UNKNOWN',uv_status='HOLD'")):
                where="object_id='model' AND provider_id IS NOT NULL AND provider_id<>'model'" if table=="model_definition" else "resolution='RESOLVED'"
                rr=c.one(db,"SELECT snapshot_id,object_id FROM "+table+" WHERE "+where+" ORDER BY snapshot_id,object_id LIMIT 1")
                def mutation():
                    with dbapi.write_transaction(db):
                        db.execute("UPDATE "+table+" SET "+update+" WHERE snapshot_id=? AND object_id=?",(rr["snapshot_id"],rr["object_id"]))
                        v=next(v for v in model_rows if snapshot_id(v["attempt_id"],json.loads(v["actual_json"]))==rr["snapshot_id"])
                        audit_model(db,SID,v["attempt_id"],json.loads(v["actual_json"]),v["evidence_id"])
                req(reject(mutation) and c.logical_db_digest(db)==before,"resolved domain mutation accepted")
                controls["resolved_domain_tamper_rejected"]+=1
        logical=c.logical_db_digest(db)
        # Backup actual DB only after all probe writes. Orphan evidence from rollback is not transferred.
        transfer=out/"verified";transfer.mkdir()
        import shutil
        with closing(sqlite3.connect(transfer/"fixture.sqlite")) as dest:db.backup(dest)
        manifest=c.backup_manifest(db,reader(root))
        for e in manifest["evidence"]:
            p=transfer/e["locator"];p.parent.mkdir(exist_ok=True);shutil.copyfile(root/e["locator"],p)
        (transfer/"manifest.json").write_bytes(enc(dict(identity=identity,manifest=manifest,db_sha256=sha((transfer/"fixture.sqlite").read_bytes()))))
        result=dict(status="PASS_BOUNDED_P02_QUEUE_WRITER",approval="PREFLIGHT_ONLY",registered_sources=len(src),core_sources=sum(q["disposition"]=="CORE" for q in src.values()),registered_batches=len(batches),registered_units=len(units),lane_counts=dict(Counter(q["lane"] for q in units.values())),typed_population=sum(typed.values()),typed_kinds=dict(typed),schema=schema,model_graph_domain=dict(domain),state_option_domain=dict(state_domain),texture_domain=dict(texture_domain),combination_domain=dict(combination_domain),render_domain=dict(render_domain),semantic_domain=dict(semantic_domain),integrated_domain=dict(integrated_domain),integrated_domain_limit="four existing batches in same fixture, model/texture/state/semantic with state option and combination contexts; source registration but no source or render execution in this profile; no P03 or full search approval",semantic_domain_limit="objective model-local measurements and unreviewed candidate only; no confirmed semantic claims or approved techniques",render_domain_limit="only two fixed opaque cube outputs; all 128 accuracy HOLD; other slots NOT_GENERATED; no P05 approval",combination_domain_limit="syntactic state cases and all eligible declared options; no registered state or runtime weighted selection; no geometry duplication",texture_domain_limit="PNG/frame bytes and declared schedule only; sidecar units retain original typed verdict; no runtime animation/atlas/render approval",state_domain_limit="declared option snapshots only, original P04 row identities and new fixture comparison; no selected runtime or syntactic assembly, no final UV PASS",model_domain_limit="model-local graph, texture definitions and face UV candidates only; P04 provider digest checked; no independent new state rotation/uvlock, frame, atlas, tint or render approval; no raw original bytes copied; no design knowledge approval",probe_batches=summaries,controls=dict(controls),profile=profile,written_units=expected_units,checkpoints=expected_checkpoints,max_checkpoint=MAX,untested_units=len(units)-expected_units,typed_records_written=sum(q["typed_records"] for q in summaries.values()),rights="UNKNOWN",integrity="ok",foreign_key_violations=0,db_sha256=sha((transfer/"fixture.sqlite").read_bytes()),manifest_sha256=sha((transfer/"manifest.json").read_bytes()),logical_db_sha256=sha(enc(logical)),identity=identity,limits="Fixed probe profile in isolated DB, not execution of ordered research queue; all typed records mapped, only selected units stored. Model-local graph tables populated only for selected MODEL probe. No production approvals, remaining domain writes or cross-job restore. P02/P03 remain PARTIAL.")
    (transfer/"summary.json").write_bytes(enc(result));print("VAN001_QUEUE_WRITER "+c.canonical(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--inputs",type=Path,required=True);p.add_argument("--profile",choices=tuple(PROFILES),default="baseline");a=p.parse_args();main(a.out,a.inputs,a.profile)
