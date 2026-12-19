"""E04 complete approved batch, retain immutable pilot and render self-contained pages."""
import hashlib,json,sqlite3,subprocess
from pathlib import Path
from init_db import ROOT,load,encode,connect
from validate import require
from writer import _write
from migrate_pilot import verify as verify_e03,git,gitblob,sha256,REPO
from pilot_read import create_pages as pilot_pages,export_readback,fingerprint,slots

BASE="dcd39a502bf50c3630a2f7425cce2a790a211660"
PARENT="E03-FURNITURE-01-PILOT-1"
MANIFEST="33539fa2f14357aae2f8fb5a0985e3a7258d4589"
def snapshot(db,rid):
    out={}
    for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        cols=[r[1] for r in db.execute("PRAGMA table_info("+t+")")]
        if "revision_id" in cols:
            rows=db.execute("SELECT * FROM "+t+" WHERE revision_id=?",(rid,))
        elif t in ("scope","approval","approval_member","schema_catalog","template_def","field_def","template_endpoint","link_rule","link_endpoint","page_kind","section_def"):
            rows=db.execute("SELECT * FROM "+t)
        else:continue
        out[t]=sorted(encode(list(r)) for r in rows)
    return sha256(encode(out).encode())
def create_pages(db,c,plan,rid):
    pilot_pages(db,c,plan,rid)
    # Attach every relevant method application and its direct part/element evidence.
    # The actual link graph, not guessed part names, determines applicability.
    for p in plan["primary_pages"]:
        pid=p["id"]
        present={r[0] for r in db.execute("SELECT record_id FROM page_record WHERE revision_id=? AND page_id=?",(rid,pid))}
        for mid in p["methods"]:
            for app,part in db.execute("SELECT a.from_id,b.to_id FROM typed_link a JOIN typed_link b ON b.revision_id=a.revision_id AND b.from_id=a.from_id AND b.kind='method_on_subject' WHERE a.revision_id=? AND a.kind='uses_method' AND a.to_id=?",(rid,mid)):
                if part not in present:continue
                for sec in c["page_kinds"]:
                    if sec["kind"]!=p["kind"]:continue
                    for z in sec["sections"]:
                        if "method-application" not in z["record_templates"]:continue
                        key=z["section_id"]
                        if not db.execute("SELECT 1 FROM page_record WHERE revision_id=? AND page_id=? AND section_id=? AND record_id=?",(rid,pid,key,app)).fetchone():
                            n=db.execute("SELECT coalesce(max(ordinal),-1)+1 FROM page_record WHERE revision_id=? AND page_id=? AND section_id=?",(rid,pid,key)).fetchone()[0]
                            db.execute("INSERT INTO page_record VALUES(?,?,?,?,?)",(rid,pid,key,app,n))
                            db.execute("UPDATE page_section SET disposition='BOUNDED',explanation='Approved historical method application' WHERE revision_id=? AND page_id=? AND section_id=?",(rid,pid,key))
def cell(v):
    if v is None:return "미확인"
    return (v if isinstance(v,str) else encode(v)).replace("|","\\|").replace("\n"," ")
def catalog_views(db,plan,c,m):
    rid=plan["revision"];views=ROOT/"data/views"
    names={"v02":"바닐라 반 블록","af-chair":"AF 의자","hc-chair":"HC 의자","s12":"Macaw with_leg","s13":"Macaw center","offset":"상태별 요소 이동"}
    sections={"identity":"출처 및 버전","summary":"핵심 설명","evidence":"근거","quality":"검증","related":"관련 지식","object":"모델과 상태","observations":"관찰","structure":"형상·부품·치수","appearance":"재질·텍스처·UV","technique":"제작 기법","game":"설치와 게임","limits":"한계","principle":"원리","steps":"절차","alternatives":"반례와 대안","applications":"적용 사례"}
    allfields={r[0]:slots(db,rid,r[0]) for r in db.execute("SELECT record_id FROM record WHERE revision_id=?",(rid,))}
    claims={i:{"statement":s,"kind":k,"evidence":json.loads(e)} for i,s,k,e in db.execute("SELECT claim_id,statement,historical_kind,evidence_json FROM claim_detail WHERE revision_id=?",(rid,))}
    anchors={i:json.loads(a) for i,a in db.execute("SELECT target_id,anchor_json FROM target WHERE revision_id=? AND target_kind='external'",(rid,))}
    graph=list(db.execute("SELECT kind,from_id,to_id FROM link_bidirectional WHERE revision_id=? ORDER BY kind,from_id,to_id",(rid,)))
    result=[]
    for p in plan["primary_pages"]:
        pid=p["id"];name=pid.split(":")[-1];data=load(views/(name+".json"))
        ids=set(data["records"]);own=p["subject"]
        # Read page-owned data and referenced approved explanatory fields only.
        def val(i,k):return allfields[i].get(k,{}).get("value")
        def ref(i,k):return ", ".join(allfields[i].get(k,{}).get("claims",[])) or "—"
        own_knowledge=[i for i in p["knowledge"] if val(i,"synthesis.topic_ref")==own]
        if own=="offset":own_knowledge=["knowledge-af"]
        require(bool(own_knowledge),"missing own explanation "+pid)
        md=["# "+p["title"],"",f"정본 개정: {rid} · 승인된 역사 연구 범위. 직접 원본 이미지·현재 게임·사용자 검증을 수행하지 않았다.","","## 핵심 구조와 제작 판단"]
        evidence_ids=set()
        for i in own_knowledge:
            for k in ("synthesis.summary","synthesis.application_guidance","synthesis.comparison"):
                x=val(i,k);require(bool(x),"missing self-contained text "+i+"/"+k);md+=["",x+" ["+ref(i,k)+"]"];evidence_ids.update(allfields[i][k]["claims"])
            for k,label in (("synthesis.applicability","적용 조건"),("synthesis.limitations","한계")):
                for z in val(i,k) or []:md.append(f"- {label}: {z['condition']} ({z['reason']})")
        md+=["","## 사례별 버전과 상태"]
        for row in db.execute("SELECT case_id,subject_ref,state_ref,release_ref,environment_ref FROM case_context WHERE revision_id=? AND subject_ref=? ORDER BY case_id",(rid,own if own!="offset" else "af-chair")):
            case,sub,st,release,env=row
            md+=["",f"**{case}** · Minecraft {cell(val(release,'source.minecraft_version'))} · 원본 배포 버전 {cell(val(release,'source.source_version'))}"]
            for f,z in allfields[st].items():
                if z["status"]=="KNOWN":md.append("- "+f+": "+cell(z["value"])+" ["+", ".join(z["claims"])+"]")
        md+=["","## 형상 및 부품","모든 치수는 기록된 좌표계의 모델 단위다. 부품의 의미는 추정 상태를 별도로 표시한다.","","| 레코드 | 필드 | 값 | 단위 | 근거 |","|---|---|---|---|---|"]
        for i in sorted(ids):
            if data["records"][i]["template"] not in {"bounds-count","element","part","coordinate","connection"}:continue
            for f,z in allfields[i].items():
                if z["status"]=="KNOWN":
                    md.append("| "+i+" | "+f+" | "+cell(z["value"])+" | "+str(z["unit"] or "—")+" | "+", ".join(z["claims"])+" |")
                    evidence_ids.update(z["claims"])
        md+=["","## 제작 절차 및 적용 조건"]
        for mid in p["methods"]:
            require(mid in ids,"method absent "+pid)
            md+=["","### "+str(val(mid,"method.title")),str(val(mid,"method.principle"))+" ["+ref(mid,"method.principle")+"]"]
            for z in val(mid,"method.steps") or []:md.append("- "+z["step_id"]+". "+z["action"]+" — "+z["expected_output"]+" / 조건: "+", ".join(z["conditions"]))
            for k,label in (("method.prerequisites","선행 조건"),("method.applicability","적용 조건"),("method.limitations","제한")):
                for z in val(mid,k) or []:md.append("- "+label+": "+z["condition"])
            for z in val(mid,"method.parameters") or []:md.append("- 매개변수 "+z["parameter_id"]+": "+cell(z["value_or_range"])+" "+str(z["unit"])+" ("+z["scope"]+")")
            counter=val(mid,"method.counterexample_refs")
            md.append("- 반례/비교 사례: "+(", ".join(counter) if counter else "명시적 반례 레코드 미확인; 적용 조건 밖으로 일반화 금지."))
            evidence_ids.update(x for z in allfields[mid].values() for x in z["claims"])
        md+=["","## 재질·UV 및 관련 비교"]
        for i in p["knowledge"]:
            if i in own_knowledge:continue
            md+=["",str(val(i,"synthesis.summary") or "미확인")+" ["+ref(i,"synthesis.summary")+"]",str(val(i,"synthesis.application_guidance") or "미확인"),str(val(i,"synthesis.comparison") or "")]
            evidence_ids.update(x for z in allfields[i].values() for x in z["claims"])
        for i in sorted(ids):
            if data["records"][i]["template"] not in {"face","texture","material-assignment","texture-frame","atlas-region"}:continue
            for f,z in allfields[i].items():
                if z["status"]=="KNOWN":
                    md.append("- "+i+" / "+f+": "+cell(z["value"])+" ["+", ".join(z["claims"])+"]")
                    evidence_ids.update(z["claims"])
        # Every actual relation on the page, both orientations and exact endpoint.
        rel=[list(x) for x in graph if x[1] in ids and x[2] in ids]
        md+=["","## 관련 부품·기법의 연결"]
        for k,u,v in rel:
            if k in ("catalog_has_part","part_has_element","uses_method","method_on_subject","part_of","element_used_by","method_applications","subject_method_applications"):
                md.append("- "+u+" → "+k+" → "+v)
        if not any(k=="method_on_subject" for k,u,v in rel):md.append("- 이 사례에 직접 연결된 기법 적용 레코드는 미확인. 종합 설명의 비교 관계만 확인.")
        md+=["","## 개별 근거 및 적용 한계"]
        for i in sorted(evidence_ids):
            require(i in claims,"unresolved claim")
            z=claims[i];md+=["",f"**{i}** ({z['kind']}): {z['statement']}"]
            for e in z["evidence"]:
                a=next((v for v in anchors.values() if v.get("location")==e.get("location") and v["id"].startswith("D03:"+e["source"]+":")),None)
                require(a is not None,"source anchor "+i)
                md.append("- "+a["path"]+" @ "+a["ref"]+" / "+a["location"]+" / blob "+a["blob"])
        md+=["","## 미확인 정보","빈칸은 연구 중 채울 항목이며 완료로 계산하지 않는다. 현재 PZ 대응·Blockbench 내보내기·게임 충돌·설치·사용자 검수 미확인.","","| 레코드 | 필드 | 상태 | 이유 | 재개 조건 |","|---|---|---|---|---|"]
        unknown=0
        for i in sorted(ids):
            for f,z in allfields[i].items():
                if z["status"]!="KNOWN":
                    unknown+=1;md.append("| "+i+" | "+f+" | "+z["status"]+" | "+cell(z["reason"])+" | "+cell(z["resume"])+" |")
        for z in data["sections"]:
            if z["status"]=="UNKNOWN":md.append("- "+sections.get(z["section"],z["section"])+": "+z["reason"])
        data.update({"relations_bidirectional":rel,"evidence_trace":{i:claims[i] for i in sorted(evidence_ids)},"source_anchors":{i:z for i,z in anchors.items() if any(i.startswith("D03:"+e["source"]+":"+e["location"]+":") for j in evidence_ids for e in claims[j]["evidence"])},"self_contained":True,"unknown_slots":unknown})
        (views/(name+".md")).write_text("\n".join(md)+"\n",encoding="utf-8")
        (views/(name+".json")).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        result.append({"page":pid,"records":len(ids),"unknown_slots":unknown,"claims":len(evidence_ids),"relations":len(rel),"own_knowledge":own_knowledge,"explicit_method_application":any(k=="method_on_subject" for k,u,v in rel)})
    return result
def main():
    plan=load(ROOT/"results/E04/batch_plan.json")
    old=load(ROOT/"results/E03/pilot_plan.json");pins=verify_e03(old)
    for x in plan["extra_pins"]:
        raw=git("show",x["ref"]+":"+x["path"]);require(gitblob(raw)==x["blob"] and gitblob((REPO/x["path"]).read_bytes())==x["blob"],"extra pin "+x["path"])
        pins.append({"path":x["path"],"ref":x["ref"],"blob":x["blob"],"sha256":sha256(raw)})
    m=load(ROOT/"results/D05/approved_set_FURNITURE-01.json");a=load(ROOT/"results/D05/approval.json");c=load(ROOT/"results/E01/field_mapping.json")
    require(plan["parent_revision"]==PARENT and plan["scope_id"]==m["scope_id"]==a["scope_id"] and plan["approval_ref"]==a["id"] and plan["destination"]==a["destination"] and plan["views"]==a["views"],"scope")
    require(set(plan["selected_ids"])==set(a["approved_candidate_ids"]+a["necessary_support_ids"]) and set(plan["new_ids"])==set(old["not_attempted_ids"]),"approved partition")
    require(plan["input_head"]==BASE and gitblob(git("show",BASE+":"+plan["destination"]))==plan["initial_db"]["blob"],"parent blob")
    path=REPO/plan["destination"];require(path.resolve()==(ROOT/"data/encyclopedia.sqlite").resolve(),"path")
    db=connect(path);rid=plan["revision"];prior=db.execute("SELECT revision_id FROM current_revision").fetchone()[0]
    if prior==PARENT:
        require(sha256(path.read_bytes())==plan["initial_db"]["sha256"] and fingerprint(db)==plan["initial_db"]["fingerprint"],"parent database differs")
    else:require(prior==rid,"unexpected current revision")
    before=snapshot(db,PARENT)
    anchors=[json.loads(a) for (a,) in db.execute("SELECT anchor_json FROM target WHERE revision_id=? AND target_kind='external' ORDER BY target_id",(PARENT,))]
    # Preserve the exact E03 verified anchor metadata, not fresh unverified refs.
    def run():return _write(db,c,m,a,MANIFEST,rid,True,plan["selected_ids"],plan,anchors,create_pages)
    first=run();after=fingerprint(db)
    require(run()["idempotent"] and fingerprint(db)==after and snapshot(db,PARENT)==before,"idempotence/history")
    receipt=export_readback(db,plan,c,m)
    pages=catalog_views(db,plan,c,m)
    require(db.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not db.execute("PRAGMA foreign_key_check").fetchall(),"integrity")
    require(db.execute("SELECT parent_revision FROM revision WHERE revision_id=?",(rid,)).fetchone()==(PARENT,),"parent lineage")
    require(db.execute("SELECT count(*) FROM revision").fetchone()==(2,),"two immutable revisions")
    actual_links=set(db.execute("SELECT kind,from_id,to_id FROM link_bidirectional WHERE revision_id=?",(rid,)))
    require(all((l["kind"],l["from"],l["to"]) in actual_links and (l["inverse"],l["to"],l["from"]) in actual_links for l in m["links"]) and len(actual_links)==176,"bidirectional all")
    oldids=set(old["selected_ids"])
    dispositions=[{"id":i,"status":"INCLUDED","origin":"RETAINED_FROM_E03" if i in oldids else "NEW_E04","rights":"approved derived only"} for (i,) in db.execute("SELECT record_id FROM member_disposition WHERE revision_id=? AND status='INCLUDED' ORDER BY record_id",(rid,))]
    require(len(dispositions)==162 and sum(x["origin"]=="NEW_E04" for x in dispositions)==16,"dispositions")
    db.close()
    result={"unit_id":"E04","revision":rid,"parent_revision":PARENT,"counts":receipt["counts"],"coverage":receipt["coverage"],"row_dispositions":dispositions,"pages":pages,"source_pins":pins,"parent_snapshot_sha256":before,"parent_unchanged":True,"idempotence":True,"roundtrip":True,"bidirectional":176,"db_sha256":sha256(path.read_bytes()),"db_blob":gitblob(path.read_bytes()),"db_bytes":path.stat().st_size,"fingerprint":after,"sqlite":sqlite3.sqlite_version,"integrity":"ok","limitations":["Only first approved FURNITURE-01 batch; global coverage unmeasured.","Known historical reports and bounded interpretations, not current runtime confirmation.","S12 has no dedicated part/technique application record; some explicit counterexamples and UV/PNG/placement unknown. Missing field values retained, no unapproved facts added.","E03 C05 question trial 5 PASS/5 PARTIAL remains; E05 full knowledge dictionary and E06 full reader separate."]}
    out=ROOT/"results/E04/execution.json";out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("E04_RESULT "+encode({k:v for k,v in result.items() if k not in ("row_dispositions","source_pins")}),flush=True)
if __name__=="__main__":main()
