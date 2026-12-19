CREATE TABLE org3bf_vanilla_tree (
 asset_id INTEGER PRIMARY KEY REFERENCES org3b_vanilla_asset,
 tree_blob TEXT, status TEXT NOT NULL
);
CREATE TABLE org3bf_vanilla_subject_review (
 subject_id INTEGER PRIMARY KEY REFERENCES org3b_vanilla_subject,
 status TEXT NOT NULL, basis TEXT NOT NULL
);
CREATE TABLE org3bf_mod_asset_supplement (
 id INTEGER PRIMARY KEY, release_scope TEXT NOT NULL REFERENCES org3b_release_context,
 path TEXT NOT NULL, blob TEXT NOT NULL, family TEXT NOT NULL,
 source_id INTEGER NOT NULL, section TEXT NOT NULL, locator TEXT NOT NULL,
 UNIQUE(release_scope,path,blob,family),
 FOREIGN KEY(source_id,section,locator) REFERENCES source_record
);
CREATE TABLE org3bf_cleanup_scope (
 value_id INTEGER PRIMARY KEY REFERENCES cleanup_value,
 kind TEXT NOT NULL CHECK(kind IN ('MOD_ASSET','MOD_ASSET_SUPPLEMENT','HISTORICAL_KEY')),
 mod_asset_id INTEGER REFERENCES mod_asset,
 historical_source_id INTEGER REFERENCES source,
 supplemental_asset_id INTEGER REFERENCES org3bf_mod_asset_supplement,
 CHECK ((kind='MOD_ASSET' AND mod_asset_id IS NOT NULL AND historical_source_id IS NULL AND supplemental_asset_id IS NULL)
     OR (kind='MOD_ASSET_SUPPLEMENT' AND supplemental_asset_id IS NOT NULL AND mod_asset_id IS NULL AND historical_source_id IS NULL)
     OR (kind='HISTORICAL_KEY' AND mod_asset_id IS NULL AND historical_source_id IS NOT NULL AND supplemental_asset_id IS NULL))
);
CREATE TABLE org3bf_history_row (
 source_id INTEGER,section TEXT,locator TEXT,
 scope_source_id INTEGER NOT NULL REFERENCES source,
 qualifiers TEXT NOT NULL,metric_columns TEXT NOT NULL,
 PRIMARY KEY(source_id,section,locator),
 FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular
) WITHOUT ROWID;
CREATE TABLE org3bf_row_review (
 cohort TEXT, source_id INTEGER, section TEXT, locator TEXT,
 status TEXT NOT NULL, subject_id INTEGER REFERENCES org3b_vanilla_subject,
 PRIMARY KEY(cohort,source_id,section,locator),
 FOREIGN KEY(source_id,section,locator) REFERENCES source_record
) WITHOUT ROWID;

CREATE VIEW org3bf_releases AS
 SELECT json_array('mod-source',release_scope) release_key, 'MOD_SOURCE' kind,
 mod_id,minecraft_version,mod_version,source_pin,loader_scope FROM org3b_release_context
 UNION ALL SELECT json_array('mod-runtime',mod_id,mc_version,mod_version,loader,jar_sha256),
 'MOD_RUNTIME',mod_id,mc_version,mod_version,jar_sha256,loader FROM org3b_runtime_context
 UNION ALL SELECT json_array('vanilla-tree','1.21.11'),'VANILLA_TREE','minecraft','1.21.11',NULL,
 'fed325720b8bc57bb34a7e6a864d87afe33b4f4a',NULL;

CREATE VIEW org3bf_assets AS
 SELECT json_array('mod',a.id) asset_key,json_array('mod-source',a.release_scope) release_key,
 a.asset path,a.blob,e.status FROM mod_asset a JOIN org3b_mod_asset_evidence e ON e.asset_id=a.id
 UNION ALL SELECT json_array('mod-supplement',id),json_array('mod-source',release_scope),path,blob,'EXACT_RECORDED_SOURCE_LEDGER'
 FROM org3bf_mod_asset_supplement
 UNION ALL SELECT json_array('vanilla',a.id),json_array('vanilla-tree',a.game_version),
 a.path,a.blob,t.status FROM org3b_vanilla_asset a JOIN org3bf_vanilla_tree t ON t.asset_id=a.id;

CREATE VIEW org3bf_subjects AS
 SELECT json_array('mod',s.id) subject_key,json_array('mod',s.asset_id) asset_key,
 s.kind,s.qualifiers,NULL provider_asset_key,'EXACT_RECORDED_CATALOG' status
 FROM mod_subject s
 UNION ALL SELECT json_array('vanilla',s.id),json_array('vanilla',s.asset_id),
 s.kind,s.qualifiers,CASE WHEN s.provider_id IS NOT NULL THEN json_array('vanilla',s.provider_id) END,
 coalesce(r.status,s.status)
 FROM org3b_vanilla_subject s LEFT JOIN org3bf_vanilla_subject_review r ON r.subject_id=s.id;

CREATE VIEW org3bf_catalog AS
 SELECT 'verified_fact' catalog,f.id value_id,json_array('vanilla',l.subject_id) subject_key,
 json_array('vanilla',s.asset_id) asset_key,'VANILLA_SUBJECT' status,
 f.kind,f.qualifiers conditions,f.metric,f.unit FROM verified_fact f
 JOIN org3b_vanilla_verified_link l ON l.fact_id=f.id JOIN org3b_vanilla_subject s ON s.id=l.subject_id
 UNION ALL
 SELECT 'cleanup_value',c.id,
 CASE WHEN l.subject_id IS NOT NULL THEN json_array('vanilla',l.subject_id)
      WHEN x.kind='HISTORICAL_KEY' THEN json_array('historical',x.historical_source_id,c.kind,json(c.conditions)) END,
 CASE WHEN s.asset_id IS NOT NULL THEN json_array('vanilla',s.asset_id)
      WHEN x.mod_asset_id IS NOT NULL THEN json_array('mod',x.mod_asset_id)
      WHEN x.supplemental_asset_id IS NOT NULL THEN json_array('mod-supplement',x.supplemental_asset_id) END,
 coalesce(CASE WHEN l.subject_id IS NOT NULL THEN 'VANILLA_SUBJECT' END,x.kind,'UNRESOLVED_CATALOG_SCOPE'),
 c.kind,c.conditions,c.metric,c.unit
 FROM cleanup_value c LEFT JOIN org3b_vanilla_cleanup_link l ON l.value_id=c.id
 LEFT JOIN org3b_vanilla_subject s ON s.id=l.subject_id
 LEFT JOIN org3bf_cleanup_scope x ON x.value_id=c.id;

CREATE VIEW org3bf_mod_cell_targets AS
 SELECT i.source_id,'table' section,i.locator,f.column_index,
 count(DISTINCT i.subject_id) targets,min(i.subject_id) subject_id,count(*) links
 FROM org3b_mod_projection_identity i JOIN mod_projection_row r USING(projection_id,source_record)
 JOIN mod_projection_field f ON f.projection_id=i.projection_id AND (r.mask & (1<<f.bit))<>0
 GROUP BY i.source_id,i.locator,f.column_index;

-- Address-first view. Vanilla matches are row context, unless a metric-specific contract exists.
CREATE VIEW org3bf_provisional AS
 SELECT p.*,CASE
  WHEN m.targets>1 OR (m.targets=1 AND coalesce(v.subject_id,x.subject_id) IS NOT NULL)
    OR (h.scope_source_id IS NOT NULL AND (m.targets=1 OR coalesce(v.subject_id,x.subject_id) IS NOT NULL))
    THEN 'MULTIPLE_CONTEXTS'
  WHEN m.targets=1 THEN 'MOD_PROJECTED_CELL'
  WHEN m.targets=0 THEN 'MOD_PROJECTION_NO_SUBJECT'
  WHEN h.scope_source_id IS NOT NULL AND EXISTS(SELECT 1 FROM json_each(h.metric_columns) WHERE value=p.column_index)
    THEN 'HISTORICAL_METRIC_ADDRESS'
  WHEN h.scope_source_id IS NOT NULL THEN 'HISTORICAL_ROW_CONTEXT'
  WHEN coalesce(v.subject_id,x.subject_id) IS NOT NULL THEN 'VANILLA_ROW_CONTEXT'
  WHEN x.status IS NOT NULL THEN 'VANILLA_ROW_UNRESOLVED'
  WHEN p.pointer IS NOT NULL THEN 'JSON_NO_SUBJECT_CONTRACT'
  ELSE 'NO_ADDRESS_CONTRACT' END identity_status,
 CASE WHEN m.targets=1 THEN json_array('mod',m.subject_id) END mod_candidate,
 CASE WHEN coalesce(v.subject_id,x.subject_id) IS NOT NULL
      THEN json_array('vanilla',coalesce(v.subject_id,x.subject_id)) END vanilla_candidate,
 CASE WHEN h.scope_source_id IS NOT NULL THEN
      json_array('historical',h.scope_source_id,'recorded_'||substr(h.section,7),json(h.qualifiers))
 END historical_candidate
 FROM extraction_research_values p
 LEFT JOIN org3bf_mod_cell_targets m USING(source_id,section,locator,column_index)
 LEFT JOIN org3b_vanilla_row_identity v USING(source_id,section,locator)
 LEFT JOIN org3bf_row_review x ON x.cohort='vanilla' AND x.source_id=p.source_id
    AND x.section=p.section AND x.locator=p.locator
 LEFT JOIN org3bf_history_row h USING(source_id,section,locator);
