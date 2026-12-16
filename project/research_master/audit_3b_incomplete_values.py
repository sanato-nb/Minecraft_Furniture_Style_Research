"""Audit historical missing values independently from an asset's identity."""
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
    by_scope=Counter()
    by_field=Counter()
    ids=Counter()
    count=0
    with readonly(index) as c, (output/"incomplete_values_by_address.csv.gz").open("wb") as raw:
        with gzip.GzipFile(filename="",fileobj=raw,mode="wb",mtime=0,compresslevel=9) as z,io.TextIOWrapper(
                z,encoding="utf-8",newline="") as f:
            w=csv.writer(f)
            w.writerow(("source_id","section","locator","column_index","pointer","field","stored_status",
                        "subject_identity","investigation_scope","retained_separate_evidence"))
            old_sid=None
            for sid,sec,loc,col,ptr,field,value in c.execute("""select source_id,section,locator,column_index,pointer,field,value
                from decisions where hold='UNSPECIFIED_OR_INCOMPLETE_RESEARCH_VALUE'
                order by source_id,section,locator,column_index,pointer"""):
                scalar=json.loads(value) if ptr else value
                identity="not_determined_by_marker"
                alt=""
                if isinstance(scalar,str) and scalar.startswith("not_rechecked_"):
                    require(col is not None,"historical version marker expects table address")
                    if sid!=old_sid:
                        headers,rows=e.table(sid)
                        old_sid=sid
                    row=rows[loc]
                    require(headers[col]==field and row[field]==scalar,("exact archived historical marker",sid,loc,col))
                    path=row["source_path"]
                    blob=row["source_git_blob_sha"]
                    if e.pinned(path,blob):
                        identity="pinned_original_model"
                    if field=="v47_own_zero_thickness_elements" and row.get("v53_own_zero_thickness_elements","").isdigit():
                        alt="later_archived_own_element_count"
                    elif field=="v50_geometry_status" and row.get("v52_geometry_source_path") and row.get("v52_geometry_source_sha"):
                        provider=row["v52_geometry_source_path"]
                        provider_blob=row["v52_geometry_source_sha"]
                        if e.pinned(provider,provider_blob):
                            alt="later_pinned_geometry_provider"
                    scope="separate_retained_measurement_or_provider" if alt else "historical_revision_not_rechecked"
                elif scalar in ("not_declared","not declared","NOT_APPLICABLE") or (
                    scalar in ("null",None) and any(name in (field or ptr or "") for name in ("slot_rule_uvlock_declared","rotation_json"))):
                    scope="undeclared_or_not_applicable"
                elif scalar in ("null",None):
                    scope="missing_value_semantics_unverified"
                else:
                    scope="historical_observation_absent_or_unconfirmed"
                by_scope[scope]+=1
                ids[identity]+=1
                by_field[field or (ptr or "").split("/")[-1]]+=1
                count+=1
                w.writerow((sid,sec,loc,col,ptr,field,value,identity,scope,alt))
    require(count==34135,"incomplete-value audit census")
    write_json(output/"incomplete_value_review.json",{"positions":count,"by_scope":dict(by_scope),
        "identity_status":dict(ids),"by_field":dict(by_field),"values_replaced":0})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("baseline","index","out"):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    audit(a.baseline,a.index,a.out)
