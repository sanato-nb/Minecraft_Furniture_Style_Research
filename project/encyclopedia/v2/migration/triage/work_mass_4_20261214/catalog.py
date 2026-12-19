"""Build normalized candidates and retain each original source location in SQLite."""
from collections import Counter, defaultdict
import json
import sqlite3

import inputs as i
from value_rules import Static

c=i.c

SCHEMA="""
CREATE TABLE fact(
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    asset TEXT NOT NULL,
    git_blob TEXT NOT NULL,
    scope TEXT NOT NULL,
    measurement TEXT NOT NULL,
    unit TEXT NOT NULL,
    value TEXT NOT NULL,
    migration TEXT NOT NULL DEFAULT 'UNCONFIRMED'
) WITHOUT ROWID;
CREATE TABLE observation(
    path TEXT NOT NULL,
    locator TEXT NOT NULL,
    field TEXT NOT NULL,
    fact TEXT NOT NULL REFERENCES fact,
    literal TEXT NOT NULL,
    evidence TEXT NOT NULL,
    PRIMARY KEY(path,locator,field,fact)
) WITHOUT ROWID;
CREATE TABLE candidate(
    id INTEGER PRIMARY KEY,
    receipt TEXT NOT NULL,
    record INTEGER NOT NULL,
    state TEXT NOT NULL,
    locations INTEGER NOT NULL,
    verified INTEGER NOT NULL,
    facts TEXT NOT NULL,
    holds TEXT NOT NULL
);
CREATE TABLE prior_canonical(
    path TEXT NOT NULL, locator TEXT NOT NULL, field TEXT NOT NULL,
    verdict TEXT NOT NULL, evidence TEXT NOT NULL,
    PRIMARY KEY(path,locator,field)
) WITHOUT ROWID;
CREATE TABLE prior_t6h(
    path TEXT NOT NULL, locator TEXT NOT NULL, field TEXT NOT NULL,
    verdict TEXT NOT NULL, face TEXT NOT NULL,
    PRIMARY KEY(path,locator,field)
) WITHOUT ROWID;
"""


def insert(db, origin, verdict, raw, evidence):
    kind,asset,blob,scope,metric,unit,value=verdict
    fid=i.digest(verdict)
    db.execute('insert or ignore into fact(id,kind,asset,git_blob,scope,measurement,unit,value) values (?,?,?,?,?,?,?,?)',
               (fid,kind,asset,blob,i.js(scope),metric,unit,i.js(value)))
    db.execute('insert or ignore into observation values (?,?,?,?,?,?)',(*origin,fid,i.js(raw),evidence))
    return fid


def add_past(db):
    put=db.executemany
    f=i.M2/'canonical_residual_verdicts.csv.gz'
    rows=list(c.records(f))
    assert len(rows)==4234
    put('insert into prior_canonical values (?,?,?,?,?)',
        ((x['path'],x['source_record'],x['field'],x['verdict'],x['evidence']) for x in rows))
    f=i.M2/'t6h_fields.csv.gz'
    rows=list(c.records(f))
    assert len(rows)==3000
    put('insert into prior_t6h values (?,?,?,?,?)',
        ((x['path'],x['source_record'],x['field'],x['state'],x['face_item']) for x in rows))
    return Counter(r['verdict'] for r in c.records(i.M2/'canonical_residual_verdicts.csv.gz')),Counter(r['state'] for r in rows)


def build(path):
    inv=i.inventory()
    pinned=c.tree(i.BASE,'1.21.11')
    resolver=Static(pinned,c.bulk)
    db=sqlite3.connect(path)
    db.execute('pragma foreign_keys=on')
    db.executescript(SCHEMA)
    canonical,t6h=add_past(db)
    position_holds=[]
    input_states=Counter()
    gid=0
    locations=0
    with db:
        for part in sorted(i.M3.glob('pinned_repeated_values_*.csv.gz')):
            for ordinal,g in enumerate(c.records(part),2):
                gid+=1
                originals=json.loads(g['original_paths_and_locators'])
                assert len(originals)==int(g['occurrences'])
                locations+=len(originals)
                facts=Counter()
                holds=Counter()
                field=g['field']
                for path,loc in originals:
                    rec=i.row(path,loc)
                    raw=i.lookup(rec,field)
                    assert i.digest(raw)==g['source_literal_sha256'],(path,loc,field)
                    verdict,state=resolver.verdict(g['asset'],g['digest'],rec,field,raw)
                    origin=path,loc,field
                    if state=='MATCHED_PINNED_STATIC_VALUE':
                        fid=insert(db,origin,verdict,raw,'MASS3_REPEATED_CANDIDATE_RECHECK')
                        facts[fid]+=1
                    else:
                        holds[state]+=1
                        position_holds.append((gid,path,loc,field,state))
                if len(facts)==1 and not holds:
                    state='CONFIRMED_SAME_SUBJECT_STATIC_VALUE'
                elif len(facts)>1:
                    state='DISTINCT_SUBJECT_QUALIFIERS_PRESERVED'
                elif facts:
                    state='PARTIAL_TYPED_SUPPORT'
                else:
                    state='HOLD_ALL_POSITIONS'
                input_states[state]+=1
                db.execute('insert into candidate values (?,?,?,?,?,?,?,?)',
                           (gid,part.name,ordinal,state,len(originals),sum(facts.values()),i.js(facts),i.js(holds)))
        assert (gid,locations)==(10440,73895)
        check=Counter()
        for path,loc,asset,sha,fields,source in i.receipts():
            if not fields:
                continue
            rec=i.row(path,loc)
            for field in fields:
                raw=i.lookup(rec,field)
                fact,state=resolver.verdict(asset,sha,rec,field,raw)
                check[state]+=1
                if state=='MATCHED_PINNED_STATIC_VALUE':
                    insert(db,(path,loc,field),fact,raw,source)
        db.executescript("""
CREATE INDEX observation_fact ON observation(fact,path,locator,field);
CREATE TABLE ambiguous AS
 SELECT path,locator,field,count(*) as interpretations FROM observation GROUP BY path,locator,field HAVING count(*)>1;
CREATE UNIQUE INDEX ambiguous_address ON ambiguous(path,locator,field);
CREATE VIEW eligible_observation AS
 SELECT o.* FROM observation o WHERE NOT EXISTS(SELECT 1 FROM ambiguous a
 WHERE a.path=o.path AND a.locator=o.locator AND a.field=o.field);
CREATE TABLE representative(
  fact TEXT PRIMARY KEY REFERENCES fact, path TEXT NOT NULL, locator TEXT NOT NULL, field TEXT NOT NULL, origin_count INTEGER NOT NULL
) WITHOUT ROWID;
INSERT INTO representative
 SELECT fact,path,locator,field,origin_count FROM (
   SELECT fact,path,locator,field,count(*) OVER (PARTITION BY fact) AS origin_count,
    row_number() OVER (PARTITION BY fact ORDER BY
      CASE WHEN path LIKE '%entry10/%' OR path LIKE '%integrations/%' THEN 0
           WHEN path LIKE '%/by_stage/%' OR path LIKE '%/phase_%/entry%' THEN 1 ELSE 2 END,
       path,locator,field) AS choice
   FROM eligible_observation
 ) WHERE choice=1;
""")
        direct_paths=[]
        db.execute('create table prior_direct_scope(path text primary key)')
        for r in c.read(i.M3/'file_status.csv'):
            if r['canonical_status']=='ALL_FIELDS_CONFIRMED_AT_DIRECT_LOCATORS':
                direct_paths.append((r['path'],))
        assert len(direct_paths)==26
        db.executemany('insert into prior_direct_scope values (?)',direct_paths)
        db.execute('''UPDATE fact SET migration='PREVIOUS_DIRECT_FIELD_CONFIRMED' WHERE EXISTS(
 SELECT 1 FROM eligible_observation o JOIN prior_direct_scope s ON o.path=s.path WHERE o.fact=fact.id
)''')
    assert not db.execute('pragma foreign_key_check').fetchall()
    assert db.execute('pragma integrity_check').fetchone()==('ok',)
    c.sliced(i.OUT,'repeated_group_holds','group_id path locator field reason',position_holds,limit=30000)
    c.pack(i.OUT/'repeated_group_verdicts.csv.gz','id prior_receipt prior_record verdict positions verified_positions fact_group_counts holds',
           db.execute('select * from candidate order by id'))
    counts={
        'repeated_candidate_groups':gid,'repeated_candidate_positions':locations,'group_verdicts':input_states,
        'repeated_group_location_holds':len(position_holds),'static_value_rechecks':check,
        'prior_canonical_verdicts':canonical,'prior_t6h_verdicts':t6h,
    }
    c.dump(i.OUT/'catalog_receipt.json',counts)
    return db,inv,resolver


def finish_catalog(db,inv):
    # Short manifest numbers reduce transfer size while preserving full paths, blobs and local round.
    files={p:n for n,p in enumerate(sorted(inv),1)}
    c.pack(i.OUT/'source_registry.csv.gz','id path git_blob stage prior_canonical_status',(
        (files[p],p,r['git_blob_sha1'],r['stage'],r['canonical_status']) for p,r in sorted(inv.items())))
    facts=db.execute('''
      select f.id,f.kind,f.asset,f.git_blob,f.scope,f.measurement,f.unit,f.value,f.migration,
       r.path,r.locator,r.field,r.origin_count from fact f join representative r on r.fact=f.id order by f.id
    ''').fetchall()
    ids={r[0]:n for n,r in enumerate(facts,1)}
    c.sliced(i.OUT,'value_catalog','id fact_sha256 type asset asset_blob typed_scope metric unit value migration_status source_id locator field source_count',
             ((n,row[0],*row[1:9],files[row[9]],*row[10:]) for n,row in enumerate(facts,1)),limit=20000)
    c.sliced(i.OUT,'value_sources','value_id source_id locator field literal evidence',(
        (ids[row[0]],files[row[1]],*row[2:]) for row in db.execute('''select fact,path,locator,field,literal,evidence
        from eligible_observation order by fact,path,locator,field''')),limit=26000)
    c.pack(i.OUT/'ambiguous_source_cells.csv.gz','path locator field possible_values',db.execute('select * from ambiguous order by path,locator,field'))
    c.pack(i.OUT/'unconfirmed_migration_value_ids.csv.gz','id fact_sha256 type metric representative_source_id representative_locator field',
           ((n,row[0],row[1],row[5],files[row[9]],row[10],row[11])
            for n,row in enumerate(facts,1) if row[8]=='UNCONFIRMED'))
    counts=Counter(row[8] for row in facts)
    counts['source_positions']=sum(row[12] for row in facts)
    counts['same_value_additional_source_positions']=sum(row[12]-1 for row in facts)
    counts['multi_source_representative_values']=sum(row[12]>1 for row in facts)
    counts['verified_value_ids']=len(facts)
    counts['single_source_value_ids_in_checked_scope']=sum(row[12]==1 for row in facts)
    counts['ambiguous_source_cells']=db.execute('select count(*) from ambiguous').fetchone()[0]
    return counts
