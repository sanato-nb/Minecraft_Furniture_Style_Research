"""Review more source-ledger evidence against the verified Bulk15 address partition."""
import argparse
import csv
import gzip
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import apply_3b_increment as increment
from checkpoint_3b_bulk15 import write_json
from organize_3b_bulk12 import Evidence, encoded, get_json_value, pointer_tokens, readonly, require, sha
from organize_3b_bulk15 import Crosswalks, UNKNOWN, matches, pair, raw_scalar, subset

prefix="org3bv"
TARGET_SOURCES=(757,1389,2138,2139,2140,2141,2474,2644,2645)
increment.STAGES[16]=("org3bu",prefix,"15")
CONTRACTS={
    "PINNED_PROVIDER_BINDING":"Match the reported face and texture alias to an independently pinned leaf and effective geometry provider.",
    "PINNED_UV_BATCH_RECORD":"Match the complete texture rectangle or PNG record to its upstream measurement batch and exact original PNG.",
    "PINNED_MULTIPART_APPLY":"Match each retained multipart rule, condition and apply object against an independent pinned source snapshot.",
    "PINNED_PROVIDER_REUSE":"Corroborate provider geometry and reuse with the original model and the complete retained geometry ledger.",
    "RETAINED_UV_PROJECTION":"Match a duplicate exact UV projection by pinned blockstate, model, template and face.",
}


class EvidencePass:
    def __init__(self,e,folder):
        self.e=e
        self.cross=Crosswalks(e,folder)
        self.c=e.conn
        self.measurements=defaultdict(list)
        for sid in range(2640,2644):
            o=e.obj(sid)
            if o["errors"]:
                continue
            for section in ("original_PNG_records","UV_rectangle_records"):
                for n,r in enumerate(o[section]):
                    p=r.get("full_source_path",r.get("source_PNG_path"))
                    pin=(p,r["git_blob_sha"])
                    if e.pinned(*pin):
                        self.measurements[pin,tuple(r.get("original_explicitUV",()))].append(([sid,section,n],r))
        self.projection=defaultdict(list)
        for locator,r in e.rows((759,)):
            key=subset(r,("blockstate","variant_key","leaf_model","parent_template","local_face","texture_id","uv"))
            self.projection[key].append((locator,r))
        self.provider_counts=Counter(subset(r,("geometry_provider_path","geometry_provider_sha"))
                                     for _,r in e.rows((1394,)) if r["geometry_provider_sha"])
        self.raw_states=defaultdict(list)
        for pin,records in self.cross.g_rows.items():
            if "/blockstates/" in pin[0]:
                self.raw_states[pin].extend(records)
        for sid in (2675,):
            for i,r in enumerate(e.obj(sid)["originals"]):
                pin=subset(r,("full_source_path","git_blob_sha"))
                if e.pinned(*pin):
                    self.raw_states[pin].append(([sid,"originals",i],r["original"]))

    def table(self,sid,r):
        if sid in (2138,2139,2140,2141):
            pin=pair(self.e,r)
            g=self.cross.geometry(pin) if pin else None
            if g and g[2] and g[2][0][0]==r["provider_path"] and r["provider_sha"] in ("",g[2][0][1]):
                provider=g[2][0]
                n=int(r["element_index"])
                f=r["face_direction"]
                binds=self.cross.texture_binding(pin,provider,f,n)
                if binds:
                    aliases,tex,face,refs=binds
                    if encoded(face)==encoded(json.loads(r["face_raw_json"])) and face["texture"]==r["face_texture_original"]:
                        return "PINNED_PROVIDER_BINDING",[*pin,*provider,n,f,*tex],{
                            "texture_alias_chain":"->".join(aliases),"resolved_source_texture_path":tex[0]},refs
        if sid==1389:
            provider=subset(r,("provider_path","provider_sha"))
            original=self.cross.original(provider) if self.e.pinned(*provider) else None
            if original and "elements" in original[1] and self.provider_counts[provider]:
                elements=original[1]["elements"]
                fields={"element_declarations":len(elements),"face_declarations":sum(len(el["faces"]) for el in elements),
                        "leaf_applied_instances":self.provider_counts[provider]}
                return "PINNED_PROVIDER_REUSE",list(provider),fields,{"provider_definition":original[0],"geometry_ledger":[1394]}
        if sid==757:
            k=subset(r,("blockstate","variant_key","model","parent_template","local_face","texture_id","model_uv"))
            choices=self.projection[k]
            if len(choices)!=1:
                return
            key=subset(r,("blockstate","variant_key","model","parent_template","element_index","local_face","texture_id"))
            source=self.cross.tex03_state.get(key)
            if not source:
                return
            ref,s=source
            path="1.21.11/assets/minecraft/blockstates/"+s["blockstate"]+".json"
            if not self.e.pinned(path,s["blockstate_blob_sha1"]) or s["template_blob_sha1"]!=r["user_template_git_blob_sha1"]:
                return
            p=self.cross.pin("1.21.11/assets/minecraft/textures/block/"+s["texture_id"]+".png")
            mref,m=choices[0]
            if p and m["source_face_UV_rotation_deg"]==r["face_uv_rotation_deg"] and m["alpha0_mapping_equals_unmirrored_mask"]=="true":
                vals={"world_face_after_blockstate_y":m["world_face_projection"],
                      "projected_face_after_blockstate_y":m["world_face_projection"],
                      "projected_cullface_after_blockstate_y":m["world_cullface_projection"]}
                if (m["mirror_x"],m["mirror_y"])==(r["uv_x_reversed"],r["uv_y_reversed"]):
                    vals["new_mask_alpha0_UV_recheck"]=m["alpha0_count"]
                return "RETAINED_UV_PROJECTION",[path,s["blockstate_blob_sha1"],s["model_blob_sha1"],s["template_blob_sha1"],*p,*key],vals,{"state":[*ref],"uv_projection":[*mref]}
        return None

    def nested(self,sid,ptr):
        tokens=pointer_tokens(ptr)
        o=self.e.obj(sid)
        if sid in (2644,2645) and len(tokens)>2 and tokens[0]=="records":
            r=o["records"][int(tokens[1])]
            pin=(r.get("full_source_path",r.get("source_PNG_path")),r["git_blob_sha"])
            peers=self.measurements[pin,tuple(r.get("original_explicitUV",()))]
            if len(peers)==1 and encoded(peers[0][1])==encoded(r):
                return "PINNED_UV_BATCH_RECORD",[*pin,r.get("original_explicitUV"),*tokens[2:]],{"measurement_batch":peers[0][0]}
        if sid==2474 and len(tokens)>=4 and tokens[0].isdigit() and tokens[1]=="source_rules":
            r=o[int(tokens[0])]
            pin=subset(r,("full_source_path","source_blob_sha"))
            source=self.raw_states[pin]
            rules=r["source_rules"]
            if not source or any(encoded(item[1].get("multipart"))!=encoded(rules) for item in source):
                return None
            n=int(tokens[2])
            match=rules[n]
            opts=match["apply"] if isinstance(match["apply"],list) else [match["apply"]]
            if all(self.cross.pin("1.21.11/assets/minecraft/models/block/"+a["model"].removeprefix("minecraft:block/")+".json") for a in opts):
                return "PINNED_MULTIPART_APPLY",[*pin,n,match.get("when"),[a["model"] for a in opts],*tokens[3:]],{"source_definition":source[0][0]}
        return None


def review(base,work,destination):
    e=Evidence(base)
    x=EvidencePass(e,destination.parent)
    cache=sqlite3.connect(work)
    targets=TARGET_SOURCES
    new=[]
    queue=(f"select source_id,section,locator,column_index,pointer,value,bulk11_status from decision "
           f"where hold is not null and source_id in ({','.join('?' for sid in targets)}) order by 1,2,3,4,5")
    for a in cache.execute(queue,targets):
        sid,sec,loc,i,ptr,value,status=a
        if value is None or UNKNOWN.search(str(value).strip('"')):
            continue
        if sec=="table":
            fields,archive=e.table(sid)
            r=archive[loc]
            found=x.table(sid,r)
            if not found:
                continue
            contract,key,vals,ref=found
            field=fields[i]
            if (field not in vals or not matches(value,raw_scalar(vals[field])) or value!=r[field]):
                continue
            key.append(field)
        else:
            found=x.nested(sid,ptr)
            if not found:
                continue
            contract,key,ref=found
            require(encoded(get_json_value(e.obj(sid),pointer_tokens(ptr)))==value,("JSON source value changed",sid,ptr))
        new.append([*a,contract,key,ref])
    print("follow-up corroborated",len(new),flush=True)
    destination.mkdir(parents=True,exist_ok=True)
    write_json(destination/"followup_candidates.json",new)


def build(base,work,package,out,baseline_receipt):
    old=json.loads(baseline_receipt.read_text())
    require(old["bulk"]==15 and sha(base)==old["result_sha256"],"verified Bulk15 baseline")
    rows=json.loads((package/"followup_candidates.json").read_text())
    with readonly(base) as db:
        sources={sid:(path,stage,blob) for sid,path,stage,blob in db.execute("select id,path,stage,git_blob from source")}
    lookup={tuple(r[:5]):r for r in rows}
    require(len(lookup)==len(rows),"unique follow-up candidates")
    stages=Counter(sources[r[0]][1] for r in rows)
    per_contract=Counter(r[7] for r in rows)
    per_source=Counter((r[0],r[1]) for r in rows)
    source_ids={r[0] for r in rows}
    for r in rows:
        for k,v in r[9].items():
            if k=="source_definitions":
                source_ids.update(a[0] for a in v)
            else:
                source_ids.add(v[0])
    d=package/"increment.jsonl.gz"
    with d.open("wb") as raw, gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0) as z:
        for r in rows:
            z.write((encoded(r)+"\n").encode())
    manifest={"bulk":16,"total":old["total"],"previous_remaining":old["remaining"],"new":len(rows),
              "remaining":old["remaining"]-len(rows),"identified":old["identified"]+len(rows),
              "sqlite_version":sqlite3.sqlite_version,"baseline_sha256":old["result_sha256"],
              "baseline_bytes":base.stat().st_size,"delta_sha256":sha(d),
              "source_blobs":{str(s):sources[s][2] for s in sorted(source_ids)},
              "contracts":{k:CONTRACTS[k] for k in sorted(per_contract)}}
    from io import TextIOWrapper
    holds=Counter()
    residual=defaultdict(Counter)
    remaining_fields=Counter()
    reviewed_followup=0
    with readonly(work) as cache, (package/"remaining_addresses.csv.gz").open("wb") as raw, gzip.GzipFile(
            filename="",mode="wb",fileobj=raw,mtime=0) as z,TextIOWrapper(z,encoding="utf-8",newline="") as f:
        w=csv.writer(f)
        w.writerow(("source_id","section","locator","column_index","pointer","hold_reason"))
        for r in cache.execute("""select source_id,section,locator,column_index,pointer,hold from decision
                               where hold is not null order by 1,2,3,4,5"""):
            reviewed_followup+=r[0] in TARGET_SOURCES
            if tuple(r[:5]) not in lookup:
                sid,sec,*_,reason=r
                holds[reason]+=1
                residual[sid,sec][reason]+=1
                remaining_fields[sources[sid][1]]+=1
                w.writerow(r)
    require(sum(holds.values())==manifest["remaining"],"total and residual census")
    with (package/"remaining_by_source.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f)
        w.writerow(("source_id","path","stage","section","positions","hold_reasons_json"))
        w.writerows((i,*sources[i][:2],sec,sum(c.values()),encoded(c)) for (i,sec),c in sorted(residual.items()))
    write_json(package/"audit.json",{"new_by_field":stages,"new_by_contract":per_contract,
                                  "new_by_source":[[i,*sources[i][:2],sec,n] for (i,sec),n in sorted(per_source.items())],
                                  "held_by_reason":holds,"remaining_by_field":remaining_fields,
                                  "baseline_remaining_positions":manifest["previous_remaining"],"reviewed_followup_positions":reviewed_followup})
    manifest["result_sha256"]=increment.insert_increment(base,out,manifest,rows)
    manifest["result_bytes"]=out.stat().st_size
    write_json(package/"increment_manifest.json",manifest)
    print("applied follow-up",manifest["new"],manifest["result_sha256"],flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("review","build","apply","verify"))
    p.add_argument("base",type=Path)
    p.add_argument("package",type=Path)
    p.add_argument("--work",type=Path)
    p.add_argument("--out",type=Path)
    p.add_argument("--baseline-manifest",type=Path)
    a=p.parse_args()
    if a.action=="review":
        review(a.base,a.work,a.package)
    elif a.action=="build":
        build(a.base,a.work,a.package,a.out,a.baseline_manifest)
    else:
        m=json.loads((a.package/"increment_manifest.json").read_text())
        delta=a.package/"increment.jsonl.gz"
        require(m["bulk"]==16 and sha(delta)==m["delta_sha256"],"round and delta hashes")
        rows=increment.load_delta(delta)
        if a.action=="apply":
            print(increment.insert_increment(a.base,a.out,m,rows),flush=True)
        else:
            path=a.package/"verification.json"
            report=increment.verify(a.base,a.out,m,rows,path)
            with readonly(a.out) as db:
                addresses=set(increment.positions(db,prefix))
            with gzip.open(a.package/"remaining_addresses.csv.gz","rt",encoding="utf-8",newline="") as f:
                for r in csv.DictReader(f):
                    col=r["column_index"]
                    addresses.remove((int(r["source_id"]),r["section"],r["locator"],int(col) if col else None,r["pointer"] or None))
            require(not addresses,"residual address CSV")
            report["remaining_address_csv_verified"]=m["remaining"]
            report["sqlite_version"]=sqlite3.sqlite_version
            write_json(path,report)
            print("all follow-up residual addresses match",flush=True)

if __name__=="__main__":
    main()
