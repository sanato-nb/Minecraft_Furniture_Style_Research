"""Extract named, typed values from the already staged historical SQLite records."""
import json

MOD = 'research/furniture_mods/'
F13 = MOD+'phase_1-3/F/furniture_research.sqlite.xz'
F14 = MOD+'phase_1-4/entry04/research_texture_uv.sqlite.xz'
E14 = MOD+'phase_1-4/E_followup/research_texture_uv_runtime.sqlite.xz'
E15 = MOD+'phase_1-5/E/comparison.sqlite.xz'

# Each schema explicitly names the row identity and the eligible research values.
# The overlapping columns of the six verified mod projections stay in their own views.
CORE = {
    'geometry': ('model_key', 'terminal_status terminal_resource'),
    'lineage': ('model_key position', 'ancestor_key'),
    'element': ('provider_key element_index', 'part_candidate part_evidence'),
    'model_slot': ('model_key slot', 'texture_id resolution face_count'),
    'state': ('id', 'evidence_id connection_class'),
    'option': ('state_id rule_index option_index', 'target_status unresolved_target'),
    'sample': ('id', 'assignment bbox front_fill side_fill top_fill'),
    'sample_option': ('sample_id state_id rule_index option_index', ''),
    'sample_part': ('sample_id rule_index provider_key element_index', 'part_candidate basis'),
    'texture': ('id', 'texture_status'),
}
UV = {
    'alternate_asset': ('texture_id path sha', 'rationale'),
    'comparison_application': ('case_id rule_index option_index', 'model_key provider_key x y uvlock'),
    'comparison_face': ('case_id rule_index option_index element_index direction',
                        'texture_id uv status frames density_u density_v frame0_rgba_sha256'),
    'exception_slot': ('texture_id model_key slot', 'face_instances blockstate_options'),
    'prior_face': ('ledger_path ledger_row', 'finding uv entry02_rgba_sha256'),
    'texture_exception': ('texture_id', 'finding model_slots particle_slots face_instances blockstate_option_faces blockstate_models item_model_faces'),
    'texture_uv_counts': ('texture_id', 'frame_width frame_height frame_count regions static_faces animated_faces zero_uv_faces outside_uv_faces'),
}
UV_RUNTIME = {
    'alternate_sprite_runtime': ('texture_id candidate_path sprite', 'model_bindings face_instances directly_selected_models atlas_result oak_states_using outcome'),
    'atlas_probe': ('kind requested properties', 'status sprite quad_sprites'),
    'missing_sprite_runtime': ('texture_id requested', 'face_instances runtime_sprite outcome'),
    'oak_chair_runtime_binding': ('runtime_state source_selector source_model', 'runtime_candidate_sprites'),
    'prior_zero_uv_support': ('ledger_path ledger_row', 'outcome source_pixel_box frame0_rgba_sha256'),
}
CROSS = {
    'application': ('case_id rule_index option_index', 'x y uvlock weight geometry_status elements faces zero_thickness_elements assembly_bbox span_blocks'),
    'element': ('case_id rule_index option_index element_index', 'local_size zero_axes assembly_bbox faces'),
    'face': ('case_id rule_index option_index element_index direction', 'slot resource_id sheet_width sheet_height frame_width frame_height png_frames uv uv_method uv_rotation cullface tintindex density_u density_v status pixel_box pixels alpha_zero alpha_partial visible_rgb'),
    'face_frame': ('case_id rule_index option_index element_index direction frame', 'pixel_box pixels alpha_zero alpha_partial visible_rgb visible_luma_mean visible_luma_stddev visible_luma_span top_rgb rgba_sha256'),
    'finding': ('finding_id', 'measurement observation scope_limit'),
    'parent_exception': ('model_key model_sha', 'declared_parent raw_parent missing_exact_path alternate_path_hint direct_state_option state_lineage sample_lineage'),
    'state_exception': ('state_id rule_index option_index case_id state_sha', 'selector model_ref model_key finding'),
    'study_case': ('case_id', 'applications elements faces bbox span_blocks zero_thickness_elements min_positive_local_thickness_blocks default_uv_faces explicit_uv_faces uvlock_declared_faces status_counts faces_measured faces_with_first_frame_alpha_zero faces_with_first_frame_alpha_partial density_axis_median faces_at_density_1x1'),
    'texture_exception': ('texture_id resource_id minecraft', 'finding model_slots particle_slots face_instances blockstate_option_face_instances models_with_direct_state_option item_model_faces sampled_model_face other_version_sample_faces'),
}
UNITS = {
    'x':'degrees','y':'degrees','uv_rotation':'degrees','uv':'UV coordinates',
    'uvlock':'declared flag','weight':'selection weight','frame_width':'pixels','frame_height':'pixels',
    'sheet_width':'pixels','sheet_height':'pixels','density_u':'texels per model unit',
    'density_v':'texels per model unit','min_positive_local_thickness_blocks':'blocks',
    'span_blocks':'blocks','front_fill':'percent','side_fill':'percent','top_fill':'percent',
    'rgba_sha256':'sha256','frame0_rgba_sha256':'sha256',
}
COUNTS = {'elements','faces','frames','frame_count','regions','pixels','alpha_zero','alpha_partial',
          'visible_rgb','applications','face_instances','zero_thickness_elements','model_slots','particle_slots'}


def atoms(text):
    out=[]
    for kind,val in json.loads(text):
        if kind=='INTEGER':
            val=int(val)
        elif kind=='REAL':
            val=float(val)
        out.append(val)
    return out


def schema(db,sid,table):
    value=db.execute('SELECT definition FROM source_schema WHERE source_id=? AND section=?',
                     (sid,'table:'+table)).fetchone()
    return json.loads(value[0])['columns'] if value else ()


def records(db,sid,table):
    return db.execute('SELECT locator,payload FROM source_record WHERE source_id=? AND section=?',
                      (sid,'table:'+table))


def inherited_tables(db,base,follow):
    # audit_references.py extends the entry04 database in memory. Verify both
    # schema columns and the full typed original rows before sharing any scope.
    for table in UV:
        if schema(db,base,table)==schema(db,follow,table) and list(records(db,base,table))==list(records(db,follow,table)):
            yield table


def scan(db,src):
    base,follow=src[F14][0],src[E14][0]
    inherited=set(inherited_tables(db,base,follow))
    for path,spec in ((F13,CORE),(F14,UV),(E14,{**UV,**UV_RUNTIME}),(E15,CROSS)):
        sid,blob=src[path]
        for table,(keys,metrics) in spec.items():
            header=schema(db,sid,table)
            if not header:
                continue
            ids=tuple((k,header.index(k)) for k in keys.split())
            fields=tuple((k,header.index(k)) for k in metrics.split())
            if not fields:
                continue
            asset,pin=(F14,src[F14][1]) if path==E14 and table in inherited else (path,blob)
            for locator,payload in records(db,sid,table):
                vals=atoms(payload)
                subject=[(k,vals[i]) for k,i in ids]
                if any(v in (None,'') for _,v in subject):
                    continue
                for field,i in fields:
                    v=vals[i]
                    if v is None or v=='':
                        continue
                    yield (sid,'table:'+table,locator,field),('recorded_'+table,asset,pin,subject,field,
                        UNITS.get(field,'count' if field in COUNTS else 'as recorded'),v),(
                        'DECLARED_SNAPSHOT_RUNTIME' if table in UV_RUNTIME else 'DECLARED_SNAPSHOT_VALUE')


# Explicit CSV-to-SQLite builder mappings. Import digest must agree with the
# source artifact manifest that is already staged in the same database.
IMPORTS = {
    E15: {
        'application':'phase_1-5/B/APPLICATIONS.csv',
        'element':'phase_1-5/B/ELEMENTS.csv',
        'face':'phase_1-5/B/FACES.csv.xz',
        'face_frame':'phase_1-5/B/ANIMATION_FRAMES.csv.xz',
        'finding':'phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv',
        'parent_exception':'phase_1-5/D/PARENT_EXCEPTIONS.csv',
        'state_exception':'phase_1-5/D/STATE_EXCEPTIONS.csv',
        'study_case':'phase_1-5/B/CASES.csv',
        'texture_exception':'phase_1-5/D/TEXTURE_EXPOSURE.csv',
    },
    F14: {
        'comparison_application':'phase_1-3/F/F_1-5_COMPARISON_CANDIDATES.csv',
        'comparison_face':'phase_1-4/entry03/SAMPLE_FACES.csv.xz',
        'texture_uv_counts':'phase_1-4/entry02/TEXTURE_UV_COUNTS.csv.xz',
    },
}


def csv_links(db,src):
    import gzip
    import hashlib
    import re

    for target,imports in IMPORTS.items():
        sid,blob=src[target]
        receipt='source_artifact' if target==E15 else 'input_artifact'
        rh=schema(db,sid,receipt)
        ix=(rh.index('path'),rh.index('sha256'))
        pins={r[ix[0]]:r[ix[1]] for _,body in records(db,sid,receipt) for r in (atoms(body),)}
        for table,tail in imports.items():
            path=MOD+tail
            if path not in pins or path not in src:
                continue
            ciid,_=src[path]
            stored=db.execute('SELECT codec,body FROM source_body WHERE source_id=?',(ciid,)).fetchone()
            if not stored or stored[0]!='gzip' or hashlib.sha256(gzip.decompress(stored[1])).hexdigest()!=pins[path]:
                continue
            meta=db.execute("SELECT definition FROM source_schema WHERE source_id=? AND section='table'",(ciid,)).fetchone()
            if not meta:
                continue
            header=json.loads(meta[0])['columns']
            keylist,metriclist=(CROSS if target==E15 else UV)[table]
            ids=keylist.split()
            cols=schema(db,sid,table)
            key_columns=[cols.index(k) for k in ids]
            aliases={'case_id':'sample_id' if table=='comparison_application' else 'case'}
            def source_name(k):
                return k if k in header else aliases.get(k,k)
            if any(source_name(k) not in header for k in ids):
                continue
            positions=[header.index(source_name(k)) for k in ids]
            available=[(k,cols.index(k),header.index(k)) for k in metriclist.split() if k in header]
            if not available:
                continue
            targets={}
            for _,text in records(db,sid,table):
                vals=atoms(text)
                key=tuple(str(vals[i]) for i in key_columns)
                targets[key]=None if key in targets else vals
            seen=set()
            repeated=set()
            material=[]
            for loc,txt in db.execute("SELECT locator,payload FROM source_record WHERE source_id=? AND section='table' ORDER BY locator",(ciid,)):
                row=json.loads(txt)
                key=tuple(row[i] for i in positions)
                if key in seen:
                    repeated.add(key)
                seen.add(key)
                material.append((loc,row,key))
            for loc,row,key in material:
                other=targets.get(key)
                if key in repeated or any(not k for k in key) or not other:
                    continue
                qualifiers=[(k,other[i]) for k,i in zip(ids,key_columns)]
                for field,target_index,source_index in available:
                    actual=row[source_index]
                    expected=other[target_index]
                    if actual=='' or expected is None or expected=='':
                        continue
                    if type(expected) is int:
                        if field=='uvlock' and actual.lower() in ('true','false') and target==F14:
                            converted=int(actual.lower()=='true')
                        elif re.fullmatch(r'-?[0-9]+',actual):
                            converted=int(actual)
                        else:
                            continue
                    elif type(expected) is float:
                        try:
                            converted=float(actual)
                        except ValueError:
                            continue
                    else:
                        converted=actual
                    addr=(ciid,'table',loc,field)
                    fact=('recorded_'+table,target,blob,qualifiers,field,
                          UNITS.get(field,'count' if field in COUNTS else 'as recorded'),expected)
                    yield addr,fact,converted==expected,actual
