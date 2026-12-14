"""Read outstanding 1-1 ledgers against their pinned source-only models and state rules."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import json
from pathlib import Path
import re

import inputs as i
from value_rules import FACE, typed

c=i.c
ROOT='1.21.11/assets/minecraft/'
MODEL_NAMES=('leaf_model_json','source_leaf_model_path','model_path','file_path','source_model_path',
             'leaf_path','mirror_model_json_path','model_template','template','leaf_example','model',
             'model_ref','selected_model','selected_leaf','source_model','leaf','model_id')
STATE_NAMES=('source_blockstate_path','blockstate_json_path','blockstate_path','state_source_path',
             'provided_path','source_path','blockstate','block','block_id','reference_block')
MODEL_SHA=('model_git_blob_sha','model_git_blob_sha1','leaf_git_blob_sha1','leaf_git_blob_sha',
           'model_blob_sha','model_blob_sha1','source_model_git_blob_sha','model_sha','leaf_sha',
           'template_sha','source_model_git_sha','R001_leaf_model_Git_blob_SHA1','template_git_blob_sha1',
           'leaf_git_sha1','model_source_sha','git_blob_sha','source_sha','git_blob_sha1')
STATE_SHA=('blockstate_git_sha1','source_blockstate_git_blob_sha','blockstate_git_blob_sha',
           'blockstate_git_blob_sha1','source_blockstate_sha','source_state_sha','blockstate_sha',
           'git_blob_sha','source_git_blob_sha','source_sha','git_blob_sha1')
ORDINAL=('array_index','choice_index','alternative_index','option_index','model_option_index')
DIRECTION=('model_local_face','source_local_face','local_face','model_local_face_direction','face_side',
           'face','direction','source_face','face_direction')
HEX=re.compile('[0-9a-f]{40}',re.I)


def raw_name(name,kind):
    if not isinstance(name,str) or not name:
        return set()
    base=name.removeprefix('minecraft:').removesuffix('.json')
    if ': ' in base or ' ' in base or ':' in base:
        return set()
    items={name, '1.21.11/'+name}
    if kind=='models':
        items.add(ROOT+'models/'+base.removeprefix('models/')+'.json')
        if '/' not in base:
            items.add(ROOT+'models/block/'+base+'.json')
            items.add(ROOT+'models/item/'+base+'.json')
    else:
        items.add(ROOT+'blockstates/'+base.removeprefix('blockstates/')+'.json')
    return {p for p in items if p.startswith(ROOT+kind+'/')}


def normalize_ref(value):
    return value.removeprefix('minecraft:').removesuffix('.json') if isinstance(value,str) else value


def original_array(value):
    if isinstance(value,list):
        return value
    if not isinstance(value,str):
        return None
    if value.startswith('['):
        try:
            decoded=json.loads(value)
        except ValueError:
            return None
        return decoded if isinstance(decoded,list) else None
    if re.fullmatch(r'-?[0-9.]+(?:[;|,]-?[0-9.]+){2,3}',value):
        try:
            return [float(x) for x in re.split(r'[;|,]',value)]
        except ValueError:
            return None
    return None


def run(inv,resolver,pending):
    evidence=[]
    summary=defaultdict(Counter)
    inventory=resolver.pinned

    def choose(record,names,digest_fields,kind):
        proven={record[k].lower() for k in digest_fields if isinstance(record.get(k),str) and HEX.fullmatch(record[k])}
        paths={p for k in names for p in raw_name(record.get(k),kind) if p in inventory and inventory[p][0] in proven}
        return next(iter(paths)) if len(paths)==1 else None

    @lru_cache(maxsize=3600)
    def geometry(asset):
        provider=resolver.provider(asset)
        if provider is None:
            return None,[]
        return provider,resolver.json(provider)['elements']

    def texture_literal(asset,slot):
        chain=[]
        p=asset
        for _ in range(80):
            doc=resolver.json(p)
            chain.append(doc.get('textures',{}))
            parent=doc.get('parent')
            candidates=raw_name(parent,'models')&inventory.keys()
            if len(candidates)!=1:
                break
            p,=candidates
        values={}
        for scope in reversed(chain):
            values.update(scope)
        visited=set()
        while isinstance(slot,str) and slot.startswith('#') and slot not in visited:
            visited.add(slot)
            slot=values.get(slot[1:])
        return slot if isinstance(slot,str) and not slot.startswith('#') else None

    def claim(row,results,names,value):
        if value is None:
            return
        for k in names:
            if k in row and row[k]!='':
                original=row[k]
                if isinstance(value,list):
                    converted=original_array(original)
                elif isinstance(value,str) and ('minecraft:' in value or value.startswith('block/')):
                    converted=normalize_ref(original)
                    value=normalize_ref(value)
                else:
                    converted=typed(original,value)
                results[k]=(original,value,converted==value)

    for path in sorted(pending):
        if not path.startswith('research/vanilla_textures/by_stage/') or inv[path]['format']!='TABLE':
            continue
        try:
            h,body=c.bulk.table(c.bulk.inflate(path,Path(path).read_bytes()))
        except (ValueError,UnicodeError,csv.Error,StopIteration):
            continue
        if not set(h)&set(MODEL_SHA+STATE_SHA):
            continue
        for k,values in enumerate(body,2):
            row=dict(zip(h,values))
            model=choose(row,MODEL_NAMES,MODEL_SHA,'models')
            state=choose(row,STATE_NAMES,STATE_SHA,'blockstates')
            for asset in (model,state):
                if asset is None:
                    continue
                matches={}
                tree=resolver.json(asset)
                if asset==model:
                    claim(row,matches,('parent','model_parent','leaf_parent','source_parent','parent_model'),tree.get('parent'))
                    provider,elements=geometry(asset)
                    if provider:
                        inds={int(row[x]) for x in ('element','element_index','original_element_index') if str(row.get(x,'')).isdigit()}
                        if not inds and len(elements)==1:
                            inds={0}
                        dirs={row[x] for x in DIRECTION if row.get(x) in FACE}
                        if len(inds)==1 and len(dirs)==1:
                            index,=inds
                            direction,=dirs
                            if 0<=index<len(elements):
                                element=elements[index]
                                face=element.get('faces',{}).get(direction)
                                if face:
                                    claim(row,matches,('texture_slot','slot','raw_texture_slot','source_slot','texture_ref'),face.get('texture'))
                                    claim(row,matches,('source_cullface','cullface'),face.get('cullface'))
                                    claim(row,matches,('uv_original','explicit_face_uv','original_uv'),face.get('uv'))
                                    claim(row,matches,('UV_rotation','local_face_uv_rotation_degrees','model_local_face_rotation'),face.get('rotation',0))
                                    claim(row,matches,('source_uv_explicit','uv_key_present'),'uv' in face)
                                    resolved=texture_literal(asset,face.get('texture'))
                                    claim(row,matches,('resolved_texture','resolved_texture_path','resolved_sprite'),resolved)
                else:
                    variants=tree.get('variants',{})
                    keys={row[x] for x in ('property','variant_key','state_key','blockstate_variant','variant','variant_property','rule_key') if x in row and row[x] in variants}
                    if len(keys)==1:
                        selector,=keys
                        node=variants[selector]
                        alternatives=node if isinstance(node,list) else [node]
                        positions={int(row[k]) for k in ORDINAL if str(row.get(k,'')).isdigit()}
                        if not positions and len(alternatives)==1:
                            positions={0}
                        if len(positions)==1:
                            ordinal,=positions
                            if 0<=ordinal<len(alternatives):
                                choice=alternatives[ordinal]
                                claim(row,matches,('selected_model','source_model','model_ref','model'),choice.get('model'))
                                claim(row,matches,('x_rotation_deg','blockstate_rotation_x','blockstate_x_deg','rotation_x'),choice.get('x',0))
                                claim(row,matches,('y_rotation_deg','blockstate_rotation_y','blockstate_y_deg','rotation_y'),choice.get('y',0))
                                claim(row,matches,('explicit_uvlock_key_present','uvlock_key_present','uvlock_json_key_present'),'uvlock' in choice)
                                if 'uvlock' in choice:
                                    claim(row,matches,('uvlock','uvlock_json'),choice['uvlock'])
                equal={f:m[:2] for f,m in matches.items() if m[2]}
                different={f:m[:2] for f,m in matches.items() if not m[2]}
                if equal or different:
                    evidence.append((path,k,asset,inventory[asset][0],i.js(equal),i.js(different)))
                    summary[path]['matched_values']+=len(equal)
                    summary[path]['candidate_differences']+=len(different)
    c.pack(i.OUT/'material_model_readback.csv.gz','path source_record original_asset original_blob matching_fields differences',evidence)
    c.write(i.OUT/'material_model_readback_summary.csv','path matching_values potential_differences',
            ((p,s['matched_values'],s['candidate_differences']) for p,s in sorted(summary.items())))
    return {p for p,s in summary.items() if s['matched_values']},dict(sum(summary.values(),Counter()))
