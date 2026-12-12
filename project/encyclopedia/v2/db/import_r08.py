"""One approved R08 batch only. Copy existing sealed snapshots, never relax schema."""
import hashlib, json, os, shutil, sqlite3, subprocess, tempfile
from pathlib import Path
from collections import Counter
from contextlib import closing
from init_db import ROOT, connect, encode, load
from validate import TYPES, obligation, nested_refs, require
from read_encyclopedia import Reader, markdown

DIR=ROOT/"results/F01/R08"
CANON=ROOT/"data/encyclopedia.sqlite"
VIEW=ROOT/"data/views"
P=load(DIR/"preflight.json")
A=load(DIR/"approval.json")
C=load(DIR/"integration_candidates.json")
R=P["revision"]; OLD=P["parent"]; S=P["scope"]; AID=A["id"]
RIGHT="rights-r08-derived-01"
TABLES=("member_disposition","target","record","record_role","field_slot","claim_detail","field_claim","typed_link","case_context","case_asset","page","page_section","page_record","denominator","denominator_item")
def blob(p):
    data=Path(p).read_bytes()
    return hashlib.sha1(("blob "+str(len(data))+"\0").encode()+data).hexdigest()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def one(db,sql,args=()):return db.execute(sql,args).fetchone()
def counts(db,r):
    return {**{t:one(db,"SELECT count(*) FROM "+t+" WHERE revision_id=?",(r,))[0] for t in ("record","page","claim_detail","typed_link","field_slot")},
            **dict(db.execute("SELECT value_status,count(*) FROM field_slot WHERE revision_id=? GROUP BY value_status",(r,)))}
def hist(db):
    ids=[x[0] for x in db.execute("SELECT revision_id FROM revision WHERE revision_id<>?",(R,))]
    return {r:{t:sorted(encode(list(x)) for x in db.execute("SELECT * FROM "+t+" WHERE revision_id=?",(r,))) for t in ("revision",)+TABLES} for r in ids}
def snapshot(db):
    return hashlib.sha256(encode([list(x) for x in db.iterdump()]).encode()).hexdigest()
def integrity(db):
    require(db.execute("PRAGMA integrity_check").fetchall()==[("ok",)],"integrity")
    require(not db.execute("PRAGMA foreign_key_check").fetchall(),"foreign keys")
def copy_table(db,t):
    cols=[x[1] for x in db.execute("PRAGMA table_info("+t+")")]
    require(cols[0]=="revision_id","copy layout")
    rest=cols[1:]
    select=["?" if x=="approval_id" else x for x in rest]
    db.execute("INSERT INTO "+t+"("+",".join(cols)+") SELECT ?,"+",".join(select)+" FROM "+t+" WHERE revision_id=?",[R]+([AID] if "approval_id" in rest else [])+[OLD])
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def pin_key(a):return (a.get("repository","sanato-nb/Minecraft_Furniture_Style_Research"),a["ref"],a["path"],a["blob"])
def check_pin(a):
    repo,ref,path,expected=pin_key(a)
    if repo=="sanato-nb/Minecraft_Furniture_Style_Research":
        p=subprocess.run(["git","rev-parse",ref+":"+path],capture_output=True,text=True)
        return p.returncode==0 and p.stdout.strip()==expected
    return pin_key(a) in {pin_key(x) for x in P["external_verified"]} and repo=="terrarium-earth/Handcrafted"
def candidate_review():
    require(blob(DIR/"integration_candidates.json")==P["proposal_blob"]==A["candidate_pin"]["blob"],"proposal pin")
    require(A["candidate_ids"]==[c["candidate_id"] for c in C["candidates"]] and len(A["candidate_ids"])==len(set(A["candidate_ids"]))==42,"approval exact set")
    require(A["proposal_id"]==C["proposal_id"] and A["destination"]==C["destination"] and A["views"]==C["views"],"approval destination")
    require(A["actor"]=="user" and A["id"]=="F01-R08-USER-APPROVAL-20261207","approval")
    require(all(u["value"] is None and u["status"]=="UNKNOWN" for u in C["unknown_fields"]),"unknown values")
    verified={}; included=[]; held={}
    for c in C["candidates"]:
        anchors=c["evidence_anchors"]
        check=[c["source_candidate"]]+anchors
        for a in check:
            k=pin_key(a)
            if k not in verified:verified[k]=check_pin(a)
        if not anchors or any(not verified[pin_key(a)] for a in check):
            held[c["candidate_id"]]="source pin unresolved: "+", ".join(a["path"] for a in check if not verified[pin_key(a)])
        else:included.append(c)
    return included,held,verified
def condition(text,status,claims,reason):
    return {"condition":text,"scope":"F01-R08-DERIVED-01-r1","claim_refs":claims,"status":status,"reason":reason}
def apply(db, selected, held, inject=False):
    require(Path(one(db,"PRAGMA database_list")[2]).resolve()!=CANON.resolve(),"scratch only")
    sid=one(db,"SELECT schema_id FROM revision WHERE revision_id=?",(OLD,))[0]
    manifest=blob(DIR/"preflight.json")
    prior=one(db,"SELECT input_manifest_blob,state,parent_revision FROM revision WHERE revision_id=?",(R,))
    if prior:
        require(prior==(manifest,"SEALED",OLD) and one(db,"SELECT revision_id FROM current_revision WHERE scope_id=?",(S,))==(R,),"idempotent identity")
        return "IDEMPOTENT"
    require(one(db,"SELECT revision_id FROM current_revision WHERE scope_id=?",(S,))==(OLD,),"current baseline")
    defs={}
    for t,k,typ,rule,enum in db.execute("SELECT template_id,field_id,logical_type,rule,enum_json FROM field_def WHERE schema_id=?",(sid,)):
        defs.setdefault(t,{})[k]=(typ,rule,json.loads(enum) if enum else None)
    existing={x[0] for x in db.execute("SELECT record_id FROM record WHERE revision_id=?",(OLD,))}
    owners={c["candidate_id"]:c["proposed_owner_record"] for c in selected}
    new={c["proposed_owner_record"] for c in selected if c["action"]=="NEW_LINK"}
    require(not new&existing,"new IDs collide")
    require(all(c["proposed_owner_record"] in existing for c in selected if c["action"]=="EXTEND"),"missing extension target")
    facts={c["candidate_id"]:"claim-"+c["candidate_id"].lower()+"-source" for c in selected}
    deriv={c["candidate_id"]:"claim-"+c["candidate_id"].lower()+"-guidance" for c in selected}
    support=set(facts.values())|set(deriv.values())|{RIGHT}
    require(not support&(existing|new),"support collisions")
    records=new|support
    db.execute("BEGIN IMMEDIATE")
    try:
        db.execute("INSERT INTO approval VALUES(?,?,?,?,?,?,?,?)",(AID,S,A["candidate_pin"]["blob"],manifest,A["destination"],A["views"],A["allowed_action"],encode(A)))
        db.executemany("INSERT INTO approval_member VALUES(?,?,?)",[(AID,x,"preserved previous approved record") for x in sorted(existing)]+[(AID,x,"R08 authorized derived knowledge or necessary claim/rights support") for x in sorted(records)])
        db.execute("INSERT INTO revision(revision_id,scope_id,schema_id,approval_id,parent_revision,created_at,input_manifest_blob) VALUES(?,?,?,?,?,?,?)",(R,S,sid,AID,OLD,"2026-12-07",manifest))
        for t in TABLES:copy_table(db,t)
        def target(id,data):
            db.execute("INSERT OR IGNORE INTO target VALUES(?,?,'external',?)",(R,id,encode(data)))
        target(AID,{"source":"results/F01/R08/approval.json","blob":blob(DIR/"approval.json"),"scope":A["proposal_id"]})
        # Expand only the existing B03 decision anchor set, from the exact pinned public source.
        decision_path=ROOT/"results/B03/judgment_requirements.json"
        require(blob(decision_path)=="ce8cfd4f6028a6968cf447801dd9b086ed3a2ee8","B03 decision source pin")
        decisions={x["id"]:x for x in load(decision_path)["decisions"]}
        for decision in sorted({z for c in selected for z in c["field_draft"]["synthesis.decision_refs"]}):
            require(decision in decisions,"unknown B03 decision")
            target(decision,{"source":"results/B03/judgment_requirements.json","ref":"3c5cf2bfa70cd1998e2dd46a4ecd2e6523c169da","blob":blob(decision_path),"locator":decision,"question":decisions[decision]["question"]})
        anchors={}
        for c in selected:
            for a in [c["source_candidate"]]+c["evidence_anchors"]:
                k=pin_key(a); aid="r08-anchor-"+hashlib.sha256(encode(k).encode()).hexdigest()[:24]
                anchors[k]=aid; target(aid,{**a,"verification":"pinned public source identity; not new raw asset analysis"})
        for x in sorted(records):
            db.execute("INSERT INTO member_disposition VALUES(?,?,?,'INCLUDED',NULL)",(R,AID,x))
            db.execute("INSERT INTO target VALUES(?,?,'record',NULL)",(R,x))
        def add_record(i,t,subject,prov):
            role=one(db,"SELECT field_kind FROM template_def WHERE schema_id=? AND template_id=?",(sid,t))[0]
            db.execute("INSERT INTO record(revision_id,schema_id,record_id,template_id,endpoint_kind,subject_ref,rights_ref,provenance_json) VALUES(?,?,?,?,?,?,?,?)",(R,sid,i,t,role,subject,RIGHT,encode(prov)))
            db.execute("INSERT INTO record_role VALUES(?,?,?,?,?)",(R,sid,i,t,role))
        def slot(i,t,k,v,claims,update=False):
            typ,rule,enum=defs[t][k]; known=v is not None
            if known:
                require(TYPES[typ](v) and (enum is None or v in enum),"field shape "+i+" "+k)
                refs=list(nested_refs(v))+([v] if typ=="ref" else v if typ=="ref_list" else [])
                require(all(one(db,"SELECT 1 FROM target WHERE revision_id=? AND target_id=?",(R,z)) for z in refs),"reference "+i+" "+k)
            vals=("APPLICABLE" if known else "UNDETERMINED","RESEARCHED" if known else "NOT_RESEARCHED","KNOWN" if known else "UNKNOWN",encode(v) if known else None,None if known else "승인 범위의 근거에서 값 또는 적용성을 확정하지 못함",None if known else "필요할 때 해당 근거/대상 확인","PRESENT" if known else "NOT_INSPECTED","NOT_REVIEWED")
            if update:
                db.execute("UPDATE field_slot SET applicability=?,research_state=?,value_status=?,value_json=?,reason=?,resume_condition=?,source_presence=?,review_state=? WHERE revision_id=? AND record_id=? AND field_id=?",(*vals,R,i,k))
            else:db.execute("INSERT INTO field_slot VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",(R,sid,i,t,k,*vals))
            if known:db.executemany("INSERT OR IGNORE INTO field_claim VALUES(?,?,?,?)",[(R,i,k,z) for z in claims])
        def fill(i,t,v,claims):
            require(set(v)<=set(defs[t]),"field ids "+i)
            for k,(typ,rule,enum) in defs[t].items():
                require(not obligation(rule,v) or v.get(k) is not None,"required value "+i+" "+k)
                slot(i,t,k,v.get(k),claims)
        add_record(RIGHT,"rights",S,{"approval":AID,"scope":A["proposal_id"],"raw_assets":False,"private":False})
        fill(RIGHT,"rights",{"evidence.rights_id":RIGHT,"evidence.allowed_action":"canonical_import_of_factual_derived_rows","evidence.destination_scope":A["destination"]+" and authorized derived views only","evidence.rights_status":"ALLOWED","evidence.rights_basis":[AID]},[])
        # First establish all endpoints (claims are separate from knowledge).
        for c in selected:
            cid=c["candidate_id"]; owner=owners[cid]
            if owner in new:add_record(owner,"knowledge",owner,{"candidate":cid,"approval":AID,"source":c["source_candidate"],"unknown_fields":c["field_draft"]["synthesis.open_questions"],"claim_refs":[facts[cid],deriv[cid]],"production_validated":False})
            for cl in (facts[cid],deriv[cid]):add_record(cl,"claim",owner,{"candidate":cid,"approval":AID,"bounded":True})
        for c in selected:
            cid=c["candidate_id"]; owner=owners[cid]; draft=c["field_draft"]
            src=[anchors[pin_key(a)] for a in c["evidence_anchors"]]
            for cl,kind,statement,ar in [(facts[cid],"SOURCE",draft["synthesis.summary"],src),(deriv[cid],"INFERRED",draft["synthesis.application_guidance"],src+[anchors[pin_key(c["source_candidate"])]])]:
                evidence=[{"source":z,"location":"pinned source/report; see target anchor","kind":"historical_report" if kind=="SOURCE" else "bounded_synthesis"} for z in ar]
                db.execute("INSERT INTO claim_detail VALUES(?,?,?,?,?)",(R,cl,statement,"HISTORICAL_REPORTED_SOURCE" if kind=="SOURCE" else "BOUNDED_PRODUCTION_GUIDANCE",encode(evidence)))
                fill(cl,"claim",{"evidence.claim_id":cl,"evidence.subject_field_ref":owner,"evidence.evidence_kind":kind,"evidence.evidence_refs":ar,"evidence.actor":"historical research reports / R04-R08 synthesis","evidence.applicable_scope":c["title"]+"; "+str(draft["synthesis.limitations"]),"evidence.certainty":"BOUNDED_DRAFT","evidence.historical_status":"source identity checked, historical report-derived; no new production verification","evidence.value_status":"KNOWN"},[])
        for c in selected:
            cid=c["candidate_id"]; owner=owners[cid]; d=c["field_draft"]; cl=[facts[cid],deriv[cid]]
            related=sorted({owners.get(z,z) for z in d["synthesis.related_knowledge_refs"] if owners.get(z,z) in existing|new and owners.get(z,z)!=owner})
            related_methods=[z for z in d["synthesis.related_method_refs"] if z in existing]
            questions=[condition(q["id"],"UNKNOWN",[],q["reason"]+"; "+q["resume"])|{"value":None} for q in d["synthesis.open_questions"]]
            lim=[condition(str(d["synthesis.limitations"]),"BOUNDED",cl,"historical report / no current production proof")]
            app=[condition(c["title"],"BOUNDED",cl,"selected historical sources and derived production guidance")]
            vals={"synthesis.knowledge_id":owner,"synthesis.topic_ref":owner,"synthesis.summary":d["synthesis.summary"],"synthesis.application_guidance":d["synthesis.application_guidance"],"synthesis.claim_refs":cl,"synthesis.decision_refs":d["synthesis.decision_refs"],"synthesis.applicability":app,"synthesis.limitations":lim,"synthesis.open_questions":questions,"synthesis.synthesis_status":"BOUNDED"}
            if related:vals["synthesis.related_knowledge_refs"]=related
            if related_methods:vals["synthesis.related_method_refs"]=related_methods
            if c["action"]=="NEW_LINK":
                fill(owner,"knowledge",vals,cl)
            else:
                # Preserve old values and old claim associations, append only approved new evidence.
                for k in ("synthesis.summary","synthesis.application_guidance","synthesis.claim_refs","synthesis.decision_refs","synthesis.applicability","synthesis.limitations","synthesis.open_questions","synthesis.related_knowledge_refs","synthesis.related_method_refs"):
                    if k not in vals:continue
                    status,v=one(db,"SELECT value_status,value_json FROM field_slot WHERE revision_id=? AND record_id=? AND field_id=?",(R,owner,k))
                    old=json.loads(v) if status=="KNOWN" else None
                    nv=vals[k]
                    if isinstance(nv,str):nv=(old+"\n\n" if old else "")+c["title"]+": "+nv
                    elif isinstance(nv,list):
                        nv=list(old or [])+[x for x in nv if x not in (old or [])]
                    slot(owner,"knowledge",k,nv,cl,True)
        if inject:raise RuntimeError("R08 rollback injection")
        # Existing section structure unchanged; append records to summary sections.
        page_specs={x["draft_id"]:x for x in C["proposed_new_pages"]}
        for c in selected:
            page=c["proposed_page"]; owner=owners[c["candidate_id"]]
            if page in page_specs:
                spec=page_specs[page]; page="dict:r08:"+page.removeprefix("new:")
                if not one(db,"SELECT 1 FROM page WHERE revision_id=? AND page_id=?",(R,page)):
                    db.execute("INSERT INTO page VALUES(?,?,?,?,?,?)",(R,sid,page,spec["kind"],spec["title"],owner))
                    for (sec,) in db.execute("SELECT section_id FROM section_def WHERE schema_id=? AND page_kind=?",(sid,spec["kind"])).fetchall():
                        db.execute("INSERT INTO page_section VALUES(?,?,?,?,?,?,?)",(R,page,sid,spec["kind"],sec,"BOUNDED" if sec in ("identity","summary","evidence","related","quality") else "UNKNOWN","R08 보고서 파생 지식; 구체 대상/게임 검증은 별도"))
            for sec in ("summary","evidence"):
                if not one(db,"SELECT 1 FROM page_section WHERE revision_id=? AND page_id=? AND section_id=?",(R,page,sec)):continue
                for rid in ([owner] if sec=="summary" else [facts[c["candidate_id"]],deriv[c["candidate_id"]]]):
                    ordinal=one(db,"SELECT coalesce(max(ordinal),-1)+1 FROM page_record WHERE revision_id=? AND page_id=? AND section_id=?",(R,page,sec))[0]
                    db.execute("INSERT OR IGNORE INTO page_record VALUES(?,?,?,?,?)",(R,page,sec,rid,ordinal))
        db.execute("INSERT INTO denominator VALUES(?,?,?)",(R,"R08_CANDIDATES","42 approved candidate dispositions, not global knowledge completeness"))
        db.executemany("INSERT INTO denominator_item VALUES(?,?,?,?,?,?,?)",[(R,"R08_CANDIDATES",cid,"INCLUDED" if cid in owners else "HOLD",1,int(cid in owners),held.get(cid)) for cid in A["candidate_ids"]])
        db.execute("UPDATE revision SET state='SEALED' WHERE revision_id=?",(R,))
        integrity(db)
        seq=one(db,"SELECT coalesce(max(sequence),0)+1 FROM publication WHERE scope_id=?",(S,))[0]
        db.execute("INSERT INTO publication VALUES(?,?,?,?,?)",(S,seq,R,"2026-12-07",encode({"approval":AID,"candidate_blob":A["candidate_pin"]["blob"],"included":list(owners),"held":held})))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return "WRITTEN"

def run():
    require(digest(CANON)==P["baseline_sha256"] and blob(CANON)==P["baseline_git_blob"],"baseline pin")
    selected,held,verified=candidate_review()
    require(selected,"nothing verified")
    with tempfile.TemporaryDirectory(prefix="r08-scratch-") as tmp:
        scratch=Path(tmp)/"encyclopedia.sqlite";shutil.copyfile(CANON,scratch)
        with closing(connect(scratch)) as db:
            integrity(db); before=counts(db,OLD); oldhist=hist(db); fp=snapshot(db)
            require(before["record"]==162 and before["page"]==15 and before["UNKNOWN"]==594,"baseline counts")
            try:apply(db,selected,held,True)
            except RuntimeError as e:require(str(e)=="R08 rollback injection","unexpected failure")
            else:raise AssertionError("injection did not fail")
            require(snapshot(db)==fp,"rollback changed logical DB")
            require(apply(db,selected,held)=="WRITTEN","write")
            after=counts(db,R); fp=snapshot(db)
            require(apply(db,selected,held)=="IDEMPOTENT" and snapshot(db)==fp,"idempotence")
            require(hist(db)==oldhist,"sealed historical rows changed")
            integrity(db)
            read=Reader(db); old=Reader(db,revision=OLD)
            require(read.revision==R and len(old.pages)==15,"reader revision")
            # Existing original pages are preserved as prior snapshot.
            require(set(old.pages)<=set(read.pages),"lost page")
            outcomes=[]
            new_records={}
            all_claims={}
            for c in selected:
                pid=c["proposed_page"]
                if pid.startswith("new:"):pid="dict:r08:"+pid.removeprefix("new:")
                page=read.page(pid); owner=c["proposed_owner_record"]
                require(owner in page["records"],"reader missing "+owner)
                record=page["records"][owner]
                require(record["fields"]["synthesis.summary"]["status"]=="KNOWN","summary unreadable")
                for q in c["field_draft"]["synthesis.open_questions"]:
                    require(any(x["condition"]==q["id"] and x["status"]=="UNKNOWN" and x.get("value") is None for x in record["fields"]["synthesis.open_questions"]["value"]),"unknown lost "+q["id"])
                cid=c["candidate_id"]; cs=["claim-"+cid.lower()+"-source","claim-"+cid.lower()+"-guidance"]
                require(all(x in page["claims"] for x in cs),"claim unavailable")
                new_records[owner]=record
                all_claims.update({k:page["claims"][k] for k in cs})
                outcomes.append({"candidate_id":cid,"record_id":owner,"page_id":pid,"status":"INCLUDED","claims":cs})
            require(len(outcomes)==len(selected),"candidate read count")
            all_out=outcomes+[{"candidate_id":cid,"status":"HOLD","reason":reason} for cid,reason in held.items()]
            index=read.index()
            data={"revision":R,"parent_revision":OLD,"scope":S,"status":"BOUNDED_APPROVED_DERIVED","index":index,"records":new_records,"claims":all_claims,"candidate_dispositions":all_out,"unknown_fields":C["unknown_fields"],"historical_view":"dictionary.json (E05 snapshot, not current)","limits":"Historical report-derived knowledge and bounded inference; not new production validation."}
            md=["# R08 보완 백과사전 — "+R,"","기존 15개 페이지는 정본 조회에서 유지. 이 문서는 추가·확장 지식의 실제 SQLite 열람 결과이며 기존 dictionary.md는 E05 역사 열람본.",""]
            for rid,rec in sorted(new_records.items()):
                fld=rec["fields"]
                md.extend(["## "+rid,"",str(fld["synthesis.summary"]["value"]),"","### 제작 판단",str(fld["synthesis.application_guidance"]["value"]),"","### 한계와 미확인",str(fld["synthesis.limitations"]["value"]),str(fld["synthesis.open_questions"]["value"]),"","근거 주장: "+", ".join(fld["synthesis.claim_refs"]["value"]),""])
            md.extend(["## 출처 주장",""]+[f"- {k}: {v['historical_kind']} / {v['statement']} / {encode(v['evidence'])}" for k,v in sorted(all_claims.items())])
            anchor_ids={a["source"] for claim in all_claims.values() for a in claim["evidence"]}
            data["source_anchors"]={x:json.loads(one(db,"SELECT anchor_json FROM target WHERE revision_id=? AND target_id=?",(R,x))[0]) for x in sorted(anchor_ids)}
            md.extend(["","## 원문 위치",""]+[f"- {k}: {encode(v)}" for k,v in sorted(data["source_anchors"].items())])
            # Verify actual backup/restore and existing reader against sealed copy.
            backup=Path(tmp)/"backup.sqlite"
            with closing(connect(backup)) as dst:db.backup(dst)
            with closing(connect(backup)) as restore:
                integrity(restore);require(snapshot(restore)==fp and Reader(restore).index()==index,"backup restore")
            receipt={"status":"PASS_SCOPED_IMPORT" if not held else "PARTIAL_SCOPED_IMPORT","revision":R,"parent":OLD,"approval":AID,"proposal_blob":P["proposal_blob"],"preflight_blob":blob(DIR/"preflight.json"),"execution_commit":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID"),"sqlite_version":sqlite3.sqlite_version,"before":before,"after":after,"included":len(selected),"held":held,"candidate_dispositions":all_out,"source_pins_checked":len(verified),"source_pin_failures":sum(not x for x in verified.values()),"checks":{"integrity":"ok","foreign_keys":0,"rollback":True,"idempotence":True,"historical_rows_unchanged":True,"backup_restore":True,"reader_current_and_prior":True,"unknown_conditions_preserved":True},"unknown_stage_fields":len(C["unknown_fields"]),"official_F01":"PARTIAL","production_validated":False}
            require(digest(CANON)==P["baseline_sha256"],"canonical modified before publication")
            dump(VIEW/"r08_dictionary.json",data)
            (VIEW/"r08_dictionary.md").write_text("\n".join(md)+"\n",encoding="utf-8")
            dump(VIEW/"r08_index.json",index);(VIEW/"r08_index.md").write_text(markdown(index),encoding="utf-8")
            (VIEW/"CURRENT.md").write_text("# 현재 정본 "+R+"\n\n- [전체 색인](r08_index.md)\n- [보완 백과사전](r08_dictionary.md)\n- [E05 역사 열람본](dictionary.md)\n- 전체 정본 페이지는 기존 db/read_encyclopedia.py index/page로 조회.\n",encoding="utf-8")
        # Scratch verified, then replace only the approved destination.
        shutil.copyfile(scratch,CANON)
        receipt["output_db_sha256"]=digest(CANON);receipt["output_db_blob"]=blob(CANON)
        dump(DIR/"execution.json",receipt)
        (DIR/"summary.md").write_text("# F01-R08 실제 이관\n\n"+receipt["status"]+"\n\n- 포함 "+str(len(selected))+"/42, 보류 "+str(len(held))+"\n- 새 개정 "+R+"\n- 기록/페이지 "+str(after["record"])+"/"+str(after["page"])+"\n- 기존 개정 보존, 원자성/무결성/백업복구/실제 reader 확인.\n- F01 공식 PARTIAL; 신규 제작/원본/비공개 자료 제외.\n",encoding="utf-8")
        print(json.dumps(receipt,ensure_ascii=False))
if __name__=="__main__":run()
