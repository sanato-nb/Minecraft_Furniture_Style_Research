-- 3-F exit read-only query contract. All existing records and structures are retained.
BEGIN;
CREATE VIEW research_master_value AS
 SELECT r.*,
  CASE WHEN v.sid IS NULL THEN 'legacy_3C_3D_selected' ELSE '3F_recovered_semantic' END AS representation,
  CASE WHEN v.sid IS NULL THEN r.value_json ELSE v.normalized_json END AS effective_value_json,
  CASE WHEN v.sid IS NULL THEN r.value_type ELSE json_type(v.normalized_json) END AS effective_json_type,
  CASE WHEN v.sid IS NULL THEN r.condition_json ELSE s.scope_json END AS effective_condition_json,
  CASE WHEN v.sid IS NULL THEN 'original_contract_tuple' ELSE 'named_semantic_scope' END AS effective_condition_format,
  v.semantic_type,v.unit,v.definition_sid,
  CASE WHEN v.sid IS NULL THEN 'legacy_not_independently_normalized'
       WHEN v.unit IS NULL THEN 'normalized_no_unit_recorded'
       ELSE 'normalized_unit_recorded' END AS unit_status,
  s.scope_kind,s.scope_json,s.evidence_json AS scope_evidence,v.scope_ptr,
  d.path AS definition_path,d.blob AS definition_git_blob,ss.sha256 AS definition_sha256
 FROM research_value r
 LEFT JOIN semantic_value v USING(sid,sec,loc,col,ptr)
 LEFT JOIN semantic_scope s ON (s.sid,s.sec,s.loc,s.scope_ptr)=(v.sid,v.sec,v.loc,v.scope_ptr)
 LEFT JOIN semantic_source ss ON ss.sid=v.definition_sid
 LEFT JOIN source d ON d.sid=ss.sid;
CREATE VIEW research_master_held AS
 SELECT u.*,src.path,src.blob,src.stage,src.format
 FROM unstructured_root u JOIN source src USING(sid);
CREATE VIEW research_master_address_status AS
 SELECT r.sid,r.sec,r.loc,r.col,r.ptr,r.field,r.contract,r.outcome,src.path,src.stage,src.blob,
 CASE WHEN v.sid IS NOT NULL THEN '3F_recovered_semantic'
      WHEN s.sid IS NOT NULL THEN 'legacy_3C_3D_selected'
      WHEN r.outcome IN ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope') THEN '3D_pending'
      ELSE 'other_unstructured' END AS representation
 FROM root r JOIN source src USING(sid)
 LEFT JOIN selected s USING(sid,sec,loc,col,ptr)
 LEFT JOIN semantic_value v USING(sid,sec,loc,col,ptr);
CREATE VIEW research_master_source_summary AS
 SELECT src.sid,src.path,src.blob,src.stage,src.format,
 count(a.sid) AS representative_addresses,
 sum(CASE WHEN a.representation='legacy_3C_3D_selected' THEN 1 ELSE 0 END) legacy_selected,
 sum(CASE WHEN a.representation='3F_recovered_semantic' THEN 1 ELSE 0 END) recovered_semantic,
 sum(CASE WHEN a.representation IN ('3D_pending','other_unstructured') THEN 1 ELSE 0 END) held
 FROM source src LEFT JOIN research_master_address_status a ON src.sid=a.sid GROUP BY src.sid;
CREATE VIEW research_master_stage_summary AS
 SELECT stage,count(*) source_count,sum(representative_addresses) representative_addresses,
 sum(legacy_selected) legacy_selected,sum(recovered_semantic) recovered_semantic,sum(held) held
 FROM research_master_source_summary GROUP BY stage;
CREATE VIEW research_master_citations AS
 SELECT c.*,d.path AS document_path,d.blob AS document_git_blob,t.path AS target_path,t.blob AS target_git_blob,
 'source_level_reference_not_value_level' AS citation_scope
 FROM source_citation c JOIN source d ON d.sid=c.doc_sid JOIN source t ON t.sid=c.target_sid;
COMMIT;
