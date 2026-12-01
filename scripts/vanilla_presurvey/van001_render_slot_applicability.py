"""Classify the locked VAN-001 ledgers without opening or rendering game assets."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path("project/research_scope/vanilla/VAN001")
SCOPE_ZIP = "6dfdeffb90490f1a017d661574303c716f3a067730bb91d937d669e75a7725a1"
PLAN_ZIP = "fae6175034520837ca7bc4d939a0f12c6660eb48d25687267b25c29bf0a50108"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def encode(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def checked_zip(path,expected):
    require(sha(path.read_bytes())==expected,"locked ZIP SHA-256")
    z = ZipFile(path)
    require(len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None,"ZIP member integrity")
    return z


def ledger(z,name,pin):
    raw = z.read(name+".jsonl")
    require(sha(raw)==pin["sha256"],"ledger digest "+name)
    out = [json.loads(line) for line in raw.splitlines()]
    require(len(out)==pin["rows"],"ledger rows "+name)
    return out


def unique(rows,key):
    index = {key(r):r for r in rows}
    require(len(index)==len(rows),"duplicate ledger key")
    return index


def classify(scope_zip,plan_zip,out):
    plan = json.loads((ROOT/"EXECUTION_PLAN_V1.json").read_bytes())["census"]["summary"]
    with checked_zip(scope_zip,SCOPE_ZIP) as scope,checked_zip(plan_zip,PLAN_ZIP) as archive:
        source = unique(ledger(scope,"source_scope",plan["locked_ledgers"]["source"]),lambda row:row["path"])
        slots = ledger(scope,"render_slots",plan["locked_ledgers"]["render"])
        options = unique(ledger(scope,"declared_options",plan["locked_ledgers"]["rules"]),
                         lambda row:(row["path"],row["rule"],row["option"]))
        found = {n:ledger(archive,n,plan["ledgers"][n]) for n in (
            "batch_queue","render_candidates","model_candidates","option_candidates","core_references","texture_candidates")}
    unique(slots,lambda row:row["case_id"])
    models = unique(found["model_candidates"],lambda row:row["path"])
    declarations = unique(found["option_candidates"],lambda row:(row["path"],row["rule"],row["option"]))
    require(set(options)==set(declarations),"option ledger coverage")
    queue = [r for r in found["batch_queue"] if r["lane"]=="RENDER"]
    batches = {}
    cursor=0
    for i,r in enumerate(queue,1):
        require(r["start"]==cursor and r["batch_id"]==f"RENDER-{i:04d}","render batch order")
        batch = slots[cursor:cursor+r["count"]]
        ids = [s["case_id"] for s in batch]
        require(len(ids)==r["count"] and sha(encode(ids))==r["unit_ids_sha256"],"render batch membership")
        for j,cid in enumerate(ids):
            batches[cid]=dict(batch=r["batch_id"],unit_id=f'{r["batch_id"]}:{j:04d}',ordinal=j)
        cursor+=r["count"]
    require(cursor==len(slots)==len(found["render_candidates"])==15284 and len(queue)==120,"fixed render denominator")
    references=defaultdict(list)
    for row in found["core_references"]:
        references[row["source"]].append(row)
    textures=unique(found["texture_candidates"],lambda row:row["path"])

    def dependencies(paths):
        missing=set()
        review=set()
        material=set()
        visited=set()
        while paths:
            path=paths.pop()
            if path in visited:
                continue
            visited.add(path)
            for edge in references[path]:
                kind=edge["relation"]
                if kind not in ("parent","face_texture","texture_slot"):
                    continue
                target=edge.get("target")
                if edge["status"]=="PRESENT" and target:
                    if kind=="parent":
                        paths.append(target)
                    elif target in textures:
                        material.add(target)
                elif edge["status"]=="UNRESOLVED" and kind=="parent":
                    missing.add(kind+":"+str(edge["raw"]))
                elif edge["status"]=="UNRESOLVED":
                    review.add(kind+":"+str(edge["raw"]))
        return sorted(missing),sorted(review),material

    counters=Counter()
    traits=Counter()
    per_group=defaultdict(Counter)
    rows=[]
    for slot,geom in zip(slots,found["render_candidates"]):
        group,path,key,view,cid=(slot[k] for k in ("group","path","key","view","case_id"))
        require(sha(encode([group,path,key,view]))==cid==geom["case_id"] and geom["group"]==group and path in source,
                "slot identity/order")
        labels=[]
        if group=="MODEL":
            represented=[models[path]]
        elif group=="STATE_OPTION":
            row=declarations[(path,*key)]
            represented=[row]
            labels.append(options[(path,*key)]["form"])
        else:
            require(group=="MULTIPART_ASSEMBLY" and slot["canonical_option_index"]==0,"scope group")
            represented=[declarations[(path,rule,0)] for rule in slot["matched_rules"]]
            labels.append("multipart_canonical")
        require(sum(r["faces"] for r in represented)==geom["faces"],"candidate face count")
        if geom["elements"]:
            labels.append("single_element" if geom["elements"]==1 else "multiple_elements")
        if any(r["provider"] and r["provider"]!=r["model"] for r in represented):
            labels.append("parent_provider")
        missing,review,material=dependencies([r["model"] for r in represented])
        missing += sorted({r["model"] for r in represented if r["model"] not in source})
        if any(textures[p]["animation_declared"] for p in material):
            labels.append("declared_animation_reference")
        if len(material)>1:
            labels.append("multiple_declared_texture_references")
        disposition=("DEPENDENCY_MISSING_OR_UNRESOLVED" if missing else
                     "NO_GEOMETRY_CANDIDATE" if not geom["faces"] else
                     "UNRESOLVED_TEXTURE_REFERENCE_REVIEW" if review else "REQUIRES_SOURCE_CAPABILITY_CHECK")
        counters[disposition]+=1
        per_group[group][disposition]+=1
        traits.update(set(labels))
        rows.append(dict(**slot,**batches[cid],disposition=disposition,input_candidate=geom["faces"]>0 and not missing and not review,
                         geometry=geom,labels=sorted(set(labels)),known_dependency_issues=missing,texture_reference_review=review,
                         approval="HOLD",render_support="UNVERIFIED",independent_oracle="UNVERIFIED",rendered=False))
    out.mkdir(exist_ok=False,parents=True)
    raw=b"".join(encode(row)+b"\n" for row in rows)
    (out/"slots.jsonl").write_bytes(raw)
    summary=dict(slots=len(rows),batches=len(queue),ledger_dispositions=dict(counters),
                 groups={name:dict(counts) for name,counts in sorted(per_group.items())},
                 overlapping_metadata_labels=dict(traits),input_candidates=sum(r["input_candidate"] for r in rows),
                 positive_geometry=sum(r["geometry"]["faces"]>0 for r in rows),
                 without_geometry=sum(not r["geometry"]["faces"] for r in rows),
                 source_capability_unverified=len(rows),render_support_confirmed=0,independent_oracle_confirmed=0,
                 unsupported_confirmed=0,rights_hold=len(rows),rendered=0,unclassified_ledger_slots=0,
                 slots_sha256=sha(raw))
    (out/"summary.json").write_bytes(encode(summary)+b"\n")
    print(json.dumps(summary,sort_keys=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("scope","plan","out"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    classify(args.scope,args.plan,args.out)
