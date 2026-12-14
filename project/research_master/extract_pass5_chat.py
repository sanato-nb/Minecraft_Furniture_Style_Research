"""Incremental extraction on the pinned pass-4 DB; only unresolved roles may change."""
import argparse,collections,hashlib,json,re,sqlite3,csv
from pathlib import Path
BASE='43c133f3bf9f1bc2c1164ec477fc72d8495543e59c012da647c4f74073d132cb'
TOTAL=16457492
# Explicit ledger-family and field contracts read from the pinned DB. No generic field-name fallback.
RULES={
'1-3':{
'D_PROPERTY_DOMAINS.csv.gz':{'Q':'property','C':'rules_using_property'},
'D_MULTIPART_ASSEMBLIES.csv.gz':{'V':'selected_rule_indices','C':'selected_rule_count'},
'CONNECTION_RULES.csv':{'Q':'json_properties','C':'json_rule_count','V':'classification','I':'registered_class'},
'B_AF_155_MODEL_REF_INDEX.csv':{'T':'asset_presence_in_pinned_tree','C':'distinct_blockstate_sources','E':'source_examples'},
'another_face_uv_rect_batch_1_of_3.csv':{'C':'original_png_w original_png_h rect_area zero_area pixel_integer_aligned within_original_png','Q':'origin_mapping'},
'another_face_uv_rect_batch_2_of_3.csv':{'C':'original_png_w original_png_h rect_area zero_area pixel_integer_aligned within_original_png','Q':'origin_mapping'},
'another_face_uv_rect_batch_3_of_3.csv':{'C':'original_png_w original_png_h rect_area zero_area pixel_integer_aligned within_original_png','Q':'origin_mapping'},
'handcrafted_16_leaf_face_rects_786.csv':{'C':'png_width png_height zero_area'},
'A_ANOTHER_204_PRIOR_CROSSWALK.csv':{'I':'normalized_source_path','V':'parent_ref','E':'source_ledger pinned_upstream_bytes','T':'model_ref_path_match A_direct_bytes_read A_rehash_status','Q':'denominator'},
'model_geometry_derived_189.csv':{'C':'possible_face_slots undeclared_face_slots flat_elements has_rotated has_flat face_declaration_rate','V':'model_root','E':'source_metrics','Q':'texture_atlas_hint'},
'E_ELEMENT_EVIDENCE.csv':{'C':'local_size assembly_size zero_axes','V':'texture_slots'},
'another_face_material_groups_113.csv':{'V':'raw_face_slot slot_resolution_chain raw_resolved_reference normalized_reference leaf_override_used original_template_parent','C':'template_face_count','T':'resolution_status','Q':'texture_source'},
'A_INPUT_MANIFEST.csv':{'Q':'prior_version file_kind','E':'repo_path bytes','T':'reads_ok'},
'B_BLOCKSTATE_INVENTORY.csv':{'E':'bytes','I':'origin_type'},
'ENTRY_QUEUE.csv':{'I':'asset_family origin_type resource_kind','M':'file_count next_stage','E':'start_source_path end_source_path','T':'processing_status'},
'A_LATEST_MAIN_SOURCE_REHASH_20261118.csv':{'I':'group','E':'bytes'},
'shutter_43_leaf_resolved_source_face_uv.csv':{'V':'parent_template slot_resolution_chain override_used','T':'previous_png_sampled'},
'another_33_leaf_807_face_uv_rects.csv':{'C':'zero_area'},
'another_69_templates_direct_original_geometry.csv':{'C':'uv_reversed_faces zero_uv_faces missing_uv_faces rotated_face_uv declared_cullfaces element_shade_false face_directions unique_face_texture_refs texture_defaults_slots'},
'C_GEOMETRY_REUSE.csv':{'I':'source_key','C':'effective_model_count'},
'A_HANDCRAFTED_PRIOR_SCOPE.csv':{'I':'record_type','V':'parent_ref','T':'A_tree_match A_original_bytes_read'},
'B_JAVA_KOTLIN_SOURCE_INDEX.csv':{'E':'bytes','I':'file_ext path_class'},
'new_10_blockstates_applied_model_records.csv':{'V':'apply_model','Q':'multipart_when'},
'E_SAMPLE_METRICS.csv':{'I':'translation','C':'model_applications width_height_depth width_height_depth_blocks front_fill_pct side_fill_pct top_fill_pct','E':'projection_mask_hashes'},
'A_CHAIR_39_RELATIONS.csv':{'V':'parent_template variant_ref','C':'face_bottom face_seat face_back apply_records_from_v23','T':'A_leaf_bytes_read','Q':'denominator coordinate_note'},
'A_ANOTHER_69_TEMPLATES.csv':{'I':'template_ref','V':'parent_ref','T':'v18_selected A_direct_bytes_read','Q':'denominator'},
},
'1-4':{
'1-5_TEXTURE_UV_HANDOFF.csv':{'C':'static_faces animated_faces distinct_texture_ids sampled_vanilla_faces'},
'REMOTE_INPUT_MANIFEST.csv':{'E':'path bytes data_rows'},
'OAK_CHAIR_RUNTIME_BINDING.csv':{'Q':'source_selector'},
'ALTERNATE_SPRITE_RUNTIME.csv':{'I':'candidate_path sprite','C':'model_bindings directly_selected_models oak_states_using','R':'atlas_result outcome'},
'VANILLA_CONTROLS.csv':{'E':'geometry_path texture_path'},
'MISSING_TEXTURE_RELEASE_CHECK.csv':{'I':'expected_png','T':'pinned_git_exists fabric_402_exists neoforge_403_exists'},
'1-4_SOURCE_EXCEPTIONS.csv':{'C':'model_face_uses','T':'source_status','M':'next_check'},
'CASE_COMPARISON.csv':{'I':'sampled_vanilla_texture_ids'},
'ALTERNATE_ASSET_CANDIDATES.csv':{'I':'candidate_path'},
'MISSING_SPRITE_RUNTIME.csv':{'I':'requested','R':'outcome'},
'UV_OUTCOME_COUNTS.csv':{'T':'original_status outcome'},
'ANIMATION_FRAMES.csv':{'V':'declared_frametime declared_interpolate'},
},
'1-5':{
'REMOTE_INPUT_MANIFEST.csv':{'E':'path bytes data_rows'},
'VANILLA_SOURCE_PROVENANCE.csv':{'E':'bytes','I':'controls'},
'MOD_CASE_SCOPE.csv':{'C':'applications static_faces animated_faces'},
'VANILLA_CONTROL_OPTIONS.csv':{'I':'control categories','Q':'axis','E':'state_path particle_only_path'},
'APPLICATIONS.csv':{'E':'state_path'},
'review_conditions.csv':{'I':'finding_id','Q':'review_condition','E':'runtime_checks'},
'PARENT_EXCEPTIONS.csv':{'I':'model_resource'},
'CATEGORY_COVERAGE.csv':{'I':'category vanilla_cases mod_cases mod_cohorts findings'},
'RUNTIME_VERIFICATION.csv':{'I':'test_id'},
'VANILLA_MCMETA.csv':{'E':'path','V':'frame_count frametime interpolate'},
'STATE_EXCEPTIONS.csv':{'E':'state_path'},
},
'1-1':{
'PROVIDED_MODEL_JSON_SHA_CENSUS.csv':{'I':'group source_relative_path','E':'provided_path user_bytes mirror_bytes','T':'match_user_mirror match_previous_ledger match_size user_exists mirror_exists'},
'SOURCE_PROJECTED_NORTH_FACE_SEAMS.csv':{'I':'texture_group left_source_png right_source_png','Q':'left_variant_index right_variant_index property projection_is_mathematical_hypothesis','C':'rgb_diff_sum mean_abs_rgb edge_pixels_mismatched pixel_pairs rgb_channel_differences'},
'WORLD_FACE_AUDIT_186.csv':{'Q':'variant_index x y z property','V':'source_enum source_rotation_name','C':'face_direction_changed','I':'source_texture_png'},
'COLORMAP_GRASS_ROW_AUDIT.csv':{'Q':'y','C':'pixels white_x_greater_y nonwhite_x_less_equal_y white_region_exception_count nonwhite_region_exception_count'},
'ENDPOINT_MODEL_GEOMETRY.csv':{'K':'source_static_z_rotation_changed source_face_UV_layout_changed source_model_texture_slot_changed','Q':'source_only_static_endpoints','V':'animated_intermediate_keyframes_in_given_JSON side_chain'},
'01_누적150종_픽셀측정.csv':{'Q':'edition source_branch','C':'visible_pct dominant_pct_visible mean_saturation adjacent_horizontal_delta adjacent_vertical_delta left_right_seam_delta top_bottom_seam_delta direction_ratio_vertical_over_horizontal'},
'DOOR_HALF_ALIGNMENT.csv':{'I':'pair_key lower_state_id upper_state_id lower_model upper_model','Q':'lower_y_rotation upper_y_rotation','C':'lower_top_local_y upper_bottom_local_y xz_footprint_match rotation_match vertical_contact_at_block_boundary source_geometry_pair_aligned'},
'MODEL_FACE_RESOLUTION.csv':{'I':'model_role source_face','E':'geometry_declared_in','V':'geometry_from_xyz geometry_to_xyz source_face_texture_slot resolved_texture_source_path particle_resolved_from_model_chain','Q':'is_1_1_08_target_texture','T':'material_resolution_status'},
'MODEL_FACE_SPRITE_BINDINGS_186.csv':{'Q':'variant_index model_rotation_x model_rotation_y model_rotation_z property','I':'model_local_face sprite_id','E':'expected_original_png'},
'TEMPLATE_UV_FACE_VALIDATION.csv':{'E':'provided_path','I':'face_side','V':'required_slot uv0 uv1 uv2 uv3 face_rotation','C':'source_png_dimension source_texel_area','T':'slot_match rotation_valid'},
'TEXTURE_150_SCOPE_LEDGER.csv':{'M':'stage_id stage_revision_at_integration stage_latest_live_revision integrated_source_record','E':'user_supplied_asset_path','T':'source_scope_complete_at_pinned_reference source_scope_complete_latest_live new_png_binary_measured_in_integration animation_source_study_latest_live'},
'TRAPDOOR_MODEL_FACE_UV_RGBA.csv':{'I':'wood variant_family model_template','C':'patch_width patch_height texel_references'},
'SHELF_STATIC_STATE_ASSEMBLIES.csv':{'I':'wood body_model front_model','V':'side_chain','Q':'yaw','C':'models faces source_texel_uses'},
'DOOR_UNIQUE_SIDE_SEAM_PATTERNS.csv':{'I':'wood upper_model lower_model','Q':'blockstate_rotation model_pattern_signature','V':'source_columns','K':'rgba_equal_column_pairs both_nontransparent_column_pairs RGB_L1_sum_visible_pairs alpha_mismatch_column_pairs alpha_mismatch_local_columns','T':'thin_face_new_sample'},
},
'1-2':{
'A_UNRESOLVED.csv':{'I':'issue_key full_source_path','T':'issue_category resolution_required_in_A','M':'owned_by_followup_stage','E':'existing_original_proof_reference'},
'04_SOURCE_REVIEW_LEDGER_544.csv':{'Q':'minecraft_version','I':'P1_category','T':'explicit_direct_review_rounds_count explicit_direct_review_flag_any selected_21_historical_CSV_link_count selected_21_historical_unique_CSV_files geometry_UV_png_blockstate_complete all_history_reconciled model_semantics_completion_unknown v35_to_v61_explicit_direct_JSON_review_flags_rounds v63_original_anvil_model_JSON_rechecked v63_historical_link_count_179_scope v63_current_direct_JSON_read_flag_any_v35_v63 v63_updated_selected_proof_tier v63_full_history_reconciled v64_prior_report_original_JSON_read_claim_named_model v65_non_inventory_historical_CSV_witness_count v65_non_inventory_historical_source_row_count v65_historical_semantic_claims_all_audited v66_oak_shelf_inventory_not_selected_by_blockstate v66_new_unique_direct_model_read_flag v66_new_direct_JSON_prior_historical_only v66_cumulative_original_JSON_direct_recheck_v35_v66 v67_selected_original_model_JSON_source_reopened v67_no_parent_elements_original_JSON_proven v67_all_model_geometry_UV_png_state_done v68_client_runtime_shape_certified v69_source_7_rules_all_8_boolean_cases_checked','C':'v66_v33_inferred_UV_148_row_model_faces v66_v38_original_parent_explicit_UV_faces v66_v38_leaf_inherited_explicitUV_faces v66_new28_own_element_count v66_new28_own_face_count v66_new28_original_explicitUV_face_count v67_source_effective_face_references v67_source_blockstate_direct_target_variants v68_parent_inherited_original_face_application_count v69_source_face_count v69_multipart_number_of_selected_states'},
'07_P1_544_EVIDENCE_LEDGER.csv':{'T':'v48_source_declared_own_explicitUV v48_parent_source_faces_referenced v50_world_state_model_referenced v56_v53_new175_cohort_scope v62_all_v5_to_v43_historical_files_exhaustively_audited v63_historical_CSV_row_link_count_after_new_v30 v64_whole_v5_v43_semantic_history_reconciled v66_inventory_only_template_or_leaf_not_in_blockstate v67_original_leaf_own_elements_zero v69_original_state_exhaustive_8_pass v69_all_model_geometry_PNG_pixel_client_certified','C':'v55_cumulative_v54_v55_source_PNG_face_refs v55_cumulative_v54_v55_source_PNG_weighted_pixels v66_v33_original_faces_without_explicitUV v68_new_original_full_RGBA_pixel_measurements v50_original_own_explicitUV v50_original_own_implicitUV v51_own_explicit_uv v51_own_implicit_uv v56_original_face_refs_unresolved_template v59_unresolved_template_texture_face_refs v59_Pillow_front_originalUV_face_refs v60_explicitUV_reversed_U_faces v60_cullface_down_count v60_Pillow_original_explicitUV_frame_face_checks v60_template_unresolved_face_references v61_missingUV_engine_unverified_faces v61_content_tintindex_0_faces v61_abstract_template_unresolved_faces v61_content_surface_y_source v63_anvil_original_blockstate_variants','V':'v53_texture_override_json v53_original_model_parent v52_source_parent v52_blockstate_source_references','E':'v66_original_source_face_proof_artifacts v61_original_animation_source_mcmeta_refs'},
}}
SQLITE_RULES={
('1-4','research_texture_uv_runtime.sqlite.xz','table:alternate_sprite_runtime'):{'I':'candidate_path sprite'},
('1-4','research_texture_uv_runtime.sqlite.xz','table:missing_sprite_runtime'):{'I':'requested'},
('1-4','research_texture_uv_runtime.sqlite.xz','table:prior_zero_uv_support'):{'E':'ledger_path'},
('1-5','comparison.sqlite.xz','table:finding_case'):{'I':'finding_id'},
('1-5','comparison.sqlite.xz','table:handoff_runtime'):{'I':'finding_id test_id'},
('1-5','comparison.sqlite.xz','table:parent_exception'):{'I':'model_resource'},
('1-5','comparison.sqlite.xz','table:phase_gate'):{'I':'gate_id'},
('1-5','comparison.sqlite.xz','table:runtime_case'):{'I':'test_id'},
('1-5','comparison.sqlite.xz','table:source_artifact'):{'E':'bytes'},
('1-5','comparison.sqlite.xz','table:state_exception'):{'E':'state_path'},
}
NUM=re.compile(r'[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
# For historical review ledgers, only numeric measurements count as C. Status placeholders are evidence of review state, never geometry values.
STATUS=re.compile(r'^(?:not_|false_|true_|prior_|unverified|unknown|absent|present|pending|none$)',re.I)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def scalar(d,q,args=()):return d.execute(q,args).fetchone()[0]
def counts(d):return dict(d.execute('select code,sum(positions) from extraction_totals group by code'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--db',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 assert digest(a.db)==BASE,'wrong baseline'
 d=sqlite3.connect(a.db);d.execute('pragma foreign_keys=on');d.execute('pragma busy_timeout=30000')
 before=counts(d);assert sum(before.values())==TOTAL and before['?']==1181512 and before['U']==54368
 protected={t:scalar(d,'select count(*) from '+t) for t in ('source','source_body','source_record','verified_fact','verified_fact_source','cleanup_value','cleanup_origin','cleanup_hold','extraction_json','extraction_document','phase4_face_correspondence')}
 d.executescript('BEGIN IMMEDIATE; CREATE TABLE phase5_chat_tabular_delta(source_id INTEGER,section TEXT,locator TEXT,previous_roles TEXT NOT NULL,new_roles TEXT NOT NULL,PRIMARY KEY(source_id,section,locator),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;')
 tally=collections.Counter();diff=collections.Counter();report=[]
 sections=d.execute("select s.id,s.stage,s.path,s.format,e.section,e.fields,e.group_id from extraction_section e join source s on s.id=e.source_id where exists(select 1 from extraction_totals t where t.source_id=s.id and t.group_id=e.group_id and t.code in ('?','U')) order by case s.stage when '1-3' then 0 when '1-4' then 1 when '1-5' then 2 when '1-2' then 3 else 4 end,s.path,e.section").fetchall()
 print('sections loaded',len(sections),flush=True)
 for sid,stage,path,fmt,sec,fields,gid in sections:
  name=Path(path).name;rules=RULES.get(stage,{}).get(name,{}) if fmt=='TABLE' else SQLITE_RULES.get((stage,name,sec),{})
  if not rules:continue
  fields=json.loads(fields);mapping={f:c for c,fs in rules.items() for f in fs.split()}; use={i:mapping[f] for i,f in enumerate(fields) if f in mapping}
  if not use:continue
  # versioned source review ledgers must carry the pinned model identity keys.
  if name in ('04_SOURCE_REVIEW_LEDGER_544.csv','07_P1_544_EVIDENCE_LEDGER.csv') and not {'source_model','source_path','source_git_blob_sha'}<=set(fields):continue
  changes=[];local=collections.Counter()
  for loc,roles,payload in d.execute("select t.locator,t.roles,r.payload from extraction_tabular t join source_record r using(source_id,section,locator) where t.source_id=? and t.section=? and (instr(t.roles,'?') or instr(t.roles,'U'))",(sid,sec)):
   vals=json.loads(payload);assert len(vals)==len(roles)==len(fields)
   new=list(roles)
   for i,c in use.items():
    old=roles[i]
    if old not in '?U':continue
    val=vals[i][1] if fmt=='SQLITE' else vals[i]
    if val in (None,''):continue # no inflation by blank cells
    if name in ('04_SOURCE_REVIEW_LEDGER_544.csv','07_P1_544_EVIDENCE_LEDGER.csv') and c=='C' and not NUM.fullmatch(str(val)):
     if STATUS.search(str(val)):c='T'
     else:continue
    new[i]=c;tally[stage,old,c]+=1;diff[sid,gid,old]-=1;diff[sid,gid,c]+=1;local[old,c]+=1
   nr=''.join(new)
   if nr!=roles:changes.append((sid,sec,loc,roles,nr))
  if changes:
   d.executemany('insert into phase5_chat_tabular_delta values(?,?,?,?,?)',changes)
   d.executemany('update extraction_tabular set roles=? where source_id=? and section=? and locator=? and roles=?',((n,s,se,l,o) for s,se,l,o,n in changes))
   print('applied',stage,Path(path).name,sec,sum(local.values()),flush=True)
   report.append({'path':path,'stage':stage,'section':sec,'rows':len(changes),'positions':sum(local.values()),'research':sum(n for (o,c),n in local.items() if c in 'VCRK'),'fields':sorted(set(mapping)&set(fields))})
 print('all rules applied',sum(tally.values()),flush=True)
 for (sid,gid,c),n in diff.items():
  d.execute('insert into extraction_totals values(?,?,?,?) on conflict(source_id,group_id,code) do update set positions=positions+excluded.positions',(sid,gid,c,n))
 d.execute('delete from extraction_totals where positions=0');assert not scalar(d,'select count(*) from extraction_totals where positions<0')
 after=counts(d);new=sum(tally.values());assert new==before['?']+before['U']-after['?']-after['U'];assert sum(after.values())==TOTAL
 # Independently reread every changed row and verify the exact role transitions against the original address.
 checked=collections.Counter();rows=0
 for stage,fmt,old,newroles,actual,payload in d.execute('select s.stage,s.format,x.previous_roles,x.new_roles,t.roles,r.payload from phase5_chat_tabular_delta x CROSS JOIN extraction_tabular t using(source_id,section,locator) CROSS JOIN source_record r using(source_id,section,locator) CROSS JOIN source s on s.id=x.source_id'):
  assert actual==newroles and len(old)==len(newroles)==len(json.loads(payload));rows+=1
  for a1,b in zip(old,newroles):
   if a1!=b:assert a1 in '?U' and b not in '?U';checked[stage,a1,b]+=1
 assert checked==tally
 assert all(scalar(d,'select count(*) from '+t)==n for t,n in protected.items())
 stages=[dict(stage=s,positions=n,unclassified=u,held=h) for s,n,u,h in d.execute("select s.stage,sum(t.positions),sum(case when t.code='?' then t.positions else 0 end),sum(case when t.code='U' then t.positions else 0 end) from extraction_totals t join source s on s.id=t.source_id group by s.stage order by s.stage")]
 target=d.execute("select coalesce(sum(t.positions),0) from extraction_totals t join source s on s.id=t.source_id where s.path like '%/D_PROPERTY_DOMAINS.csv.gz' and t.code in ('?','U')").fetchone()[0]
 print('readback done',rows,flush=True)
 integrity=d.execute('pragma integrity_check').fetchall();print('integrity',integrity,flush=True);fk=d.execute('pragma foreign_key_check').fetchall();print('foreign keys',len(fk),flush=True);assert integrity==[('ok',)] and not fk
 d.commit();d.close()
 audit={'baseline_sha256':BASE,'positions_total':TOTAL,'before':before,'after':after,'new_classified':new,'cumulative_classified':TOTAL-after['?']-after['U'],'new_research':sum(n for (s,o,c),n in tally.items() if c in 'VCRK'),'from_unclassified':before['?']-after['?'],'from_held':before['U']-after['U'],'transitions':[list(k)+[n] for k,n in sorted(tally.items())],'stages':stages,'changed_rows_checked':rows,'changed_sections':len(report),'target_property_domains_remaining':target,'protected_table_counts':protected,'integrity':'ok','foreign_key_errors':0,'document_and_json_unchanged':True,'database_bytes':0}
 audit['database_bytes']=a.db.stat().st_size;audit['database_sha256']=digest(a.db)
 (a.out/'extract_05_chat_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
 (a.out/'extract_05_chat_sections.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(audit,ensure_ascii=False))
if __name__=='__main__':main()
