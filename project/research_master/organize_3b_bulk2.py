"""Append disjoint field and JSON identities, retaining all old addresses."""
import argparse
import csv
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re
import sqlite3

from organize_3b_bulk import Bulk, digest, indexed, js, splitptr, table, write_csv
import cleanup_history as history

BASE='6b3713320d81c640fdb71b788972c696a4debb3f9c6debb3884a0a750c24a66a'
COMMIT='6e4bd3be7b19a782b3aa1490829e7abf7e58d326'
VROOT='1.21.11/assets/minecraft/'
SINGLE='BULK2_VALUE'
REL='BULK2_RELATION'
INST='BULK2_INSTANCE'
EXACT={SINGLE,REL,INST}
OLD={'MOD_PROJECTED_CELL','NEW_EXACT_VALUE','NEW_EXACT_RELATION'}
ROLES={'C':764920,'K':23794,'R':2432,'V':3024401}
CONTRACTS={
 'F_FACE_TYPED':'F provider/element/direction to B/C original face. Individual typed equality, including 0/1 declaration flag; blanks and NULL have no equivalence.',
 'MOD_DECLARED_FACE':'Model/provider scope matched by resource, pinned path and hash; declared face and element ordinal distinct.',
 'MOD_FACE_RASTER':'Pinned leaf/provider face, original UV and fixed PNG path/hash and recorded sampled pixel box. Preserve the research round and PNG checkpoint.',
 'MOD_CHAIR_RASTER':'1-4 chair source model/provider, exact face and fixed original texture cohort, with measured UV box.',
 'V_SOURCE_APPLIED':'Effective face ledgers v51-v53: exact leaf plus resolved provider and face ordinal; applied and declared coordinates separately scoped.',
 'V_APPLIED_TEXTURE':'Verified inherited slot binding from pinned leaf/provider/face to pinned source PNG. No inferred reference.',
 'V_STATE_OPTION':'Pinned source blockstate, original selector/rule/option and model application; declared option checked against original Git JSON.',
 'V_COVERAGE_MODEL':'C fixed scope and P1 selected evidence: per-model source checks and recorded test outcomes anchored by path and SHA.',
 'V_COVERAGE_GEOMETRY':'F and P1 model aggregates anchored to actual pinned geometry provider and recorded source-stage method.',
 'V_SLOT_BINDING':'C slot binding on pinned leaf and defining source; PNG exists and exact inherited slot resolution agrees.',
 'V_SHELF_INSTANCE':'R010 evaluated 1.21.11 shelf state and model instance on pinned blockstate, leaf/provider/face and original PNG, separate from runtime.',
 'V_TRAPDOOR_INSTANCE':'R009 original variant, leaf/provider face and PNG. Rotation and projection use only the recorded static convention.',
 'V_SOURCE_PNG':'Original PNG dimensions/whole-image alpha or color measurements with exact path/hash and study scope.',
 'CMP_CASE':'A/B/E comparison case with source state, explicit cohort, Minecraft and mod versions, conditions and documented source-only method.',
 'CMP_APPLICATION':'Comparison case + original rule/option with explicitly pinned state, model and provider identities.',
 'CMP_FACE':'Comparison application, element, face, UV and typed pinned PNG plus sampled bounds and frame scope.',
 'CMP_FINDING':'C finding anchored to all explicit case operands from the fixed A/B cohort and its comparison axis and limits.',
 'CMP_RUNTIME':'D/R10 test ID and runtime condition, linked to recorded cases with their source and version; game observations remain separate from static findings.',
 'J_F_GEOMETRY':'F snapshot feature/element object with recorded leaf/provider path/blob and element index verified in the provider.',
 'J_G_ANALYSIS':'G rollup raw source equal to Git object; named derived own counts independently rechecked per captured model.',
}
ROUND_GEOMETRY=re.compile(r'^v(?:4[7-9]|5\d|6[0-9])_(?:(?:original|source|applied|effective|inheritance_applied)_)*(?:own_(?:source_|original_)?(?:elements|faces|element_count|face_count|explicit_uv|implicit_uv)|applied_(?:elements|faces|face_refs)|effective_(?:elements|faces|face_instances|face_applications|explicit_uv_faces|original_explicitUV_faces|implicitUV_applications|rotated_elements|zero_thickness_elements)|(?:zero_thickness|rotated)_elements|original_(?:explicitUV|implicitUV)_faces)$')
DIRECTIONS={'north','south','east','west','up','down'}


def strict(a,b):
    return type(a) is type(b) and a==b


def as_int(a):
    if type(a) is int:
        return a
    return int(a) if type(a) is str and re.fullmatch(r'-?\d+',a) else None


def is_int(a,b):
    return a is not None and b is not None and as_int(a) is not None and as_int(a)==as_int(b)


def serial(a):
    return json.dumps(a,sort_keys=True,ensure_ascii=False,separators=(',',':'))


def resource(path):
    return 'minecraft:'+path


class Round2(Bulk):
    def __init__(self,db,repo):
        super().__init__(db,repo)
        self.processed=set()
        self.audit_face=Counter()
        self.touched=set()
        self.history_candidates={}
        self.model_by_resource={r['model_id']:(k,r) for k,(_,r) in self.models.items()}
        self.model_by_ref_pin={(r['model_id'],r['source_hash']):(k,r) for k,(_,r) in self.models.items()}
        self.png_queue={}
        for _,r in table(db,181):
            if r['path'] and r['source_sha']:
                self.png_queue.setdefault((r['resource_id'],r['source_sha']),[]).append(r)

    @lru_cache(maxsize=12)
    def previous(self,sid,sec):
        base=defaultdict(set)
        for loc,cols in self.db.execute('SELECT locator,columns_json FROM org3bg_tabular WHERE source_id=? AND section=? AND status IN (?,?)',
                                     (sid,sec,'NEW_EXACT_VALUE','NEW_EXACT_RELATION')):
            base[loc].update(json.loads(cols))
        return base

    def put(self,sid,sec,loc,mask,groups):
        self.touched.add((sid,sec))
        old=self.previous(sid,sec).get(loc,set())
        seen=set(); rows=[]
        for code,key,fields,status in groups:
            if key is None:
                continue
            indices=[]
            for f in dict.fromkeys(fields.split()):
                if f not in mask:
                    continue
                i,role=mask[f]
                # The projected mask includes older deliberately unresolved mod addresses.
                if role=='L' and sec.startswith('table:') and code.startswith('CMP_'):
                    self.history_candidates[sid,sec,loc,f]=(code,key)
                if role not in 'CVKR' or i in old or (sec=='table' and (sid,loc,i) in self.known):
                    continue
                if i in seen:
                    raise ValueError((sid,sec,loc,f))
                seen.add(i);indices.append(i)
            if indices:
                rows.append((sid,sec,loc,code,js(key),status,js(indices)))
        self.db.executemany('INSERT INTO org3bh_tabular VALUES(?,?,?,?,?,?,?)',rows)

    def historical_faces(self):
        fields={'slot':'texture_slot','uv':'uv','uv_declared':'uv_declared','uv_rotation':'uv_rotation',
                'cullface':'cullface','tintindex':'tintindex'}
        def face(r,loc):
            k=r['provider_key'],r['element_index'],r['direction']
            if k not in self.faces or k[0] not in self.modpins:
                self.audit_face['provider_or_face_unconfirmed']+=1
                return []
            o=self.faces[k][1]; confirmed=['direction']
            for f,g in fields.items():
                eq=is_int(r[f],o[g]) if f in ('uv_declared','uv_rotation','tintindex') and r[f]!='' and o[g]!='' else strict(r[f],o[g])
                self.audit_face[(f,'equals' if eq else 'unmatched')]+=1
                if eq:confirmed.append(f)
            return [('F_FACE_TYPED',['mod-declared-face',self.modpins[k[0]],k[1],k[2]],' '.join(confirmed),SINGLE)]
        self.scan(192,face,'table:face')

    def pin_face(self,leaf,blob,parent_sha,i,direction,namespace):
        leaf_ref=namespace+':block/'+leaf.removesuffix('.json')
        hit=self.model_by_ref_pin.get((leaf_ref,blob))
        if not hit:
            return None
        key,r=hit
        p=r['geometry_source_key']
        if key not in self.modpins or p not in self.modpins or self.modpins[p][1]!=parent_sha:
            return None
        if (p,i,direction) not in self.faces:
            return None
        return ['mod-applied-face',self.modpins[key],self.modpins[p],i,direction]

    def texture(self,resource_id,h,minecraft):
        # Ambiguous same-content resources retain separate identities.
        items={(r['path'],r['source_sha'],r['source_id'],r['source_hash_kind']) for r in self.png_queue.get((resource_id,h),())
               if r['minecraft']==minecraft}
        return list(next(iter(items))) if len(items)==1 else None

    def mod_faces(self):
        rgba='pixel_x0 pixel_y0 pixel_x1 pixel_y1 rect_texels visible_texels transparent_texels partial_alpha_texels visible_rgba_colors mean_visible_r mean_visible_g mean_visible_b uv_integer_aligned uv_inside_png pixel_integer_aligned png_bounds_valid status'
        geom='raw_slot slot_chain uv_raw source_uv uv_reversed uv_zero_area face_uv_rotation inheritance_levels uv from to uv_zero_area leaf_override_used'
        for p,sid in sorted(self.sources.items()):
            if re.fullmatch(r'research/furniture_mods/v(?:21|23)/(?:another_new_38_leaf_all_rgba_1192|new_38_leaf_rgba_faces_batch_\d_of_4|new_51_leaf_all_1119_face_actual_rgba|new_51_leaf_face_rgba_batch_\d_of_6)\.csv',p):
                def assign(r,_):
                    k=self.pin_face(r['leaf'],r['leaf_sha'],r.get('parent_template_sha',r.get('parent_sha')),int(r['element_index']),r['face'],'another_furniture')
                    if not k:return []
                    png=self.texture(r['png_name'],r['png_sha'],k[1][4]); pixel=None
                    limits=[as_int(r[c]) for c in ('pixel_x0','pixel_y0','pixel_x1','pixel_y1')]
                    if png and all(x is not None for x in limits) and 0<=limits[0]<=limits[2] and 0<=limits[1]<=limits[3]:
                        pixel=['mod-source-raster',k,png,limits,r.get('uv_raw',r.get('source_uv')),r['png_checkpoint'],p.split('/')[2]]
                    return [('MOD_DECLARED_FACE',k,geom,REL),('MOD_FACE_RASTER',pixel,rgba,REL)]
                self.scan(sid,assign)
            elif re.fullmatch(r'research/furniture_mods/v(?:21|23)/(?:another_new_38_leaf_face_resolution|new_51_leaf_source_face_texture_resolution)\.csv',p):
                def assign(r,_):
                    sha=r.get('parent_sha',r.get('parent_template_sha'))
                    i=as_int(r.get('element_index'))
                    if not sha or i is None or not r.get('leaf_sha') or not r.get('leaf') or not r.get('face'):
                        return []
                    k=self.pin_face(r['leaf'],r['leaf_sha'],sha,i,r['face'],'another_furniture')
                    return [('MOD_DECLARED_FACE',k,geom,REL)]
                self.scan(sid,assign)
        def historical_template(r,_):
            matches=[]
            for pin in self.modpins_by_blob.get(r['template_sha'],()):
                if pin[0].endswith('/template/'+r['template'].removesuffix('.json')+'.json') and pin[2]=='AF':
                    matches.append(pin)
            if len(matches)!=1:return []
            p=matches[0]; k=self.model_by_ref_pin.get(('another_furniture:block/template/'+r['template'],r['template_sha']))
            i=as_int(r['element_index'])
            if not k or (k[0],i,r['face']) not in self.faces:return []
            return [('MOD_DECLARED_FACE',['mod-original-face',p,i,r['face']],
                     'element_rotated element_flat face_texture_ref uv uv_zero_area uv_reversed uv_missing face_uv_rotation cullface tintindex element_shade ambientocclusion from to',SINGLE)]
        self.modpins_by_blob=defaultdict(list)
        for p in self.modpins.values():
            self.modpins_by_blob[p[1]].append(p)
        self.scan(321,historical_template)
        def rect(r,_):
            k=self.pin_face(r['leaf'],r['leaf_sha'],r['template_sha'],int(r['element_index']),r['face'],'another_furniture')
            if not k:return []
            png=self.texture(r['texture_ref'],r['original_png_sha'],k[1][4])
            return [('MOD_DECLARED_FACE',k,'raw_slot uv_u1 uv_v1 uv_u2 uv_v2 zero_area uv_reversed face_uv_rotation origin_mapping',REL),
                ('MOD_FACE_RASTER',['mod-v19-face-rect',k,png,r['original_png_sha'],[r[c] for c in ('pixel_x0','pixel_y0','pixel_x1','pixel_y1')]] if png else None,
                 'original_png_w original_png_h pixel_x0 pixel_y0 pixel_x1 pixel_y1 rect_area pixel_integer_aligned within_original_png',REL)]
        self.scan(300,rect)
        def chair(r,_):
            key=r['model_key']; i=as_int(r['element_index']); dr=r['direction']
            if key not in self.modpins:return []
            m=self.models[key][1]
            provider=m['geometry_source_key']
            if provider not in self.modpins or (r['model_sha'],r['model_ref'])!=(m['source_hash'],m['model_id']) or r['parent_sha']!=self.modpins[provider][1] or (provider,i,dr) not in self.faces:
                return []
            leaf=self.modpins[key]; bound=['mod-chair-face',leaf,self.modpins[provider],i,dr]
            png=self.texture(r['resource_id'],r['texture_sha'],leaf[4])
            return [('MOD_DECLARED_FACE',bound,'texture_slot uv uv_rotation u_reversed v_reversed',REL),
                ('MOD_CHAIR_RASTER',['mod-chair-raster',bound,png,r['uv'],r['pixel_box'],r['texture_scope'],r['status']] if png and r['pixel_box'] else None,
                 'pixel_box status transparent partial_alpha opaque visible_rgb_colors top4_visible_rgba_counts rgba8_sha256',REL)]
        self.scan(442,chair)

    @lru_cache(maxsize=8000)
    def binding(self,leaf,slot):
        chain=[]; maps=[]
        while leaf in self.van.tree and leaf not in chain:
            chain.append(leaf); doc=self.van.doc(leaf); maps.append(doc.get('textures',{}))
            parent=doc.get('parent')
            if not isinstance(parent,str) or ':' in parent.removeprefix('minecraft:'):
                break
            leaf=VROOT+'models/'+parent.removeprefix('minecraft:')+'.json'
        entries={}
        for m in reversed(maps):
            entries.update(m)
        seen=set()
        while isinstance(slot,str) and slot.startswith('#') and slot not in seen:
            seen.add(slot);slot=entries.get(slot[1:])
        if not isinstance(slot,str) or slot.startswith('#') or ':' in slot.removeprefix('minecraft:'):
            return None
        png=VROOT+'textures/'+slot.removeprefix('minecraft:')+'.png'
        return [png,self.van.tree[png]] if png in self.van.tree else None

    def van_face(self,r,fields):
        leaf,sha,p,h,i,dr=(r[k] for k in fields)
        i=as_int(i)
        if i is None or not self.valid_pin(leaf,sha) or not self.valid_pin(p,h) or self.van.provider(leaf)!=(p,h):
            return None
        elements=self.van.doc(p).get('elements',[])
        if not 0<=i<len(elements) or dr not in elements[i].get('faces',{}):
            return None
        return [leaf,sha,p,h,i,dr]

    @lru_cache(maxsize=10000)
    def declared_option(self,state,sha,ordinal,option):
        if not self.valid_pin(state,sha):return None
        d=self.van.doc(state)
        if 'variants' in d and 'multipart' not in d:
            rules=list(d['variants'].items());kind='variant'
        elif 'multipart' in d and 'variants' not in d:
            rules=[(x.get('when'),x['apply']) for x in d['multipart']];kind='multipart'
        else:return None
        if not 0<=ordinal<len(rules):return None
        condition,raw=rules[ordinal]; opts=raw if isinstance(raw,list) else [raw]
        return (kind,condition,opts[option]) if 0<=option<len(opts) else None

    def vanilla(self):
        face_fields={
          2536:('model_source_path','model_source_sha','geometry_source_path','geometry_source_sha','element_index','face_side'),
          2555:('full_source_path','model_git_blob_sha','geometry_full_source_path','geometry_blob_sha','element_index','face'),
          2591:('source_path','source_sha','geometry_source_path','geometry_source_sha','element_index','face_side')}
        for sid,fields in face_fields.items():
            def effective(r,_):
                k=self.van_face(r,fields)
                if not k:return []
                raw=self.van.doc(k[2])['elements'][k[4]]['faces'][k[5]]
                png=self.binding(k[0],raw.get('texture'))
                declared=r.get('texture_path_after_slot_resolution',r.get('resolved_texture_path',r.get('resolved_texture_source_ref')))
                agrees=bool(png and declared in (png[0],resource(png[0][len(VROOT+'textures/'):-4])))
                return [('V_SOURCE_APPLIED',['vanilla-effective-face',*k],
                         'element_from element_to element_rotation original_element_from original_element_to original_element_rotation original_element_zero_thickness original_from original_to original_rotation original_zero_thickness original_face_uv_key_present original_uv_json original_texture_ref tintindex_key_present source_cullface source_face_rotation_key_present face_original_uv_key_present original_explicit_uv_json implicit_uv_derived original_face_texture_slot original_UV_key_present original_explicitUV derived_implicit_UV',
                         SINGLE if k[:2]==k[2:4] else REL),
                    ('V_APPLIED_TEXTURE',['vanilla-face-png',k,png] if agrees else None,
                     'resolved_texture_source_ref source_texture_resolution source_PNG_RGBA_pixel_verified resolved_texture_path texture_slot_resolved PNG_source_RGBA_verified actual_face_uv_RGBA_texels_measured texture_path_after_slot_resolution texture_unresolved source_png_byte_RGBA_verified face_UV_texel_pixels_verified',REL)]
            self.scan(sid,effective)
        def scope(r,_):
            p,h=r['source_path'],r['git_blob_sha']
            if not self.valid_pin(p,h):return []
            geom=self.van.provider(p)
            return [('V_COVERAGE_MODEL',['vanilla-C-scope',p,h,r['C_assignment']],
                     'C_model_source_checked C_prior_P1_v69_link C_prior_semantic_claim_adopted',SINGLE),
                    ('V_COVERAGE_GEOMETRY',['vanilla-C-applied-metrics',p,h,geom,r['C_assignment']] if geom else None,
                     'C_applied_faces C_explicit_uv_faces C_implicit_uv_key_absent_faces C_bound_png_face_refs C_template_unbound_face_refs C_corrected_bare_slot_refs C_binding_rows',REL)]
        self.scan(1572,scope)
        entry2={}
        for body, in self.db.execute("SELECT payload FROM source_record WHERE source_id=1623 AND section='jsonl'"):
            row=json.loads(body)
            entry2[row['state_id']]=row
        for p,sid in sorted(self.sources.items()):
            if re.fullmatch(r'research/vanilla_models/phase_1-2-D/entry[1-6]/[^/]*STATE_MODEL_BC_LINKS.csv',p):
                def state(r,_):
                    b=r.get('blockstate_path',r.get('blockstate_source_path'))
                    h=r.get('blockstate_sha',r.get('blockstate_git_sha',r.get('blockstate_source_sha')))
                    if sid==1631:
                        record=entry2.get(r['state_id'])
                        if not record or r['property_combination']!=record.get('property_combination'):return []
                        b,h=record['blockstate_path'],record['blockstate_sha']
                    i=as_int(r.get('rule_index',r.get('source_rule_index')))
                    j=as_int(r.get('alternative_index',r.get('choice_index')))
                    m,mh=r['model_path'],r['model_git_sha']
                    if i is None or j is None or not self.valid_pin(m,mh):return []
                    opt=self.declared_option(b,h,i,j)
                    if not opt or m!=self.resource_path('models',opt[2]['model']):return []
                    kind,condition,raw=opt
                    subject=['vanilla-state-option',b,h,i,j,kind,condition,r['state_id'],m,mh]
                    declared=[]
                    for k in ('x','y','uvlock','weight'):
                        if r.get(k+'_explicit','').lower()==str(k in raw).lower():
                            declared.append(k+'_explicit')
                            rec=r.get(k+'_value',r.get(k))
                            if k in raw and rec is not None and str(raw[k]).lower()==rec.lower():
                                declared.append(k+'_value')
                    return [('V_STATE_OPTION',subject,' '.join(declared),INST),
                        ('V_STATE_OPTION',['vanilla-state-evidence-crosswalk',subject,r.get('C_entry')],
                         'C_applied_faces_preexisting C_png_bound_preexisting C_template_unbound_preexisting D_new_BC_or_RGBA_credit C_applied_faces_existing_per_model C_bound_face_count_existing_per_model C_unbound_face_count_existing_per_model D_new_model_geometry_or_texture_credit C_applied_faces C_bound_png_face_refs C_template_unbound_face_refs prior_BC_not_D_new',INST)]
                self.scan(sid,state)
            elif re.fullmatch(r'research/vanilla_models/phase_1-2-C/entry[1-5]/TEXTURE_BINDINGS.csv',p):
                def slot(r,_):
                    if not self.valid_pin(r['leaf_path'],r['leaf_sha']):return []
                    png=self.binding(r['leaf_path'],'#'+r['slot'].lstrip('#'))
                    ref=r['resolved_texture']
                    if not png or self.resource_path('textures',ref).replace('.json','.png')!=png[0]:return []
                    owner=r['defining_source_path']
                    blob=self.van.tree.get(owner)
                    if not blob:return []
                    return [('V_SLOT_BINDING',['vanilla-slot-resolution',r['leaf_path'],r['leaf_sha'],r['slot'],owner,blob,png],
                             'raw_value resolved_texture slot_chain status',REL)]
                self.scan(sid,slot)
            elif re.fullmatch(r'research/vanilla_models/phase_1-2-F/entry[1-6]/(?:STYLE_OBSERVATIONS|F_GEOMETRY_FEATURES).csv',p) or sid in (1835,1837,1839):
                def style(r,_):
                    leaf=r.get('model_path',r.get('source_path')); h=r.get('model_sha',r.get('git_blob_sha'))
                    if not self.valid_pin(leaf,h):return []
                    g=self.van.provider(leaf)
                    if g and r.get('geometry_provider_path',g[0]) and (r.get('geometry_provider_path',g[0]),r.get('geometry_provider_sha',g[1]))!=g:return []
                    return [('V_COVERAGE_MODEL',['vanilla-F-source-study',leaf,h,r.get('F_entry',p.split('/')[-2]),r.get('E_exception',r.get('E_exception_owned'))],
                             'source_json_direct F_PNG_first_frame_observed F3_verified_bound_PNG_count F_style_scope_accepted F_taxonomy_assigned runtime_renderer',SINGLE),
                        ('V_COVERAGE_GEOMETRY',['vanilla-F-applied-geometry',leaf,h,g] if g else None,
                         'element_count face_count UV_explicit UV_key_absent bbox_min_json bbox_max_json bbox_extent_json axis_thickness_json zero_elements thin_elements rotated_elements inverted_elements outside_elements primary_archetype archetype C_prior_face_rows elements_prior_or_measured C_faces_prior_or_measured C_geometry_faces_prior C_uv_explicit_faces_prior C_uv_implicit_faces_prior C_bound_png_faces_prior C_unbound_template_faces_prior',REL)]
                self.scan(sid,style)
            elif re.fullmatch(r'research/vanilla_models/v\d+/07_P1_544_EVIDENCE_LEDGER.csv',p):
                def p1(r,_):
                    leaf,h=r['source_path'],r['source_git_blob_sha']
                    if not self.valid_pin(leaf,h):return []
                    g=self.van.provider(leaf)
                    nums=[k for k,v in r.items() if ROUND_GEOMETRY.fullmatch(k) and as_int(v) is not None]
                    if g and nums:
                        return [('V_COVERAGE_GEOMETRY',['vanilla-P1-applied-geometry',leaf,h,g,p.split('/')[-2]],' '.join(nums),REL)]
                    return []
                self.scan(sid,p1)
        # Revisit only the previously conditional face references. Newly exact
        # routes need a concrete defining-source/provider and the PNG blob.
        for sid in (1519,1529,1542,1555,1575):
            conditionals={loc for loc, in self.db.execute(
                "SELECT locator FROM org3bg_tabular WHERE source_id=? AND status='CONDITIONAL_TEXTURE_REF'",(sid,))}
            if not conditionals:continue
            def recover(r,loc):
                if loc not in conditionals:return []
                k=self.van_face(r,('leaf_path','leaf_sha','geometry_path','geometry_sha','element_index','direction'))
                if not k:return []
                raw=self.van.doc(k[2])['elements'][k[4]]['faces'][k[5]]
                png=self.binding(k[0],raw.get('texture'))
                want=self.resource_path('textures',r['resolved_texture']).replace('.json','.png')
                if not png or want!=png[0]:return []
                return [('V_APPLIED_TEXTURE',['vanilla-face-slot-png',k,r['slot_chain'],png],'slot_chain resolved_texture texture_status',REL)]
            self.scan(sid,recover)

    def vanilla_textures(self):
        shelf=indexed(table(self.db,1225),lambda r:tuple(r[k] for k in ('wood','facing','powered','side_chain')))
        def shelf_face(r,_):
            wood,facing,powered,side=(r[k] for k in ('wood','facing','powered','side_chain'))
            s=shelf[wood,facing,powered,side][1]
            if (r['model'],r['leaf_sha']) not in ((s['body_model'],s['body_sha']),(s['front_model'],s['front_sha'])):
                return []
            leaf=VROOT+'models/block/'+r['model'].removesuffix('.json')+'.json'
            state=VROOT+'blockstates/'+wood+'_shelf.json'
            g=self.van.provider(leaf)
            if not g or not self.valid_pin(leaf,r['leaf_sha']) or g[1]!=r['template_sha'] or not self.valid_pin(state,s['blockstate_sha']):
                return []
            i=as_int(r['element'])
            if i is None or i<0 or i>=len(self.van.doc(g[0])['elements']):return []
            face=self.van.doc(g[0])['elements'][i]['faces'].get(r['local_face'])
            png=self.binding(leaf,face.get('texture')) if face else None
            if not png or png[1]!=r['PNG_sha']:return []
            return [('V_SHELF_INSTANCE',['R010-static-shelf',state,s['blockstate_sha'],[facing,powered,side],
                     leaf,r['leaf_sha'],g,i,r['local_face'],s['yaw'],png,r['UV']],
                     'model element local_face world_normal world_cullface UV source_texel_uses alpha_zero alpha_partial',INST)]
        self.scan(1224,shelf_face)
        def trapdoor(r,_):
            state=VROOT+'blockstates/'+r['wood']+'_trapdoor.json'
            leaf=self.resource_path('models',r['variant_model'])
            g=self.van.provider(leaf)
            if not g or g[1]!=r['template_sha'] or not self.valid_pin(leaf,r['leaf_sha']) or not self.valid_pin(state,r['source_blockstate_sha']):return []
            option=self.van.doc(state).get('variants',{}).get(r['key'])
            if not isinstance(option,dict) or self.resource_path('models',option.get('model',''))!=leaf:return []
            if any(as_int(r['rotation_'+axis])!=option.get(axis,0) for axis in ('x','y')):return []
            faces=[(i,e['faces'][r['local_face']]) for i,e in enumerate(self.van.doc(g[0])['elements']) if r['local_face'] in e.get('faces',{})]
            if len(faces)!=1:return []
            i,face=faces[0]; png=self.binding(leaf,face.get('texture'))
            if not png or png[1]!=r['source_png_sha']:return []
            return [('V_TRAPDOOR_INSTANCE',['R009-static-trapdoor',state,r['source_blockstate_sha'],r['key'],leaf,r['leaf_sha'],g,i,r['local_face'],png,r['UV']],
                     'world_normal world_cullface UV UV_rotation texels alpha_zero alpha_opaque alpha_partial',INST)]
        self.scan(1217,trapdoor)
        # Each schema describes a complete original PNG read, not a face sample.
        for sid,pathfield,hashfield,cols in (
            (1177,'provided_path','provided_git_blob_sha','bytes width height bit_depth color_type PNG_crc_verified'),
            (2284,'texture_path','git_blob_sha','png_file_bytes width_px height_px bit_depth color_type png_header_valid'),
            (2404,'source_path','source_git_blob_sha','raw_bytes png_width png_height png_bit_depth png_color_type source_rgba_pixels source_opaque source_transparent source_partial_alpha unique_rgba_colors'),
            (2412,'path','git_blob_sha','png_bytes width height source_RGBA_pixels opaque_pixels alpha_zero_pixels partial_alpha_pixels unique_rgba_colors')):
            self.scan(sid,lambda r,_:[('V_SOURCE_PNG',['vanilla-source-png',r[pathfield],r[hashfield],sid] if self.valid_pin(r[pathfield],r[hashfield]) else None,cols,SINGLE)])

    def comparison(self):
        mod_cases=indexed(table(self.db,491),lambda r:r['case'])
        vanilla=defaultdict(list)
        for _,r in table(self.db,493):
            vanilla[r['control']].append(r)
        study=indexed(table(self.db,528,'table:study_case'),lambda r:r['case_id'])
        keys={}
        for c,(_,r) in study.items():
            if c in mod_cases:
                a=mod_cases[c][1]
                if (r['cohort'],r['minecraft'],r['mod_version'])!=(a['mod'],a['minecraft'],a['mod_version']):continue
                keys[c]=['1-5-mod-case',c,a['mod'],a['minecraft'],a['mod_version'],a['state_id'],a['state_sha'],a['assignment']]
            elif c in vanilla and r['cohort']=='VANILLA' and r['minecraft']=='1.21.11':
                distinct={(a['state_path'],a['state_git_blob_sha1'],a['properties']) for a in vanilla[c]}
                if len(distinct)==1 and all(a['block']==r['block'] for a in vanilla[c]):
                    keys[c]=['1-5-vanilla-case',c,'VANILLA','1.21.11',*next(iter(distinct))]
        assets=indexed(table(self.db,528,'table:asset'),lambda r:r['asset_id'])
        hashes=defaultdict(list)
        for _,r in table(self.db,528,'table:asset_hash'):
            hashes[r['asset_id']].append([r['algorithm'],r['digest']])
        links=defaultdict(dict)
        for _,r in table(self.db,528,'table:application_source'):
            k=(r['case_id'],r['rule_index'],r['option_index'])
            assert r['role'] not in links[k]
            links[k][r['role']]=r['asset_id']
        def asset(i):
            if i not in assets or not hashes[i]:return None
            r=assets[i][1]
            return [r['source_scope'],r['minecraft'],r['path'],sorted(hashes[i])]
        def appkey(r,kind='case'):
            return r[kind],as_int(r['rule_index']),as_int(r['option_index'])
        app={}
        for _,r in table(self.db,497):
            k=appkey(r)
            if r['case'] not in keys:continue
            m=asset(links[k].get('model')); g=asset(links[k].get('provider')); b=asset(links[k].get('state'))
            def checked(path,sha,a):
                return bool(path and sha and a and a[2]==path and any(s[1]==sha for s in a[3]))
            # E calls its geometry role "provider"; the recorded B pin
            # for either operand stays in the key irrespective of scope.
            if not checked(r['model_path'],r['model_sha'],m):continue
            if r['provider_path'] and not checked(r['provider_path'],r['provider_sha'],g):continue
            ck=keys[r['case']]
            state_sha=ck[-2]
            if r['state_sha']!=state_sha:continue
            if b and not checked(r['state_path'],r['state_sha'],b):continue
            app[k]=['1-5-source-application',ck,k[1:],r['state'],r['state_path'],r['state_sha'],m,g]
        def fkey(r,kind='case'):
            return (*appkey(r,kind),as_int(r['element_index']),r['direction'])
        faces=indexed(table(self.db,501),fkey)
        elements=indexed(table(self.db,500),lambda r:(*appkey(r),as_int(r['element_index'])))
        face_proof={}
        for _,r in table(self.db,528,'table:face'):
            k=fkey(r,'case_id')
            if k[:3] not in app or k not in faces or k[:4] not in elements or k[-1] not in DIRECTIONS:continue
            f=faces[k][1]
            a=asset(r['png_asset_id'])
            if not a or a[2]!=f['png_path'] or not any(s[1]==f['png_sha'] for s in a[3]):continue
            if (r['slot'],r['resource_id'],r['uv'],r['pixel_box'],r['status'])!=(f['slot'],f['resource_id'],f['uv'],f['pixel_box'],f['status']):continue
            face_proof[k]=['1-5-sampled-source-face',app[k[:3]],k[3:],a,f['slot'],f['uv'],f['uv_method'],f['pixel_box'],f['status']]
        casecols='applications elements faces bbox span_blocks zero_thickness_elements min_positive_local_thickness_blocks default_uv_faces explicit_uv_faces uvlock_declared_faces status_counts faces_measured faces_with_first_frame_alpha_zero faces_with_first_frame_alpha_partial density_axis_median faces_at_density_1x1'
        appcols='x y uvlock weight geometry_status elements faces zero_thickness_elements assembly_bbox span_blocks'
        facecols='slot resource_id sheet_width sheet_height frame_width frame_height png_frames uv uv_method uv_rotation cullface tintindex density_u density_v status pixel_box pixels alpha_zero alpha_partial visible_rgb visible_luma_mean visible_luma_stddev visible_luma_span top_rgb rgba_sha256'
        framecols='pixel_box pixels alpha_zero alpha_partial visible_rgb visible_luma_mean visible_luma_stddev visible_luma_span top_rgb rgba_sha256'
        for sid,section,keycol in ((499,'table','case'),(528,'table:study_case','case_id'),(491,'table','case')):
            self.scan(sid,lambda r,_:[('CMP_CASE',keys.get(r[keycol]),casecols+' static_faces animated_faces zero_uv_faces',INST)],section)
        for sid,sec,kind in ((497,'table','case'),(528,'table:application','case_id')):
            self.scan(sid,lambda r,_:[('CMP_APPLICATION',app.get(appkey(r,kind)),appcols,INST)],sec)
        for sid,sec,kind in ((500,'table','case'),(528,'table:element','case_id')):
            self.scan(sid,lambda r,_:[('CMP_APPLICATION',['1-5-source-element',app[appkey(r,kind)],r['element_index']] if appkey(r,kind) in app else None,
                 'local_size zero_axes assembly_bbox faces',INST)],sec)
        for sid,sec,kind in ((501,'table','case'),(528,'table:face','case_id')):
            self.scan(sid,lambda r,_:[('CMP_FACE',face_proof.get(fkey(r,kind)),facecols,INST)],sec)
        for sid,sec,kind in ((496,'table','case'),(528,'table:face_frame','case_id')):
            self.scan(sid,lambda r,_:[('CMP_FACE',['1-5-animation-frame',face_proof[fkey(r,kind)],r['frame'],r['pixel_box']] if fkey(r,kind) in face_proof else None,framecols,INST)],sec)
        by_finding={}
        for _,r in table(self.db,508):
            ids=r['cases'].split('|')
            if all(c in keys for c in ids):
                by_finding[r['finding_id']]=['1-5-source-comparison',r['finding_id'],r['category'],r['axis'],r['classification'],[keys[c] for c in ids],r['scope_limit']]
        for sid,sec in ((508,'table'),(524,'table'),(528,'table:finding'),(528,'table:phase2_handoff')):
            self.scan(sid,lambda r,_:[('CMP_FINDING',by_finding.get(r['finding_id']),
                      'classification measurement observation scope_limit disposition review_condition runtime_checks',REL)],sec)
        by_test=defaultdict(list)
        tests=indexed(table(self.db,517),lambda r:r['test_id'])
        for _,r in table(self.db,528,'table:runtime_case'):
            by_test[r['test_id']].append(r['case_id'])
        for sid,sec in ((517,'table'),(547,'table'),(550,'table'),(528,'table:runtime_check')):
            def runtime(r,_):
                use=by_test.get(r['test_id'])
                if not use or not all(c in keys for c in use) or r['test_id'] not in tests:return []
                test=tests[r['test_id']][1]
                # Setup evidence remains scoped to the original test, rather
                # than attributing a measured outcome to one participant.
                if sid in (547,550):
                    # Static scope records alone cannot identify runtime version.
                    return []
                return [('CMP_RUNTIME',['1-5-planned-runtime-test',r['test_id'],test['axis'],test['setup'],[keys[c] for c in sorted(use)]],
                         'observation_required status',REL)]
            self.scan(sid,runtime,sec)

    @lru_cache(maxsize=8)
    def prior_json(self,sid):
        return {(sec,loc,p) for sec,loc,p in self.db.execute(
            'SELECT section,locator,pointer FROM org3bg_json WHERE source_id=? AND status IN (?,?)',(sid,'NEW_EXACT_VALUE','NEW_EXACT_RELATION'))}

    def json_rows(self):
        families={}
        for path,sid in self.sources.items():
            if re.fullmatch(r'research/vanilla_models/phase_1-2-F/entry6/F_ENTRY6_FEATURE_REPLAY_[12]\.json',path):
                families[sid]='F'
            elif re.fullmatch(r'research/vanilla_models/phase_1-2-G/entry2/(?:rollup/G_ENTRY2_RECHECK_PART_\d+|source_batches/G_ENTRY2_ORIGINAL_SOURCE_\d+)\.json',path):
                families[sid]='G'
        for sid,family in sorted(families.items()):
            docs={loc:json.loads(p) for loc,p in self.db.execute("SELECT locator,payload FROM source_record WHERE source_id=? AND section='json'",(sid,))}
            prior=self.prior_json(sid); out=[]
            self.touched.add((sid,'json'))
            for sec,loc,ptr,scalar in self.db.execute("SELECT section,locator,pointer,scalar_json FROM extraction_json WHERE source_id=? AND role IN ('C','V','K','R')",(sid,)):
                if (sec,loc,ptr) in prior:continue
                parts=splitptr(ptr)
                if len(parts)<3 or not parts[1].isdigit():continue
                group,i,*tail=parts
                records=docs[loc].get(group)
                if not isinstance(records,list) or not 0<=int(i)<len(records):continue
                r=records[int(i)]; key=None; code=None
                if not isinstance(r,dict):continue
                if family=='F' and group in ('features','elements','styles'):
                    p,h=r.get('model_path'),r.get('model_sha')
                    if not self.valid_pin(p,h):continue
                    provider=self.van.provider(p)
                    g=(r.get('geometry_provider_path',r.get('provider_path')),r.get('geometry_provider_sha',r.get('provider_sha')))
                    if not provider or provider!=g:continue
                    fields={'element_count','face_count','UV_explicit','UV_key_absent','bbox_min_json','bbox_max_json',
                            'bbox_extent_json','axis_thickness_json','zero_elements','thin_elements','rotated_elements',
                            'inverted_elements','outside_elements','primary_archetype'}
                    if group=='elements':
                        fields={'from_json','to_json','axis_thickness_json','rotation_json','face_count','face_UV_explicit','thin_le_1','zero_thickness'}
                        n=as_int(r.get('element_index'))
                        if n is None or not 0<=n<len(self.van.doc(g[0])['elements']):continue
                    else:n=None
                    if tail[0] in fields:
                        key=['vanilla-F-replay',p,h,g,n,group];code='J_F_GEOMETRY'
                elif family=='G' and group in ('rows','records') and len(tail)==2 and tail[0]=='analysis':
                    p,h=r.get('path'),r.get('sha',r.get('expected_git_sha'))
                    if not self.valid_pin(p,h) or '/models/' not in p:continue
                    raw=self.van.doc(p)
                    if serial(raw)!=serial(r.get('raw_json',r.get('content'))):continue
                    el=raw.get('elements',[]);faces=[f for e in el for f in e.get('faces',{}).values()]
                    fields={'own_uv_explicit':sum('uv' in f for f in faces),'own_uv_implicit':sum('uv' not in f for f in faces),
                            'own_face_count':len(faces),'own_element_count':len(el),
                            'own_elements_key_explicit':'elements' in raw,'ambientocclusion_explicit':'ambientocclusion' in raw}
                    f=tail[1]
                    if f in fields and scalar==js(fields[f]):
                        key=['vanilla-G-declared-model',p,h];code='J_G_ANALYSIS'
                if key:
                    out.append((sid,sec,loc,ptr,code,js(key),REL if family=='F' else SINGLE))
            self.db.executemany('INSERT INTO org3bh_json VALUES(?,?,?,?,?,?,?)',out)

    def cleanup(self):
        old={i for i, in self.db.execute('SELECT DISTINCT value_id FROM org3bg_cleanup_address_evidence')}
        checked=Counter(); out=[]
        for sid,sec in sorted({(k[0],k[1]) for k in self.history_candidates}):
            kind=sec.removeprefix('table:')
            if kind not in history.CROSS:continue
            sourcepath,blob=self.db.execute('SELECT path,git_blob FROM source WHERE id=?',(sid,)).fetchone()
            keycols,metrics=history.CROSS[kind]
            rows=dict(table(self.db,sid,sec))
            for i,loc,f,pointer,asset,asset_sha,c,metric,unit,value in self.db.execute("""SELECT v.id,o.locator,o.field,o.record_pointer,v.asset,v.asset_blob,
                v.conditions,v.metric,v.unit,v.value FROM cleanup_origin o JOIN cleanup_value v ON v.id=o.value_id
                WHERE o.source_id=? AND o.section=? AND v.kind=? AND o.basis='DECLARED_SNAPSHOT_VALUE'""",(sid,sec,'recorded_'+kind)):
                k=(sid,sec,loc,f)
                if k not in self.history_candidates or i in old or pointer or asset!=sourcepath or asset_sha!=blob or metric!=f or f not in metrics.split():
                    continue
                row=rows[loc]
                cond=[[k,row[k]] for k in keycols.split()]
                expected_unit=history.UNITS.get(f,'count' if f in history.COUNTS else 'as recorded')
                if serial(cond)!=serial(json.loads(c)) or expected_unit!=unit or not strict(row[f],json.loads(value)):
                    checked['rejected_literal_scope_or_unit']+=1
                    continue
                code,scope=self.history_candidates[k]
                out.append((i,sid,sec,loc,f,code,js(scope),'PINNED_COMPARISON_CONTEXT'))
                checked['matched_origin']+=1
        self.db.executemany('INSERT INTO org3bh_cleanup_link VALUES(?,?,?,?,?,?,?,?)',out)
        return dict(previous_unique=len(old),new_unique=len({x[0] for x in out}),review=dict(checked))


def audit(db,out,runner,cleanup):
    duplicates=db.execute('''SELECT 1 FROM org3bh_tabular t CROSS JOIN json_each(t.columns_json)
         GROUP BY source_id,section,locator,value HAVING count(*)>1 LIMIT 1''').fetchone()
    assert not duplicates
    # Independently recheck the 1st pass overlays: no duplicate column addresses.
    olddup=db.execute('''SELECT 1 FROM org3bg_tabular t CROSS JOIN json_each(t.columns_json)
         GROUP BY source_id,section,locator,value HAVING count(*)>1 LIMIT 1''').fetchone()
    assert not olddup
    assert db.execute('SELECT COUNT(*) FROM org3bg_json').fetchone()[0]==112180
    counts=Counter(); roles=Counter(); contracts=Counter()
    for stage,path,section,prior,current,code,role in db.execute(
      'SELECT stage,path,section,current_status,bulk2_status,bulk2_contract,role FROM org3bh_provisional'):
        counts[stage,path,section,prior,current]+=1;roles[role]+=1
        if current in EXACT:
            assert prior not in OLD
            contracts[code,current]+=1
        if prior in OLD:
            assert current==prior
    assert roles==ROLES
    stage=Counter(); states=Counter(); changes=Counter(); left=Counter()
    for (s,p,sec,old,new),n in counts.items():
        stage[s,new]+=n;states[new]+=n;changes[old,new]+=n
        if new not in OLD|EXACT:
            left[p,sec,new]+=n
    assert sum(states[k] for k in OLD)==2199480
    assert sum(states.values())==3815547
    write_csv(out/'coverage.csv',['stage','path','section','prior','current','positions'],
              ((*k,v) for k,v in sorted(counts.items())))
    write_csv(out/'pending.csv',['path','section','status','positions'],((*k,v) for k,v in left.most_common()))
    write_csv(out/'remaining_by_source.csv',['path','section','positions'],(
           (*k,v) for k,v in (lambda x:x.most_common())(aggregate_left(left))))
    write_csv(out/'stage.csv',['stage','status','positions'],((*k,v) for k,v in sorted(stage.items())))
    write_csv(out/'contract_coverage.csv',['contract','status','positions'],((*k,v) for k,v in sorted(contracts.items())))
    write_csv(out/'contracts.csv',['contract','basis'],CONTRACTS.items())
    write_csv(out/'reviewed_sources.csv',['source_id','path','section'],((s,runner.paths[s],t) for s,t in sorted(runner.touched)))
    linkrows=db.execute("""SELECT status,count(*),count(DISTINCT subject_key) FROM org3bh_tabular GROUP BY status""").fetchall()
    return dict(baseline_sha256=BASE,baseline_commit=COMMIT,roles=dict(roles),statuses=dict(states),
        transitions=[[*k,v] for k,v in sorted(changes.items())], stages=[[*k,v] for k,v in sorted(stage.items())],
        contracts=[[*k,v] for k,v in sorted(contracts.items())], tabular_row_links=linkrows,
        json_links=db.execute('SELECT count(*) FROM org3bh_json').fetchone()[0],
        historical_face={str(k):v for k,v in runner.audit_face.items()},cleanup=cleanup,
        reviewed_source_sections=len(runner.touched),reviewed_files=len({s for s,_ in runner.touched}),
        duplicate_old_tabular=0,duplicate_new_tabular=0,old_exact_overlap=0,scope_status='PARTIAL_3B_BULK2')


def aggregate_left(left):
    r=Counter()
    for (p,s,_),v in left.items():
        r[p,s]+=v
    return r


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('db',type=Path);p.add_argument('repo',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    assert digest(a.db)==BASE
    a.out.mkdir(exist_ok=True,parents=True)
    with sqlite3.connect(a.db) as d:
        d.execute('PRAGMA foreign_keys=ON')
        d.execute('PRAGMA cache_size=-50000')
        d.executescript('BEGIN IMMEDIATE;\n'+Path(__file__).with_suffix('.sql').read_text())
        d.executemany('INSERT INTO org3bh_contract VALUES(?,?)',CONTRACTS.items())
        r=Round2(d,a.repo)
        for f in (r.historical_faces,r.mod_faces,r.vanilla,r.vanilla_textures,r.comparison,r.json_rows):
            f();print(f.__name__,flush=True)
        cl=r.cleanup();print('cleanup',cl,flush=True)
        d.executemany('INSERT INTO org3bh_reviewed_source VALUES(?,?)',sorted(r.touched))
        aout=audit(d,a.out,r,cl)
        d.commit()
    aout.update(database_sha256=digest(a.db),database_bytes=a.db.stat().st_size)
    (a.out/'audit.json').write_text(json.dumps(aout,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
