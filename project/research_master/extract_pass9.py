"""Apply documented role refinements and contextual document extraction to phase 8."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from extract import report
from extract_pass3 import adjust_totals

BASE = 'ce80c438424220a148974053266ec866fe2c856e6edc24a7f340836d4c947fe9'
RESEARCH = 'VCRK'
OPEN = ('UNCLASSIFIED', 'INTERPRETATION_HOLD')
OLD_RESEARCH = ('MEASUREMENT_OR_OBSERVATION', 'COMPARISON', 'CONDITION_OR_EXCEPTION', 'MODELING_GUIDANCE', 'RESEARCH_CLAIM')
D = re.compile(r'모델|기하|형상|정점|요소|좌표|회전|가구|의자|침대|선반|상속|텍스처|슬롯|화소|픽셀|투명|알파|재질|렌더|아틀라스|블록상태|컬링|\b(?:model|geometry|element|face|UV|RGBA|pixel|sprite|texture|blockstate|render|multipart|alpha)\b',re.I)
CLAIM = re.compile(r'확인했|관찰했|측정했|일치|달랐|차이|갖는다|변한다|바뀐다|포함한다|사용한다|구성한다|정적 재계산|없었다|존재한다|검출|연결된|보존한|대응한|해석된|의미한다|구성된|였다|이었다|\b(?:matches?|contains?|observed|measured|uses?|retains?|differs?|resolved|renders?|includes?|produces?|maps?|requires?|equals?|found)\b',re.I)
MEASURE = re.compile(r'\d(?:\.\d+)?\s*(?:px|%|면|요소|블록|화소|픽셀|도|degrees?|faces?|blocks?)|\d\s*[×x]\s*\d|\[-?\d+[\d., -]*\]|#[0-9a-f]{6}\b',re.I)
COMP = re.compile(r'비교|차이|일치|동일|반면|달랐|다르|compar|match|differ|equal',re.I)
LIMIT = re.compile(r'한정|예외|조건|미검증|검증되지|인증이 아니|범위 밖|scope|only|exception|unverified',re.I)
HYP = re.compile(r'가설|추정|추론|가능성|후보|예상|hypothes|inferred|likely|candidate',re.I)
GUIDE = re.compile(r'권장|제작 원칙|제작 지침|recommend|modeling guideline|design rule',re.I)
OPS = re.compile(r'체크포인트|인수인계|커밋|백업|다운로드|무결성|인벤토리|manifest|workflow|git\s|작업 지시|후속 작업|다음 단계',re.I)
WORK_STATUS = re.compile(r'(?:게이트|분모|감사 대기|고정 원장 SHA|독립.{0,8}감사|\bPASS\b|진행 중|in_game_verified|진행률|후속 과제|연구 저장소 파일|조사 범위 확정)',re.I)
TODO = re.compile(r'^\s*(?:[-*+]\s*)?(?:TODO|다음 작업|재현 명령)|검증해야 한다[.]?$',re.I)
PROPS = re.compile(r'"(?:elements|faces|uv|texture|textures|from|to|rotation|parent|variants|multipart|apply)"\s*:',re.I)
FORMULA = re.compile(r'\b(?:uv|pixel|texel|alpha|rgba|u[01]|v[01])\w*\s*=|\b(?:floor|ceil|lerp)\s*\(',re.I)
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?(?:[Ee][-+]?\d+)?\Z')
SEP = re.compile(r'^[\s|:\-]+$')

SCHEMA = """
CREATE TABLE phase9_document_delta(source_id INTEGER,line_number INTEGER,previous_class TEXT NOT NULL,previous_basis TEXT NOT NULL,new_class TEXT NOT NULL,reason TEXT NOT NULL,line_sha256 TEXT NOT NULL,PRIMARY KEY(source_id,line_number),FOREIGN KEY(source_id,line_number) REFERENCES extraction_document) WITHOUT ROWID;
CREATE TABLE phase9_knowledge_block(id INTEGER PRIMARY KEY,source_id INTEGER NOT NULL REFERENCES source(id),kind TEXT NOT NULL,topic TEXT NOT NULL,role TEXT NOT NULL,heading TEXT NOT NULL,first_line INTEGER NOT NULL,last_line INTEGER NOT NULL,record_status TEXT NOT NULL);
CREATE TABLE phase9_knowledge_line(block_id INTEGER REFERENCES phase9_knowledge_block,source_id INTEGER,line_number INTEGER,line_purpose TEXT NOT NULL,PRIMARY KEY(block_id,source_id,line_number),FOREIGN KEY(source_id,line_number) REFERENCES document_line) WITHOUT ROWID;
CREATE TABLE phase9_tabular_delta(source_id INTEGER,section TEXT,locator TEXT,previous_roles TEXT NOT NULL,new_roles TEXT NOT NULL,PRIMARY KEY(source_id,section,locator),FOREIGN KEY(source_id,section,locator) REFERENCES extraction_tabular) WITHOUT ROWID;
CREATE TABLE phase9_json_delta(source_id INTEGER,section TEXT,locator TEXT,pointer TEXT,previous_role TEXT NOT NULL,new_role TEXT NOT NULL,PRIMARY KEY(source_id,section,locator,pointer),FOREIGN KEY(source_id,section,locator,pointer) REFERENCES extraction_json) WITHOUT ROWID;
CREATE VIEW phase9_knowledge_sources AS SELECT b.id,s.path,b.topic,b.kind,b.role,b.heading,b.record_status,k.line_number,k.line_purpose,l.text FROM phase9_knowledge_block b JOIN source s ON s.id=b.source_id JOIN phase9_knowledge_line k ON k.block_id=b.id JOIN document_line l ON l.source_id=k.source_id AND l.line_number=k.line_number;
CREATE VIEW phase9_knowledge_ledger AS SELECT DISTINCT k.block_id,x.target_source_id,x.source_id,x.line_number,x.original_reference FROM phase9_knowledge_line k JOIN document_reference x USING(source_id,line_number);
CREATE VIEW phase9_image_links AS SELECT DISTINCT k.block_id,a.image_id,a.source_id,a.line_number FROM phase9_knowledge_line k JOIN phase3_image_document a USING(source_id,line_number);
"""

# Exact ledger family plus required schema fields. Numeric counts reject status tokens.
TABLES = (
 ('research/vanilla_textures/by_stage/1-1-10/TEX10-R007/BIOME_COLORMAP_LOOKUP_65.csv',{'biome_json_git_blob_sha','colormap_index'},{'I':'id','Q':'raw_temperature raw_downfall temperature_modifier grass_color_modifier','C':'clamped_temperature_float32 clamped_downfall_float32 colormap_x colormap_y colormap_index','V':'foliage_colormap_rgb foliage_override_rgb foliage_biome_getter_selected_rgb grass_colormap_rgb grass_override_rgb grass_pre_modifier_selected_rgb dry_foliage_colormap_rgb dry_foliage_override_rgb dry_biome_getter_selected_rgb'}),
 ('research/vanilla_textures/by_stage/1-1-02/TEX02-R012/R007_NORTH_SEAMS_RECALCULATED_64.csv',{'R012_mean_abs_rgb','R007_rgb_diff_sum'},{'I':'texture_group left_source_png right_source_png','Q':'property left_variant_index right_variant_index direction world_face left_local_face right_local_face','K':'R007_rgb_diff_sum R012_rgb_diff_sum R007_mean_abs_rgb R012_mean_abs_rgb R007_edge_pixels_mismatched R012_edge_pixels_mismatched aggregate_metric_changed','C':'pixel_pairs rgb_channel_differences','T':'pixelwise_old_difference_map_available source_png_directly_redecoded not_ingame'}),
 ('research/vanilla_models/v5/05_v4계승_150종_픽셀측정.csv',{'visible_pixels','left_right_seam_delta'},{'Q':'edition source_branch','C':'pixels_total visible_pixels visible_pct fully_opaque_pct mean_alpha unique_rgb_visible dominant_pct_visible mean_luma luma_std mean_saturation adjacent_horizontal_delta adjacent_vertical_delta direction_ratio_vertical_over_horizontal left_right_seam_delta top_bottom_seam_delta shannon_entropy_colors_bits png_bytes','V':'dominant_rgb median_rgb','T':'verification','E':'evidence_type'}),
 ('research/furniture_mods/phase_1-3/D/D_CODE_EVIDENCE.csv',{'registration_class','observation'},{'E':'code_sources locators registration_source','I':'registration_class','Q':'properties','V':'observation'}),
 ('research/furniture_mods/v20/another_69_template_prefix_grouping.csv',{'template_count','uv_reversed_faces'},{'I':'prefix','C':'template_count uv_reversed_faces uv_rotated_faces cullface_faces'}),
 ('research/furniture_mods/v14/handcrafted_leaf_coverage_16.csv',{'mod_slots','slot_total'},{'C':'slot_total mod_slots v13_png_sampled_mod_slots minecraft_slots other_slots','T':'uv_parent_in_v13_sample'}),
 ('STYLE_OBSERVATIONS.csv',{'primary_geometry_archetype','C_applied_face_refs_prior'},{'E':'F_original_source_snapshot C_model_evidence_path C_texture_evidence_F F_direct_source_PNG_paths D_prior_crosswalk_citations','C':'C_applied_face_refs_prior C_explicit_UV_faces_prior C_implicit_UV_key_absent_faces_prior C_face_png_bound_refs_prior C_unbound_template_faces_prior C_texture_slot_links_F C_unique_face_png_paths_F D_state_model_links_F D_unique_syntactic_state_ids_F D_unique_blockstate_paths_F F_direct_source_PNG_count D_original_rule_choice_count_F','V':'primary_geometry_archetype geometry_tags material_appearance F_texture_detail_vs_geometry','T':'original_F_json_direct_read leaf_declares_elements F_original_PNG_visual_observed D_direct_selected F_geometry_source_status F_style_visual_status F_D_assembly_status F_record_status furniture_reuse_pattern_claim_grade'}),
 ('F_ASSEMBLY_LINKS.csv',{'D_state_model_rows','F_D_original_rule_choices'},{'C':'D_state_model_rows D_distinct_syntactic_states D_distinct_blockstate_paths D_rows_with_x_y_uvlock_explicit_provenance D_rows_without_x_y_uvlock_explicit_provenance F_D_original_rule_choices F_D_original_x_explicit_choices F_D_original_y_explicit_choices F_D_original_uvlock_explicit_choices F_D_original_weight_explicit_choices','E':'D_blockstate_paths D_prior_entry_files','Q':'F_D_original_rule_kinds','T':'D_state_link_grade F_in_game_state_registry_verified F_D_original_source_status'}),
 ('F3_PNG_FIRST_FRAME_332.csv',{'full_dimensions','visual_frame_type'},{'V':'full_dimensions first_frame_dimensions visual_frame_type','T':'visual_contact_status description_type'}),
 ('G_SOURCE_CROSSWALK.csv',{'PNG_dimension','PNG_alpha_pixels'},{'V':'PNG_dimension PNG_original_mode PNG_alpha_pixels','C':'PNG_original_bytes','Q':'PNG_C_scope'}),
 ('research/vanilla_models/v53/04_PER_MODEL_175_GEOMETRY_UV_STATUS.csv',{'effective_original_explicitUV_faces','geometry_source_new_P1_own'},{'C':'effective_original_explicitUV_faces effective_original_implicitUV_faces effective_rotated_element_applications standalone_template_unresolved_texture_faces source_png_RGBA_pixels_per_face_measured','T':'geometry_source_from_prior_v52 geometry_source_new_P1_own geometry_source_new_v53_outside_P1 particle_only_special_geometry_unresolved full_1_2_deep_complete'}),
 ('F_TEXTURE_VISUAL_EVIDENCE.csv',{'C_prior_declared_slot_rows','F_original_PNG_image_directly_seen'},{'C':'C_prior_declared_slot_rows C_prior_slot_rows_joined C_prior_resolved_texture_refs C_prior_face_png_ledger_hits C_prior_face_png_unique C_prior_png_not_in_face_ledger_refs','T':'C_slot_count_agrees F_original_PNG_image_directly_seen F_style_confidence F_texture_detail_style','M':'C_model_assignment'}),
 ('research/vanilla_models/v34/05_eight_source_models_153_explicit_uv_faces_static_alpha.csv',{'source_face_texture_slot','pillow_alpha_matrix_sampled'},{'I':'group','V':'source_face_texture_slot source_element_rotation_angle','T':'pillow_alpha_matrix_sampled','Q':'sampling_note'}),
 ('research/vanilla_models/v54/05_P1_175_BLOCKSTATE_REVERSE_LINKS.csv',{'blockstate_apply_reference_count','source_reference_class'},{'C':'blockstate_apply_reference_count','I':'blockstate_stems blockstate_source_paths','T':'source_reference_class explicit_state_model_target has_own_elements_declared','V':'parent_name'}),
 ('research/vanilla_models/phase_1-2-D/D_FIXED_SCOPE_1168.csv',{'status'},{'T':'status'}),
 ('research/vanilla_models/v67/01_ORIGINAL_INHERITED_FACE_134.csv',{'from_original','resolved_original_texture_full_path'},{'I':'leaf_original_source_model_path geometry_parent_source_path','V':'from_original to_original element_rotation_original_JSON face_original_texture_reference resolved_original_texture_full_path','T':'real_PNG_RGBA_pixel_decoded_this_round'}),
 ('F_GEOMETRY_FEATURES.csv',{'axis_dim_per_element','source_geometry_C_B_agrees'},{'C':'B_element_face_sum C_prior_face_count thin_le_1_elements outside_bounds_elements','V':'axis_dim_per_element','T':'source_elements_key source_geometry_C_B_agrees'}),
 ('research/vanilla_models/v29/01_fence_gate_160_source_face_uv_rgba.csv',{'model_from','mean_r','mean_g','mean_b'},{'V':'model_from model_to texture_source','C':'mean_r mean_g mean_b'}),
)
MIPS = 'research/vanilla_textures/by_stage/1-1-10/TEX10-R011/REPORT.md'
PINNED_DOCS = {
 9: ('MEASUREMENT_OR_OBSERVATION','REPORTED_STATIC_CALCULATION','파생 알파값'),
 10: ('COMPARISON','REIMPLEMENTATION_COMPARISON','32/32'),
 11: ('CONDITION_OR_EXCEPTION','REPORTED_VALIDATION_LIMIT','동등성은 미검증'),
 34: ('CONDITION_OR_EXCEPTION','REPORTED_NUMERIC_EDGE_CASE','NaN'),
}
TOPICS = (
 ('textures_uv', r'UV|컬링|슬롯|매핑|텍스처 좌표|cullface'),
 ('material_rendering', r'알파|재질|색상|렌더|화소|픽셀|쉐이더|alpha|sprite|render'),
 ('state_assembly', r'블록상태|조립|멀티파트|variant|multipart'),
 ('geometry', r'모델|형상|치수|부품|정점|요소|회전|model|geometry'),
)
TOPIC_RE = [(k,re.compile(v,re.I)) for k,v in TOPICS]


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def units(rows,join_list_lines=()):
    heading = None
    paragraph = []
    header = None
    in_table = False
    fence = None
    for row in rows:
        line,kind,text,old,basis = row
        x = text.strip()
        if x.startswith((chr(96)*3,'~~~')):
            if fence is not None:
                yield 'example',heading,None,fence,paragraph
                fence = None
            else:
                if paragraph:
                    yield 'paragraph',heading,None,'',paragraph
                fence=x[3:].strip().lower()
            paragraph=[]
            continue
        if fence is not None:
            paragraph.append(row)
        elif kind=='HEADING' or re.match(r'^#{1,6}\s',x):
            if paragraph:
                yield 'paragraph',heading,None,'',paragraph
            heading=row
            paragraph=[]
            header=None
            in_table=False
        elif kind=='TABLE_ROW' or x.startswith('|'):
            if paragraph:
                yield 'paragraph',heading,None,'',paragraph
                paragraph=[]
            if SEP.fullmatch(x):
                in_table=True
            elif in_table and header:
                yield 'table',heading,header,'',[row]
            else:
                header=row
        else:
            in_table=False
            header=None
            if not x or kind=='LIST' and row[0] not in join_list_lines:
                if paragraph:
                    yield 'paragraph',heading,None,'',paragraph
                paragraph=[]
            if x:
                paragraph.append(row)
    if paragraph and fence is None:
        yield 'paragraph',heading,None,'',paragraph


def classify(kind,heading,header,lang,group):
    text='\n'.join(x[2] for x in group)
    if kind=='example':
        if lang not in ('','json','jsonc','text','plaintext','math','js','javascript','python','java','ts','glsl'):
            return None
        if len(set(PROPS.findall(text)))>=2 or D.search(heading) and FORMULA.search(text):
            return 'MODELING_GUIDANCE','RECORDED_MODEL_OR_FORMULA_EXAMPLE','EXAMPLE_NOT_INDEPENDENTLY_TESTED'
        return None
    if TODO.search(text) or WORK_STATUS.search(text) or not D.search(text+' '+heading) or len(text)<24:
        return None
    if OPS.search(text) and not (D.search(text) and CLAIM.search(text) and MEASURE.search(text)):
        return None
    if kind=='table' and not (D.search(text) or D.search(header)):
        return None
    if not (CLAIM.search(text) and (D.search(text) or MEASURE.search(text)) or kind=='table' and MEASURE.search(text)):
        return None
    if HYP.search(text):
        if not (MEASURE.search(text) or CLAIM.search(text) and D.search(heading)):
            return None
        return 'RESEARCH_CLAIM','CONTEXTUAL_HYPOTHESIS','HYPOTHESIS_OR_UNCERTAIN_SCOPE'
    if GUIDE.search(text):
        return 'MODELING_GUIDANCE','CONTEXTUAL_GUIDANCE','REPORTED_GUIDANCE'
    if LIMIT.search(text):
        return 'CONDITION_OR_EXCEPTION','CONTEXTUAL_LIMIT','REPORTED_WITH_LIMIT'
    if COMP.search(text):
        return 'COMPARISON','CONTEXTUAL_COMPARISON','REPORTED_COMPARISON'
    return 'MEASUREMENT_OR_OBSERVATION','CONTEXTUAL_OBSERVATION','REPORTED_OBSERVATION'


def precheck(db):
    candidates={
      'research/furniture_mods/phase_1-4/C_followup/REPORT.md':((7,8,9,12,16,17,20),('UV_SOURCE_SUPPORT.csv.xz','SLOT_CHILD_CONTEXT.csv.xz')),
      'research/furniture_mods/phase_1-5/runtime_followup/REPORT.md':((13,14,16,18),('WHITE_BED_VERTICES.csv','WORLD_READBACK.csv')),
      MIPS:((8,9,10,11,24,25,31,32,33,34,40),('ALPHA_LEVELS_HEX_8.json','MIP_ALPHA_METRICS_32.csv')),
    }
    doc=[]
    raw=[]
    for path,(lines,names) in candidates.items():
        for line in lines:
            row=db.execute("""SELECT l.text,d.class FROM source s JOIN document_line l ON l.source_id=s.id LEFT JOIN extraction_document d USING(source_id,line_number) WHERE s.path=? AND l.line_number=?""",(path,line)).fetchone()
            if row:
                doc.append((path,line,row[1],hashlib.sha256(row[0].encode()).hexdigest(),row[0]))
        for name in names:
            raw+=db.execute("""SELECT s.path,t.code,sum(t.positions) FROM source s JOIN extraction_totals t ON t.source_id=s.id WHERE s.path=? GROUP BY s.path,t.code""",(str(Path(path).parent/name),)).fetchall()
    return doc,raw


def documents(db):
    screened=Counter()
    changes=Counter()
    statuses=Counter()
    for sid,path in db.execute("""SELECT id,path FROM source WHERE path LIKE 'research/%' AND (path LIKE '%.md' OR path LIKE '%.txt' OR path LIKE '%.rst') ORDER BY id"""):
        rows=db.execute("""SELECT l.line_number,l.kind,l.text,d.class,d.basis FROM document_line l LEFT JOIN extraction_document d USING(source_id,line_number) WHERE l.source_id=? ORDER BY l.line_number""",(sid,)).fetchall()
        screened.update(r[3] for r in rows if r[3])
        for kind,heading,header,lang,group in units(rows,(9,10,11) if path==MIPS else ()):
            anchor=heading[2] if heading else ''
            pinned=[r for r in group if path==MIPS and r[0] in PINNED_DOCS and r[3] in OPEN and PINNED_DOCS[r[0]][2] in r[2]]
            generic=[r for r in group if r[3] in OPEN or kind=='example' and r[3]=='CODE_OR_REFERENCE'] if not pinned else []
            outcome=classify(kind,anchor,header[2] if header else '',lang,group) if generic else None
            picked={}
            if outcome:
                for n,k,t,old,b in generic:
                    ok=(PROPS.search(t) or FORMULA.search(t)) if kind=='example' else ((D.search(t) or MEASURE.search(t)) and (CLAIM.search(t) or MEASURE.search(t)) and not TODO.search(t) and not WORK_STATUS.search(t))
                    if ok:
                        picked[n]=outcome
            for n,k,t,old,b in pinned:
                role,status,_=PINNED_DOCS[n]
                picked[n]=(role,'PINNED_MIPMAP_REPORT_CONTEXT',status)
            if not picked:
                continue
            role,_,status=next(iter(picked.values()))
            if len({x[0] for x in picked.values()})>1:
                role='MIXED'
                status='REPORTED_CONTEXT_WITH_DISTINCT_LINE_ROLES'
            text=' '.join(r[2] for r in group)+' '+anchor
            topic=next((k for k,rule in TOPIC_RE if rule.search(text)),'research_scope')
            block=db.execute('INSERT INTO phase9_knowledge_block(source_id,kind,topic,role,heading,first_line,last_line,record_status) VALUES(?,?,?,?,?,?,?,?)',(sid,kind,topic,role,anchor,group[0][0],group[-1][0],status)).lastrowid
            refs={r[0]:('EXISTING_RESEARCH' if r[3] in OLD_RESEARCH else 'SOURCE_CONTEXT') for r in group}
            if heading: refs[heading[0]]='HEADING'
            if header: refs[header[0]]='TABLE_HEADER'
            refs.update({n:'NEW_CLASSIFICATION' for n in picked})
            db.executemany('INSERT INTO phase9_knowledge_line VALUES(?,?,?,?)',((block,sid,n,v) for n,v in refs.items()))
            for n,k,t,old,b in group:
                if n not in picked:
                    continue
                role,reason,_=picked[n]
                db.execute('INSERT INTO phase9_document_delta VALUES(?,?,?,?,?,?,?)',(sid,n,old,b,role,reason,hashlib.sha256(t.encode()).hexdigest()))
                db.execute('UPDATE extraction_document SET class=?,basis=? WHERE source_id=? AND line_number=?',(role,reason,sid,n))
                changes[old,role]+=1
            statuses[status]+=1
    return screened,changes,statuses


def role_for(rule,value):
    if value in ('',None):
        return 'N'
    if rule=='C' and (isinstance(value,bool) or not NUM.fullmatch(str(value))):
        return None
    if rule and rule in RESEARCH and isinstance(value,str) and value.strip().casefold() in {'unknown','unverified','n/a','none','not measured','not_measured','pending'}:
        return None
    return rule


def structured(db):
    tally=Counter()
    delta=Counter()
    query="""SELECT s.id,e.section,e.group_id,e.fields,s.stage,s.path,s.format FROM extraction_section e JOIN source s ON s.id=e.source_id
      WHERE EXISTS(SELECT 1 FROM extraction_totals t WHERE t.source_id=e.source_id AND t.group_id=e.group_id AND t.code IN ('?','U'))
      ORDER BY CASE s.stage WHEN '1-3' THEN 1 WHEN '1-4' THEN 2 WHEN '1-5' THEN 3 WHEN '1-2' THEN 4 ELSE 5 END,s.path,e.section"""
    for sid,sec,gid,cols,stage,path,fmt in db.execute(query).fetchall():
        fields=json.loads(cols)
        rules={}
        for name,required,roles in TABLES:
            if (path==name or '/' not in name and ('/phase_1-2-G/' in path if name=='G_SOURCE_CROSSWALK.csv' else '/phase_1-2-F/' in path) and path.endswith('/'+name)) and required<=set(fields):
                rules.update({k:r for r,group in roles.items() for k in group.split()})
        changes=[]
        for loc,roles,raw in db.execute("""SELECT t.locator,t.roles,r.payload FROM extraction_tabular t JOIN source_record r USING(source_id,section,locator) WHERE t.source_id=? AND t.section=? AND (instr(t.roles,'?') OR instr(t.roles,'U'))""",(sid,sec)):
            vals=json.loads(raw)
            assert len(vals)==len(roles)==len(fields)
            updated=list(roles)
            for i,old in enumerate(roles):
                if old not in '?U': continue
                v=vals[i][1] if fmt=='SQLITE' else vals[i]
                new=role_for(rules.get(fields[i]),v)
                if not new: continue
                updated[i]=new
                delta[sid,gid,old]-=1
                delta[sid,gid,new]+=1
                tally[stage,fmt,old,new]+=1
            result=''.join(updated)
            if result!=roles:
                changes.append((sid,sec,loc,roles,result))
        db.executemany('INSERT INTO phase9_tabular_delta VALUES(?,?,?,?,?)',changes)
        db.executemany('UPDATE extraction_tabular SET roles=? WHERE source_id=? AND section=? AND locator=? AND roles=?',((n,s,e,l,o) for s,e,l,o,n in changes))
    changes=[]
    for sid,sec,loc,ptr,gid,old,kind,raw,stage,path in db.execute("""SELECT j.source_id,j.section,j.locator,j.pointer,j.group_id,j.role,j.value_type,j.scalar_json,s.stage,s.path FROM extraction_json j JOIN source s ON s.id=j.source_id WHERE j.role IN ('?','U') AND j.value_type NOT IN ('object','array')"""):
        val=json.loads(raw) if raw is not None else None
        rule=None
        if path==str(Path(MIPS).with_name('ALPHA_LEVELS_HEX_8.json')):
            if re.fullmatch(r'/targets/\d+/levels/\d+/alpha_hex_rows/\d+',ptr) and isinstance(val,str) and re.fullmatch(r'[0-9a-fA-F]+',val):
                rule='V'
        new=role_for(rule,val)
        if new:
            changes.append((sid,sec,loc,ptr,old,new))
            delta[sid,gid,old]-=1
            delta[sid,gid,new]+=1
            tally[stage,'JSON',old,new]+=1
    db.executemany('INSERT INTO phase9_json_delta VALUES(?,?,?,?,?,?)',changes)
    db.executemany('UPDATE extraction_json SET role=? WHERE source_id=? AND section=? AND locator=? AND pointer=? AND role=?',((n,s,e,l,p,o) for s,e,l,p,o,n in changes))
    adjust_totals(db,delta)
    return tally


def prove(db,tally,doc):
    reread=Counter()
    for stage,fmt,old,new,current,raw in db.execute("""SELECT s.stage,s.format,d.previous_roles,d.new_roles,t.roles,r.payload FROM phase9_tabular_delta d JOIN extraction_tabular t USING(source_id,section,locator) JOIN source_record r USING(source_id,section,locator) JOIN source s ON s.id=d.source_id"""):
        vals=json.loads(raw)
        assert current==new and len(vals)==len(new)==len(old)
        for a,b,v in zip(old,new,vals):
            if a==b: continue
            assert a in '?U'
            value=v[1] if fmt=='SQLITE' else v
            assert (b=='N')==(value in ('',None))
            reread[stage,fmt,a,b]+=1
    for stage,old,new,current,raw in db.execute("""SELECT s.stage,d.previous_role,d.new_role,j.role,j.scalar_json FROM phase9_json_delta d JOIN extraction_json j USING(source_id,section,locator,pointer) JOIN source s ON s.id=d.source_id"""):
        assert old in '?U' and new==current and (new=='N')==(json.loads(raw) in ('',None))
        reread[stage,'JSON',old,new]+=1
    assert reread==tally
    lines=Counter()
    for old,new,current,sha,text in db.execute("""SELECT x.previous_class,x.new_class,d.class,x.line_sha256,l.text FROM phase9_document_delta x JOIN extraction_document d USING(source_id,line_number) JOIN document_line l USING(source_id,line_number)"""):
        assert new==current and hashlib.sha256(text.encode()).hexdigest()==sha
        lines[old,new]+=1
    assert lines==doc


def export(db,out):
    qs={
      'document_knowledge.csv':'SELECT * FROM phase9_knowledge_sources ORDER BY path,id,line_number',
      'document_ledger_links.csv':'SELECT k.*,s.path FROM phase9_knowledge_ledger k JOIN source s ON s.id=k.target_source_id ORDER BY block_id,source_id,line_number',
      'document_changes.csv':'SELECT s.path,x.* FROM phase9_document_delta x JOIN source s ON s.id=x.source_id ORDER BY s.path,x.line_number',
      'document_remaining.csv':"""SELECT s.path,d.line_number,l.heading,l.text,d.class,d.basis FROM extraction_document d JOIN document_line l USING(source_id,line_number) JOIN source s ON s.id=d.source_id WHERE d.class IN ('UNCLASSIFIED','INTERPRETATION_HOLD') ORDER BY s.path,d.line_number""",
      'structured_open.csv.gz':'SELECT * FROM phase3_open_positions',
    }
    for name,query in qs.items():
        opening=gzip.open if name.endswith('.gz') else open
        with opening(out/name,'wt',encoding='utf-8',newline='') as f:
            cur=db.execute(query)
            w=csv.writer(f)
            w.writerow([c[0] for c in cur.description])
            w.writerows(cur)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--db',type=Path,required=True)
    cli.add_argument('--output',type=Path,required=True)
    a=cli.parse_args()
    assert digest(a.db)==BASE
    a.output.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(a.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA cache_size=-32768')
        before=dict(db.execute('SELECT code,sum(positions) FROM extraction_totals GROUP BY code'))
        assert (before['?'],before['U'],before['H'])==(134171,12071,291)
        doc0,raw0=precheck(db)
        protected=[r[0] for r in db.execute("""SELECT name FROM sqlite_schema WHERE type='table' AND (name IN ('source','source_body','source_record','verified_fact','verified_fact_source','cleanup_value','cleanup_origin','cleanup_hold','extraction_tabular','extraction_json','extraction_document','document_line','document_reference') OR name LIKE 'phase%')""")]
        def protected_counts():
            return {t:db.execute('SELECT count(*) FROM "'+t+'"').fetchone()[0] for t in protected}
        old_counts=protected_counts()
        db.executescript('BEGIN IMMEDIATE;'+SCHEMA)
        screened,doc,status=documents(db)
        print('document transitions',doc.total(),flush=True)
        tally=structured(db)
        print('structured transitions',tally.total(),flush=True)
        prove(db,tally,doc)
        assert protected_counts()==old_counts
        result=report(db,a.output,Counter())
        assert result['cumulative_classified_positions']-16311250==tally.total()
        assert result['role_positions']['PRIOR_HOLD']==291
        with (a.output/'baseline_document_precheck.csv').open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f)
            w.writerow(('path','line','previous_class','sha256','text'))
            w.writerows(doc0)
        with (a.output/'baseline_ledger_precheck.csv').open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f)
            w.writerow(('path','role','positions'))
            w.writerows(raw0)
        result['phase9']={'baseline_sha256':BASE,'new_positions':tally.total(),
          'new_research_positions':sum(n for (s,f,o,k),n in tally.items() if k in RESEARCH),
          'structured_transitions':[[*key,n] for key,n in sorted(tally.items())],
          'new_document_lines':doc.total(),'document_transitions':[[*key,n] for key,n in sorted(doc.items())],
          'document_screened_classes':dict(screened),'document_blocks':status.total(),
          'document_block_status':dict(status),'document_ledger_links':db.execute('SELECT count(*) FROM phase9_knowledge_ledger').fetchone()[0],
          'images_with_new_linked_claims':db.execute('SELECT count(DISTINCT image_id) FROM phase9_image_links').fetchone()[0],
          'protected_counts':old_counts}
        export(db,a.output)
        result['integrity']=[r[0] for r in db.execute('PRAGMA integrity_check')]
        result['foreign_key_errors']=len(db.execute('PRAGMA foreign_key_check').fetchall())
        assert result['integrity']==['ok'] and result['foreign_key_errors']==0
        db.commit()
    result.update(database_sha256=digest(a.db),database_bytes=a.db.stat().st_size)
    (a.output/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    main()
