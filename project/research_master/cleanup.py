"""Add conservative, source-addressable research values to a built master."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

import cleanup_history as history

COMMIT='52ed2a092b916f7a5e0a18cfec970b83b2fc73f1'
TRIAGE=Path('project/encyclopedia/v2/migration/triage')
sys.path[:0]=[str((TRIAGE/p).resolve()) for p in (
 'work_mass_5_20261214','work_mass_4_20261214','work_mass_3_20261214')]
from subjects import Resolver
from value_rules import MODEL_FIELDS, ELEMENT_FIELDS, FACE_FIELDS, STATE_FIELDS, IMAGE_FIELDS
from material_readback import MODEL_NAMES, STATE_NAMES
from source_readback import PATHS, RAW, path_variants
import common as c

SCHEMA="""
CREATE TABLE cleanup_value(
 id INTEGER PRIMARY KEY, stable_key TEXT UNIQUE NOT NULL, scope_key TEXT NOT NULL,
 kind TEXT NOT NULL, asset TEXT NOT NULL, asset_blob TEXT NOT NULL,
 conditions TEXT NOT NULL, metric TEXT NOT NULL, unit TEXT NOT NULL, value TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('PIN_READBACK','RECORDED_STATIC','RECORDED_RUNTIME')),
 existing_fact_id INTEGER REFERENCES verified_fact(id));
CREATE INDEX cleanup_scope ON cleanup_value(scope_key);
CREATE TABLE cleanup_origin(
 source_id INTEGER NOT NULL, section TEXT NOT NULL, locator TEXT NOT NULL, field TEXT NOT NULL,
 record_pointer TEXT NOT NULL, value_id INTEGER NOT NULL REFERENCES cleanup_value(id),
 basis TEXT NOT NULL, prior_origin INTEGER NOT NULL CHECK(prior_origin IN (0,1)),
 PRIMARY KEY(source_id,section,locator,record_pointer,field,basis),
 FOREIGN KEY(source_id,section,locator) REFERENCES source_record(source_id,section,locator)) WITHOUT ROWID;
CREATE INDEX cleanup_value_origins ON cleanup_origin(value_id);
CREATE TABLE cleanup_hold(
 source_id INTEGER NOT NULL, section TEXT NOT NULL, locator TEXT NOT NULL,
 record_pointer TEXT NOT NULL, field TEXT NOT NULL, reason TEXT NOT NULL,
 observed TEXT NOT NULL, expected TEXT,
 PRIMARY KEY(source_id,section,locator,record_pointer,field,reason),
 FOREIGN KEY(source_id,section,locator) REFERENCES source_record(source_id,section,locator)) WITHOUT ROWID;
CREATE TABLE cleanup_document(
 source_id INTEGER NOT NULL, line_number INTEGER NOT NULL,
 classification TEXT NOT NULL, evidence_links INTEGER NOT NULL,
 reason TEXT NOT NULL, PRIMARY KEY(source_id,line_number),
 FOREIGN KEY(source_id,line_number) REFERENCES document_line(source_id,line_number)) WITHOUT ROWID;
CREATE TABLE cleanup_conflicted_scope(
 scope_key TEXT PRIMARY KEY, distinct_values INTEGER NOT NULL, prior_values INTEGER NOT NULL
) WITHOUT ROWID;
CREATE TABLE cleanup_file_status(
 source_id INTEGER PRIMARY KEY REFERENCES source(id), attempted_records INTEGER NOT NULL,
 origin_positions INTEGER NOT NULL, held_positions INTEGER NOT NULL,
 document_reviewed INTEGER NOT NULL, open_raw_positions INTEGER NOT NULL, outcome TEXT NOT NULL);
CREATE VIEW cleanup_research_values AS
 SELECT v.*,CASE WHEN x.scope_key IS NOT NULL THEN 'MULTIPLE_VALUES_IN_EXACT_SCOPE' ELSE v.status END AS review_status
 FROM cleanup_value v LEFT JOIN cleanup_conflicted_scope x USING(scope_key);
CREATE VIEW cleanup_value_evidence AS
 SELECT s.path,s.stage,o.*,v.kind,v.asset,v.asset_blob,v.conditions,v.metric,v.unit,v.value,v.review_status
 FROM cleanup_origin o JOIN source s ON s.id=o.source_id JOIN cleanup_research_values v ON v.id=o.value_id;
CREATE VIEW cleanup_document_review AS
 SELECT s.path,d.line_number,l.heading,l.text,d.classification,d.evidence_links,d.reason
 FROM cleanup_document d JOIN source s ON s.id=d.source_id
 JOIN document_line l USING(source_id,line_number);
CREATE VIEW cleanup_uncertain AS
 SELECT s.path,h.section,h.locator,h.record_pointer,h.field,h.reason,h.observed,h.expected
 FROM cleanup_hold h JOIN source s ON s.id=h.source_id
 UNION ALL SELECT e.path,e.section,e.locator,e.record_pointer,e.field,e.review_status,e.value,NULL
 FROM cleanup_value_evidence e WHERE e.review_status='MULTIPLE_VALUES_IN_EXACT_SCOPE';
"""

FIELDS=set(MODEL_FIELDS)|set(ELEMENT_FIELDS)|set(FACE_FIELDS)|set(STATE_FIELDS)|set(IMAGE_FIELDS)|{
 'uv_original_json','face_texture_original','cullface_value','tintindex_value','face_rotation_original',
 'face_raw_json','element_count','face_count','uv_explicit','uv_key_absent','variant_rule_count',
 'multipart_rule_count','x_explicit','y_explicit','uvlock_explicit','weight_explicit',
 'x_present','y_present','uvlock_present','weight_present','alternative_count','rule_index',
 'alternative_index','model_ref','model_path','x_value','y_value','uvlock_value','weight_value',
 'x','y','uvlock','weight','uv_key_explicit','cullface_key_explicit','tintindex_key_explicit','rotation_key_explicit',
}
PATH_ALIASES={
 'source_model_full_path':'source_model_path','source_repository_path':'source_path',
 'repo_source_json':'source_path','source_json_path':'source_path','mirror_png_path':'png_path',
 'repo_png_path':'png_path','user_supplied_asset_path':'png_path','original_path':'source_path',
 'texture_png_path':'png_path','geometry_source_path':'geometry_path','blockstate_source_path':'blockstate_path',
 'full_source_path':'source_path','leaf_full_source_path':'leaf_path','source_model_json_path':'source_model_path',
}
PIN_ALIASES={
 'git_blob_sha1':'git_blob_sha','source_git_blob_sha1':'source_git_blob_sha',
 'source_blob_sha':'source_sha','source_git_sha':'source_sha','git_blob_sha1_current':'git_blob_sha',
 'original_git_blob_sha':'git_blob_sha','model_git_blob_sha1':'model_sha','leaf_git_blob_sha1':'leaf_sha',
 'blockstate_git_blob_sha1':'blockstate_sha','blockstate_source_sha':'blockstate_sha',
 'png_git_blob_sha1':'png_git_blob_sha','source_png_sha256':'png_sha256',
 'v4_historical_sha256':'sha256','v4_source_sha256':'sha256','original_source_sha':'source_sha',
}
FIELD_ALIASES={'variant_rule_count':'variant_rules','multipart_rule_count':'multipart_rules',
               'decoded_width':'width','decoded_height':'height','decoded_png_width':'width',
               'decoded_png_height':'height','byte_length':'original_bytes'}
EMPTY={'','unknown','unverified','n/a','na','not recorded','not_recorded','unrecorded'}
HEX=re.compile(r'[a-fA-F0-9]{40}|[a-fA-F0-9]{64}')
REF_FIELD=set(PATHS)|set(PATH_ALIASES)|set(PATH_ALIASES.values())|set(MODEL_NAMES)|set(STATE_NAMES)
CAPTURE=set(RAW)|{'body','original_json','original_JSON','raw_json_object','source_body'}
START = re.compile(r'^(?:[-*+]\s+|\d+[.)]\s+)?(?:next|todo|task|다음|작업 지시|추후|재현 방법|실행 방법|다음 작업)\b',re.I)
OPERATION=re.compile(r'커밋|체크포인트|작업 완료|재현 명령|sha256sum|설치|업로드|git (?:pull|push)|workflow|PR #',re.I)
UNCERTAIN=re.compile(r'미확인|미검증|가설|추정|불명|추후 검증|미검수|indeterminate|unverified|hypothes|unknown|pending',re.I)
LIMIT=re.compile(r'제외|한정|조건|예외|별도|지원하지|런타임 범위|limitation|scope|exception|only when',re.I)
OBSERVED=re.compile(r'관찰|측정|검증|확인|실측|일치|기록|나타|observed|verified|measured|matches|decoded|computed',re.I)
RESULT=re.compile(r'결론|비교 결과|검증 결과|차이|공통점|결과|finding|result|difference|conclusion',re.I)
GUIDANCE=re.compile(r'재사용|제작 기법|모델링 규칙|설계 원칙|권장|권고|modeling guidance|technique|reuse',re.I)


def size(db,q,args=()):
    return db.execute(q,args).fetchone()[0]


def sha(x):
    return hashlib.sha256(c.js(x).encode()).hexdigest()


def pointer(x):
    return str(x).replace('~','~0').replace('/','~1')


def translated(record, rules):
    for k,v in list(record.items()):
        dest=rules.get(k.lower())
        if dest and dest not in record:
            record[dest]=v


def strict_value(a,b):
    if isinstance(a,list) and isinstance(b,list):
        return len(a)==len(b) and all(strict_value(x,y) for x,y in zip(a,b))
    if isinstance(a,dict) and isinstance(b,dict):
        return a.keys()==b.keys() and all(strict_value(v,b[k]) for k,v in a.items())
    if type(a) in (int,float) and type(b) in (int,float):
        return a==b
    return type(a) is type(b) and a==b


class Stage:
    def __init__(self,db,pins):
        self.db=db
        self.pins=pins
        self.resolver=Resolver(pins)
        self.sources={path:(sid,blob) for sid,path,blob in db.execute('SELECT id,path,git_blob FROM source')}
        self.prior=dict(db.execute('SELECT stable_hash,id FROM verified_fact'))
        self.values={}
        self.origin=[]
        self.rows_seen=Counter()
        self.supported_attempt=Counter()
        self.stats=Counter()
        self.mod_source_index={}
        for (provenance,asset,blob),(mod,pin,family) in self.resolver.mods.items():
            self.mod_source_index.setdefault((mod,asset,blob),set()).add((pin,family))

    def flush(self):
        if self.origin:
            self.db.executemany('INSERT OR IGNORE INTO cleanup_origin VALUES (?,?,?,?,?,?,?,?)',self.origin)
            self.origin.clear()

    def accept(self,addr,fact,basis,status,prior_locator=None,p=''):
        kind,asset,blob,scope,metric,unit,value=fact
        fid=sha(fact)
        scope_key=sha(fact[:-1])
        prior=self.prior.get(fid) if status=='PIN_READBACK' else None
        old=bool(prior and prior_locator is not None and self.db.execute(
            'SELECT 1 FROM verified_fact_source WHERE source_id=? AND locator=? AND field=? AND fact_id=?',
            (addr[0],prior_locator,addr[3],prior)).fetchone())
        if fid not in self.values:
            self.values[fid]=self.db.execute(
                'INSERT INTO cleanup_value(stable_key,scope_key,kind,asset,asset_blob,conditions,metric,unit,value,status,existing_fact_id) VALUES(?,?,?,?,?,?,?,?,?,?,?)',
                (fid,scope_key,kind,asset,blob,c.js(scope),metric,unit,c.js(value),status,prior)).lastrowid
        sid,section,loc,field=addr
        self.origin.append((sid,section,loc,field,p,self.values[fid],basis,int(old)))
        if len(self.origin)>=4000:
            self.flush()

    def hold(self,addr,where,reason,value,expected=None):
        self.db.execute('INSERT OR IGNORE INTO cleanup_hold VALUES (?,?,?,?,?,?,?,?)',
                        (*addr[:3],where,addr[3],reason,c.js(value),None if expected is None else c.js(expected)))

    def mod(self,sid,path,section,loc,p,row):
        source_name=Path(path).name
        core=path.startswith('research/furniture_mods/phase_1-3/B/source_verification/') and source_name.endswith('_SOURCE_BODIES.csv.gz')
        catalog=path=='research/furniture_mods/phase_1-3/C/mod_furniture_catalog.csv.gz'
        if not (core or catalog):
            return False
        asset=row.get('path')
        blob=row.get('sha' if core else 'source_hash')
        mod=row.get('mod_id' if core else 'mod')
        scopes=self.mod_source_index.get((mod,asset,blob),())
        if len(scopes)!=1:
            return True
        pin,family=next(iter(scopes))
        metrics={'own_elements','own_faces'} if family=='models' else set()
        if core:
            metrics.update({'references','distinct_references','local_references','minecraft_external_references','other_references'})
            if family=='models':
                metrics.update({'parent','parent_status','parent_path'})
        if catalog:
            metrics.update({'inherited_elements','inherited_faces','faces_explicit_uv','faces_implicit_uv',
                            'faces_resolved','faces_unbound','faces_slot_cycle','texture_resource_ids'})
        for name in sorted(metrics&row.keys()):
            value=row[name]
            if value is None or value=='':
                continue
            if name not in ('parent','parent_status','parent_path','texture_resource_ids'):
                if not re.fullmatch(r'0|[1-9][0-9]*',str(value)):
                    self.hold((sid,section,loc,name),p,'TYPED_MOD_MEASUREMENT_UNCERTAIN',value)
                    continue
                value=int(value)
                unit='count'
            else:
                unit='recorded reference'
            self.accept((sid,section,loc,name),('mod_'+family,asset,blob,[mod,pin],name,unit,value),
                        'MOD_FIXED_SOURCE_MODEL_LEDGER','RECORDED_STATIC',p=p)
        return True

    def check(self,sid,path,section,loc,p,r,parent=None):
        if self.mod(sid,path,section,loc,p,r):
            return
        keys={f for f in r if f.lower() in FIELDS or f.lower() in FIELD_ALIASES}
        capturing=set(r)&CAPTURE
        if not keys and not capturing:
            return
        if not any(isinstance(v,str) and HEX.fullmatch(v) for v in r.values()) and parent is None:
            return
        inherited=dict(r)
        translated(inherited,PATH_ALIASES)
        translated(inherited,PIN_ALIASES)
        if parent:
            parent=dict(parent)
            translated(parent, PATH_ALIASES)
            translated(parent, PIN_ALIASES)
        self.supported_attempt[sid]+=1
        # Preserve source field spelling in the address and canonical spelling only in the recipe.
        methods={k:FIELD_ALIASES.get(k.lower(),k) for k in keys}
        mapped={}
        for k,f in sorted(methods.items()):
            if f not in inherited:
                inherited[f]=r[k]
            if f not in mapped:
                mapped[f]=k
        ident,detail=self.resolver.identify(path,inherited,parent)
        primary=str(int(loc)+1) if section=='table' else (p or '/')
        if ident:
            for k,fact,ok in self.resolver.claims(ident,detail,inherited,sorted(mapped)):
                field=mapped[k]
                addr=sid,section,loc,field
                actual=r[field]
                if isinstance(fact[-1],(list,dict)):
                    if isinstance(actual,str):
                        try:
                            actual=json.loads(actual)
                        except ValueError:
                            pass
                    if isinstance(actual,(list,dict)):
                        ok=ok and strict_value(actual,fact[-1])
                if ok:
                    self.accept(addr,fact,'PINNED_ORIGINAL_RECIPE','PIN_READBACK',primary,p)
                else:
                    self.hold(addr,p,'RECORDED_VALUE_DIFFERS_FROM_PIN',r[field],fact[-1])
        if capturing:
            explicit={v.lower() for v in r.values() if isinstance(v,str) and HEX.fullmatch(v)}
            candidates={q for k in REF_FIELD for q in path_variants(r.get(k),Path(path).parent)
                        if q in self.pins and q.endswith('.json')}
            actuals=[q for q in sorted(candidates) if self.pins[q][0] in explicit or (
                    any(len(v)==64 for v in explicit) and self.resolver.read(q)[1] in explicit)]
            if len(actuals)==1:
                q,=actuals
                original=self.resolver.json(q)
                for k in sorted(capturing):
                    v=r[k]
                    if not isinstance(v,(dict,list)):
                        continue
                    if strict_value(v,original):
                        self.capture(sid,section,loc,p+'/'+pointer(k),q,v)
                    else:
                        self.hold((sid,section,loc,k),p,'CAPTURE_DIFFERS_OR_IS_PARTIAL',
                                  {'capture_type':type(v).__name__,'capture_sha256':sha(v)},
                                  {'asset':q,'asset_blob':self.pins[q][0]})

    def capture(self,sid,sec,loc,p,asset,doc):
        if not isinstance(doc,dict):
            return
        blob=self.pins[asset][0]
        def store(root,kind,scope,k,metric,unit,v):
            self.accept((sid,sec,loc,k),(kind,asset,blob,scope,metric,unit,v),
                        'PINNED_CAPTURED_ORIGINAL','PIN_READBACK',p=root)
        if '/models/' in asset:
            if isinstance(doc.get('parent'),str):
                store(p,'model',[],'parent','parent','resource reference',doc['parent'])
            for k in ('textures','display','ambientocclusion','render_type','gui_light'):
                if k in doc:
                    store(p,'model',[],k,'declared_'+k,'JSON',doc[k])
            for n,elem in enumerate(doc.get('elements',[])):
                scope=[asset,blob,n]
                root=p+'/elements/'+str(n)
                for name in ('from','to','rotation','shade','light_emission'):
                    if name in elem:
                        store(root,'element',scope,name,name,'model coordinates' if name in ('from','to') else
                              'rotation JSON' if name=='rotation' else 'as recorded',elem[name])
                for direction,face in elem.get('faces',{}).items():
                    for k,u in (('uv','model UV'),('texture','raw texture reference'),('rotation','degrees'),
                                ('cullface','direction'),('tintindex','index')):
                        if k in face:
                            store(root+'/faces/'+pointer(direction),'face',scope+[direction],k,k,u,face[k])
        elif '/blockstates/' in asset:
            for k in ('variants','multipart'):
                if k in doc:
                    store(p,'blockstate',[],k,'declared_'+k,'JSON',doc[k])

    def walk(self,sid,path,section,loc,node,p='',parent=None):
        if isinstance(node,dict):
            self.check(sid,path,section,loc,p,node,parent)
            for k,v in node.items():
                if isinstance(v,(dict,list)) and k not in CAPTURE:
                    self.walk(sid,path,section,loc,v,p+'/'+pointer(k),node if k=='model_options' else None)
        elif isinstance(node,list):
            for i,x in enumerate(node):
                self.walk(sid,path,section,loc,x,p+'/'+str(i),parent)

    def extract(self):
        for sid,path,fmt,n in self.db.execute("""SELECT id,path,format,records FROM source
                        ORDER BY CASE stage WHEN '1-3' THEN 0 WHEN '1-4' THEN 1 WHEN '1-5' THEN 2
                        WHEN '1-1' THEN 3 WHEN '1-2' THEN 4 ELSE 5 END,id"""):
            if fmt=='TABLE':
                defi=self.db.execute('SELECT definition FROM source_schema WHERE source_id=? AND section=?',
                                     (sid,'table')).fetchone()
                if not defi:
                    continue
                header=json.loads(defi[0])['columns']
                if not any(k.lower() in FIELDS or k.lower() in FIELD_ALIASES or k in CAPTURE or k=='references' for k in header):
                    continue
                for loc,value in self.db.execute('SELECT locator,payload FROM source_record WHERE source_id=? AND section=?',(sid,'table')):
                    self.rows_seen[sid]+=1
                    self.check(sid,path,'table',loc,'',dict(zip(header,json.loads(value),strict=True)))
            elif fmt=='JSON':
                for sec,loc,payload in self.db.execute('SELECT section,locator,payload FROM source_record WHERE source_id=?',(sid,)):
                    self.rows_seen[sid]+=1
                    self.walk(sid,path,sec,loc,json.loads(payload))
        for addr,fact,basis in history.scan(self.db,self.sources):
            self.accept(addr,fact,basis,'RECORDED_RUNTIME' if basis=='DECLARED_SNAPSHOT_RUNTIME' else 'RECORDED_STATIC')
            self.stats[basis]+=1
        self.flush()


    def import_links(self):
        for addr,fact,match,actual in history.csv_links(self.db,self.sources):
            if match:
                self.accept(addr,fact,'PINNED_SQLITE_IMPORT_VALUE','RECORDED_STATIC')
            else:
                self.hold(addr,'','DOCUMENTED_IMPORT_VALUE_DIFFERS',actual,fact[-1])
        self.flush()


def documents(db):
    counts={}
    for s,n,status in db.execute('SELECT source_id,line_number,status FROM ledger_count_claim'):
        counts.setdefault((s,n),set()).add(status.upper())
    refs=dict(((s,n),k) for s,n,k in db.execute(
        'SELECT source_id,line_number,count(DISTINCT target_source_id) FROM document_reference GROUP BY source_id,line_number'))
    rows=[]
    for sid,n,head,kind,text in db.execute(
            "SELECT source_id,line_number,heading,kind,text FROM document_line WHERE candidate=1 ORDER BY source_id,line_number"):
        line=text.strip().replace('**','')
        links=refs.get((sid,n),0)
        declared=counts.get((sid,n),set())
        if declared and any('DIFFER' in v or 'MISMATCH' in v for v in declared):
            classification,reason='COUNT_VARIANCE_HOLD','EXPLICIT_LEDGER_COUNT_VARIANCE'
        elif declared:
            classification,reason='ROW_COUNT_CHECK','EXISTING_EXPLICIT_LEDGER_COUNT'
        elif START.search(line) or (re.search(r'재개|다음 작업|다음 대화|업무 지시|next steps',head,re.I) and not OBSERVED.search(line)):
            classification,reason='INSTRUCTION','DIRECTIVE_OR_NEXT_WORK_SECTION'
        elif UNCERTAIN.search(line):
            classification,reason='UNCERTAINTY_OR_EXCEPTION','EXPLICIT_QUALIFICATION_PRESERVED'
        elif LIMIT.search(line) and (links or re.search(r'제외|예외|한정|limitation|only when',line,re.I)):
            classification,reason='CONDITION_OR_EXCEPTION','CONDITION_OR_LIMIT_IN_ORIGINAL_TEXT'
        elif OPERATION.search(line) and not OBSERVED.search(line):
            classification,reason='PROGRESS_OR_OPERATIONS','WORK_LOG_OR_COMMAND'
        elif links and OBSERVED.search(line):
            classification,reason='ATTRIBUTED_RESEARCH_OBSERVATION','SAME_LINE_REFERENCE_RESOLVES_CLAIM_NOT_INDEPENDENTLY_REPLAYED'
        elif links and GUIDANCE.search(line):
            classification,reason='ATTRIBUTED_MODELING_GUIDANCE','SAME_LINE_REFERENCE_RESOLVES_GUIDANCE_NOT_GENERALIZED'
        elif links and RESULT.search(line):
            classification,reason='ATTRIBUTED_RESEARCH_RESULT','SAME_LINE_REFERENCE_RESOLVES_CLAIM_NOT_INDEPENDENTLY_REPLAYED'
        elif OPERATION.search(line) and re.search(r'완료|검산|commit|sha|checkpoint|artifacts?',line,re.I):
            classification,reason='PROGRESS_OR_OPERATIONS','BUILD_OR_SCOPE_STATUS'
        else:
            classification,reason='UNRESOLVED_DOCUMENT_CLAIM','QUALIFIED_CLAIM_OR_DIRECT_EVIDENCE_NOT_ESTABLISHED'
        rows.append((sid,n,classification,links,reason))
    db.executemany('INSERT INTO cleanup_document VALUES (?,?,?,?,?)',rows)


def reconcile(db,stage):
    db.execute('DELETE FROM cleanup_conflicted_scope')
    db.execute('DELETE FROM cleanup_file_status')
    # Restricted to scopes touched by this pass. The baseline indexes stay untouched.
    prior=[]
    scopes={r[0] for r in db.execute('SELECT DISTINCT scope_key FROM cleanup_value')}
    for k,a,b,q,m,u,v in db.execute('SELECT kind,asset,asset_blob,qualifiers,metric,unit,value FROM verified_fact'):
        scope=sha((k,a,b,json.loads(q),m,u))
        if scope in scopes:
            prior.append((scope,sha(json.loads(v))))
    db.execute('CREATE TEMP TABLE cleanup_prior_scope(scope_key TEXT,value_key TEXT)')
    db.executemany('INSERT INTO cleanup_prior_scope VALUES(?,?)',prior)
    updated=[(s,sha(json.loads(v))) for s,v in db.execute('SELECT scope_key,value FROM cleanup_value')]
    db.execute('CREATE TEMP TABLE cleanup_new_scope(scope_key TEXT,value_key TEXT)')
    db.executemany('INSERT INTO cleanup_new_scope VALUES(?,?)',updated)
    db.execute("""INSERT INTO cleanup_conflicted_scope
        SELECT t.scope_key,count(*),count(q.value_key)
        FROM (SELECT * FROM cleanup_prior_scope UNION SELECT * FROM cleanup_new_scope) t
        LEFT JOIN (SELECT DISTINCT scope_key,value_key FROM cleanup_prior_scope) q USING(scope_key,value_key)
        GROUP BY t.scope_key HAVING count(*)>1""")
    stats_sql="""CREATE TEMP TABLE cleanup_position_stat AS
        SELECT source_id,count(*) n FROM (
          SELECT source_id,section,locator,record_pointer,field FROM cleanup_origin
          UNION SELECT source_id,section,locator,record_pointer,field FROM cleanup_hold
        ) GROUP BY source_id;
        CREATE TEMP TABLE cleanup_origin_stat AS
        SELECT source_id,count(*) n FROM cleanup_origin GROUP BY source_id;
        CREATE TEMP TABLE cleanup_hold_stat AS
        SELECT source_id,count(*) n FROM cleanup_hold GROUP BY source_id;
        CREATE TEMP TABLE cleanup_doc_stat AS
        SELECT source_id,count(*) n FROM cleanup_document GROUP BY source_id;"""
    for query in stats_sql.strip().rstrip(';').split(';'):
        db.execute(query)
    coverage=[]
    for sid,raw,origins,held,docs,positions,status in db.execute("""SELECT s.id,
        p.raw_table_cells+p.raw_json_nodes,coalesce(o.n,0),coalesce(h.n,0),coalesce(d.n,0),coalesce(q.n,0),p.scope_status
        FROM source s JOIN source_knowledge_coverage p ON p.source_id=s.id
        LEFT JOIN cleanup_origin_stat o ON o.source_id=s.id
        LEFT JOIN cleanup_hold_stat h ON h.source_id=s.id
        LEFT JOIN cleanup_doc_stat d ON d.source_id=s.id
        LEFT JOIN cleanup_position_stat q ON q.source_id=s.id ORDER BY s.id"""):
        if positions>raw:
            raise ValueError(('raw denominator exceeded',sid,positions,raw))
        outcome=('HAS_EXTRACTED_OR_LINKED_VALUES' if origins else 'TYPED_CANDIDATES_HELD' if held else
                 'DOCUMENT_CANDIDATES_REVIEWED' if docs else status)
        coverage.append((sid,stage.rows_seen[sid],origins,held,docs,raw-positions,outcome))
    db.executemany('INSERT INTO cleanup_file_status VALUES (?,?,?,?,?,?,?)',coverage)
    assert len(coverage)==2911


def emit_csv(db,folder):
    def write(name,q):
        with (folder/name).open('w',encoding='utf-8',newline='') as f:
            cursor=db.execute(q)
            output=csv.writer(f,lineterminator='\n')
            output.writerow([d[0] for d in cursor.description])
            output.writerows(cursor)
    write('file_status.csv',"""SELECT s.path,s.stage,s.format,c.outcome,p.scope_status AS previous_status,
      c.attempted_records,c.origin_positions,c.held_positions,c.document_reviewed,c.open_raw_positions
      FROM cleanup_file_status c JOIN source s ON s.id=c.source_id
      JOIN source_knowledge_coverage p ON p.source_id=s.id ORDER BY s.stage,s.path""")
    write('pending.csv',"""SELECT s.path,s.stage,c.outcome,c.open_raw_positions,c.held_positions
      FROM cleanup_file_status c JOIN source s ON s.id=c.source_id
      WHERE c.open_raw_positions>0 OR c.held_positions>0 OR s.format='IMAGE_REFERENCE' OR EXISTS(
        SELECT 1 FROM cleanup_document d WHERE d.source_id=s.id AND d.classification IN
        ('UNRESOLVED_DOCUMENT_CLAIM','COUNT_VARIANCE_HOLD','UNCERTAINTY_OR_EXCEPTION'))
      ORDER BY CASE s.stage WHEN '1-3' THEN 0 WHEN '1-4' THEN 1 WHEN '1-5' THEN 2 ELSE 3 END,s.stage,s.path""")
    write('uncertain.csv',"""SELECT * FROM cleanup_uncertain ORDER BY path,section,locator,record_pointer,field""")
    write('stages.csv',"""SELECT s.stage,count(*) files,
      sum(p.scope_status='RAW_ONLY_OR_OTHER_EVIDENCE') raw_priority_files,
      sum(p.scope_status='RAW_ONLY_OR_OTHER_EVIDENCE' AND f.origin_positions>0) raw_priority_with_values,
      sum(f.origin_positions>0) files_with_values,sum(f.document_reviewed>0) files_with_document_review,
      sum(p.raw_table_cells+p.raw_json_nodes) staged_positions,
      sum(p.raw_table_cells+p.raw_json_nodes-f.open_raw_positions) classified_positions
      FROM cleanup_file_status f JOIN source s ON s.id=f.source_id
      JOIN source_knowledge_coverage p ON p.source_id=s.id GROUP BY s.stage ORDER BY s.stage""")


def audit(db,phase):
    v=lambda q:size(db,q)
    assert v('SELECT count(*) FROM cleanup_origin o LEFT JOIN cleanup_value v ON v.id=o.value_id WHERE v.id IS NULL')==0
    return {
        'phase':phase,'baseline':COMMIT,'files':v('SELECT count(*) FROM cleanup_file_status'),
        'raw_priority_files':v("SELECT count(*) FROM source_knowledge_coverage WHERE scope_status='RAW_ONLY_OR_OTHER_EVIDENCE'"),
        'raw_priority_files_with_values':v("""SELECT count(*) FROM cleanup_file_status f JOIN source_knowledge_coverage p USING(source_id)
                                           WHERE p.scope_status='RAW_ONLY_OR_OTHER_EVIDENCE' AND f.origin_positions>0"""),
        'files_with_value_links_this_pass':v('SELECT count(*) FROM cleanup_file_status WHERE origin_positions>0'),
        'files_with_document_review_this_pass':v('SELECT count(*) FROM cleanup_file_status WHERE document_reviewed>0'),
        'staged_raw_positions':v('SELECT sum(raw_table_cells+raw_json_nodes) FROM source_knowledge_coverage'),
        'classified_raw_positions_this_pass':v('SELECT coalesce(sum(n),0) FROM cleanup_position_stat'),
        'raw_positions_outside_this_pass':v('SELECT sum(open_raw_positions) FROM cleanup_file_status'),
        'existing_representative_facts_reused':v('SELECT count(DISTINCT existing_fact_id) FROM cleanup_value'),
        'new_values_by_status':dict(db.execute('SELECT review_status,count(*) FROM cleanup_research_values WHERE existing_fact_id IS NULL GROUP BY review_status')),
        'origins':v('SELECT count(*) FROM cleanup_origin'),
        'preexisting_origin_addresses_reconfirmed':v('SELECT coalesce(sum(prior_origin),0) FROM cleanup_origin'),
        'additional_origins_sharing_new_or_prior_representative':v("""SELECT count(*)-(
          SELECT count(*) FROM cleanup_value WHERE existing_fact_id IS NULL) FROM cleanup_origin WHERE prior_origin=0"""),
        'exact_scope_held':v('SELECT count(*) FROM cleanup_conflicted_scope'),
        'held_raw_positions_and_reasons':dict(db.execute('SELECT reason,count(*) FROM cleanup_hold GROUP BY reason')),
        'uncertain_value_origins':v('SELECT count(*) FROM cleanup_uncertain'),
        'document_classification':dict(db.execute('SELECT classification,count(*) FROM cleanup_document GROUP BY classification')),
        'missing_origin_links':v('SELECT count(*) FROM cleanup_value v WHERE NOT EXISTS(SELECT 1 FROM cleanup_origin o WHERE o.value_id=v.id)'),
        'existing_origin_counts_preserved':{table:v('SELECT count(*) FROM '+table) for table in (
            'source','source_body','source_record','verified_fact','verified_fact_source','mod_projection_row','document_line','comparison_receipt')},
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,required=True)
    parser.add_argument('--reports',type=Path,required=True)
    parser.add_argument('--link-completed-pass',action='store_true',help='Append the documented SQLite import links to a checkpoint already extracted without them')
    args=parser.parse_args()
    if args.db.name!='minecraft_research_master.sqlite' or not args.db.is_file():
        parser.error('use the built research master SQLite')
    args.reports.mkdir(parents=True,exist_ok=True)
    assert c.git('rev-parse','HEAD:research')==c.TREE and c.git('rev-parse',COMMIT+':research')==c.TREE
    assert c.git('rev-parse','HEAD:'+c.CANON)==c.CANON_BLOB
    assert not c.git('status','--porcelain','--','research','1.21.11',c.CANON)
    with sqlite3.connect(args.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        assert size(db,'SELECT count(*) FROM source')==2911
        assert size(db,'SELECT count(*) FROM verified_fact')==199689
        assert size(db,'SELECT count(*) FROM source_knowledge_coverage')==2911
        if not args.link_completed_pass:
            db.executescript(SCHEMA)
        try:
            stage=Stage(db,c.tree(COMMIT,'1.21.11/assets'))
            if args.link_completed_pass:
                assert size(db,'SELECT count(*) FROM cleanup_file_status')==2911
                stage.rows_seen.update(dict(db.execute('SELECT source_id,attempted_records FROM cleanup_file_status')))
                stage.values.update(db.execute('SELECT stable_key,id FROM cleanup_value'))
            else:
                stage.extract()
                documents(db)
            stage.import_links()
            reconcile(db,stage)
            result=audit(db,'RESEARCH_MASTER_KNOWLEDGE_CLEANUP_01')
            assert result['missing_origin_links']==0
            assert result['staged_raw_positions']==16457492
            assert result['raw_priority_files']==2096
            assert sum(result['document_classification'].values())==5536
            result['integrity']=[x[0] for x in db.execute('PRAGMA integrity_check')]
            result['foreign_key_errors']=len(db.execute('PRAGMA foreign_key_check').fetchall())
            assert result['integrity']==['ok'] and not result['foreign_key_errors']
            emit_csv(db,args.reports)
            db.commit()
        except BaseException:
            db.rollback()
            raise
    result['database_bytes']=args.db.stat().st_size
    with args.db.open('rb') as stream:
        result['database_sha256']=hashlib.file_digest(stream,'sha256').hexdigest()
    (args.reports/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False),flush=True)


if __name__=='__main__':
    main()
