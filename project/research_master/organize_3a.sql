CREATE TABLE org30_baseline (
 sha256 TEXT PRIMARY KEY, version TEXT NOT NULL, commit_sha TEXT NOT NULL
) WITHOUT ROWID;

CREATE TABLE org30_tabular (
 source_id INTEGER, section TEXT, locator TEXT, column_index INTEGER,
 field TEXT, role TEXT NOT NULL CHECK(role IN ('?','U')),
 PRIMARY KEY(source_id,section,locator,column_index),
 FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular
) WITHOUT ROWID;

CREATE TABLE org30_json (
 source_id INTEGER, section TEXT, locator TEXT, pointer TEXT,
 role TEXT NOT NULL CHECK(role IN ('?','U')),
 PRIMARY KEY(source_id,section,locator,pointer),
 FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json
) WITHOUT ROWID;

CREATE TABLE org30_document (
 source_id INTEGER, line_number INTEGER, role TEXT NOT NULL
 CHECK(role IN ('UNCLASSIFIED','INTERPRETATION_HOLD','CODE_OR_REFERENCE')),
 basis TEXT NOT NULL,
 PRIMARY KEY(source_id,line_number),
 FOREIGN KEY(source_id,line_number) REFERENCES extraction_document
) WITHOUT ROWID;

CREATE TABLE org30_mismatch (
 source_id INTEGER, section TEXT, locator TEXT, record_pointer TEXT,
 field TEXT, reason TEXT, PRIMARY KEY(source_id,section,locator,record_pointer,field,reason),
 FOREIGN KEY(source_id,section,locator,record_pointer,field,reason) REFERENCES cleanup_hold
) WITHOUT ROWID;

CREATE VIEW org30_structured AS
 SELECT json_array('tabular',t.source_id,t.section,t.locator,t.column_index) deferred_id,
 s.stage,s.path,s.git_blob,t.source_id,t.section,t.locator,t.column_index,t.field,
 NULL pointer,t.role,r.payload original_record,NULL scalar_json
 FROM org30_tabular t JOIN source s ON s.id=t.source_id JOIN source_record r USING(source_id,section,locator)
 UNION ALL
 SELECT json_array('json',j.source_id,j.section,j.locator,j.pointer),
 s.stage,s.path,s.git_blob,j.source_id,j.section,j.locator,NULL,NULL,j.pointer,
 j.role,NULL,x.scalar_json
 FROM org30_json j JOIN extraction_json x USING(source_id,section,locator,pointer)
 JOIN source s ON s.id=j.source_id;

CREATE VIEW org30_document_context AS
 SELECT json_array('document',d.source_id,d.line_number) deferred_id,
 s.stage,s.path,s.git_blob,d.*,l.heading,l.kind,l.text,
 (SELECT json_group_array(json_array(p.path,r.original_reference))
  FROM document_reference r JOIN source p ON r.target_source_id=p.id
  WHERE r.source_id=d.source_id AND r.line_number=d.line_number) ledger_refs
 FROM org30_document d JOIN document_line l USING(source_id,line_number)
 JOIN source s ON s.id=d.source_id;

CREATE VIEW org30_prior_mismatch AS
 SELECT json_array('prior_mismatch',m.source_id,m.section,m.locator,m.record_pointer,m.field,m.reason) deferred_id,
 s.stage,s.path,s.git_blob,m.*,h.observed,h.expected
 FROM org30_mismatch m JOIN cleanup_hold h USING(source_id,section,locator,record_pointer,field,reason)
 JOIN source s ON s.id=m.source_id;

CREATE VIEW org3a_source_coverage AS
 WITH roles AS (
  SELECT source_id,sum(positions) positions,
  sum(CASE WHEN code IN ('C','K','R','V') THEN positions ELSE 0 END) provisional,
  sum(CASE WHEN code IN ('?','U') THEN positions ELSE 0 END) structured_open
  FROM extraction_totals GROUP BY source_id
 ), docs AS (
  SELECT source_id,count(*) lines,sum(class IN ('INTERPRETATION_HOLD','UNCLASSIFIED')) document_open,
  sum(class IN ('MEASUREMENT_OR_OBSERVATION','COMPARISON','CONDITION_OR_EXCEPTION','MODELING_GUIDANCE','RESEARCH_CLAIM')) document_knowledge,
  sum(class='CODE_OR_REFERENCE') code_review
  FROM extraction_document GROUP BY source_id
 )
 SELECT s.id source_id,s.path,s.git_blob,s.stage,s.format,s.records,coalesce(r.positions,0) positions,
 coalesce(r.provisional,0) provisional,coalesce(r.structured_open,0) structured_open,
 coalesce(d.lines,0) document_lines,coalesce(d.document_open,0) document_open,
 coalesce(d.document_knowledge,0) document_knowledge,coalesce(d.code_review,0) code_review,
 (SELECT count(*) FROM org30_mismatch m WHERE m.source_id=s.id) mismatches
 FROM source s LEFT JOIN roles r ON r.source_id=s.id LEFT JOIN docs d ON d.source_id=s.id;

CREATE VIEW org3a_document_links AS
 SELECT 'phase9_ledger_citation' evidence_kind,k.block_id knowledge_id,k.source_id,k.line_number,
 k.target_source_id,k.original_reference detail FROM phase9_knowledge_ledger k
 UNION ALL
 SELECT 'phase10_ledger_'||l.scope,l.knowledge_id,k.source_id,NULL,l.source_id,
 json_array(l.section,l.locator) FROM phase10_ledger l JOIN phase10_knowledge k ON k.id=l.knowledge_id
 UNION ALL
 SELECT 'phase4_claim_record',NULL,p.source_id,p.line_number,p.target_id,
 json_array(p.section,p.locator) FROM phase4_claim_evidence p
 UNION ALL
 SELECT 'image_document_reference',NULL,p.source_id,p.line_number,p.image_id,p.reference FROM phase3_image_document p;

-- Catalog-specific scope. Keys retain the original qualifiers and units.
CREATE TABLE org3a_scope (
 catalog TEXT, scope_key TEXT, observations INTEGER NOT NULL, distinct_values INTEGER NOT NULL,
 PRIMARY KEY(catalog,scope_key)
) WITHOUT ROWID;

CREATE VIEW org3a_candidate_scopes AS
 SELECT catalog,scope_key,observations,distinct_values,
 CASE WHEN distinct_values=1 THEN 'REPEATED_WITHIN_RECORDED_SCOPE'
      ELSE 'DIFFERENT_VALUES_WITHIN_RECORDED_SCOPE' END candidate_type
 FROM org3a_scope;

CREATE VIEW org3a_mod_releases AS
 SELECT release_scope,json_extract(release_scope,'$[0]') mod_id,
 json_extract(release_scope,'$[1]') source_pin,
 json_extract(release_scope,'$[2]') minecraft_version,
 json_extract(release_scope,'$[3]') mod_version,count(*) assets
 FROM mod_asset GROUP BY release_scope;

CREATE VIEW org3a_mod_subject_context AS
 SELECT s.id subject_id,s.kind,s.qualifiers,a.id asset_id,a.asset,a.blob,a.release_scope
 FROM mod_subject s JOIN mod_asset a ON a.id=s.asset_id;

CREATE TABLE org3a_record_repeat (
 source_id INTEGER REFERENCES source(id),section TEXT,payload_digest TEXT,members INTEGER NOT NULL,
 PRIMARY KEY(source_id,section,payload_digest)
) WITHOUT ROWID;
