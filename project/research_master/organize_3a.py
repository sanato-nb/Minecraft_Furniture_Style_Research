"""Materialize Pass 10 deferred addresses and survey the preserved catalogs."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3

SHA = 'f40cb905959ec174542b34b1edb6495572db7c6435347284c5f37e9723b81a71'
COMMIT = '150306218f7ded61d1fdbd6029829ef08b75c921'
EXPECTED = {'?':112068,'U':10553,'UNCLASSIFIED':3643,'INTERPRETATION_HOLD':3290,
            'PRIOR_MISMATCH':291,'CODE_OR_REFERENCE':18338}
STAGES = {'1-1':(37464,3018),'1-2':(80918,2829),'1-3':(3844,959),
          '1-4':(163,49),'1-5':(232,72),'other':(0,6)}

TAB = """SELECT t.source_id,t.section,t.locator,CAST(j.key AS INTEGER),
 json_extract(m.fields,'$['||j.key||']'),substr(t.roles,j.key+1,1)
 FROM extraction_tabular t JOIN source_record r USING(source_id,section,locator)
 JOIN extraction_section m USING(source_id,section)
 CROSS JOIN json_each(r.payload) j
 WHERE (instr(t.roles,'?')>0 OR instr(t.roles,'U')>0)
 AND substr(t.roles,j.key+1,1) IN ('?','U')"""
JS = """SELECT source_id,section,locator,pointer,role FROM extraction_json WHERE role IN ('?','U')"""
DOC = """SELECT source_id,line_number,class,basis FROM extraction_document
 WHERE class IN ('UNCLASSIFIED','INTERPRETATION_HOLD','CODE_OR_REFERENCE')"""
HOLD = """SELECT source_id,section,locator,record_pointer,field,reason FROM cleanup_hold"""

SCOPES = (
    """SELECT 'verified_fact',json_array(kind,asset,asset_blob,qualifiers,metric,unit),
           count(*),count(DISTINCT value) FROM verified_fact
       WHERE asset<>'' AND asset_blob<>'' AND kind<>'' AND metric<>''
       GROUP BY kind,asset,asset_blob,qualifiers,metric,unit HAVING count(*)>1""",
    """SELECT 'cleanup_value',json_array(scope_key),count(*),count(DISTINCT value)
       FROM cleanup_value WHERE scope_key<>'' AND asset<>'' AND asset_blob<>''
       GROUP BY scope_key HAVING count(*)>1""",
    """SELECT 'mod_projection',json_array(subject_id,projection_kind,field),
           count(*),count(DISTINCT json_array(typeof(value),value))
       FROM mod_observation_keys WHERE subject_id IS NOT NULL
       GROUP BY subject_id,projection_kind,field HAVING count(*)>1""",
)


def scalar(db, sql, args=()):
    return db.execute(sql,args).fetchone()[0]


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def export(db, path, sql, args=()):
    opener = gzip.open if path.suffix=='.gz' else open
    with opener(path,'wt',encoding='utf-8',newline='') as stream:
        cur = db.execute(sql,args)
        writer = csv.writer(stream)
        writer.writerow([col[0] for col in cur.description])
        writer.writerows(cur)


def journal_deferred(db):
    db.execute('INSERT INTO org30_baseline VALUES(?,?,?)',(SHA,'pass10',COMMIT))
    for name,query in [('org30_tabular',TAB),('org30_json',JS),('org30_document',DOC),('org30_mismatch',HOLD)]:
        db.execute(f'INSERT INTO {name} '+query)
        for difference in (f'{query} EXCEPT SELECT * FROM {name}',
                           f'SELECT * FROM {name} EXCEPT {query}'):
            if db.execute(difference).fetchone() is not None:
                raise ValueError(f'Address mismatch in {name}')
    counts = Counter(dict(db.execute('SELECT role,count(*) FROM org30_tabular GROUP BY role')))
    counts.update(dict(db.execute('SELECT role,count(*) FROM org30_json GROUP BY role')))
    counts.update(dict(db.execute('SELECT role,count(*) FROM org30_document GROUP BY role')))
    counts['PRIOR_MISMATCH'] = scalar(db,'SELECT count(*) FROM org30_mismatch')
    assert counts==EXPECTED,counts
    assert scalar(db,'SELECT count(*) FROM org30_tabular WHERE field IS NULL')==0
    assert scalar(db,'SELECT count(*) FROM org30_mismatch m JOIN source_record r USING(source_id,section,locator)')==291
    return dict(counts)


def ensure_source_baseline(db):
    original = db.execute("SELECT name,type,sql FROM baseline.sqlite_master WHERE sql IS NOT NULL").fetchall()
    for name,kind,definition in original:
        assert db.execute('SELECT sql FROM main.sqlite_master WHERE name=?',(name,)).fetchone()==(definition,),name
        if kind!='table':
            continue
        ident='"'+name.replace('"','""')+'"'
        cols=db.execute(f'PRAGMA baseline.table_info({ident})').fetchall()
        keys=sorted((col[5],col[1]) for col in cols if col[5])
        order=','.join('"'+col.replace('"','""')+'"' for _,col in keys) or 'rowid'
        before=db.execute(f'SELECT * FROM baseline.{ident} ORDER BY {order}')
        after=db.execute(f'SELECT * FROM main.{ident} ORDER BY {order}')
        from itertools import zip_longest
        if not all(x==y for x,y in zip_longest(before,after)):
            raise ValueError(f'Previous table changed: {name}')
    return sum(kind=='table' for _,kind,_ in original)



TABLE_EXPORTS = {
 'research_value_inventory.csv': """
 SELECT 'original_files' collection,count(*) amount,'file' unit FROM source
 UNION ALL SELECT 'raw_records',count(*),'record' FROM source_record
 UNION ALL SELECT 'raw_structured',sum(positions),'position' FROM extraction_totals
 UNION ALL SELECT 'classified_structured_including_prior_hold',sum(positions),'position' FROM extraction_totals WHERE code NOT IN ('?','U')
 UNION ALL SELECT 'verified_static',count(*),'representative' FROM verified_fact
 UNION ALL SELECT 'cleanup_pass1',count(*),'representative' FROM cleanup_value
 UNION ALL SELECT 'qualified_mod',count(*),'verified projection position' FROM mod_observation_keys WHERE subject_id IS NOT NULL
 UNION ALL SELECT 'unqualified_mod',count(*),'verified projection position' FROM mod_observation_keys WHERE subject_id IS NULL
 UNION ALL SELECT label,sum(positions),'position' FROM extraction_totals JOIN extraction_role USING(code) GROUP BY code
 UNION ALL SELECT 'cleanup_status:'||status,count(*),'representative' FROM cleanup_value GROUP BY status
 """,
 'evidence_inventory.csv': """
 SELECT 'source_body' kind,count(*) amount,'source bodies' unit FROM source_body
 UNION ALL SELECT 'verified_fact_source',count(*),'source links' FROM verified_fact_source
 UNION ALL SELECT 'cleanup_origin',count(*),'source links' FROM cleanup_origin
 UNION ALL SELECT 'document_reference',count(*),'reference edges' FROM document_reference
 UNION ALL SELECT 'raw_scope_comparisons',count(*),'comparison receipts' FROM comparison_receipt
 UNION ALL SELECT 'phase9_ledger',count(*),'reference edges' FROM phase9_knowledge_ledger
 UNION ALL SELECT 'phase10_ledger:'||scope,count(*),'reference edges' FROM phase10_ledger GROUP BY scope
 UNION ALL SELECT 'phase3_image',count(*),'images' FROM phase3_image
 UNION ALL SELECT 'phase3_image_document',count(*),'image-to-document edges' FROM phase3_image_document
 UNION ALL SELECT 'phase3_image_record',count(*),'image-to-record edges' FROM phase3_image_record
 UNION ALL SELECT 'phase3_image_tile',count(*),'tile edges' FROM phase3_image_tile
 """,
 'document_knowledge_inventory.csv': """
 SELECT 'line_class' family,class category,count(*) amount,'line' unit FROM extraction_document GROUP BY class
 UNION ALL SELECT 'phase9_block',kind,count(*),'block' FROM phase9_knowledge_block GROUP BY kind
 UNION ALL SELECT 'phase9_source',line_purpose,count(*),'edge' FROM phase9_knowledge_line GROUP BY line_purpose
 UNION ALL SELECT 'phase10_block',relation||':'||kind,count(*),'block' FROM phase10_knowledge GROUP BY relation,kind
 UNION ALL SELECT 'phase10_evidence','original_line',count(*),'edge' FROM phase10_evidence
 UNION ALL SELECT 'phase10_relation','prior_pass9_block',count(*),'edge' FROM phase10_prior
 """,
 'identifier_inventory.csv': """
 WITH grouped AS (SELECT stage,format,lower(c.value) field,count(*) sections
 FROM extraction_section e JOIN source s ON e.source_id=s.id CROSS JOIN json_each(e.fields) c
 WHERE c.value IS NOT NULL GROUP BY stage,format,lower(c.value))
 SELECT * FROM grouped
 WHERE field IN ('minecraft','minecraft_version','game_version','mc_version','mod','mod_id','mod_name','mod_version',
 'loader','mod_loader','release','release_scope','namespace','resource_namespace','block_id','blockstate',
 'blockstate_id','blockstate_path','item_id','item_model','model','model_id','model_ref','model_path',
 'source_model','applied_model','parent','parent_id','parent_ref','parent_model','geometry_provider',
 'texture_id','texture_path','texture_slot','texture_ref','sprite','element','element_index','element_id',
 'direction','face_direction','facing','variant','multipart','condition','conditions','state','state_key',
 'model_y','uvlock','sha','sha256','git_blob','asset_blob','source_sha','source_sha256','git_blob_sha',
 'source_pin','method','measurement_method','unit','units','metric')
 ORDER BY stage,format,field
 """,
 'mod_release_inventory.csv': 'SELECT * FROM org3a_mod_releases ORDER BY release_scope',
 'subject_identifier_inventory.csv': """
 SELECT 'mod_subject' family,s.kind category,count(*) members,count(DISTINCT asset_id) assets
 FROM mod_subject s GROUP BY s.kind
 UNION ALL SELECT 'verified_fact',kind,count(*),count(DISTINCT json_array(asset,asset_blob)) FROM verified_fact GROUP BY kind
 UNION ALL SELECT 'cleanup_value',kind,count(*),count(DISTINCT json_array(asset,asset_blob)) FROM cleanup_value GROUP BY kind
 """,
 'coverage_by_source.csv': 'SELECT * FROM org3a_source_coverage ORDER BY path',
 'coverage_by_stage.csv': """
 SELECT stage,count(*) files,sum(records) records,sum(positions) positions,sum(provisional) provisional,
 sum(structured_open) structured_open,sum(document_lines) document_lines,sum(document_open) document_open,
 sum(document_knowledge) document_knowledge,sum(code_review) code_review,sum(mismatches) mismatches
 FROM org3a_source_coverage GROUP BY stage ORDER BY stage""",
 'document_links.csv.gz': 'SELECT * FROM org3a_document_links',
 'identifier_candidates.csv': '''
 SELECT 'asset_path_multiple_releases' candidate,asset key,count(*) members,count(DISTINCT release_scope) variants
 FROM mod_asset GROUP BY asset HAVING count(DISTINCT release_scope)>1
 UNION ALL SELECT 'same_asset_blob_multiple_names',json_array(blob,release_scope),count(*),count(DISTINCT asset)
 FROM mod_asset WHERE blob<>'' GROUP BY blob,release_scope HAVING count(DISTINCT asset)>1
 UNION ALL SELECT 'same_ledger_multiple_documents',json_array(target_source_id),count(*),count(DISTINCT source_id)
 FROM document_reference GROUP BY target_source_id HAVING count(DISTINCT source_id)>1
 ''',
 'duplicate_file_links.csv': '''SELECT a.path source_path,b.path representative_path,x.git_blob
 FROM exact_file_alias x JOIN source a ON a.id=x.source_id JOIN source b ON b.id=x.representative_source_id''',
 'shared_ledger_documents.csv.gz': '''SELECT d.target_source_id,t.path ledger,d.source_id,s.path document,d.line_number,d.original_reference
 FROM document_reference d JOIN source s ON s.id=d.source_id JOIN source t ON t.id=d.target_source_id
 WHERE d.target_source_id IN (SELECT target_source_id FROM document_reference
 GROUP BY target_source_id HAVING count(DISTINCT source_id)>1)''',
 'duplicate_candidates.csv.gz': """
 SELECT catalog,scope_key,observations,distinct_values,candidate_type FROM org3a_candidate_scopes
 WHERE distinct_values=1
 UNION ALL SELECT 'identical_git_blob',json_array(git_blob),n,1,'IDENTICAL_FILE_BYTES'
 FROM (SELECT git_blob,count(*) n FROM source WHERE git_blob<>'' GROUP BY git_blob HAVING count(*)>1)
 UNION ALL SELECT 'cleanup_origin',json_array(source_id,section,locator,record_pointer,field),
 count(*),count(DISTINCT value_id),'SAME_ORIGINAL_ADDRESS_MULTIPLE_LINKS'
 FROM cleanup_origin GROUP BY source_id,section,locator,record_pointer,field HAVING count(*)>1
 UNION ALL SELECT 'record_content',json_array(source_id,section,payload_digest),members,1,'SAME_SERIALIZED_RECORD_WITHIN_SOURCE_SECTION'
 FROM org3a_record_repeat
 UNION ALL
 SELECT 'multiple_verified_origins',json_array(fact_id),count(*),1,'MULTIPLE_SOURCES_FOR_EXISTING_REPRESENTATIVE'
 FROM verified_fact_source GROUP BY fact_id HAVING count(*)>1
 UNION ALL
 SELECT 'multiple_cleanup_origins',json_array(value_id),count(*),1,'MULTIPLE_ORIGINS_FOR_EXISTING_REPRESENTATIVE'
 FROM cleanup_origin GROUP BY value_id HAVING count(*)>1
 """,
 'conflict_candidates.csv.gz': """
 SELECT catalog,scope_key,observations,distinct_values,candidate_type FROM org3a_candidate_scopes
 WHERE distinct_values>1
 UNION ALL SELECT 'existing_pin_mismatch',deferred_id,1,NULL,'PREVIOUSLY_HELD_MISMATCH' FROM org30_prior_mismatch
 """,
}

RELATIONSHIPS = [
 ('verified_value_origin','verified_fact_source.fact_id', 'explicit_foreign_key',
  'SELECT count(*) FROM verified_fact_source'),
 ('verified_to_cleanup','cleanup_value.existing_fact_id','explicit_foreign_key',
  'SELECT count(*) FROM cleanup_value WHERE existing_fact_id IS NOT NULL'),
 ('verified_to_cleanup_distinct','cleanup_value.existing_fact_id','unique_existing_ids',
  'SELECT count(DISTINCT existing_fact_id) FROM cleanup_value'),
 ('cleanup_value_origin','cleanup_origin.value_id','explicit_foreign_key','SELECT count(*) FROM cleanup_origin'),
 ('cleanup_vs_provisional_tabular','same source+section+locator+column name','address_overlap',
  """SELECT count(*) FROM (
     SELECT DISTINCT o.source_id,o.section,o.locator,CAST(j.key AS INTEGER)
     FROM cleanup_origin o JOIN extraction_tabular t USING(source_id,section,locator)
     JOIN extraction_section e USING(source_id,section) CROSS JOIN json_each(e.fields) j
     WHERE o.record_pointer='' AND j.value=o.field
     AND substr(t.roles,j.key+1,1) IN ('V','C','R','K')
     AND (SELECT count(*) FROM json_each(e.fields) k WHERE k.value=o.field)=1)"""),
 ('cleanup_vs_provisional_json','same source+section+locator+pointer','address_overlap',
  """SELECT count(*) FROM (SELECT DISTINCT o.source_id,o.section,o.locator,o.record_pointer
     FROM cleanup_origin o JOIN extraction_json j ON j.source_id=o.source_id
     AND j.section=o.section AND j.locator=o.locator AND j.pointer=o.record_pointer
     WHERE j.role IN ('V','C','R','K') AND (o.record_pointer<>'' OR o.field IN ('','/')))"""),
 ('mod_projection_to_subject','mod_observation_keys.subject_id','qualified_projection_position',
  'SELECT count(*) FROM mod_observation_keys WHERE subject_id IS NOT NULL'),
 ('mod_projection_to_provisional','projection source row minus one + field column','address_overlap',
  """SELECT count(*) FROM (SELECT DISTINCT p.source_id,t.section,t.locator,f.column_index
     FROM mod_projection p JOIN mod_projection_row m ON m.projection_id=p.id
     JOIN extraction_tabular t ON t.source_id=p.source_id AND t.section='table' AND t.locator=CAST(m.source_record-1 AS TEXT)
     JOIN mod_projection_field f ON f.projection_id=p.id AND (m.mask & (1<<f.bit))<>0
     WHERE substr(t.roles,f.column_index+1,1) IN ('V','C','R','K'))"""),
 ('phase9_to_document','phase9_knowledge_line','explicit_line','SELECT count(*) FROM phase9_knowledge_line'),
 ('phase10_to_document','phase10_evidence','explicit_line','SELECT count(*) FROM phase10_evidence'),
 ('phase10_to_phase9','phase10_prior','explicit_prior_block','SELECT count(*) FROM phase10_prior'),
 ('phase9_to_image','phase9_image_links','existing_explicit_join','SELECT count(*) FROM phase9_image_links'),
 ('document_code_review','org30_document','separate_reconsideration','SELECT count(*) FROM org30_document WHERE role=\'CODE_OR_REFERENCE\''),
 ('document_shared_ledger','document_reference.target_source_id','candidate_common_ledger',
  'SELECT count(*) FROM (SELECT target_source_id FROM document_reference GROUP BY target_source_id HAVING count(DISTINCT source_id)>1)'),
 ('assets_with_multiple_releases','mod_asset.asset','candidate_same_path_across_releases',
  'SELECT count(*) FROM (SELECT asset FROM mod_asset GROUP BY asset HAVING count(DISTINCT release_scope)>1)'),
 ('assets_sharing_bytes_across_names','mod_asset.blob and release_scope','candidate_rename_or_shared_asset',
  "SELECT count(*) FROM (SELECT blob,release_scope FROM mod_asset WHERE blob<>'' GROUP BY blob,release_scope HAVING count(DISTINCT asset)>1)"),
 ('phase4_face_correspondence','phase4_face_correspondence','previous_recheck','SELECT count(*) FROM phase4_face_correspondence'),
 ('phase4_claim_to_ledger','phase4_claim_evidence','explicit_ledger_record','SELECT count(*) FROM phase4_claim_evidence'),
 ('phase9_to_ledger','phase9_knowledge_ledger','explicit_ledger_citation','SELECT count(*) FROM phase9_knowledge_ledger'),
 ('phase10_to_ledger','phase10_ledger','explicit_ledger','SELECT count(*) FROM phase10_ledger'),
 ('image_to_document','phase3_image_document','explicit_image_citation','SELECT count(*) FROM phase3_image_document'),
]
ROW_REPEATS = """
INSERT INTO org3a_record_repeat
SELECT source_id,section,payload_digest,count(*) FROM (
 SELECT source_id,section,sha256text(payload) payload_digest FROM source_record WHERE source_id=?
) GROUP BY source_id,section,payload_digest HAVING count(*)>1
"""


def export_all(db,output,counts,by_stage,preserved):
    deferred=output/'deferred'
    reports=output/'reports'
    for filename,code in [('structured_unclassified','?'),('structured_interpretation_hold','U')]:
        export(db,deferred/(filename+'.csv.gz'),'''SELECT deferred_id,stage,path,git_blob,source_id,
        section,locator,column_index,field,pointer,role,
        CASE WHEN column_index IS NOT NULL THEN original_record -> ('$['||column_index||']') ELSE scalar_json END value_json
        FROM org30_structured WHERE role=?''',(code,))
    for filename,role in [('document_unclassified','UNCLASSIFIED'),
                          ('document_interpretation_hold','INTERPRETATION_HOLD'),
                          ('code_reference_review','CODE_OR_REFERENCE')]:
        export(db,deferred/(filename+'.csv.gz'),'SELECT * FROM org30_document_context WHERE role=?',(role,))
    export(db,deferred/'prior_mismatch.csv','SELECT * FROM org30_prior_mismatch')
    for level,field in [('stage','stage'),('file','path')]:
        export(db,deferred/f'remaining_by_{level}.csv',f'''
         SELECT {field},sum(structured_open) structured_open,sum(document_open) document_open,
         sum(code_review) code_review,sum(mismatches) prior_mismatch FROM org3a_source_coverage
         GROUP BY {field} HAVING sum(structured_open+document_open+code_review+mismatches)>0 ORDER BY {field}''')
    for name,query in TABLE_EXPORTS.items():
        export(db,reports/name,query)
    catalog={}
    for kind in ('table','view'):
        with (reports/f'{kind}_inventory.csv').open('w',encoding='utf-8',newline='') as stream:
            w=csv.writer(stream)
            w.writerow(['name','origin','rows','columns','foreign_keys','definition'])
            objects=db.execute('SELECT name,sql FROM sqlite_master WHERE type=? ORDER BY name',(kind,)).fetchall()
            catalog[kind]=Counter()
            for name,definition in objects:
                ident='"'+name.replace('"','""')+'"'
                columns=db.execute(f'PRAGMA table_info({ident})').fetchall()
                fk=db.execute(f'PRAGMA foreign_key_list({ident})').fetchall()
                # Definitions are inventoried for every view. Expensive derived views use their source counts.
                number=scalar(db,f'SELECT count(*) FROM {ident}') if kind=='table' else None
                origin='organization' if name.startswith(('org30_','org3a_')) else 'pass10'
                catalog[kind][origin]+=1
                w.writerow([name,origin,number,json.dumps(columns),json.dumps(fk),definition])
    relations={}
    with (reports/'relationship_inventory.csv').open('w',encoding='utf-8',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['relation','join_basis','confidence_or_unit','count'])
        for name,key,kind,query in RELATIONSHIPS:
            relations[name]=scalar(db,query)
            w.writerow([name,key,kind,relations[name]])
    candidate_counts={}
    for name in ('duplicate','conflict'):
        with gzip.open(reports/(name+'_candidates.csv.gz'),'rt',encoding='utf-8',newline='') as stream:
            candidate_counts[name]=dict(Counter(row['catalog'] for row in csv.DictReader(stream)))
    high_level=dict(provisional_by_role=dict(db.execute("SELECT code,sum(positions) FROM extraction_totals WHERE code IN ('V','C','R','K') GROUP BY code")))
    return dict(baseline_sha256=SHA,baseline_commit=COMMIT,
                deferred=counts,open_by_stage=by_stage,objects=catalog,relationships=relations,
                candidate_groups=candidate_counts,prior_tables_row_equal=preserved,
                source_files=scalar(db,'SELECT count(*) FROM source'),
                source_records=scalar(db,'SELECT count(*) FROM source_record'),
                structured_positions=scalar(db,'SELECT sum(positions) FROM extraction_totals'),
                document_lines=scalar(db,'SELECT count(*) FROM extraction_document'),
                exact_deferred_identifier_sets_equal=True,integrity='ok',foreign_key_errors=0,
                identity_census_scope='Recorded catalogs, selected schema fields and source addresses',
                semantic_duplicates_confirmed=0,semantic_conflicts_resolved=0,**high_level)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline',type=Path)
    p.add_argument('copy',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.baseline.resolve()==a.copy.resolve() or any(sha(f)!=SHA for f in (a.baseline,a.copy)):
        p.error('Both separately stored input files must match verified Pass 10')
    for name in ('deferred','reports'):
        (a.output/name).mkdir(parents=True,exist_ok=True)
    # Use the existing copy only. ATTACH opens the baseline explicitly read-only.
    with sqlite3.connect(a.copy,uri=True) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('ATTACH ? AS baseline',(a.baseline.resolve().as_uri()+'?mode=ro',))
        db.executescript('BEGIN IMMEDIATE;\n'+Path(__file__).with_suffix('.sql').read_text())
        counts=journal_deferred(db)
        for query in SCOPES:
            db.execute('INSERT INTO org3a_scope '+query)
        db.create_function('sha256text',1,lambda value:hashlib.sha256(value.encode()).hexdigest(),deterministic=True)
        for (source_id,) in db.execute('SELECT id FROM source ORDER BY id'):
            db.execute(ROW_REPEATS,(source_id,))
        by_stage={s:(x,y) for s,x,y in db.execute(
            'SELECT stage,sum(structured_open),sum(document_open) FROM org3a_source_coverage GROUP BY stage')}
        assert by_stage==STAGES,by_stage
        preserved=ensure_source_baseline(db)
        messages=db.execute('PRAGMA main.integrity_check').fetchall()
        foreign=db.execute('PRAGMA main.foreign_key_check').fetchall()
        assert messages==[('ok',)] and not foreign,(messages,foreign[:10])
        audit=export_all(db,a.output,counts,by_stage,preserved)
        db.commit()
    audit.update(database_sha256=sha(a.copy),database_bytes=a.copy.stat().st_size)
    (a.output/'reports'/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
