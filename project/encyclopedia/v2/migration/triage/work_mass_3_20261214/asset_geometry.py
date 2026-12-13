"""Compare explicit geometry, slot and state source fields against Git-linked JSON."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re

from source_readback import PATHS, SHA, path_variants, rows_from_json
from material_scope import vector
from source_readback import substantive


MODEL_KEYS=('model','leaf','model_ref','model_id','source_model','source_model_path','model_path',
            'leaf_path','template','parent_template','provider_path','geometry_provider_path',
            'selected_model','leaf_model','leaf_source_path','full_source_path','source_path','path','selected_leaf')
BLOCK_KEYS=('block','blockstate','blockstate_path','blockstate_source_path','state_source','source_blockstate_path','path','source_path')
PNG_KEYS=('texture','png','texture_id','source_png','texture_path','png_path','asset_path','source_texture','file')
DIRECTIONS={'down','up','north','south','east','west'}
SLOT_FIELDS=('face_texture','face_texture_ref','source_face_slot','texture_raw','raw_texture_slot','texture_slot','source_texture_slot','source_uv_slot')
OWN_FIELDS={
    'parent':('parent','parent_actual','source_parent','parent_model','parent_ref','leaf_parent_raw','raw_parent'),
    'elements':('own_elements','own_element_count','source_own_elements','leaf_own_elements','raw_elements','own_element_declarations'),
    'faces':('own_faces','own_face_count','source_faces','own_face_declarations'),
    'explicit':('own_explicit_uv','own_uv_explicit','source_explicit_uv'),
    'implicit':('own_implicit_uv','own_uv_implicit','source_implicit_uv'),
}
EFFECTIVE={
    'geometry_path':('geometry_path','effective_provider_path','geometry_provider_path','source_geometry_provider_path','provider_path','source_provider_path'),
    'geometry_sha':('geometry_sha','effective_provider_sha','geometry_provider_sha','source_geometry_provider_sha','provider_sha','source_provider_sha'),
    'elements':('effective_elements','applied_elements','effective_element_instances','applied_element_count'),
    'faces':('effective_faces','applied_faces','effective_face_declaration_refs','applied_face_count','applied_face_refs'),
}
CROP={
    'from':('from','source_from','element_from','original_from','raw_from','from_xyz'),
    'to':('to','source_to','element_to','original_to','raw_to','to_xyz'),
    'rotation':('rotation_json','rotation_source_json','source_rotation_json','element_rotation_json'),
}
STATE={
    'rule_total':('rule_positions','rules','rule_count','rule_entries','source_rule_count'),
    'alternatives':('rule_choice_rows','choice_rows','model_alternative_rows','apply_entries','apply_choice_count','original_choice_count','source_choice_count'),
}
COMMON_SHA=('source_sha','source_hash','sha','git_sha','git_blob_sha','git_blob_sha1','blob_sha','expected_git_blob_sha','expected_git_sha','observed_git_sha','actual_git_blob_sha','source_git_sha','source_git_blob_sha','source_git_blob_sha1','received_sha','computed_sha','current_sha','provided_git_blob_sha','user_git_blob_sha')
ROLE_SHA={'model':('model_sha','leaf_sha','leaf_git_blob_sha','model_git_blob_sha','model_git_sha','model_source_sha','model_git_sha1','leaf_source_sha','template_sha'),
          'blockstates':('blockstate_sha','blockstate_source_sha','blockstate_git_sha','blockstate_git_blob_sha','blockstate_git_blob_sha1','source_blockstate_sha'),
          'png':('png_sha','png_git_sha','original_PNG_git_sha','texture_sha','texture_git_sha','PNG_git_blob_SHA1','Git_blob_SHA1_PNG')}
EMPTY_CONVERSIONS={'none','null','no_parent',''}


def typed(actual, expected):
    if isinstance(expected,bool):
        if type(actual) is bool:
            return actual
        if str(actual).lower() in {'true','false','1','0'}:
            return str(actual).lower() in {'true','1'}
    if type(expected) is int and re.fullmatch(r'-?\d+',str(actual)):
        return int(actual)
    if isinstance(expected,(list,dict)):
        if isinstance(actual,str):
            try:
                return json.loads(actual)
            except ValueError:
                return actual
        return actual
    if expected is None and isinstance(actual,str) and actual.lower() in EMPTY_CONVERSIONS:
        return None
    if isinstance(expected,str) and expected.startswith('minecraft:') and isinstance(actual,str) and ':' not in actual:
        return 'minecraft:'+actual
    return actual


def short_name(p):
    return p.split('/assets/minecraft/',1)[-1].removesuffix('.json').removesuffix('.png')


def model_ref(value):
    if not isinstance(value,str):
        return ''
    return value.removeprefix('minecraft:').removesuffix('.json')


def compare(inventory,pending,known,io,bulk,out):
    public={p:sha for p,(sha,size) in known.items()
            if p.startswith('1.21.11/assets/minecraft/') and p.endswith(('.json','.png'))}
    by_digest=defaultdict(list)
    for p,h in public.items():
        by_digest[h].append(p)

    @lru_cache(maxsize=10000)
    def read_asset(path):
        raw=Path(path).read_bytes()
        assert bulk.blob(raw)==public[path]
        return substantive(path,raw)

    def resolve_path(name,role):
        if not isinstance(name,str) or not name:
            return set()
        n=short_name(name).removeprefix('minecraft:')
        candidates=set(path_variants(name,Path('.')))
        if no_namespace(n):
            if role=='model':
                candidates.add('1.21.11/assets/minecraft/models/'+n.removeprefix('models/')+'.json')
                if '/' not in n:
                    for kind in ('block','item'):
                        candidates.add(f'1.21.11/assets/minecraft/models/{kind}/{n}.json')
            elif role=='blockstates':
                candidates.add('1.21.11/assets/minecraft/blockstates/'+n.removeprefix('blockstates/')+'.json')
            else:
                candidates.add('1.21.11/assets/minecraft/textures/'+n.removeprefix('textures/')+'.png')
                if '/' not in n:
                    candidates.add('1.21.11/assets/minecraft/textures/block/'+n+'.png')
        return {p for p in candidates if p in public}

    @lru_cache(maxsize=7000)
    def inherited(path):
        trail=[]
        while path in public and path not in {p for p,_ in trail}:
            doc=read_asset(path)[2]
            if not isinstance(doc,dict):
                return trail,None,None
            trail.append((path,doc))
            parent=doc.get('parent')
            if not parent:
                break
            wanted=resolve_path(parent,'model')
            if len(wanted)!=1:
                break
            path,=wanted
        for path,doc in trail:
            if 'elements' in doc:
                return trail,path,doc['elements']
        return trail,None,None

    def no_namespace(n):
        return ':' not in n and not n.startswith(('http','file:'))

    output=[]
    summary=defaultdict(Counter)
    for p in sorted(pending):
        fmt=inventory[p]['format']
        if fmt not in {'TABLE','JSON'}:
            continue
        try:
            if fmt=='TABLE':
                h,rows=bulk.table(bulk.inflate(p,Path(p).read_bytes()),'\t' if bulk.file_format(p)=='.tsv' else ',')
                if not set(h)&set(COMMON_SHA+sum(ROLE_SHA.values(),())):
                    continue
                iterator=((i,dict(zip(h,r))) for i,r in enumerate(rows,2))
            else:
                iterator=rows_from_json(bulk.json_bytes(p))
        except (ValueError,UnicodeError,StopIteration):
            continue
        for loc,row in iterator:
            base={row[k].lower() for k in COMMON_SHA if isinstance(row.get(k),str) and SHA.fullmatch(row[k])}
            for role,kinds in (('model',MODEL_KEYS),('blockstates',BLOCK_KEYS),('png',PNG_KEYS)):
                digests=base|{row[k].lower() for k in ROLE_SHA[role] if isinstance(row.get(k),str) and SHA.fullmatch(row[k])}
                pinned={path for d in digests for path in by_digest.get(d,())}
                if not pinned:
                    continue
                possible={asset for k in kinds for asset in resolve_path(row.get(k),role)}
                hits=pinned&possible
                if len(hits)!=1:
                    continue
                asset,=hits
                aliases,pixels,body=read_asset(asset)
                values={}
                def add(fields,expected):
                    for k in fields:
                        if k in row and row[k] not in (None,''):
                            values[k]=[row[k],expected,typed(row[k],expected)==expected]
                if role=='model' and '/models/' in asset and isinstance(body,dict):
                    children=body.get('elements',[])
                    faces=[face for e in children for face in e.get('faces',{}).values()]
                    facts={'parent':body.get('parent'),'elements':len(children),'faces':len(faces),
                           'explicit':sum('uv' in f for f in faces),'implicit':sum('uv' not in f for f in faces)}
                    for fact,names in OWN_FIELDS.items():
                        add(names,facts[fact])
                    add(('source_textures_json','texture_slots_json','tex_json','textures_override','source_texture_slots_json'),body.get('textures',{}))
                    trail,provider,elements=inherited(asset)
                    if elements is not None:
                        resolved={'geometry_path':provider,'geometry_sha':public[provider],
                                  'elements':len(elements),'faces':sum(len(e.get('faces',{})) for e in elements)}
                        for fact,names in EFFECTIVE.items():
                            add(names,resolved[fact])
                        index=next((int(str(row[k])) for k in ('element_index','element','original_element_index') if str(row.get(k,'')).isdigit()),None)
                        direction=next((row[k] for k in ('direction','face_direction','face','side','local_face','source_face','face_side') if isinstance(row.get(k),str) and row[k] in DIRECTIONS),None)
                        if index is not None and 0<=index<len(elements):
                            el=elements[index]
                            for fact,names in CROP.items():
                                if fact in el:
                                    add(names,el[fact])
                            if direction and direction in el.get('faces',{}):
                                face=el['faces'][direction]
                                add(SLOT_FIELDS,face.get('texture'))
                                add(('cullface','source_cullface','cullface_original'),face.get('cullface'))
                                add(('source_face_rotation','face_rotation_original','source_uv_rotation'),face.get('rotation',0))
                                add(('source_explicit_uv','uv_declared','uv_key_explicit','explicit_uv','source_declares_explicit_uv'),'uv' in face)
                                if 'uv' in face:
                                    for k in ('explicit_uv_rect','original_uv','source_uv','uv_original','source_uv_coords_0_to_16'):
                                        if k in row and row[k] not in ('',None):
                                            values[k]=[row[k],face['uv'],vector(row[k])==vector(face['uv'])]
                if role=='blockstates' and '/blockstates/' in asset and isinstance(body,dict):
                    variant=body.get('variants',{})
                    multipart=body.get('multipart',[])
                    rules=list(variant.values())+[r['apply'] for r in multipart if 'apply' in r]
                    add(STATE['rule_total'],len(rules))
                    add(STATE['alternatives'],sum(len(r) if isinstance(r,list) else 1 for r in rules))
                    selector=next((row[k] for k in ('variant_key','state_key','rule_key','source_selector','variant') if isinstance(row.get(k),str) and row[k] in variant),None)
                    if selector is not None:
                        v=variant[selector]
                        arr=v if isinstance(v,list) else [v]
                        i=next((int(str(row[k])) for k in ('choice_index','alternative_index','option_index','array_index') if str(row.get(k,'')).isdigit()),0 if len(arr)==1 else None)
                        if i is not None and i<len(arr):
                            model=arr[i]
                            for k in ('model_ref','model','selected_model'):
                                if row.get(k):
                                    values[k]=[row[k],model['model'],model_ref(row[k])==model_ref(model['model'])]
                            add(('x','rotation_x','x_rot','x_rotation_deg'),model.get('x',0))
                            add(('y','rotation_y','y_rot','y_rotation_deg'),model.get('y',0))
                            add(('uvlock_explicit','uvlock_key_present'),'uvlock' in model)
                if role=='png' and asset.endswith('.png'):
                    for field,names in aliases.items():
                        add(names,pixels[field])
                    add(('pixels','full_rgba_pixels','source_pixels','rgba_pixels'),pixels['width']*pixels['height'])
                if not values:
                    continue
                good=[f for f,v in values.items() if v[2]]
                bad={f:v[:2] for f,v in values.items() if not v[2]}
                summary[p]['matched_fields']+=len(good)
                summary[p]['differing_fields']+=len(bad)
                summary[p]['rows']+=1
                output.append((p,loc,asset,public[asset],','.join(good),io.js(bad)))
    io.sliced(out,'typed_asset_readback','path locator asset git_blob matching_fields differing_fields',output)
    io.write(out/'typed_asset_summary.csv','path compared_locators agreeing_fields differing_fields',((p,c['rows'],c['matched_fields'],c['differing_fields']) for p,c in sorted(summary.items())))
    return {p for p,c in summary.items() if c['matched_fields']}, output
