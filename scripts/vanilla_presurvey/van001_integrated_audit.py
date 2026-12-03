"""P02 same-DB bounded four-lane integration audit. No research authorization."""
import json
from collections import Counter,defaultdict
import design_contract as c
from van001_model_domain import ORDER,snapshot_id
from van001_preflight import reader,reject
from mcfr import research_db as dbapi
def req(v,m):c.require(v,m)
def audit(db,root,sid,results):
    stats=Counter()
    by_lane=defaultdict(dict)
    for v in results:
        q=json.loads(v["actual_json"]);u=q["unit"];snap=snapshot_id(v["attempt_id"],q)
        req(u["key"] not in by_lane[u["lane"]],"duplicate root identity")
        by_lane[u["lane"]][u["key"]]=snap
    req({k:len(v) for k,v in by_lane.items()}=={"MODEL":64,"TEXTURE":64,"STATE":64,"SEMANTIC":64},"integration denominator")
    req(set(by_lane["MODEL"])==set(by_lane["SEMANTIC"]),"shared model sample mismatch")
    def same_rows(t,a,b):
        def get(s):
            return sorted(c.canonical({k:v for k,v in x.items() if k!="snapshot_id"}) for x in c.rows(db,"SELECT * FROM "+t+" WHERE snapshot_id=?",(s,)))
        x,y=get(a),get(b);req(x==y,"cross-domain row drift "+t);return len(x)
    for p,a in by_lane["MODEL"].items():
        b=by_lane["SEMANTIC"][p]
        for t in ORDER:
            if t not in ("analysis_snapshot","object_evidence"):stats["model_semantic_rows"]+=same_rows(t,a,b)
        stats["model_semantic_pairs"]+=1
    def option_projection(s):
        result={}
        sql="""SELECT o.rule_ordinal,o.option_ordinal,o.model_raw,o.x_rotation,o.y_rotation,o.uvlock,o.weight,r.asset_path model_path,p.asset_path provider_path,m.resolution provider_resolution
        FROM state_option o JOIN research_object r ON r.snapshot_id=o.snapshot_id AND r.object_id=o.model_id
        JOIN model_definition m ON m.snapshot_id=o.snapshot_id AND m.object_id=o.model_id
        LEFT JOIN research_object p ON p.snapshot_id=m.snapshot_id AND p.object_id=m.provider_id
        WHERE o.snapshot_id=?"""
        for row in c.rows(db,sql,(s,)):
            k=(row["rule_ordinal"],row["option_ordinal"]);req(k not in result,"duplicate option")
            result[k]=row
        return result
    for p,s in by_lane["STATE"].items():
        normalized=option_projection(s);transformed={}
        for r in c.rows(db,"SELECT snapshot_id FROM analysis_snapshot WHERE snapshot_id LIKE ? ORDER BY snapshot_id",(s+":option:%",)):
            a=r["snapshot_id"];q=option_projection(a);req(len(q)==1 and not set(q)&set(transformed),"duplicate transform")
            transformed.update(q)
        req(normalized==transformed,"state option projection drift")
        stats["state_option_pairs"]+=len(normalized)
        for a in c.rows(db,"SELECT * FROM state_application WHERE snapshot_id=?",(s,)):
            k=(a["rule_ordinal"],a["option_ordinal"]);o=normalized[k];t=json.loads(a["transform_json"])
            req(a["selection_status"]=="UNRESOLVED" and (t["x"],t["y"],int(t["uvlock"]),t["weight"]["weight"],t["model_path"],t["provider"])==(o["x_rotation"],o["y_rotation"],o["uvlock"],o["weight"],o["model_path"],o["provider_path"]),"state candidate transform mismatch")
            stats["state_application_links"]+=1
        stats["state_source_pairs"]+=1
    sql="""SELECT t.*,o.asset_release,o.asset_path,s.attempt_id FROM texture_definition t
    JOIN research_object o USING(snapshot_id,object_id) JOIN analysis_snapshot s USING(snapshot_id)"""
    grouped=defaultdict(list)
    for v in c.rows(db,sql):grouped[(v["asset_release"],v["asset_path"])].append(v)
    for key,vs in grouped.items():
        req(key[0]==sid and len({c.canonical([v[k] for k in ("width","height","color_mode","animation_json","sidecar_release","sidecar_path")]) for v in vs})==1,"texture identity drift")
        lanes={v["attempt_id"].split(":")[1].split("-")[0] for v in vs}
        stats["texture_distinct_paths"]+=1
        if len(lanes)>1:stats["cross_lane_texture_paths"]+=1;stats["cross_lane_texture_rows"]+=len(vs)
        if "TEXTURE" in lanes and len(lanes)>1:stats["standalone_texture_links"]+=1
    req(stats["model_semantic_pairs"]==64 and stats["state_source_pairs"]==64 and stats["state_option_pairs"]>0 and stats["standalone_texture_links"]>0,"cross-domain sample lacks overlap")
    req(not c.rows(db,"SELECT 1 FROM research_object WHERE asset_release IS NOT NULL AND asset_release<>?",(sid,)),"foreign release")
    req(not c.rows(db,"SELECT 1 FROM claim WHERE certainty='CONFIRMED' OR review_status='PASS'") and not c.rows(db,"SELECT 1 FROM technique WHERE disposition<>'CANDIDATE'"),"claim promotion")
    claims=c.rows(db,"SELECT claim_id FROM claim")
    req(claims and all(not c.claim_rights_allowed(db,v["claim_id"],None) for v in claims),"rights gate")
    stats["rights_blocked_claims"]=len(claims)
    # The actual exported confirmed knowledge must remain empty; raw internal SQL view is not an approval.
    export=c.export(db,reader(root),confirmed_only=True,release=sid)
    req(not export["items"],"confirmed knowledge leak")
    stats["confirmed_export_items"]=len(export["items"])
    req(not c.export(db,reader(root),confirmed_only=False,release=sid,allowed_releases=set())["items"],"release isolation leak")
    stats["release_isolation"]=1
    return stats
