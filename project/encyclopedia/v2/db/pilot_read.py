"""Bounded pilot pages and readback solely from sealed SQLite; E06 full reader deferred."""
import hashlib,json
from init_db import ROOT,encode
from validate import require
def fingerprint(db):
    data={t:sorted(encode(list(x)) for x in db.execute('SELECT * FROM "'+t+'"')) for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")}
    return hashlib.sha256(encode(data).encode()).hexdigest()
def slots(db,rid,id):
    return {f:{"status":s,"value":json.loads(v) if v is not None else None,"reason":why,"resume":res,"unit":unit,"claims":[x[0] for x in db.execute("SELECT claim_id FROM field_claim WHERE revision_id=? AND record_id=? AND field_id=? ORDER BY claim_id",(rid,id,f))]} for f,s,v,why,res,unit in db.execute("SELECT f.field_id,f.value_status,f.value_json,f.reason,f.resume_condition,d.unit FROM field_slot f JOIN field_def d USING(schema_id,template_id,field_id) WHERE f.revision_id=? AND f.record_id=? ORDER BY f.field_id",(rid,id))}
def create_pages(db,c,plan,rid):
    sid=c["schema_id"];records={i:(t,s) for i,t,s in db.execute("SELECT record_id,template_id,subject_ref FROM record WHERE revision_id=?",(rid,))}
    for p in plan["primary_pages"]:
        root=p["subject"];base={root,*p["knowledge"],*p["methods"],"frame","rights-report-derivatives","rights-raw-payload"}
        subjects={root} if p["kind"]!="method" else {"af-chair"}
        for x in subjects:
            base.add(x)
            for row in db.execute("SELECT state_ref,application_ref,model_ref,provider_ref,release_ref,environment_ref,case_id FROM case_context WHERE revision_id=? AND subject_ref=?",(rid,x)):
                base.update(row[:-1]);base.update(y[0] for y in db.execute("SELECT asset_ref FROM case_asset WHERE revision_id=? AND case_id=?",(rid,row[-1])))
        # Recurse only subject ownership from primary topic/context; do not attach every cross-mod dependent record.
        owned=set(base)
        while True:
            more={i for i,(t,s) in records.items() if s in owned and t not in {"knowledge","claim","rights"}}
            if more<=owned:break
            owned|=more
        base|=owned
        base.update(x[0] for i in list(base) for x in db.execute("SELECT DISTINCT claim_id FROM field_claim WHERE revision_id=? AND record_id=?",(rid,i)))
        base&=records.keys()
        db.execute("INSERT INTO page VALUES(?,?,?,?,?,?)",(rid,sid,p["id"],p["kind"],p["title"],root))
        schema=next(x for x in c["page_kinds"] if x["kind"]==p["kind"])
        for sec in schema["sections"]:
            ids=sorted(i for i in base if records[i][0] in sec["record_templates"])
            status="BOUNDED" if ids else "UNKNOWN"
            why="Approved historical values/inferences; see individual status and evidence." if ids else "No approved record for this section in the pilot; not N/A. No current editor/game/user test."
            db.execute("INSERT INTO page_section VALUES(?,?,?,?,?,?,?)",(rid,p["id"],sid,p["kind"],sec["section_id"],status,why))
            db.executemany("INSERT INTO page_record VALUES(?,?,?,?,?)",[(rid,p["id"],sec["section_id"],i,n) for n,i in enumerate(ids)])
def export_readback(db,plan,c,m):
    rid=plan["revision"];current=db.execute("SELECT revision_id FROM current_revision WHERE scope_id=?",(plan["scope_id"],)).fetchone()
    require(current==(rid,),"current publication")
    records={i:(t,s) for i,t,s in db.execute("SELECT record_id,template_id,subject_ref FROM record WHERE revision_id=?",(rid,))}
    included=set(records);require(included==set(plan["selected_ids"]),"selected identity")
    original={r["record_id"]:r for r in m["records"]};defs={f["field_id"]:f for f in c["fields"]}
    allslots={i:slots(db,rid,i) for i in records}
    # Compare all original field states, values, evidence references, unit and review/source metadata.
    for i,fs in allslots.items():
        src={f["field_id"]:f for f in original[i]["field_entries"]}
        require(set(fs)==set(src),"slot identity "+i)
        for k,x in fs.items():
            f=src[k];require(x["status"]==f["value_status"] and x["value"]==f["value"] and x["reason"]==f["reason"] and x["resume"]==f["resume_condition"] and x["unit"]==defs[k]["unit"] and set(x["claims"])==set(f["claim_refs"]),"roundtrip "+i+"/"+k)
        for f,ap,rs,sp,rv in db.execute("SELECT field_id,applicability,research_state,source_presence,review_state FROM field_slot WHERE revision_id=? AND record_id=?",(rid,i)):
            z=src[f];require((ap,rs,sp,rv)==tuple(z[k] for k in ("applicability","research_state","source_presence","review_state")),"field metadata")
    claims={i:{"statement":s,"kind":k,"evidence":json.loads(e)} for i,s,k,e in db.execute("SELECT claim_id,statement,historical_kind,evidence_json FROM claim_detail WHERE revision_id=?",(rid,))}
    expected_claims={x["id"]:{"statement":x["statement"],"kind":x["kind"],"evidence":x["evidence"]} for x in m["claims"] if x["id"] in included}
    require(claims==expected_claims,"claim evidence")
    actual_links=set(db.execute("SELECT kind,from_id,to_id FROM typed_link WHERE revision_id=?",(rid,)))
    require(actual_links=={(x["kind"],x["from"],x["to"]) for x in m["links"] if x["from"] in included},"link equality")
    ctx=[]
    for row in db.execute("SELECT case_id,subject_ref,state_ref,application_ref,model_ref,provider_ref,release_ref,environment_ref,source_refs_json FROM case_context WHERE revision_id=? ORDER BY case_id",(rid,)):
        k,s,st,ap,mo,pr,re,en,src=row;original_context=next(x for x in m["case_contexts"] if x["case_id"]==k)
        assets=[x[0] for x in db.execute("SELECT asset_ref FROM case_asset WHERE revision_id=? AND case_id=? ORDER BY asset_ref",(rid,k))]
        require((s,st,ap,mo,pr,re,en,json.loads(src))==tuple(original_context[x] for x in ("subject","state","app","model","provider","release_ref","environment_ref","source_refs")) and set(assets)==set(original_context["asset_refs"]),"case context")
        ctx.append({"case":k,"subject":s,"release":re,"environment":en,"version":allslots[re],"game":allslots[en],"assets":assets})
    coverage=db.execute("SELECT numerator,denominator,ratio FROM coverage WHERE revision_id=? AND metric_id='MIGRATION'",(rid,)).fetchone()
    require(coverage[:2]==(len(included),plan["counts"]["approved"]),"actual migration denominator")
    pages=[];views=ROOT/"data/views";views.mkdir(parents=True,exist_ok=True)
    def val(id,f):return allslots[id].get(f,{}).get("value")
    for pid,kind,title,sub in db.execute("SELECT page_id,kind,title,subject_ref FROM current_page ORDER BY page_id"):
        sections=[];ids=set()
        for sec,dis,why in db.execute("SELECT section_id,disposition,explanation FROM page_section WHERE revision_id=? AND page_id=? ORDER BY section_id",(rid,pid)):
            rr=[x[0] for x in db.execute("SELECT record_id FROM page_record WHERE revision_id=? AND page_id=? AND section_id=? ORDER BY ordinal",(rid,pid,sec))]
            ids.update(rr);sections.append({"section":sec,"status":dis,"reason":why,"records":rr})
        data={"page_id":pid,"revision":rid,"kind":kind,"title":title,"subject":sub,"sections":sections,"records":{i:{"template":records[i][0],"fields":allslots[i]} for i in sorted(ids)},"claims":{i:claims[i] for i in sorted(ids&claims.keys())},"quality":"Historical bounded; actual editor/game/user tests not executed."}
        name=pid.split(":")[-1];(views/(name+".json")).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        md=["# "+title,"","정본 "+rid+" · 승인된 역사 연구의 제한적 대표 페이지. 실제 제작/인게임 시험 없음.",""]
        for i in sorted(ids):
            if records[i][0]=="knowledge":
                md+=["## "+i,val(i,"synthesis.summary") or "미확인",val(i,"synthesis.application_guidance") or "미확인",val(i,"synthesis.comparison") or "", ""]
        md+=["## 구조·상태·버전 (정본 값)","| 레코드 | 필드 | 값 | 단위 | 근거 |","|---|---|---|---|---|"]
        for i in sorted(ids):
            if records[i][0] in {"bounds-count","element","part","release","state","coordinate"}:
                for f,z in allslots[i].items():
                    if z["status"]=="KNOWN":md.append("| "+i+" | "+f+" | "+encode(z["value"]).replace("|","\\|")+" | "+str(z["unit"] or "—")+" | "+", ".join(z["claims"])+" |")
        for i in sorted(ids):
            if records[i][0]=="method":
                md+=["","## 제작 기법 — "+str(val(i,"method.title")),str(val(i,"method.principle"))]
                for st in val(i,"method.steps") or []:md.append(st["step_id"]+". "+st["action"]+" — "+st["expected_output"])
        md+=["","## 근거 및 제한"]
        for i in sorted(ids&claims.keys()):md.append("- "+i+": "+claims[i]["statement"]+" ("+claims[i]["kind"]+")")
        md+=["","## 미확인/누락","- 현재 대상의 실제 PNG·면별 UV·재질·설치·게임 동작과 사용자 검증을 확정하지 않는다.","- 세부 상태와 이유는 같은 이름의 JSON 페이지에 보존."]
        for z in sections:
            if z["status"]=="UNKNOWN":md.append("- "+z["section"]+": "+z["reason"])
        (views/(name+".md")).write_text("\n".join(md)+"\n",encoding="utf-8")
        pages.append({"id":pid,"kind":kind,"records":len(ids),"sections":len(sections),"md":name+".md","json":name+".json"})
    # Fixed evidence packet for the original two C05 questions. SQL reads only.
    wanted=["knowledge-af","knowledge-v02","knowledge-uv","knowledge-style","offset","plate","frame","s01-b","s02-b","v02-b","s01-e4","s01-e4-b","s01-e7","legs","seat","back","release-af-source","release-vanilla-source","env-af-source","env-vanilla-source"]
    query_rows={i:allslots[i] for i in wanted}
    query_rows["claims"]=claims
    query_rows["case_contexts"]=ctx
    query_rows["keyword_search"]=db.execute("SELECT DISTINCT record_id,subject_ref FROM search_text WHERE revision_id=? AND (instr(text_value,?)>0 OR instr(text_value,?)>0) ORDER BY record_id",(rid,"의자","판재")).fetchall()
    counts={"records":len(records),"slots":sum(len(x) for x in allslots.values()),"known":sum(f["status"]=="KNOWN" for x in allslots.values() for f in x.values()),"unknown":sum(f["status"]=="UNKNOWN" for x in allslots.values() for f in x.values()),"links":len(actual_links),"cases":len(ctx),"pages":len(pages),"not_attempted":db.execute("SELECT count(*) FROM member_disposition WHERE revision_id=? AND status='NOT_ATTEMPTED'",(rid,)).fetchone()[0]}
    require(counts=={"records":plan["counts"]["included"],"slots":plan["counts"]["fields"],"known":plan["counts"]["known"],"unknown":plan["counts"]["unknown"],"links":plan["counts"]["links"],"cases":plan["counts"]["cases"],"pages":plan["counts"]["pages"],"not_attempted":plan["counts"]["not_attempted"]},"count agreement")
    return {"revision":rid,"counts":counts,"coverage":list(coverage),"roundtrip_all_fields_units_claims_versions":True,"integrity":"ok","page_details":pages,"query_rows":query_rows}
