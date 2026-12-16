"""Revisit the retained ledgers affected by newly validated subject links."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

from checkpoint_3b_bulk15 import write_json
from organize_3b_bulk12 import encoded, require
from organize_3b_final import canonical, meaningful, mpath, subset
from integrate_3b_index import Integration
from subject_3b_index import SharedEvidence,SubjectIndex,verify_base


class Expansion:
    def __init__(self,idx):
        self.idx=idx
        self.e=idx.e
        self.rules=Integration(idx)
        self.c=idx.c
        self.ready=defaultdict(set)
        for pid,sid,field in self.c.execute("""select s.path,t.source_id,d.field from target_field t
             join subject_asset s on s.subject=t.subject and s.role='leaf'
             join decisions d on (d.source_id,d.section,d.locator,coalesce(d.column_index,-1),coalesce(d.pointer,''))=
                 (t.source_id,t.section,t.locator,t.column_index,t.pointer)
             where d.contract='INDEX_SOURCE_FACE'"""):
            self.ready[pid].add((sid,field))
        self.native_uv=defaultdict(list)
        self.native_png={}
        db=idx.x.i.native[435]
        for row in db.execute("select id,resource_id,minecraft,path,sha,hash_kind from texture"):
            i,resource,version,path,sha,kind=row
            self.native_png[str(i)]=(resource,version,path,sha,kind)
        for path,line,texture,uv,outcome,box,digest in db.execute("""
           select z.ledger_path,z.ledger_row,p.texture_id,p.uv,z.outcome,z.source_pixel_box,z.frame0_rgba_sha256
           from prior_zero_uv_support z join prior_face p using(ledger_path,ledger_row)"""):
            self.native_uv[str(texture),uv,outcome,box,digest].append((path,line))
        self.e.raw(435)

    def archived_r10(self):
        e = self.e
        report = e.obj(544)
        displays = {(row["minecraft"], row["item_id"]): loc for loc,row in e.table(201)[1].items()}
        cases = {}
        for loc,row in e.table(520)[1].items():
            if not row["finding"].startswith("DECLARATION_"):
                continue
            key = row["minecraft"],row["texture_id"],row["resource_id"],row["finding"]
            require(key not in cases, ("duplicate declared texture",key))
            cases[key] = loc
        require(len(cases)==report["target_ids"]==report["verified_ids"],"archived R10 declaration totals")
        captures = {}
        for version,sid in (("1.21.1",542),("1.21.11",543)):
            raw = e.decoded(sid)
            records = list(csv.DictReader(io.StringIO(raw.decode()),delimiter="\t"))
            scan = defaultdict(list)
            for line,row in enumerate(records,1):
                scan[row["kind"]].append((line,row))
            require(len({(r["kind"],r["case"],r["key"]) for r in records})==len(records),"R10 unique capture rows")
            totals = {"blocks":len(scan["BLOCK_SCAN"]),"items":len(scan["ITEM_SCAN"]),
                      "states":sum(int(r["value"]) for _,r in scan["BLOCK_SCAN"])}
            require({r["case"]:int(r["value"]) for _,r in scan["TOTAL"]}==totals,"R10 capture census")
            require(report["captures"][version]==dict(totals,rows=len(records),sha256=hashlib.sha256(raw).hexdigest()),
                    "R10 retained capture digest and reporting scope")
            items = defaultdict(dict)
            for line,row in scan["ITEM_SCAN"]:
                sprites,_ = row["value"].split("|")
                for sprite in filter(None,sprites.split(";")):
                    items[sprite][row["case"]] = line
            models = {(r["case"],r["key"]):(r["value"],line) for line,r in scan["PARTICLE_MODEL"]}
            particles = defaultdict(list)
            for line,row in scan["PARTICLE_EVENT"]:
                count,actual = row["value"].split("|")
                sprite,source = row["case"],row["key"]
                if int(count)>0 and actual==sprite:
                    state,model_line = models[sprite,source]
                    particles[sprite].append((source,state,int(count),line,model_line))
            captures[version] = sid,items,particles
        result = {}
        for (version,texture,sprite,finding),loc in cases.items():
            sid,item_map,particle_map = captures[version]
            items = sorted(item_map[sprite])
            seen = [item for item in items if (version,item) in displays]
            particles = sorted(particle_map[sprite])
            require(particles if finding=="DECLARATION_WITH_PARTICLE" else seen,("R10 retained corroboration",texture))
            refs = [[544],[520,loc]]
            refs += [[sid,item_map[sprite][item]] for item in items]
            refs += [[201,displays[version,item]] for item in seen]
            refs += [[sid,n] for particle in particles for n in particle[3:]]
            fields = {"result":"VERIFIED","item_quad_ids":";".join(items),"observed_item_display_ids":";".join(seen),
                      "break_particle_blocks_and_counts":" | ".join(f"{b}[{s}]={n}" for b,s,n,*_ in particles)}
            result[version,texture,sprite,finding] = fields,refs
        for name,field in (("item_quad_ids_matched","item_quad_ids"),("ids_with_item_display_evidence","observed_item_display_ids"),
                           ("ids_with_break_particle_events","break_particle_blocks_and_counts")):
            require(sum(bool(fields[field]) for fields,_ in result.values())==report[name], ("R10 aggregate",name))
        return result

    def fields(self,sid,row):
        if sid==1572:
            p=self.idx.vanilla_asset(row["source_path"],row["git_blob_sha"])
            if not p or p[2] not in self.ready or row["C_assignment"] not in ("ENTRY1","ENTRY2","ENTRY3","ENTRY4","ENTRY5"):
                return None
            r=self.rules
            geom=r.x.geometry(p[2:])
            rows=r.c_faces[p]
            if not geom or not geom[2] or not rows:
                return None
            q=self.idx.vanilla_asset(*geom[2][0])
            faces=geom[2][2]["elements"]
            all_faces={(k,l) for k,el in enumerate(faces) for l in el["faces"]}
            actual={(int(b["element_index"]),b["direction"]) for _,b in rows}
            if all_faces!=actual or len(actual)!=len(rows) or not all(b["geometry_path"]==q[2] and b["geometry_sha"]==q[3] for _,b in rows):
                return None
            fields={"C_applied_faces":len(rows),"C_explicit_uv_faces":sum("uv" in faces[i]["faces"][l] for i,l in actual),
                    "C_implicit_uv_key_absent_faces":sum("uv" not in faces[i]["faces"][l] for i,l in actual)}
            if all(t["texture_status"] in ("resolved","missing_slot") for _,t in rows):
                fields.update(C_bound_png_face_refs=sum(t["texture_status"]=="resolved" for _,t in rows),
                    C_template_unbound_face_refs=sum(t["texture_status"]=="missing_slot" for _,t in rows))
            node=self.idx.node("model","complete_c_face_census",(("leaf",p),("provider",q)),(row["C_assignment"],))
            refs=[ref for ref,_ in rows]+geom[3]["source_definitions"]
            return node,fields,refs,"INDEX_MODEL_GEOMETRY"
        if sid==545:
            key = subset(row,("minecraft","texture_id","resource_id","declaration"))
            hit = self.r10.get(key)
            if not hit:
                return None
            version,texture,sprite,finding = key
            node = self.idx._subject("archived_texture_display",version,sprite.split(":",1)[0],
                                     "R10_capture_and_readback",encoded([texture,sprite,finding]))
            return node,*hit,"INDEX_R10_ARCHIVED_CAPTURE"
        if sid==423:
            tid=row["texture_id"]
            pin=self.native_png.get(tid)
            if not pin:
                return None
            rs,ver,path,sha,kind=pin
            if rs!=row["resource_id"] or not(path and sha and ver):
                return None
            k=subset(row,("texture_id","uv","outcome","pixel_box","rgba_sha256"))
            refs=self.native_uv.get(k,())
            if not refs or row["frame"]!="0" or row["original_status"]!="ZERO_UV_AREA":
                return None
            # Native entry-02 cross-links explicitly retain each original contributing face.
            node=self.idx._subject("texture_frame",ver,rs.split(":",1)[0],"native_zero_uv_support",
                encoded([path,sha,kind,row["uv"],row["frame"],row["pixel_box"],row["rgba_sha256"]]))
            fields={"uv":row["uv"],"pixel_box":row["pixel_box"],"face_instances":len(set(refs))}
            return node,fields,[[435,p,n] for p,n in refs],"INDEX_NATIVE_RECORD"
        return None

    def run(self):
        for sid in (1572,423,545):
            if self.c.execute("select 1 from checkpoint where rule='affected-subject' and source_id=?",(sid,)).fetchone():
                continue
            if sid==545:
                self.r10 = self.archived_r10()
            fields,rows=self.e.table(sid)
            n=0
            new=[]
            cached={}
            for sec,loc,col,field,value in self.c.execute("""
                select section,locator,column_index,field,value from decisions where source_id=? and hold is not null""",(sid,)):
                if loc not in cached:
                    cached[loc]=self.fields(sid,rows[loc])
                hit=cached[loc]
                if not hit:
                    continue
                n+=1
                if field not in hit[1]:
                    continue
                node,expected,refs,contract=hit
                require(rows[loc][field]==value and fields[col]==field,("archived value drift",sid,loc,field))
                self.idx.observed(node,{field:expected[field]},refs)
                self.idx.target(node,(sid,sec,loc,col,None),field)
                if meaningful(value) and canonical(value,expected[field]):
                    record=self.c.execute("select kind,version,namespace,scope,canonical_key from subject where id=?",(node,)).fetchone()
                    new.append((contract,encoded([*record[:4],json.loads(record[4]),field]),
                          encoded({"references":sorted({tuple(r) for r in refs},key=encoded)}),sid,sec,loc,col))
            with self.c:
                self.c.executemany("""update decisions set contract=?,subject_key=?,evidence=?,hold=null,details=null,need=null
                   where (source_id,section,locator,column_index)=(?,?,?,?) and hold is not null""",new)
                self.c.execute("insert into checkpoint values(?,?,?,?)",("affected-subject",sid,self.e.info[sid][1],n))
            print("affected",sid,n,len(new),flush=True)


def run(base,index):
    verify_base(base)
    e=SharedEvidence(base)
    idx=SubjectIndex(e,index)
    ex=Expansion(idx)
    ex.run()
    c=idx.c
    # A disagreeing comparison is never overridden by a single matching observation.
    c.executescript("""drop table if exists competing_observation;
        create table competing_observation as select subject,predicate,count(distinct value) as variants from observation
        group by subject,predicate having count(distinct value)>1;
        create unique index competing_by_subject on competing_observation(subject,predicate);""")
    visits=[]
    for sid,sec,loc,col,ptr,p in c.execute("""select t.source_id,t.section,t.locator,t.column_index,t.pointer,t.predicate
         from competing_observation a join target_field t using(subject,predicate)
         join decisions d on (d.source_id,d.section,d.locator,coalesce(d.column_index,-1),coalesce(d.pointer,''))=
             (t.source_id,t.section,t.locator,t.column_index,t.pointer) where d.contract is not null"""):
        visits.append((sid,sec,loc,None if col==-1 else col,ptr or None,p))
    with c:
        for sid,sec,loc,col,ptr,p in visits:
            details=encoded({"indexed_predicate":p,"cause":"Different retained values in the same versioned subject and predicate."})
            c.execute("""update decisions set contract=null,subject_key=null,evidence=null,hold='CONFLICTING_RETAINED_EVIDENCE',
               details=?,need='Resolve competing retained observations under the exact indexed scope.'
               where source_id=? and section=? and locator=? and column_index is ? and pointer is ?""",(details,sid,sec,loc,col,ptr))
    report=idx.audit()
    report["accepted_demoted_by_index_conflict"]=len(visits)
    report["accepted_after_affected_pass"]=c.execute("select count(contract) from decisions").fetchone()[0]
    report["affected_source_ledgers"]=dict(c.execute("select source_id,considered from checkpoint where rule='affected-subject'"))
    report["structurally_closed"]="all applicable accepted groups have unique source evidence within their indexed scopes"
    write_json(index.with_name("index_audit_final.json"),report)
    print(report["accepted_after_affected_pass"],"final candidates",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("index",type=Path)
    a=p.parse_args()
    run(a.base,a.index)
