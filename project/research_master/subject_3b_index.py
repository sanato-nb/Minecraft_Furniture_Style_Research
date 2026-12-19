"""Shared, versioned subject and provenance index for the existing research database."""
import csv
import gzip
import hashlib
import io
import json
import re
import sqlite3
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from organize_3b_bulk12 import Evidence, encoded, readonly, require, sha
from organize_3b_final import Ledgers, canonical, mpath, meaningful, png_path, subset

BASE="662ca13edc94ef3955d94bf0c4f2f80113f3f33fd8f5ae5fc2b7e1702b855664"
SIZE=3283501056
PENDING=190769
TOTAL=3815547
PRIOR="org3bw"
HEX=re.compile(r"^[0-9a-f]{40}$")

SCHEMA="""
create table if not exists asset(
 version text not null, namespace text not null, path text not null, blob text not null,
 resource_id text not null, primary key(version,namespace,path,blob)) without rowid;
create table if not exists subject(
 id integer primary key, kind text not null, version text not null, namespace text not null,
 scope text not null, canonical_key text not null check(json_valid(canonical_key)),
 unique(kind,version,namespace,scope,canonical_key));
create table if not exists subject_asset(
 subject integer not null references subject, role text not null,
 version text not null, namespace text not null, path text not null, blob text not null,
 primary key(subject,role), foreign key(version,namespace,path,blob) references asset) without rowid;
create table if not exists subject_edge(
 subject integer not null references subject, related integer not null references subject,
 relation text not null, primary key(subject,related,relation)) without rowid;
create table if not exists source_anchor(
 subject integer not null references subject, source_id integer not null,
 section text not null, locator text not null, pointer text not null,
 primary key(subject,source_id,section,locator,pointer)) without rowid;
create index if not exists anchor_source on source_anchor(source_id,section,locator,pointer);
create table if not exists observation(
 subject integer not null references subject, predicate text not null,
 value text not null check(json_valid(value)), references_json text not null check(json_valid(references_json)),
 primary key(subject,predicate,value,references_json)) without rowid;
create table if not exists target_field(
 subject integer not null references subject, predicate text not null, source_id integer not null, section text not null,
 locator text not null, column_index integer not null, pointer text not null,
 primary key(subject,predicate,source_id,section,locator,column_index,pointer)) without rowid;
create index if not exists target_address on target_field(source_id,section,locator,column_index,pointer);
create table if not exists checkpoint(
 rule text not null, source_id integer not null, fingerprint text not null, considered integer not null,
 primary key(rule,source_id)) without rowid;
"""

def verify_base(base):
    require(sqlite3.sqlite_version=="3.55.0" and base.stat().st_size==SIZE and sha(base)==BASE,
            "Bulk17 SHA-256, exact size and SQLite engine")


def canon_json(v):
    return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"))


def resource(path,namespace):
    if "/assets/" in path:
        tail=path.split("/assets/",1)[1].split("/",2)
        if len(tail)==3:
            namespace=tail[0]
            return namespace+":"+tail[2].removesuffix(".json").removesuffix(".png")
    return namespace+":"+Path(path).stem


class SharedEvidence(Evidence):
    """Preserve source-blob and extracted-value verification with a shared ledger cache."""
    def __init__(self,base):
        super().__init__(base)
        self.metrics=Counter()
        self.tables={}
        self.objects={}
        self.lines={}
        self.conn.set_trace_callback(self._statement)

    def _statement(self,_):
        self.metrics["sql_statements"]+=1

    def raw(self,sid):
        prior=Evidence.raw.cache_info().misses
        b=super().raw(sid)
        if Evidence.raw.cache_info().misses>prior:
            self.metrics["source_bodies_loaded"]+=1
        return b

    def table(self,sid):
        self.metrics["table_requests"]+=1
        if sid not in self.tables:
            self.tables[sid]=super().table(sid)
            self.metrics["tables_verified"]+=1
        return self.tables[sid]

    def obj(self,sid):
        self.metrics["json_requests"]+=1
        if sid not in self.objects:
            self.objects[sid]=super().obj(sid)
            self.metrics["json_verified"]+=1
        return self.objects[sid]

    def jsonl(self,sid):
        self.metrics["jsonl_requests"]+=1
        if sid not in self.lines:
            self.lines[sid]=super().jsonl(sid)
            self.metrics["jsonl_verified"]+=1
        return self.lines[sid]


class SubjectIndex:
    def __init__(self,e,path):
        self.e=e
        self.path=path
        self.c=sqlite3.connect(path,uri=True)
        self.c.executescript(SCHEMA)
        self.c.execute("pragma foreign_keys=on")
        self.ledgers=Ledgers(e,path.parent)
        self.x=self.ledgers.x
        self.pins={p:(p.split("/",1)[0],"minecraft",p,h) for p,h in e.pins
                   if re.fullmatch(r"\d+\.\d+(?:\.\d+)?",p.split("/",1)[0])}
        self.vanilla={p:pin for p,pin in self.pins.items()
                      if self.x.pin(p)==(p,pin[3])}
        d=self.x.i.mod
        self.mods={}
        for m,row in self.x.i.mod_models.items():
            src,rs,path,h=row
            mod_pin=self.x.i.mod_pins.get(src)
            if mod_pin and h and HEX.fullmatch(h):
                self.mods[m]=("release@"+mod_pin,src,path,h)
        with self.c:
            pins=[(v,n,p,h,resource(p,n)) for v,n,p,h in set(self.vanilla.values())|set(self.mods.values())]
            self.c.executemany("insert or ignore into asset values(?,?,?,?,?)",pins)
            # The retained release ledger gives the game and loader context for mod-version subjects.
            self.c.execute("""create table if not exists mod_release(
                namespace text, revision text, game_version text, mod_version text, loader text,
                primary key(namespace,revision,game_version,mod_version,loader)) without rowid""")
            self.c.executemany("insert or ignore into mod_release values(?,?,?,?,?)",
                e.conn.execute("select mod_id,source_pin,coalesce(minecraft_version,''),coalesce(mod_version,''),coalesce(loader_scope,'') from org3b_release_context"))
        self.targets=defaultdict(list)

    def vanilla_asset(self,path,h=None):
        p=self.vanilla.get(path)
        return p if p and (h is None or p[3]==h) else None

    @lru_cache(maxsize=180000)
    def _subject(self,kind,version,namespace,scope,canonical_key):
        self.c.execute("insert or ignore into subject(kind,version,namespace,scope,canonical_key) values(?,?,?,?,?)",
                       (kind,version,namespace,scope,canonical_key))
        return self.c.execute("select id from subject where (kind,version,namespace,scope,canonical_key)=(?,?,?,?,?)",
             (kind,version,namespace,scope,canonical_key)).fetchone()[0]

    def node(self,kind,scope,asset_roles,key):
        essential=asset_roles[0][1]
        require(all(p is not None for _,p in asset_roles),"unverified asset in scoped subject")
        return self._node(kind,scope,essential[0],essential[1],tuple(asset_roles),canon_json(key))

    @lru_cache(maxsize=150000)
    def _node(self,kind,scope,version,namespace,roles,key):
        value=canon_json([[[r,*p] for r,p in roles],json.loads(key)])
        n=self._subject(kind,version,namespace,scope,value)
        for role,p in roles:
            self.c.execute("insert or ignore into subject_asset values(?,?,?,?,?,?)",(n,role,*p))
        return n

    def edge(self,left,right,relation):
        self.c.execute("insert or ignore into subject_edge values(?,?,?)",(left,right,relation))

    @lru_cache(maxsize=16000)
    def model(self,pin):
        if not pin:
            return None
        v,n,p,h=pin
        a=self.node("model","original_model",(("leaf",pin),),())
        g=self.x.geometry((p,h))
        if g:
            chain=g[1]
            ids=[]
            for q,ref,_ in chain:
                other=self.vanilla_asset(*q)
                if other:
                    b=self.node("model","original_model",(("leaf",other),),())
                    ids.append(b)
                    self.anchor(b,ref[0],"json","",encoded(list(ref[1:])))
            for m,c in zip(ids,ids[1:]):
                self.edge(m,c,"declared_parent")
            if g[2]:
                q=g[2][0]
                prov=self.vanilla_asset(*q)
                if prov:
                    b=self.node("model","original_model",(("leaf",prov),),())
                    self.edge(a,b,"geometry_provider")
        return a

    def anchor(self,n,sid,section,loc="",pointer=""):
        self.c.execute("insert or ignore into source_anchor values(?,?,?,?,?)",(n,sid,section,str(loc),pointer))

    def observed(self,node,fields,refs):
        refs=sorted({tuple(q) for q in refs},key=encoded)
        self.c.executemany("insert or ignore into observation values(?,?,?,?)",
             ((node,f,encoded(v),encoded(refs)) for f,v in fields.items() if v is not None and v!=""))
        for q in refs:
            self.anchor(node,q[0],"evidence",q[1] if len(q)>1 else "",encoded(list(q[2:])))

    def target(self,node,address,predicate):
        sid,sec,loc,col,ptr=address
        self.anchor(node,sid,sec,loc,ptr or "")
        self.c.execute("insert or ignore into target_field values(?,?,?,?,?,?,?)",
                       (node,predicate,sid,sec,loc,-1 if col is None else col,ptr or ""))

    def audit(self):
        c=self.c
        rules={
           "subject_asset_cross_context":"""select count(*) from subject_asset a join subject s on s.id=a.subject
                                           where a.version<>s.version or a.namespace<>s.namespace""",
           "edge_cross_context":"""select count(*) from subject_edge x join subject s on s.id=x.subject
                join subject t on t.id=x.related where s.version<>t.version or s.namespace<>t.namespace""",
           "dangling_target":"""select count(*) from target_field x where not exists(select 1 from subject s where s.id=x.subject)""",
        }
        result={k:c.execute(s).fetchone()[0] for k,s in rules.items()}
        result["foreign_key_violations"]=len(c.execute("pragma foreign_key_check").fetchall())
        result["same_context_path_multiple_blobs"]=c.execute("""select count(*) from (select version,namespace,path
           from asset group by 1,2,3 having count(distinct blob)>1)""").fetchone()[0]
        result["semantic_conflict_groups"]=c.execute("""select count(*) from (select subject,predicate from observation
            group by 1,2 having count(distinct value)>1)""").fetchone()[0]
        result["multiple_subjects_per_target_address"]=c.execute("""select count(*) from
            (select * from target_field group by source_id,section,locator,column_index,pointer having count(distinct subject)>1)""").fetchone()[0]
        result["rows"]={t:c.execute(f"select count(*) from {t}").fetchone()[0] for t in (
            "asset","subject","subject_asset","subject_edge","source_anchor","observation","target_field","checkpoint","mod_release")}
        result["subject_kinds"]=dict(c.execute("select kind,count(*) from subject group by 1"))
        return result
