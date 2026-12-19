CREATE TABLE org3bh_contract (
 code TEXT PRIMARY KEY, basis TEXT NOT NULL
) WITHOUT ROWID;
CREATE TABLE org3bh_tabular (
 source_id INTEGER, section TEXT, locator TEXT,
 contract TEXT NOT NULL REFERENCES org3bh_contract,
 subject_key TEXT NOT NULL CHECK(json_valid(subject_key)), status TEXT NOT NULL,
 columns_json TEXT NOT NULL CHECK(json_valid(columns_json)),
 PRIMARY KEY(source_id,section,locator,contract,subject_key),
 FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular
) WITHOUT ROWID;
CREATE TABLE org3bh_json (
 source_id INTEGER, section TEXT, locator TEXT, pointer TEXT,
 contract TEXT NOT NULL REFERENCES org3bh_contract,
 subject_key TEXT NOT NULL CHECK(json_valid(subject_key)), status TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator,pointer),
 FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json
) WITHOUT ROWID;
CREATE TABLE org3bh_cleanup_link (
 value_id INTEGER, source_id INTEGER, section TEXT, locator TEXT, field TEXT,
 contract TEXT NOT NULL REFERENCES org3bh_contract, subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),
 scope_level TEXT NOT NULL,
 PRIMARY KEY(value_id,source_id,section,locator,field),
 FOREIGN KEY(value_id) REFERENCES cleanup_value,
 FOREIGN KEY(source_id,section,locator) REFERENCES source_record
) WITHOUT ROWID;
CREATE VIEW org3bh_provisional AS
 SELECT p.*,coalesce(t.status,j.status,p.current_status) bulk2_status,
 coalesce(t.contract,j.contract,p.identity_contract) bulk2_contract,
 coalesce(t.subject_key,j.subject_key,p.subject_key) bulk2_subject_key
 FROM org3bg_provisional p
 LEFT JOIN org3bh_tabular t ON (t.source_id,t.section,t.locator)=(p.source_id,p.section,p.locator)
  AND EXISTS(SELECT 1 FROM json_each(t.columns_json) WHERE value=p.column_index)
 LEFT JOIN org3bh_json j ON (j.source_id,j.section,j.locator,j.pointer)=(p.source_id,p.section,p.locator,p.pointer);
CREATE TABLE org3bh_reviewed_source (
 source_id INTEGER REFERENCES source, section TEXT,
 PRIMARY KEY(source_id,section)
) WITHOUT ROWID;
CREATE VIEW org3bh_pending AS
 SELECT p.*,CASE
 WHEN p.bulk2_status='CONDITIONAL_TEXTURE_REF' THEN 'Pinned PNG or exact binding unavailable'
 WHEN p.bulk2_status='MOD_PROJECTION_NO_SUBJECT' THEN 'Original geometry provider unresolved or absent'
 WHEN s.source_id IS NULL THEN 'Source section outside second-pass contracts'
 WHEN p.bulk2_status IN ('VANILLA_ROW_CONTEXT','HISTORICAL_ROW_CONTEXT')
  THEN 'Row context retained; no matching field-level contract'
 ELSE 'Reviewed source; field contract or required evidence did not match'
 END pending_reason
 FROM org3bh_provisional p LEFT JOIN org3bh_reviewed_source s USING(source_id,section)
 WHERE p.bulk2_status NOT IN ('MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION','BULK2_VALUE','BULK2_RELATION','BULK2_INSTANCE');
