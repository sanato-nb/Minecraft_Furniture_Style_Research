"""Distinguish retained observation scopes from unverified contradictions."""
import argparse
import csv
import gzip
import io
import json
from collections import Counter
from pathlib import Path

from checkpoint_3b_bulk15 import write_json
from organize_3b_bulk12 import readonly, require
from subject_3b_index import SharedEvidence
from resolve_3b_retained import verify_base


def audit(base,index,output):
    verify_base(base)
    e=SharedEvidence(base)
    late= {}
    for loc,r in e.table(2021)[1].items():
        key=r["model_path"],r["model_sha"]
        require(key not in late,("duplicate later F3 status",key))
        late[key]=(loc,r)
    counts=Counter()
    domains=Counter()
    with readonly(index) as c, (output/"retained_conflict_scope.csv.gz").open("wb") as raw:
        with gzip.GzipFile(filename="",fileobj=raw,mode="wb",mtime=0,compresslevel=9) as z,io.TextIOWrapper(
                z,encoding="utf-8",newline="") as f:
            w=csv.writer(f)
            w.writerow(("source_id","section","locator","column_index","pointer","field","scope_result","retained_references"))
            for sid,sec,loc,col,ptr,field,value,j in c.execute("""select source_id,section,locator,column_index,pointer,
                 field,value,details from decisions where hold='CONFLICTING_RETAINED_EVIDENCE'
                 order by source_id,section,locator,column_index,pointer"""):
                detail=json.loads(j)
                scope="same_scope_difference_not_established"
                refs=[]
                context=detail.get("subject_context",{})
                if sid in (2014,2020) and value in ("NO_NEW_VISUAL_OBSERVATION","PNG_FIRST_FRAME_NOT_VISUALLY_REVIEWED"):
                    old=e.table(sid)[1][loc]
                    key=old["model_path"],old["model_sha"]
                    h=late.get(key)
                    if h and e.pinned(*key) and (old[field]==value and
                        h[1]["F3_actual_game_renderer"]=="UNVERIFIED" and
                        h[1]["F3_source_observed"] in ("YES_8_CONTACT_SHEETS_ALL_PNG","NO_UNBOUND_TEMPLATE_F3_PENDING")):
                        scope="historical_observation_scope_confirmed"
                        refs=[(sid,loc),(2021,h[0])]
                if not refs and detail.get("compared_candidates"):
                    refs=[ref for r in detail["compared_candidates"] for ref in r["references"]]
                    scope="retained_comparison_requires_value_or_scope_resolution"
                if not refs and {"model_path","model_sha"} <= set(context) and e.pinned(context["model_path"],context["model_sha"]):
                    scope="model_pinned_field_scope_unconfirmed"
                name=(field or ptr or "").lower()
                domain=next((k for k,words in {
                    "uv_or_first_frame":("uv","png","rgba","alpha","color","texture","frame"),
                    "geometry_or_coordinate":("geom","face","rotation","bbox","vertex","position","provider","parent"),
                    "version_or_runtime":("runtime","render","version","observed","duration","condition"),
                }.items() if any(s in name for s in words)), "other")
                counts[scope]+=1
                domains[domain]+=1
                w.writerow((sid,sec,loc,col,ptr,field,scope,json.dumps(refs)))
    write_json(output/"retained_conflict_scope.json",{"positions":sum(counts.values()),"by_scope":dict(counts),
                                                        "by_field_scope":dict(domains),"source_values_overwritten":0})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("baseline","index","out"):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    audit(a.baseline,a.index,a.out)
