"""Modeling roles scoped to named research ledgers and identifiable schemas."""
import re

from extract_pass3_rules import FURNITURE_DB, mapping, path_name
from extract_rules import norm

# Keys are original ledger names or prefixes within the corresponding research stage.
MOD = (
    ('model_faces.', {'source_key','element_index','direction','texture_slot'}, {'I':'source_key'}),
    ('parts.', {'source_key','geometry_type','candidate_part','center'}, {'I':'source_key','V':'geometry_type candidate_part texture_slots','C':'center'}),
    ('d_blockstates.', {'rule_count','option_count','local','vanilla_jar','unresolved'}, {'E':'bytes','C':'rule_count option_count local vanilla_jar unresolved multipart_assignments'}),
    ('b_model_inventory_', {'resource_kind','origin_type','role_from_path_only'}, {'E':'bytes','I':'resource_kind origin_type','T':'role_from_path_only'}),
    ('1-3_texture_uv_handoff.', {'texture_status','non_face_slot_count','disposition'}, {'C':'non_face_slot_count','T':'texture_status disposition','E':'previous_ledger previous_ledger_line'}),
)
UV = (
    ('prior_face_links.', {'row','finding'}, {'E':'row','I':'finding'}),
    ('1-4_png_pixel_ledger.', {'pinned_path','png_frames','mcmeta_status'}, {'E':'pinned_path','C':'png_frames','T':'mcmeta_status'}),
    ('texture_uv_counts.', {'static','animated'}, {'C':'static animated'}),
    ('1-4_new_uv_queue.', {'static_model_face_instances','mcmeta_status'}, {'C':'static_model_face_instances','T':'mcmeta_status'}),
    ('slot_child_context.', {'slot','bound_child_models','example_texture'}, {'I':'slot example_child example_texture','T':'outcome','C':'bound_child_models unique_child_textures','V':'direct_blockstate_selection'}),
    ('uv_source_support.', {'original_status','outcome'}, {'T':'original_status outcome'}),
    ('1-4_chair_uv_ledger.', {'status','texture_id'}, {'T':'status'}),
    ('uv_exceptions.', {'reason','texture_id'}, {'T':'reason'}),
    ('case_comparison.', {'geometry_providers','model_applications','density_min'}, {'I':'geometry_providers sampled_texture_ids direction_texture_ids','Q':'state','K':'model_applications sampled_faces total_faces face_statuses faces_with_alpha_zero faces_with_alpha_partial faces_fully_transparent distinct_texture_uv distinct_rgba_frame0 median_visible_colors median_visible_luma_stddev density_min density_median density_max sampled_frames_per_face'}),
    ('category_comparison.', {'sampled_faces','vanilla_png_faces','density_1x1_faces'}, {'K':'cases sample_states sampled_faces vanilla_png_faces faces_with_zero_alpha faces_with_partial_alpha density_1x1_faces blank_faces'}),
    ('paired_states.', {'case_a','case_b','same_assembly'}, {'I':'case_a case_b','K':'comparison same_assembly elements_a elements_b sampled_faces_a sampled_faces_b texture_ids_a texture_ids_b equal_index_direction_texture_uv_rgba_faces'}),
    ('texture_exception_review.', {'finding','model_slots','particle_slots'}, {'T':'finding','C':'model_slots particle_slots blockstate_option_face_instances models_with_direct_state_option item_model_faces'}),
    ('alternate_sprite_model_binding.', {'sprite','model_resource','slot','direct_blockstate_options'}, {'I':'sprite model_resource slot','V':'direct_blockstate_options'}),
)
COMPARISON = (
    ('world_readback.', {'test_id','condition','measure','value'}, {'I':'test_id','Q':'condition measure','R':'value'}),
    ('limited_findings.', {'finding_id','result','actual_client_measurement'}, {'I':'finding_id','K':'result','R':'actual_client_measurement'}),
    ('r10_texture_display.', {'declaration','result','item_quad_ids'}, {'Q':'declaration','R':'result item_quad_ids observed_item_display_ids break_particle_blocks_and_counts'}),
    ('phase2_handoff.', {'finding_id','measurement','observation','scope_limit'}, {'I':'finding_id category','Q':'axis cases cohorts scope_limit review_condition','K':'classification measurement observation','T':'disposition','E':'runtime_checks'}),
    ('cross_category_findings.', {'classification','finding_id','axis'}, {'I':'finding_id category','Q':'axis cases cohorts','K':'classification'}),
    ('runtime_checks.', {'observation_required','source_basis','setup'}, {'I':'test_id','Q':'axis cases_or_scope setup observation_required','E':'source_basis'}),
    ('parent_deployment.', {'model_in_jar','exact_parent_in_jar'}, {'T':'model_in_jar exact_parent_in_jar packaged_blockstate_or_item_roots'}),
)
VANILLA = (
    ('f_fixed_scope_2390.', {'f_entry','c_geometry_faces_prior','f_status'}, {'M':'f_entry c_assignment e_exception_owned f_taxonomy_assigned','T':'d_direct_model_selected e_prior_classification_status f_source_json_newly_inspected f_status','C':'c_geometry_faces_prior c_uv_explicit_faces_prior c_uv_implicit_faces_prior c_bound_png_faces_prior c_unbound_template_faces_prior'}),
    ('f_all_2390_', {'f_entry','f_record_status','elements_prior_or_measured'}, {'M':'f_entry f_style_scope_accepted','T':'source_json_direct f_record_status f_png_first_frame_observed e_exception d_direct_selected f6_visual_pending f3_exception_status','C':'elements_prior_or_measured c_faces_prior_or_measured','measure_or_reference':'d_source_option_count f3_verified_bound_png_count','E':'source_entry_file f3_model_evidence'}),
    ('c_scope_2390_', {'c_assignment','c_applied_faces','c_model_source_checked'}, {'M':'c_assignment','T':'c_model_source_checked c_prior_semantic_claim_adopted','E':'c_prior_p1_v69_link','C':'c_applied_faces c_explicit_uv_faces c_implicit_uv_key_absent_faces c_bound_png_face_refs c_template_unbound_face_refs c_corrected_bare_slot_refs c_binding_rows'}),
    ('model_geometry_all_', {'leaf_parent_ref_raw','parent_chain_paths','parent_chain_depth'}, {'I':'full_source_path leaf_parent_ref_raw parent_chain_paths','M':'group_id new_model_identity_credit','E':'parent_chain_shas','T':'p1_parent_ancestry','C':'parent_chain_depth leaf_own_element_declarations effective_face_declaration_refs effective_cullface_declaration_refs outside_0_16_elements'}),
    ('texture_bindings.', {'slot','resolved_texture','defining_source_path'}, {'V':'slot raw_value slot_chain resolved_texture','T':'status binding_status','E':'defining_source_path'}),
    ('elements_', {'element_index','outside_0_16','rotation_present'}, {'C':'outside_0_16 negative_axes','V':'rotation_present face_directions cullface_refs face_cullface_values rotation_raw_json','Q':'inherited'}),
    ('a_to_bcdefg_handoff_', {'source_model_full_path','next_dependent_stages'}, {'I':'source_model_full_path','M':'group_id source_group_label next_dependent_stages reason_stage_routed','T':'unresolved_status p1_parent_dependency_review_state no_new_original_model_study'}),
    ('a_p2_p3_', {'source_model_full_path','next_dependent_stages'}, {'I':'source_model_full_path','M':'group_id source_group_label next_dependent_stages reason_stage_routed','T':'unresolved_status p1_parent_dependency_review_state no_new_original_model_study'}),
    ('a_asset_registry_', {'full_source_path','file_mode','model_group_id'}, {'I':'full_source_path','M':'model_group_id original_filename_group_label','E':'file_mode'}),
    ('g_final_source_sha_', {'type','path','bytes'}, {'I':'type path','E':'bytes'}),
)
TEXTURE = (
    ('door_face_pixel_uv_bindings.', {'panel_column','upper_png_x','lower_png_x'}, {'I':'wood source_template_lower source_template_upper','E':'source_class','C':'panel_column upper_png_x lower_png_x upper_y lower_y'}),
    ('shelf_state_face_projection.', {'wood','side_chain','source_texel_uses'}, {'I':'wood','V':'side_chain','C':'source_texel_uses'}),
    ('static_state_transition_candidates.', {'changed_property','from_models','to_models'}, {'Q':'wood changed_property from_value to_value','I':'from_models to_models','K':'model_changed x_rotation_changed y_rotation_changed z_rotation_changed model_count_changed source_model_selection_different','T':'source_timings_known','V':'side_chain'}),
    ('state_world_face_projection.', {'projected_face_after_blockstate_y','from_x','to_x'}, {'I':'parent_template','Q':'state_y_deg state_x_deg','V':'from_x from_y from_z to_x to_y to_z','C':'projected_face_after_blockstate_y rotated_x_min rotated_x_max rotated_z_min rotated_z_max'}),
    ('endpoint_model_geometry.', {'from_model_element_bounds','to_model_element_bounds'}, {'Q':'wood changed_property from_value to_value','I':'from_models to_models from_template_paths to_template_paths','C':'source_model_count from_model_element_bounds to_model_element_bounds','K':'source_geometry_element_bounds_changed source_static_x_rotation_changed source_static_y_rotation_changed'}),
    ('inx_d_vertex_values_', {'source_local_vertex_index','local_normalized_position'}, {'Q':'variant_index source_local_vertex_index property','V':'local_normalized_position source_rotated_normalized_position inx_d_interning_return_normalized_position','T':'coordinate_components_value_preserved','E':'vertex_transformer_source'}),
    ('static_state_model_links.', {'provided_path','rule_key','x_rot'}, {'I':'expected_model','Q':'rule_key','E':'provided_path model_provided_path','V':'x_rot y_rot','T':'model_match model_exists rotation_valid rule_json_parsed'}),
    ('door_source_side_seams.', {'source_columns','rgba_equal_column_pairs','alpha_mismatch_column_pairs'}, {'I':'wood upper_model lower_model','Q':'blockstate_rotation','V':'source_columns model_pattern_signature','K':'rgba_equal_column_pairs both_nontransparent_column_pairs rgb_l1_sum_visible_pairs alpha_mismatch_column_pairs alpha_mismatch_local_columns','T':'thin_face_new_sample'}),
    ('top_seam_pixel_coords.', {'first_screen_x','first_original_png_x','second_model_y_deg'}, {'I':'panel seam first_cell second_cell','Q':'first_facing second_facing first_model_y_deg second_model_y_deg first_assumed_image_cw_deg second_assumed_image_cw_deg','C':'first_screen_x first_screen_y first_original_png_x first_original_png_y second_screen_x second_screen_y second_original_png_x second_original_png_y'}),
    ('biome_tint_reference_', {'biome_id','single_biome_reference_block_tint_rgb'}, {'I':'biome_id block_texture_id','Q':'color_provider_mode','E':'color_source','V':'model_tintindex item_constant_rgb_inherited_r005 biome_foliage_override_defined','C':'clamped_reference_colormap_x clamped_reference_colormap_y single_biome_reference_block_tint_rgb'}),
    ('static_state_coverage.', {'models','projected_faces','expected_models','model_count_correct'}, {'C':'models projected_faces expected_models','T':'model_count_correct'}),
    ('rotated_model_instances.', {'model_index','geometry_elements','projected_faces'}, {'I':'model_index','Q':'block_x_rotation block_y_rotation','C':'geometry_elements projected_faces geometry_inside_unit_block'}),
    ('rebaked_uv_audit_', {'variant_index','source_texture_png','r007_tl_u','r012_tl_u'}, {'I':'source_texture_png','Q':'variant_index','V':'x y z'}),
    ('state_face_resolution.', {'parent_template','sampled_alpha0','sampled_alpha255'}, {'I':'parent_template slot','Q':'transform_x_deg transform_y_deg','C':'sampled_alpha0 sampled_alpha255','E':'source_face_census_revision source_state_binary_revision'}),
    ('state_329_weighted_face_uv.', {'selected_models','all_model_face_instances'}, {'I':'selected_model_ids selected_models model_declared_particle_refs','Q':'row_kind state_key model_x_degrees model_y_degrees','C':'all_model_face_instances target_face_instances other_face_instances fixed21_target_face_counts'}),
    ('blockstate_256_selections.', {'mask_decimal','occupancy_bit_order_slot0_to_slot5'}, {'Q':'mask_decimal occupancy_bit_order_slot0_to_slot5 yaw_degrees','C':'model_count','V':'base_model slot0 slot1 slot2 slot3 slot4 slot5 body_uvlock overlay_uvlock','T':'actual_ingame_checked'}),
    ('trapdoor_state_192_face_projection.', {'wood','variant_model','model_template'}, {'I':'wood variant_model model_template'}),
    ('door_static_face_projection.', {'wood','rotation_y','alpha0'}, {'I':'wood','Q':'rotation_y','C':'alpha0'}),
    ('face_uv_world_corners.', {'screen_u_x','screen_v_x','top_left_u'}, {'I':'source_texture_png','Q':'x y','C':'screen_u_x screen_u_y screen_v_x screen_v_y det top_left_u top_left_v top_right_u top_right_v bottom_left_u bottom_left_v bottom_right_u bottom_right_v'}),
    ('door_model_face_rgba.', {'source_texel_uses','mean_visible_r'}, {'I':'wood png_source slot','V':'reverse_u reverse_v','C':'source_texel_uses alpha0 alpha255 mean_visible_r mean_visible_g mean_visible_b'}),
    ('side_edge_pairwise.', {'exact_pairs','pairs_per_edge','seam_axis'}, {'I':'world_face','Q':'seam_axis first_facing second_facing','K':'exact_pairs pairs_per_edge'}),
    ('pixel_rgba.', {'x','y','r','g','b'}, {'Q':'x y'}),
    ('first_weighted_model_choice_', {'selected_variant_index','collapsed_structural_outcome_probability'}, {'I':'selected_model','Q':'z group selected_variant_index source_default_block_state_seed assumption','V':'selected_x selected_y selected_z model_declared_weight','C':'conditional_probability_slot collapsed_structural_outcome_probability source_first_random_slot'}),
    ('door_face_state_uv_seams.', {'equal_rgba','alpha_mismatch','rgb_l1_mean'}, {'I':'wood blockstate_lower_model blockstate_upper_model template_lower template_upper','Q':'blockstate_y','V':'source_columns','K':'alpha_mismatch equal_rgba both_opaque rgb_l1_mean alpha_mismatch_columns'}),
    ('top_facing_2x2_', {'tl_image_cw','top_horizontal_mae'}, {'Q':'tl_image_cw tr_image_cw bl_image_cw br_image_cw tl_facing_right_handed_inference tr_facing_right_handed_inference bl_facing_right_handed_inference br_facing_right_handed_inference tl_facing_opposite_projection tr_facing_opposite_projection bl_facing_opposite_projection br_facing_opposite_projection','K':'top_horizontal_mae bottom_horizontal_mae left_vertical_mae right_vertical_mae'}),
)
STAGE_RULES = {'1-3':MOD,'1-4':UV,'1-5':COMPARISON,'1-2':VANILLA,'1-1':TEXTURE}

def table_rules(stage,path,section,fields):
    keys={norm(f) for f in fields}
    name=path_name(path)
    out={}
    for prefix,anchors,roles in STAGE_RULES.get(stage,()):
        if name.startswith(prefix) and anchors<=keys:
            out.update(mapping(*roles.items()))
    if stage=='1-3' and name.endswith('leaf_face_resolution.csv') and {'leaf_ref','parent_template','leaf_override_used'}<=keys:
        out.update(mapping(('I','leaf_ref parent_template source_blockstate'),('V','leaf_override_used'),('T','status source_png_already_sampled_v19')))
    if stage=='1-3' and name.endswith('leaf_source_face_texture_resolution.csv') and {'source_raw_slot','raw_slot_chain','texture_slot_origin','parent_template'}<=keys:
        out.update(mapping(('I','leaf_ref parent_template'),('V','inheritance_chain source_raw_slot raw_slot_chain texture_slot_origin')))
    if stage=='1-3' and name.endswith('uv_rects.csv') and {'rect_area','pixel_integer_aligned','within_original_png'}<=keys:
        out.update(mapping(('Q','origin_mapping'),('V','original_png_w original_png_h'),('C','rect_area pixel_integer_aligned within_original_png')))
    if path==FURNITURE_DB and section=='table:exception':
        out.update(mapping(('T','detail')))
    if stage=='1-4' and name.startswith('research_texture_uv') and name.endswith('.sqlite.xz'):
        sqlite={'table:texture':{'T':'disposition'},'table:exception_slot':{'I':'model_resource slot'},
                'table:atlas_probe':{'Q':'requested properties','R':'sprite quad_sprites'},
                'table:alternate_sprite_model_binding':{'I':'sprite model_resource slot','V':'direct_blockstate_options'},
                'table:oak_chair_runtime_binding':{'Q':'source_selector'}}
        out.update(mapping(*sqlite.get(section,{}).items()))
    if stage in ('1-4','1-5') and (('runtime_followup/' if stage=='1-5' else 'E_followup/') in path):
        if name in ('atlas_readback.csv','atlas_runtime.tsv') and 'requested' in keys:
            out.update(mapping(('Q','requested properties'),('R','actual sprite quad_sprites frames finding')))
    if stage=='1-5' and name=='comparison.sqlite.xz':
        sqlite={'table:face':{'I':'png_asset_id'},'table:asset_hash':{'E':'algorithm'},
                'table:finding':{'I':'finding_id','Q':'axis','K':'classification'},
                'table:phase2_handoff':{'I':'finding_id','Q':'review_condition','T':'disposition'},
                'table:runtime_check':{'I':'test_id','Q':'axis cases_or_scope setup observation_required','E':'source_basis'}}
        out.update(mapping(*sqlite.get(section,{}).items()))
    if stage=='1-2' and 'phase_1-2-D/' in path and 'state_model_bc_links' in name and {'state_id','c_entry','c_applied_faces_preexisting'}<=keys and keys & {'model_ref','model_path'}:
        out.update(mapping(('M','e_owned c_entry d_new_bc_or_rgba_credit'),('C','c_applied_faces_preexisting')))
    if stage=='1-1' and name.startswith('rebaked_uv_audit_') and {'r007_tl_u','r012_tl_u'}<=keys:
        out.update({k:'C' for k in keys if re.fullmatch(r'r0(?:07|12)_(?:tl|tr|bl|br)_[uv]',k)})
    return out

def json_role(stage,path,pointer,kind,value):
    if kind in ('array','object','null') or value=='':
        return None
    keys=[norm(x) for x in pointer.split('/') if x and not x.isdecimal()]
    if not keys:
        return None
    key=keys[-1]
    parent=keys[-2] if len(keys)>1 else ''
    filename=path_name(path)
    if stage=='1-1':
        if filename=='alpha_levels_hex_8.json' and '/TEX10-R011/' in path:
            return mapping(('C','opacity_scale_factor source_coverage_4x4_bilinear'),
                           ('Q','level strategy'),('E','combined_680_crc32 data_origin note'),('M','schema')).get(key)
        if filename=='state_face_aggregates.json' and '/TEX03-R004/' in path and parent=='per_blockstate':
            return mapping(('C','alpha0_face_occurrences alpha0_texel_occurrences model_face_occurrences total_sampled_texel_occurrences variant_count')).get(key)
        if filename=='colormap_audit.json' and '/TEX10-R004/' in path:
            return mapping(('I','colormap'),('Q','x y'),('V','png_channels'),('T','adler32_valid crc_valid'),('E','png_size_bytes'),('M','date')).get(key)
    if stage=='1-5' and filename=='r10_summary.json' and '/runtime_followup/' in path and not parent:
        return mapping(('R','ids_with_break_particle_events item_quad_ids_matched'),('Q','target_ids')).get(key)
    if stage=='1-2' and ('phase_1-2-D/' in path or 'phase_1-2-F/' in path):
        if parent in ('model_options','d_choices','choices','apply'):
            return mapping(('V','raw_apply_json raw_apply x y uvlock weight'),
                           ('Q','rule_type rule_kind condition_json property_combination alternative_not_simultaneous x_key_present y_key_present weight_key_present'),
                           ('I','source_model_full_path model_resource')).get(key)
        if 'feature_replay' in filename and parent in ('elements','features'):
            return mapping(('C','outside_0_16 negative_axes thin_le_1'),('V','face_directions cullface_refs face_cullface_values rotation_raw_json'),
                           ('Q','inherited'),('T','rotation_present')).get(key)
    return None
