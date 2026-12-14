"""Role refinements for existing ledger families, without changing prior roles."""
import re

from extract_rules import norm

FURNITURE_DB = 'research/furniture_mods/phase_1-3/F/furniture_research.sqlite.xz'

# Historical SQLite contracts are declared by the original handoff/UV builders.
SQLITE_F = {
    'model_slot': {'I': 'slot'},
    'lineage': {'Q': 'position'},
    'face': {'V': 'slot'},
    'exception': {'M': 'stage', 'U': 'detail'},
    'sample_part': {'I': 'sample_id'},
    'sample_option': {'I': 'sample_id'},
    'source': {'E': 'origin'},
}
MODEL_C = {
    'mod_furniture_catalog.csv.gz': {'C': 'rotated_size outside_raw outside_rotated elements_nonvanilla_1_21_1_angle elements_outside_vanilla_1_21_1_coord_limit', 'M': 'entry', 'V': 'texture_resource_ids'},
    'model_parent_chains.csv.gz': {'V': 'chain_keys terminal_ref', 'T': 'terminal_status', 'C': 'depth'},
    'mod_model_elements.csv.gz': {'I': 'source_key nearest_element', 'C': 'raw_size zero_axes reversed_axes outside_raw outside_rotated rotated_aabb_signed_gap nonvanilla_1_21_1_angle outside_vanilla_1_21_1_coord_limit'},
}
DOMAIN_PATH = re.compile(r'(?:^|/)(?:assets|models|blockstates|textures)/|^research/|^[\w.-]+/assets/', re.I)
NUM = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?')
BOOL = {'true','false','yes','no','1','0'}
TUPLE = re.compile(r'^\s*[\[(]-?[\d.]+(?:\s*[,| ]\s*-?[\d.]+){1,5}\s*[\])]\s*$')
VERSIONED = re.compile(r'^v\d+_(.+)$')
FLAG = re.compile(r'(?:^|_)(?:checked|rechecked|checked_this_revision|verified|validated|reused_prior|review|tested|status|evidence_class|complete|completion|mentions|review_flag|sampled|unresolved_check|recovered|checked_this_round|measured|authenticated|crosscheck|crosschecked|reviewed|source_read|observed|direct|explicit_uv_inherited|implicit_uv_inherited|source_json_(?:parent|elements)_key|source_json_only_particle_texture|fully_completed)(?:_|$)')
EVIDENCE = re.compile(r'(?:^|_)(?:sha|hash|blob|path|paths|ledger|manifest|basis|provenance|source_files?|source_refs)(?:_|$)')
CROSS_VALUE = re.compile(r'^(?:.+_)?(?:own|applied|effective|inherited|original|rotated|zero_thickness|bound|unbound|implicit|explicit|computed|candidate|resolved)_(?:.+_)?(?:elements|faces|applications|candidates|faces_count|slots|refs|observations|pixels|pixel_uses|ref_count)$|^(?:source_json_original_own_elements|own_element_declarations|blockstate_source_references|original_blockstate_variants)$')
TEXT_FLAG_PREFIX = re.compile(r'^(?:not_|false_|true_|prior_|unverified|unknown|absent|present|source_|outside_|no_|partially_|original_|matched|mismatch|passed|pending|verified|deferred|not assessed|none$)',re.I)

def path_name(path):
    return path.rsplit('/',1)[-1].lower()

def mapping(*pairs):
    return {field:role for role,fields in pairs for field in fields.split()}

TABLE_CONTEXT = (
    ('model source bodies', '1-3', 'source_verification/b_', 'source_bodies.csv.gz', {'path','parse','asset_id','bytes'},
     mapping(('E','bytes origin_type'),('T','parse'),('I','resource_kind source_key'),('Q','role_from_path_only'))),
    ('face color measurement', '1-3', '', '', {'element_index','face','png_sha','visible_texels','pixel_x0'},
     mapping(('C','mean_visible_r mean_visible_g mean_visible_b png_bounds_valid rect_area pixel_integer_aligned within_original_png'),('V','original_uv source_uv source_face_uv_rotation raw_slot'),('Q','origin_mapping'),('T','status'))),
    ('template face geometry', '1-3', '', '', {'template','template_sha','element_index','face','face_texture_ref'},
     mapping(('V','element_rotated element_flat element_shade face_uv_rotation texture_slots'),('I','parent_template'),('C','zero_area'))),
    ('UV sample ledger', '1-4', '', '', {'texture_id','uv'},
     mapping(('E','ledger_path ledger_row pinned_path'),('V','mcmeta_status png_frames static animated u_reversed v_reversed state_rotation_x state_rotation_y'),('C','static_model_face_instances local_size region_frame_count within_sprite_fraction'),('Q','texture_scope u_axis v_axis'),('I','parent_ref sprite slot model_resource'),('U','disposition finding status outcome original_status'))),
    ('rotated vanilla faces', '1-1', 'oriented_face_projection', '', {'model_index','source_face','block_x_rotation','block_y_rotation'},
     mapping(('Q','model_index block_x_rotation block_y_rotation'),('I','source_face'))),
    ('CSV face evidence', '1-2', '', '', {'element_index','direction','geometry_sha','face_texture'},
     mapping(('V','face_rotation_original texture_status resolved_texture slot rotation_present original_rotation'),('I','geometry_source_model'))),
    ('effective face application', '1-2', 'effective_face_application', '', {'geometry_source_model','face_side','original_rotation'},
     mapping(('I','geometry_source_model geometry_source_path face_side'),('E','geometry_from_previous_research'),('Q','own_or_inherited'),('V','original_rotation original_explicituv original_texture_ref texture_path_after_slot_resolution texture_unresolved'))),
    ('selected state choices', '1-2', 'state_model_bc_link', '', {'state_id','model_ref'},
     mapping(('Q','property_combination choice_index choice_count alternative_not_simultaneous'),('C','c_applied_faces c_applied_faces_preexisting c_applied_faces_existing_per_model c_bound_png_face_refs c_template_unbound_face_refs'),('M','c_assignment c_entry e_owned d_new_bc_or_rgba_credit prior_bc_not_d_new'),('T','c_model_source_checked'))),
    ('vanilla scope', '1-2', 'scope_', '', {'asset_type','git_blob_sha'},
     mapping(('I','full_source_path geometry_provider_source_path'),('T','b_geometry_source_status c_png_used d_direct_selected g_execution_status'),('M','group_id b_direct_source_leaf_read_entry c_entry e_owned g_global_index g_entry upstream_phase upstream_entry'))),
    ('vanilla element geometry', '1-2', '/elements.csv', '', {'element_index'},
     mapping(('C','negative_axes outside_0_16'),('V','rotation_present face_directions cullface_refs face_cullface_values rotation_raw_json'),('Q','inherited'))),
)

def tabular_rules(stage,path,section,fields):
    name=path_name(path)
    keys={norm(f) for f in fields}
    result={}
    if path==FURNITURE_DB and section.startswith('table:'):
        result.update(mapping(*SQLITE_F.get(section.split(':',1)[1],{}).items()))
    if path.startswith('research/furniture_mods/phase_1-3/C/'):
        result.update(mapping(*MODEL_C.get(name,{}).items()))
    if stage=='1-5' and 'runtime_followup/' in path:
        if {'vertex','quad','block_x','block_y','block_z'}<=keys:
            result.update(mapping(('I','part quad vertex'),('C','block_x block_y block_z texture_u_px texture_v_px')))
        if {'test_id','result'}<=keys:
            result.update(mapping(('I','test_id'),('R','result'),('Q','controls setup review_condition'),('E','source_basis')))
    for label,s,contains,ends,anchors,rules in TABLE_CONTEXT:
        if s==stage and contains in path.lower() and path.lower().endswith(ends) and anchors<=keys:
            result.update(rules)
    if stage=='1-2' and name.endswith('p1_544_evidence_ledger.csv') and {'source_model','source_path','source_git_blob_sha'}<=keys:
        for k in keys:
            match=VERSIONED.fullmatch(k)
            if not match:
                continue
            suffix=match[1]
            if suffix.endswith(('_note','_notes')):
                continue
            if EVIDENCE.search(suffix):
                result[k]='E'
            elif CROSS_VALUE.fullmatch(suffix):
                result[k]='numeric_or_flag'
            elif FLAG.search(suffix) or suffix in ('new_direct_model_json','new_direct_json','direct_model_json_this_round','original_parent_or_template','source_blockstate','explicit_uv_inherited','implicit_uv_inherited'):
                result[k]='T' if suffix not in ('original_parent_or_template','source_blockstate') else 'I'
            elif suffix in ('deep_geometry_uv_png_state_completion','geometry_and_zero_planes_checked','runtime_renderer'):
                result[k]='T'
            elif suffix in ('original_model_type','model_type','asset_type','model_category','original_parent','model_group'):
                result[k]='I'
    return result

JSON_FIELDS = {
    'model_options': mapping(('Q','weight_value rule_kind multipart_when'),('V','raw_apply')),
    'd_choices': mapping(('V','raw_apply'),('Q','rule_kind multipart_when weight_value'),('E','prior_d_rules_file')),
    'c_rows': mapping(('C','c_applied_faces c_binding_rows c_bound_png_face_refs c_corrected_bare_slot_refs'),('M','c_assignment'),('T','c_model_source_checked c_prior_semantic_claim_adopted'),('E','c_prior_p1_v69_link')),
    'elements': mapping(('V','from_json to_json rotation_json face_directions rotation_present'),('C','thin_le_1 outside_0_16 zero_axes')),
    'features': mapping(('V','tags geometry_feature geometry_kind')),
    'assembly': mapping(('I','d_blockstate_paths_json'),('Q','d_x_y_uvlock_original_keys_json'),('T','d_direct_selected'),('C','d_original_rule_choices')),
    'choices': mapping(('Q','alternative_count option_count choice_index choice_count')),
    'apply': mapping(('V','x y uvlock weight')),
    'source_records': mapping(('I','path')),
    'sources': mapping(('T','d_direct_selected'),('E','source_file')),
}

def classify_json(path,pointer,kind,value):
    if kind=='null' or kind=='text' and value=='':
        return 'N'
    if kind in ('array','object'):
        return None
    fields=[norm(x) for x in pointer.split('/') if x and not x.isdecimal()]
    if not fields:
        return None
    field=fields[-1]
    parent=fields[-2] if len(fields)>1 else ''
    path=path.lower()
    if 'research/vanilla_models/phase_1-2-' not in path:
        return None
    if 'phase_1-2-d/' in path and path.endswith('.jsonl'):
        role=mapping(('Q','conditions_domain_only property_key state_origin'),('T','game_state_registered')).get(field)
        if role:
            return role
        if parent=='model_options':
            return JSON_FIELDS[parent].get(field)
    if 'phase_1-2-f/' in path and any(x in path for x in ('analysis_context','feature_replay','source_b_c_e_join')):
        return JSON_FIELDS.get(parent,{}).get(field)
    if 'phase_1-2-g/' in path and 'recheck' in path:
        if parent in ('choices','apply'):
            return JSON_FIELDS[parent].get(field)
        if parent=='rows':
            return mapping(('I','path type'),('T','ok'),('M','index')).get(field)
        if parent=='analysis':
            return mapping(('T','direct_chain_self_match model_source_matches_prior parent_match e_exception'),('I','f_geometry_provider'),('C','multipart_rules')).get(field)
    if 'source_json_cache' in path and parent=='source_records' and field=='path' and DOMAIN_PATH.search(str(value)):
        return 'I'
    return None

def classify_cell(rule,value):
    if value in ('',None):
        return 'N'
    if rule=='numeric_or_flag':
        if NUM.fullmatch(str(value)):
            return 'C'
        if str(value).casefold() in BOOL or TEXT_FLAG_PREFIX.search(str(value)):
            return 'T'
        return None
    return None if rule=='U' else rule
