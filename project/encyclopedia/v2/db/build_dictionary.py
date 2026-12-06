"""E05: bounded synthesis dictionary from the same approved canonical rows."""
import json,sqlite3,tempfile
from pathlib import Path
from init_db import ROOT,load,encode,connect
from validate import require
from writer import _write
from migrate_pilot import verify as verify_e03,git,gitblob,sha256,REPO
from migrate_catalog import snapshot
from pilot_read import slots,fingerprint
BASE="b67d622623dd2f33d589854a7d7135235a8bb557"
PARENT="E04-FURNITURE-01-CATALOG-1"
MANIFEST="33539fa2f14357aae2f8fb5a0985e3a7258d4589"
HISTORY=("E03-FURNITURE-01-PILOT-1",PARENT)
RESEARCH_TABLES=("member_disposition","target","record","record_role","field_slot","claim_detail","field_claim","typed_link","case_context","case_asset","denominator","denominator_item")
def rows(db,table,rid):
    cols=[r[1] for r in db.execute("PRAGMA table_info("+table+")") if r[1]!="revision_id"]
    return sorted(encode(list(r)) for r in db.execute("SELECT "+",".join(cols)+" FROM "+table+" WHERE revision_id=?",(rid,)))
def copy_pages(db,c,plan,rid):
    sid=c["schema_id"]
    for table in ("page","page_section","page_record"):
        cols=[r[1] for r in db.execute("PRAGMA table_info("+table+")") if r[1]!="revision_id"]
        db.execute("INSERT INTO "+table+"(revision_id,"+",".join(cols)+") SELECT ?,"+",".join(cols)+" FROM "+table+" WHERE revision_id=?",(rid,PARENT))
    recs={i:(t,s) for i,t,s in db.execute("SELECT record_id,template_id,subject_ref FROM record WHERE revision_id=?",(rid,))}
    for p in plan["entries"]:
        ids=set(p["knowledge"]+p["methods"]+["frame","rights-report-derivatives","rights-raw-payload","VERSION-CONTEXT"])
        for name in p["catalog"]:
            src=next(x for x in plan["previous_pages"] if x["subject"]==name)
            ids.update(x[0] for x in db.execute("SELECT DISTINCT record_id FROM page_record WHERE revision_id=? AND page_id=?",(rid,src["id"])))
        # Only requested common methods/knowledge and their actual applications.
        ids={i for i in ids if recs[i][0]!="method" or i in p["methods"]}
        ids={i for i in ids if recs[i][0]!="knowledge" or i in p["knowledge"]}
        ids={i for i in ids if recs[i][0]!="method-application" or any(x[0] in p["methods"] for x in db.execute("SELECT to_id FROM typed_link WHERE revision_id=? AND from_id=? AND kind='uses_method'",(rid,i)))}
        ids.update(x[0] for i in list(ids) for x in db.execute("SELECT DISTINCT claim_id FROM field_claim WHERE revision_id=? AND record_id=?",(rid,i)))
        ids.update(x[0] for x in p["prose"])
        if p["subject"] in recs:ids.add(p["subject"])
        db.execute("INSERT INTO page VALUES(?,?,?,?,?,?)",(rid,sid,p["id"],p["kind"],p["title"],p["subject"]))
        schema=next(x for x in c["page_kinds"] if x["kind"]==p["kind"])
        for sec in schema["sections"]:
            selected=sorted(i for i in ids if recs[i][0] in sec["record_templates"])
            if p["id"].endswith(":failure") and sec["section_id"]=="failure":
                selected=[] # comparison cautions do not become observed failures
            dis="BOUNDED" if selected else "UNKNOWN"
            why="승인된 역사 지식의 제한적 재사용; 값별 근거 등급 유지." if selected else "승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요."
            db.execute("INSERT INTO page_section VALUES(?,?,?,?,?,?,?)",(rid,p["id"],sid,p["kind"],sec["section_id"],dis,why))
            db.executemany("INSERT INTO page_record VALUES(?,?,?,?,?)",[(rid,p["id"],sec["section_id"],i,n) for n,i in enumerate(selected)])
def write_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def build_book(db,plan,c,m):
    rid=plan["revision"];views=ROOT/"data/views"
    recs={i:{"template":t,"subject":s,"fields":slots(db,rid,i)} for i,t,s in db.execute("SELECT record_id,template_id,subject_ref FROM record WHERE revision_id=? ORDER BY record_id",(rid,))}
    for i,f,ap,rs,sp,rv in db.execute("SELECT record_id,field_id,applicability,research_state,source_presence,review_state FROM field_slot WHERE revision_id=?",(rid,)):
        recs[i]["fields"][f].update({"applicability":ap,"research_state":rs,"source_presence":sp,"review_state":rv})
    claims={i:{"statement":s,"kind":k,"evidence":json.loads(e)} for i,s,k,e in db.execute("SELECT claim_id,statement,historical_kind,evidence_json FROM claim_detail WHERE revision_id=?",(rid,))}
    anchors={i:json.loads(a) for i,a in db.execute("SELECT target_id,anchor_json FROM target WHERE revision_id=? AND target_kind='external'",(rid,))}
    graph=set(db.execute("SELECT kind,from_id,to_id FROM link_bidirectional WHERE revision_id=?",(rid,)))
    require(len(graph)==176 and all((x["kind"],x["from"],x["to"]) in graph and (x["inverse"],x["to"],x["from"]) in graph for x in m["links"]),"all directions")
    def v(i,f):return recs[i]["fields"].get(f,{}).get("value")
    def textval(x):return x if isinstance(x,str) else encode(x)
    def cites(i,f):return ", ".join(recs[i]["fields"][f]["claims"])
    actual_pages={}
    for pid,kind,title,sub in db.execute("SELECT page_id,kind,title,subject_ref FROM current_page ORDER BY page_id"):
        sections=[]
        for sec,dis,why in db.execute("SELECT s.section_id,s.disposition,s.explanation FROM page_section s JOIN section_def d ON d.schema_id=s.schema_id AND d.page_kind=s.kind AND d.section_id=s.section_id WHERE s.revision_id=? AND s.page_id=? ORDER BY d.ordinal",(rid,pid)):
            rr=[x[0] for x in db.execute("SELECT record_id FROM page_record WHERE revision_id=? AND page_id=? AND section_id=? ORDER BY ordinal",(rid,pid,sec))]
            sections.append({"section":sec,"status":dis,"reason":why,"records":rr})
        actual_pages[pid]={"id":pid,"kind":kind,"title":title,"subject":sub,"sections":sections}
    require(len(actual_pages)==15,"page count")
    def pageids(pid):return {i for s in actual_pages[pid]["sections"] for i in s["records"]}
    catalog={p["subject"]:p["id"] for p in plan["previous_pages"] if p["kind"]!="method"}
    method_pages={"offset":"pilot:method:offset","swap":"dict:method:swap","plate":"dict:method:plate"}
    methods={}
    for mid,pid in method_pages.items():
        apps=[]
        for app in sorted(u for k,u,t in graph if k=="uses_method" and t==mid):
            part=v(app,"method.subject_ref");owner=v(part,"part.owner_ref");cp=catalog[owner]
            require(("method_on_subject",app,part) in graph and ("subject_method_applications",part,app) in graph and ("method_applications",mid,app) in graph and ("catalog_has_part",owner,part) in graph and ("part_of",part,owner) in graph,"application chain")
            require({mid,app,part}<=pageids(cp) and {mid,app,part}<=pageids(pid),"page cross reference")
            require(v(app,"method.application_method_ref")==mid,"same definition")
            element_refs=v(part,"part.element_refs") or []
            require(all(("part_has_element",part,i) in graph and ("element_used_by",i,part) in graph for i in element_refs),"part elements")
            apps.append({"application":app,"part":part,"owner":owner,"catalog_page":cp,"method_page":pid,"element_refs":element_refs,"parameters":v(app,"method.application_parameters"),"result_refs":v(app,"method.application_result_refs"),"tradeoff":v(app,"method.tradeoff")})
        methods[mid]={"definition_record":mid,"page":pid,"applications":apps,"fields":recs[mid]["fields"]}
    require(sum(len(x["applications"]) for x in methods.values())==7,"seven application chains")
    for p in plan["previous_pages"]:
        pid=p["id"];name=pid.split(":")[-1]
        old_view=load(views/(name+".json"))
        # Existing views remain pinned E04 snapshots, not silently relabelled.
        require(old_view["revision"]==PARENT and old_view["page_id"]==pid,"snapshot identity")
        require(set(old_view["records"])==pageids(pid),"snapshot page record membership")
        for i,r in old_view["records"].items():
            for f,z in r["fields"].items():
                require(all(recs[i]["fields"][f][k]==value for k,value in z.items()),"snapshot value equality")
        actual_pages[pid]["view"]={"path":name+".json","markdown":name+".md","revision":PARENT,"equivalent_to_current":True}
    md=["# 가구 제작 지식 백과사전 — 공통 기법 및 비교 사전","","정본 개정: "+rid,"","첫 번째 승인 배치의 역사 연구에 한정한다. 아래 목차는 개방형이며 새로운 기법을 금지하거나 제작 방식 하나를 강제하지 않는다. 기존 5개 개별 도감은 E04 판본의 동일 값과 페이지 매핑을 유지한다.","","## 목차"]
    for mid,x in methods.items():md.append("- "+v(mid,"method.title")+" — "+mid)
    for p in plan["entries"]:
        if p["kind"]!="method":md.append("- "+p["title"])
    md+=["","## 1. 공통 기법 정의 (단일 ID 재사용)"]
    def method_md(mid):
        out=["","### "+v(mid,"method.title")+" ("+mid+")",v(mid,"method.principle")+" ["+cites(mid,"method.principle")+"]"]
        for step in v(mid,"method.steps") or []:out.append("- "+step["step_id"]+". "+step["action"]+" / 조건: "+", ".join(step["conditions"])+" / 근거: "+", ".join(step["check_refs"]))
        for f,label in (("method.prerequisites","선행 조건"),("method.applicability","적용 조건"),("method.limitations","한계")):
            for z in v(mid,f) or []:out.append("- "+label+": "+z["condition"]+" ["+", ".join(z["claim_refs"])+"]")
        for z in v(mid,"method.parameters") or []:out.append("- 변수 "+z["parameter_id"]+": "+textval(z["value_or_range"])+" "+z["unit"]+" ("+z["scope"]+")")
        counter=v(mid,"method.counterexample_refs")
        out.append("- 명시적 반례: "+(", ".join(counter) if counter else "미확인 — 적용 범위 밖에 일반화 금지"))
        for x in methods[mid]["applications"]:
            name=x["catalog_page"].split(":")[-1]
            out.append("- 적용: ["+x["owner"]+"]("+name+".md) / "+x["part"]+" / "+x["application"]+" / "+textval(x["parameters"])+" / 결과 참조 "+", ".join(x["result_refs"] or []))
            if x["tradeoff"]:out.append("  - "+x["tradeoff"])
        return out
    for mid in methods:md+=method_md(mid)
    md+=["","## 2. 분야별 통합 설명"]
    entries=[]
    for p in plan["entries"]:
        pid=p["id"];ids=pageids(pid);require(all(x[0] in ids for x in p["prose"]),"page claim membership "+pid)
        actual_pages[pid]["view"]={"path":"dictionary.json","markdown":"dictionary.md","revision":rid,"page_id":pid}
        md+=["","### "+p["title"]]
        for claim,body in p["prose"]:
            require(claim in claims,"claim")
            md.append(body+" ["+claim+"]")
        for i in p["knowledge"]:
            require(i in ids,"knowledge membership")
            md+=["","**"+i+"**",v(i,"synthesis.summary")+" ["+cites(i,"synthesis.summary")+"]",v(i,"synthesis.application_guidance"),"비교: "+v(i,"synthesis.comparison")]
            for f,label in (("synthesis.applicability","적용 조건"),("synthesis.limitations","한계")):
                for z in v(i,f) or []:md.append("- "+label+": "+z["condition"])
        md.append("공통 기법 ID: "+", ".join(p["methods"]))
        md.append("개별 도감: "+", ".join("["+x+"]("+x+".md)" for x in p["catalog"]))
        if "s12" in p["catalog"]:md.append("S12는 비교 근거만 확인; 독립적인 부품·기법 적용 행은 미확인.")
        unknown=[{"record":i,"field":f,"reason":z["reason"],"resume":z["resume"]} for i in sorted(ids) for f,z in recs[i]["fields"].items() if z["status"]=="UNKNOWN"]
        md.append("해당 페이지에 연결된 미확인 필드: "+str(len(unknown))+"개 (중복 참조 포함).")
        for s in actual_pages[pid]["sections"]:
            if s["status"]=="UNKNOWN":md.append("- "+s["section"]+": "+s["reason"])
        entries.append({"id":pid,"reading":[{"claim":k,"text":v} for k,v in p["prose"]],"knowledge":p["knowledge"],"method_refs":p["methods"],"catalog_pages":[catalog[x] for x in p["catalog"]],"unknown_refs":[[x["record"],x["field"]] for x in unknown]})
    md+=["","## 3. 근거와 근거 등급"]
    for cid,z in sorted(claims.items()):
        md+=["","**"+cid+" — "+z["kind"]+"**",z["statement"]]
        for e in z["evidence"]:
            a=next((v for v in anchors.values() if v.get("location")==e["location"] and v["id"].startswith("D03:"+e["source"]+":")),None)
            require(a is not None,"source anchor "+cid)
            md.append("- "+a["path"]+" @ "+a["ref"]+" / "+a["location"]+" / blob "+a["blob"])
    d=load(ROOT/"results/D03/scope_FURNITURE-01.json");q=load(ROOT/"results/E03/query_trial.json")
    unknown=[{"record":i,"field":f,**z} for i,r in recs.items() for f,z in r["fields"].items() if z["status"]=="UNKNOWN"]
    require(len(unknown)==594 and all(x["reason"] and x["resume"] for x in unknown),"unknown preservation")
    require({i for i,r in recs.items() if r["template"]=="knowledge"}=={i for e in plan["entries"] for i in e["knowledge"]},"all seven knowledge records")
    md+=["","## 4. 미확인 및 격리 원장","- 승인 162개 모두 유지; 현재 범위 내 이관 누락 0. 전역 연구 분모 미측정.","- 594개 UNKNOWN은 dictionary.json의 unknown_ledger에서 이유와 재개 조건을 조회한다.","- 실제 실패 재현, 명시적 반례의 누락, 재질 배정·개별 UV·PZ 치수·설치·게임 검증은 미확인.","- C05 질문 시험은 5 PASS / 5 PARTIAL 유지."]
    md.append("- 격리: "+d["dispositions"]["quarantine"]["id"]+" / "+d["dispositions"]["quarantine"]["reason"])
    for x in d["dispositions"]["hold"]:md.append("- 보류: "+x)
    for x in d["dispositions"]["remaining"]:md.append("- 미조사: "+x)
    for x in q["missing_knowledge"]:md.append("- 후속 연구: "+x["topic"]+" — "+x["action"])
    book={"scope":plan["scope_id"],"revision":rid,"policy":plan["policy"],"pages":actual_pages,"entries":entries,"methods":methods,"record_index":recs,"claims":claims,"source_anchors":anchors,"links_bidirectional":[list(x) for x in sorted(graph)],"unknown_ledger":unknown,"outside_approved_scope":d["dispositions"],"global_coverage":"UNMEASURED","question_trial":{"counts":q["counts"],"missing_knowledge":q["missing_knowledge"]}}
    write_json(views/"dictionary.json",book)
    (views/"dictionary.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    return {"pages":len(actual_pages),"new_pages":len(entries),"method_definitions":len(methods),"method_applications":sum(len(x["applications"]) for x in methods.values()),"knowledge_records":7,"claims":len(claims),"unknown":len(unknown),"all_links":len(graph),"historical_views_equivalent":6,"actual_failure_records":0}
def main():
    plan=load(ROOT/"results/E05/dictionary_plan.json");old=load(ROOT/"results/E03/pilot_plan.json");prev=load(ROOT/"results/E04/batch_plan.json")
    require(gitblob((ROOT/"results/E05/dictionary_plan.json").read_bytes())==gitblob(git("show","HEAD:project/encyclopedia/v2/results/E05/dictionary_plan.json")),"working plan")
    pins=verify_e03(old)
    for x in prev["extra_pins"]+plan["extra_pins"]:
        b=git("show",x["ref"]+":"+x["path"]);require(gitblob(b)==x["blob"] and gitblob((REPO/x["path"]).read_bytes())==x["blob"],"pin "+x["path"])
        pins.append({"path":x["path"],"ref":x["ref"],"blob":x["blob"],"sha256":sha256(b)})
    m=load(ROOT/"results/D05/approved_set_FURNITURE-01.json");a=load(ROOT/"results/D05/approval.json");c=load(ROOT/"results/E01/field_mapping.json")
    require(plan["parent_revision"]==PARENT and plan["input_head"]==BASE and plan["scope_id"]==m["scope_id"]==a["scope_id"] and plan["approval_ref"]==a["id"] and plan["destination"]==a["destination"] and plan["views"]==a["views"],"scope gate")
    require(set(plan["selected_ids"])==set(a["approved_candidate_ids"]+a["necessary_support_ids"]),"approval membership")
    require(gitblob(git("show",BASE+":"+plan["destination"]))==plan["initial_db"]["blob"],"parent blob")
    path=REPO/plan["destination"];require(path.resolve()==(ROOT/"data/encyclopedia.sqlite").resolve(),"path")
    db=connect(path);rid=plan["revision"];prior=db.execute("SELECT revision_id FROM current_revision").fetchone()[0]
    if prior==PARENT:
        require(sha256(path.read_bytes())==plan["initial_db"]["sha256"] and fingerprint(db)==plan["initial_db"]["fingerprint"],"parent db")
    else:require(prior==rid,"unexpected current")
    history={r:snapshot(db,r) for r in HISTORY}
    anchors=[json.loads(x) for (x,) in db.execute("SELECT anchor_json FROM target WHERE revision_id=? AND target_kind='external' ORDER BY target_id",(PARENT,))]
    def run():return _write(db,c,m,a,MANIFEST,rid,True,plan["selected_ids"],plan,anchors,copy_pages)
    first=run();fp=fingerprint(db)
    require(run()["idempotent"] and fingerprint(db)==fp,"idempotence")
    require(all(snapshot(db,r)==history[r] for r in HISTORY),"immutable history")
    require(all(rows(db,t,rid)==rows(db,t,PARENT) for t in RESEARCH_TABLES),"approved data exact equality")
    # All old pages retain their exact mapping, not only counts.
    for table in ("page","page_section","page_record"):
        cols=[r[1] for r in db.execute("PRAGMA table_info("+table+")") if r[1]!="revision_id"]
        oldrows=set(rows(db,table,PARENT));newrows=set(rows(db,table,rid))
        require(oldrows<=newrows,"historical page mapping")
    require(db.execute("SELECT parent_revision FROM revision WHERE revision_id=?",(rid,)).fetchone()==(PARENT,) and db.execute("SELECT count(*) FROM revision").fetchone()==(3,),"lineage")
    require(db.execute("SELECT numerator,denominator,ratio FROM coverage WHERE revision_id=? AND metric_id='MIGRATION'",(rid,)).fetchone()==(162,162,1.0),"approval denominator")
    require(db.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not db.execute("PRAGMA foreign_key_check").fetchall(),"integrity")
    summary=build_book(db,plan,c,m)
    # Real file backup -> independent restored file -> logical verification.
    with tempfile.TemporaryDirectory() as td:
        backup=Path(td)/"backup.sqlite";restored=Path(td)/"restored.sqlite"
        b=sqlite3.connect(backup);db.backup(b);b.close()
        import shutil
        shutil.copyfile(backup,restored)
        r=connect(restored)
        require(fingerprint(r)==fp and r.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not r.execute("PRAGMA foreign_key_check").fetchall(),"actual restore")
        require(r.execute("SELECT count(*) FROM current_page").fetchone()==(15,) and r.execute("SELECT revision_id FROM current_revision").fetchone()==(rid,),"restore reader")
        r.close()
        restore={"backup_bytes":backup.stat().st_size,"backup_sha256":sha256(backup.read_bytes()),"restored_sha256":sha256(restored.read_bytes()),"logical_fingerprint":fp,"integrity":"ok","page_count":15}
    db.close()
    receipt={"unit_id":"E05","revision":rid,"parent_revision":PARENT,"summary":summary,"counts":{"records":162,"slots":1664,"known":1070,"unknown":594,"links":88,"cases":7,"pages":15},"source_pins":pins,"history":history,"history_unchanged":True,"equal_approved_tables":list(RESEARCH_TABLES),"coverage":[162,162,1.0],"idempotence":True,"restore":restore,"db_blob":gitblob(path.read_bytes()),"db_sha256":sha256(path.read_bytes()),"db_bytes":path.stat().st_size,"fingerprint":fp,"sqlite":sqlite3.sqlite_version,"limits":["First approved batch only; global coverage unmeasured.","Nine new page mappings; E04 views retained as equivalent snapshots. No extra knowledge record or new raw assets.","Failure section explicitly unknown; no actual failure/reproduction record. S12 missing direct part/method application, known limitations retained.","C05 question 5 PASS/5 PARTIAL unchanged; no new game/editor/user test or independent audit."]}
    write_json(ROOT/"results/E05/execution.json",receipt)
    print("E05_RESULT "+encode({k:v for k,v in receipt.items() if k!="source_pins"}),flush=True)
if __name__=="__main__":main()
