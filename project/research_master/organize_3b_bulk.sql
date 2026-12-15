CREATE TABLE org3bg_contract (
 code TEXT PRIMARY KEY, basis TEXT NOT NULL
) WITHOUT ROWID;
CREATE TABLE org3bg_tabular (
 source_id INTEGER, section TEXT, locator TEXT, contract TEXT NOT NULL REFERENCES org3bg_contract,
 subject_key TEXT NOT NULL CHECK(json_valid(subject_key)), status TEXT NOT NULL,
 columns_json TEXT NOT NULL CHECK(json_valid(columns_json)),
 PRIMARY KEY(source_id,section,locator,contract,subject_key),
 FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular
) WITHOUT ROWID;
CREATE TABLE org3bg_json (
 source_id INTEGER, section TEXT, locator TEXT, pointer TEXT,
 contract TEXT NOT NULL REFERENCES org3bg_contract, subject_key TEXT NOT NULL CHECK(json_valid(subject_key)),
 status TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator,pointer),
 FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json
) WITHOUT ROWID;

CREATE VIEW org3bg_provisional AS
 SELECT p.*,coalesce(t.status,j.status,p.identity_status) current_status,
 coalesce(t.contract,j.contract) identity_contract,
 coalesce(t.subject_key,j.subject_key,p.mod_candidate) subject_key
 FROM org3bf_provisional p
 LEFT JOIN org3bg_tabular t ON t.source_id=p.source_id AND t.section=p.section AND t.locator=p.locator
  AND EXISTS(SELECT 1 FROM json_each(t.columns_json) WHERE value=p.column_index)
 LEFT JOIN org3bg_json j ON j.source_id=p.source_id AND j.section=p.section AND j.locator=p.locator AND j.pointer=p.pointer;

CREATE VIEW org3bg_cleanup_address_evidence AS
 SELECT c.id value_id,o.source_id,o.section,o.locator,o.field,t.contract,t.subject_key,t.status,
        c.kind,c.asset,c.asset_blob,c.conditions,c.metric,c.unit,o.basis
 FROM cleanup_value c JOIN cleanup_origin o ON o.value_id=c.id AND o.field=c.metric AND o.record_pointer=''
 JOIN org3bg_tabular t USING(source_id,section,locator) JOIN extraction_section e USING(source_id,section)
 JOIN extraction_tabular a USING(source_id,section,locator)
 CROSS JOIN json_each(t.columns_json) x
 WHERE o.field=json_extract(e.fields,'$['||x.value||']') AND substr(a.roles,x.value+1,1)='L'
   AND ((t.contract IN ('C_MODEL','C_EFFECTIVE') AND o.basis='MOD_FIXED_SOURCE_MODEL_LEDGER'
     AND c.asset=json_extract(t.subject_key,'$[1]') AND c.asset_blob=json_extract(t.subject_key,'$[2]')
     AND json(c.conditions)=json_array(json_extract(t.subject_key,'$[3]'),json_extract(t.subject_key,'$[4]')))
    OR (t.contract='F_HISTORY_METRIC' AND o.basis IN ('DECLARED_SNAPSHOT_VALUE','DECLARED_SNAPSHOT_RUNTIME')
     AND c.asset=(SELECT path FROM source WHERE id=json_extract(t.subject_key,'$[1]'))
     AND c.asset_blob=(SELECT git_blob FROM source WHERE id=json_extract(t.subject_key,'$[1]'))
     AND json(c.conditions)=json_extract(t.subject_key,'$[3]')));
