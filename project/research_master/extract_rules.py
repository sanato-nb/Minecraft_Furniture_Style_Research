"""Classify ledger fields using their study structure and preserve original spelling."""
import functools
import re

ROLES = {
    'L': 'PRIOR_LINK', 'H': 'PRIOR_HOLD', 'V': 'RECORDED_RESEARCH_VALUE',
    'C': 'RECORDED_STATIC_CALCULATION', 'R': 'RECORDED_RUNTIME_OBSERVATION',
    'K': 'RECORDED_COMPARISON', 'I': 'SUBJECT_IDENTIFIER', 'Q': 'RESEARCH_CONDITION',
    'E': 'SOURCE_EVIDENCE', 'T': 'EXISTING_VERIFICATION_RECORD', 'M': 'ADMINISTRATION',
    'D': 'EXPLICIT_DUPLICATE_INDICATOR', 'N': 'STRUCTURAL_OR_MISSING_VALUE',
    'U': 'INTERPRETATION_HOLD', '?': 'UNCLASSIFIED',
}
VALUES = 'VCRK'

def words(s):
    return set(s.split())

EVIDENCE = re.compile(r'(?:^|_)(?:sha(?:1|256)?|hash|blob|commit|digest|pin|provenance|evidence|citation|checksum|receipt)(?:_|$)')
CHECK = re.compile(r'(?:^|_)(?:verified|verification|validated|validation|authenticated|grade|verdict|audit|readback)(?:_|$)')
ADMIN = re.compile(r'(?:^|_)(?:priority|checkpoint|queue|work_item|next_action|workflow|handoff|owner|batch|entry_id|exported_at)(?:_|$)')
DUPLICATE = re.compile(r'(?:^|_)(?:duplicate|dedup|canonical_match|matching_ref_count|already_measured|previously_sampled)(?:_|$)')
OUTCOME = re.compile(r'(?:^|_)(?:outcome|exception|disposition|unresolved|reason|finding|limitation|conclusion|guidance|recommendation)(?:_|$)')
STATE = words('selector source_selector variant_key variant variants multipart properties state assignment when condition apply options explicit_fields')
IDS = words('model model_id model_key model_ref model_path provider provider_key provider_path source_model applied_model geometry_provider geometry_source_key leaf leaf_path template block block_id blockstate blockstate_id blockstate_path blockstate_source_path resource resource_id resource_key asset asset_id asset_type texture_id texture_ref png_name png_path state_id item_id material_id namespace mod mod_id source_path file_path texture_name blockstate_names terminal_resource ancestor_key')
COORD = words('from to source_from source_to element_from element_to from_xyz to_xyz dimensions_xyz pivot axis angle rotation local_rotation rescale origin shade light_emission ambientocclusion display gui_light render_type position min max bbox box_min_xyz box_max_xyz dimensions size')
GEOMETRY = re.compile(r'^(?:(?:own|effective|effective_inherited|inherited|declared|rotated|zero_thickness|zero|thin|outside|explicit_uv|implicit_uv|original|local|raw|bound|unbound|slim|applied|inverted)_)?(?:element|face)(?:s|_count|_instances)?$|(?:^|_)(?:bbox|thickness|dimensions|geometry_status|archetype|proportion|part_candidate|structure|silhouette|design_feature|style_feature)(?:_|$)')
UV = re.compile(r'(?:^|_)(?:uv|uvlock|cullface|tintindex|pixel_box|pixel_x[01]|pixel_y[01]|pixels_per_[uv]|density_[uv]|texels)(?:_|$)')
PIXEL = re.compile(r'(?:^|_)(?:rgba|rgb|luma|alpha|opaque|transparent|transparency|pixel|pixels|color|colour|colors|chromatic|pattern|material|texture_width|texture_height|bit_depth|color_type)(?:_|$)')
FACE = words('direction face local_face world_face local_normal world_normal face_texture texture texture_raw resolved_texture texture_raw_ref face_texture_ref raw_slot slot_chain raw_value texture_reference resolved_slot texture_slot textures face_directions')
MODEL = words('parent declared_parent parent_path parent_chain parent_status inheritance_levels inheritance_depth lineage texture_keys display_keys own_texture_slots texture_slot_overrides texture_values texture_defaults texture_resources texture_keys render_type gui_light ambientocclusion')
STATE_VALUE = words('x y rotation_x rotation_y x_value y_value x_mod_360 y_mod_360 uvlock_value weight x_explicit y_explicit uvlock_explicit weight_explicit apply_entries rule_entries alternative_count apply_form model_refs')
CONDITION = words('unit units game_version minecraft version mc_version mod_version origin_version frame frame_index frame_no sample_scope source_scope scope measurement_method method population comparison_scope cohort family facing hinge half powered open side partition rule_index source_rule_index option_index alternative_index part_index element_index layer frame_width frame_height')
OBSERVATION = re.compile(r'(?:^|_)(?:visual|render|rendered|runtime|in_game|ingame|observed|world)(?:_|$)')
MEASURED = re.compile(r'(?:^|_)(?:rotated_bbox|computed|calculated|density|ratio|extent|projected|mean|stddev|span|pixel_box|count|total|occupied|alpha|samples|minimum|maximum)(?:_|$)')
DIFFERENCE = re.compile(r'(?:^|_)(?:difference|diff|delta|match|equal|identical|mismatch|comparison|parity)(?:_|$)')
HINT_OBJECT = words('parent elements faces textures display variants multipart apply when rotation uv bounds bbox condition options results finding observation report advisory')
MISSING = words('unknown n/a null none unverified unrecorded pending unspecified undetermined')
ACTUAL_IDENTIFIER = IDS | words('resource_location block_name model_name face_id rules state_kind model_kind variant_id option_id')

def norm(field):
    return re.sub(r'[^a-z0-9]+', '_', field.lower()).strip('_')

@functools.lru_cache(maxsize=24000)
def ledger(stage, section, fields, tags=()):
    keys = {norm(f) for f in fields}
    scope = set(tags) | set(re.split(r'[^a-z0-9]+', section.lower()))
    asset = bool(keys & IDS) or bool(scope & {'models','elements','faces','blockstates','textures','geometry','model','face','element','source','blockstate','texture'})
    shape = bool(keys & {'from','to','from_xyz','to_xyz','element_index','element_from','provider_key','bbox','own_elements','element_count'}) or bool(scope & {'geometry','model','element','elements','models'})
    face = bool(keys & {'direction','local_face','face','uv','face_texture','cullface','uv_rotation','face_texture_ref'}) or bool(scope & {'face','faces','uv'})
    pixel = bool(keys & {'png_sha','png_name','png_path','bit_depth','alpha_zero','rgba_sha256','png_asset_id','frame_width','visible_rgb_colors','rgba8_sha256'}) or stage in ('1-1','1-4') and bool(keys & {'texture','texture_id','pixel_box','material_id','material'}) or bool(scope & {'texture','textures','png','rgba','pixel'})
    state = bool(keys & {'state_id','blockstate','blockstate_id','blockstate_path','variant_key','model_options','uvlock','selector','multipart'}) or bool(scope & {'rule','option','state','blockstates','variants','multipart','apply','when'})
    comparison = (stage=='1-5' or bool(scope & {'comparison','cross','parity'})) and bool(keys & {'case','case_id','kind','key','reference','comparison_id','baseline','sample_id'} or scope & {'comparison','parity'})
    runtime = bool(scope & {'runtime','ingame','in_game','rendered'}) or bool(keys & {'runtime_observation','observed_in_game','runtime_result','ingame_observation'})
    return asset,shape,face,pixel,state,comparison,runtime

def rule(field, profile, *, node=False):
    k=norm(field)
    asset,shape,face,pixel,state,comparison,runtime=profile
    qualified=any(profile)
    if not k:
        return '?'
    if DUPLICATE.search(k):
        return 'D'
    if CHECK.search(k):
        return 'T'
    if EVIDENCE.search(k) or k in ('url','source_url','ledger','ledger_line','ledger_row','source_id','source_file','basis','references'):
        return 'E'
    if ADMIN.search(k) or k in ('generated_at','timestamp','created_at','updated_at','filename','next','task','queue_index','readme'):
        return 'M'
    if k in ACTUAL_IDENTIFIER or k in ('path','id','name','n','kind','category','case','case_id','part','provider_id','key','family','role','texture') and qualified:
        return 'I'
    if k in CONDITION or k in ('platform','animation','frame_count','form','index','source_pin','input_version') and qualified:
        return 'Q'
    if state and (k in STATE or k.startswith('properties_')):
        return 'Q' if k not in ('apply','options','variants','multipart') else 'V'
    if runtime and qualified and (OBSERVATION.search(k) or k in ('result','value','status','behavior','observation','visible','finding','renders','notes')):
        return 'R'
    if comparison and (DIFFERENCE.search(k) or k in ('value','result','observed','observed_value','expected_value','finding','detail','status','notes','verdict')):
        return 'K'
    if state and k in STATE_VALUE or face and k in FACE or shape and k in COORD or (asset or shape) and k in MODEL:
        return 'C' if MEASURED.search(k) else 'V'
    if (shape or asset or face) and GEOMETRY.search(k):
        return 'C' if MEASURED.search(k) else 'V'
    if (face or state or pixel) and UV.search(k) or pixel and (PIXEL.search(k) or k in ('width','height','mode','format','animation','frames','png_bytes','bytes','r','g','b','a','frame','visible','partial')):
        return 'C' if MEASURED.search(k) else 'V'
    if qualified and OBSERVATION.search(k) and (state or face or shape):
        return 'R' if runtime else 'V'
    if qualified and OUTCOME.search(k) or qualified and k in ('value','result','status','metric','feature','flags','note','notes','details','mapping'):
        return 'U'
    if k in ('license','copyright','author','title','description') and not qualified:
        return 'M'
    if node and k in HINT_OBJECT:
        return 'N'
    return '?'

def value_role(role, raw):
    if raw is None or isinstance(raw,str) and raw.strip().lower() in MISSING | {''}:
        return 'N' if role!='?' else role
    return role

CROSSWALK_VERIFICATION = re.compile(r'(?:^|_)(?:checked|crosscheck|resolved|linked|complete|completed|reconciliation|rechecked|read|recovered|semantic_audited|status|matched|tier|history_scanned|new_evidence_file)(?:_|$)')
CROSSWALK_MEASURE = re.compile(r'^(?:(?:own|original|source|effective|applied|inheritance|rotated|zero|thickness|implicituv|explicituv|explicit|implicit|uv|geometry|derived|candidate|computed)_)+(?:elements|faces|zero_thickness_elements|face_applications|applications|explicituv|implicituv|uv)$')
VER_SUFFIX = re.compile(r'^v\d+_(.+)$')

def ledger_extension(stage, keys):
    """Additional rules for the actual state-assembly and versioned evidence schemas."""
    norm_keys={norm(k) for k in keys}
    crosswalk=stage=='1-2' and {'source_model','source_path','source_git_blob_sha','priority','group_id'}<=norm_keys
    crosswalk=crosswalk and sum(bool(VER_SUFFIX.match(k)) for k in norm_keys)>=8
    state=stage=='1-3' and {'model_key','model_id','state_id','rule_index','option_index','uvlock','reference_status','missing_parent'}<=norm_keys
    if not (crosswalk or state):
        return {}
    patch={}
    for i,col in enumerate(keys):
        key=norm(col)
        if state and key in ('reference_status','missing_parent'):
            patch[i]='T'
        if not crosswalk:
            continue
        if key in ('group_id','group_name','next_review_class','evidence_rounds','evidence_rounds_count'):
            patch[i]='M'
        elif key in ('source_model',):
            patch[i]='I'
        elif key=='model_geometry_uv_states_fully_completed' or key=='full_prior_history_scanned' or key.endswith('_source_tier'):
            patch[i]='T'
        elif key=='known_v36_basename_conflict_type':
            patch[i]='D'
        elif match:=VER_SUFFIX.match(key):
            suffix=match[1]
            if suffix.endswith(('_notes','_note')):
                continue
            if CROSSWALK_VERIFICATION.search(suffix):
                patch[i]='T'
            elif suffix.endswith(('_path','_paths','_path_refs','_file','_files','_row_links','_row_references','_source_refs')):
                patch[i]='E'
            elif CROSSWALK_MEASURE.fullmatch(suffix) or suffix.endswith(('_pixel_uses','_pixel_observations','_face_refs_total')):
                patch[i]='C'
    return patch
