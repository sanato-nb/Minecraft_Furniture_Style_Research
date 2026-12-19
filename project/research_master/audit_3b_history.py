"""Audit historical 3-B assignment addresses, old cross-round conflicts and retained deltas."""
import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

from apply_3b_increment import load_delta, positions
from organize_3b_bulk12 import Evidence, encoded, readonly, require, sha
from organize_3b_final import BASE, TOTAL, verify_baseline


def distinct_research_addresses(db):
    for tag,table,field in (
        ("table","extraction_tabular_positions","column_index"),
        ("json","extraction_json_positions","pointer"),
    ):
        rows,unique=db.execute(f"""select sum(n),count(*) from
         (select count(*) n from {table} where role in ('V','C','R','K') group by source_id,section,locator,{field})""").fetchone()
        require(rows==unique,("historical research address duplicate",tag,rows,unique))
        yield tag,rows


def relation_tables(db):
    for n, in db.execute("select name from sqlite_schema where type='table' and name glob 'org3b?_*' order by name"):
        if not n.endswith(("_tabular","_json")):
            continue
        cols={r[1] for r in db.execute(f"pragma table_info({n})")}
        if {"subject_key","source_id","section","locator","contract","status"}<=cols:
            yield n,cols


def audit(base,out,archives):
    verify_baseline(base)
    e=Evidence(base)
    db=e.conn
    db.execute("pragma cache_size=-160000")
    require(sha(base)==BASE,"audit baseline")
    population=dict(distinct_research_addresses(db))
    require(sum(population.values())==TOTAL,"historical population")
    report={"complete":False,"extract_address_population":population}
    out.write_text(encoded(report)+"\n")
    # Check recorded historical assignment rows and report overlaps without modifying the historic relations.
    ledger=sqlite3.connect("")
    ledger.execute("pragma temp_store=file")
    ledger.execute("pragma journal_mode=off")
    ledger.executescript("""drop table if exists relation;
      create table relation(source_id integer,section text,locator text,kind text,address text,table_name text,key blob,
      primary key(source_id,section,locator,kind,address,table_name,key)) without rowid;""")
    totals={}
    duplicate_within=Counter()
    broken=Counter()
    for name,cols in relation_tables(db):
        json_address="pointer" in cols
        expanded="columns_json" in cols
        a="pointer" if json_address else "j.value" if expanded else "column_index"
        data= "json_each(t.columns_json) j" if expanded else None
        original="extraction_json" if json_address else "extraction_tabular"
        original_pk=" and p.pointer=t.pointer" if json_address else ""
        n=db.execute(f"""select count(*) from {name} t where not exists(select 1 from {original} p
              where (p.source_id,p.section,p.locator)=(t.source_id,t.section,t.locator){original_pk})""").fetchone()[0]
        if n:
            broken[name]+=n
        if expanded:
            bad=db.execute(f"""select count(*) from {name} t join extraction_section s using(source_id,section)
              join json_each(t.columns_json) j
              where j.type<>'integer' or j.value<0 or j.value>=json_array_length(s.fields)""").fetchone()[0]
        elif not json_address:
            bad=db.execute(f"""select count(*) from {name} t join extraction_section s using(source_id,section)
               where t.column_index<0 or t.column_index>=json_array_length(s.fields)""").fetchone()[0]
        else:
            bad=0
        if bad:
            broken[name]+=bad
        companion=","+data if expanded else ""
        q=f"select source_id,section,locator,?,cast({a} as text),?,subject_key from {name} t{companion}"
        count=db.execute(f"select count(*) from {name} t{companion}").fetchone()[0]
        with ledger:
            changes=ledger.total_changes
            ledger.executemany("insert or ignore into relation values(?,?,?,?,?,?,?)",((*r[:-1], hashlib.sha256(r[-1].encode()).digest()) for r in db.execute(q,("json" if json_address else "table",name))))
            accepted=ledger.total_changes-changes
        totals[name]=count
        if accepted!=count:
            duplicate_within[name]=count-accepted
        print(name,count,flush=True)
    report.update(assignment_cells_by_table=totals,invalid_old_addresses=broken,repeated_old_exact_same_table=duplicate_within)
    # Only flag addresses whose historical subject keys differ. Alternate references are audited as such.
    groups=ledger.execute("""select source_id,section,locator,kind,address,count(*),count(distinct key),group_concat(distinct table_name)
       from relation group by 1,2,3,4,5 having count(distinct key)>1""")
    conflicts=Counter()
    with out.with_name("historical_relation_review.csv").open("w",encoding="utf-8",newline="") as f:
        wr=csv.writer(f)
        wr.writerow(("source_id","section","locator","address_type","address","historical_rows","distinct_subject_keys","tables"))
        for r in groups:
            wr.writerow(r)
            conflicts[r[-1]]+=1
    report["distinct_subject_key_overlap"]=dict(conflicts)
    ledger.close()
    # Match Bulk13–16 delta relationships and their unchanged archived values to the current DB.
    last=Counter()
    checked_sources=set()
    record_cache={}
    for rnum,folder,prefix in zip((13,14,15,16),archives,("org3bs","org3bt","org3bu","org3bv"),strict=True):
        manifest=json.loads((folder/"increment_manifest.json").read_text())
        d=folder/"increment.jsonl.gz"
        require(sha(d)==manifest["delta_sha256"],("historic delta digest",rnum))
        blob_manifest={int(i):h for i,h in manifest["source_blobs"].items()}
        for sid,h in blob_manifest.items():
            require(e.info[sid][1]==h,("historical source blob",sid))
            if sid not in checked_sources:
                e.raw(sid);checked_sources.add(sid)
        actual={}
        for part,field in (("tabular","column_index"),("json","pointer")):
            for sid,sec,loc,k,c,key,ref in db.execute(f"select source_id,section,locator,{field},contract,subject_key,evidence_json from {prefix}_{part}"):
                addr=(sid,sec,loc,k,None) if part=="tabular" else (sid,sec,loc,None,k)
                require(addr not in actual,("duplicate historic assignment",rnum,addr))
                actual[addr]=(c,key,ref)
        for row in load_delta(d):
            sid,sec,loc,col,ptr,v,status,contract,key,refs=row
            k=tuple(row[:5])
            require(actual.pop(k,None)==(contract,encoded(key),encoded(refs)),("historical assignment differs",rnum,k))
            if ptr is None:
                rec=(sid,sec,loc)
                if rec not in record_cache:
                    p,=db.execute("select payload from source_record where (source_id,section,locator)=(?,?,?)",rec).fetchone()
                    record_cache[rec]=json.loads(p)
                saved=record_cache[rec][col]
                if e.info[sid][3]=="SQLITE":
                    saved=saved[1]
            else:
                saved,=db.execute("select scalar_json from extraction_json where (source_id,section,locator,pointer)=(?,?,?,?)",k[:3]+(ptr,)).fetchone()
            require(saved==v,("historical stored value differs",rnum,k))
            last[rnum]+=1
        require(not actual and last[rnum]==manifest["new"],("historical replay population",rnum))
        print("old delta",rnum,last[rnum],flush=True)
    report.update(delta_relations_and_values_verified=dict(last),delta_source_blobs_rehashed=len(checked_sources),
                  assignment_cells_audited=sum(totals.values()),complete=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("historical structural and retained-delta audit complete",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("archives",type=Path,nargs=4)
    a=p.parse_args()
    audit(a.base,a.out,a.archives)
