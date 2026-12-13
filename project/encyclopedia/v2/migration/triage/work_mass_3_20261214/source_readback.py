"""Read back research observations against their existing pinned public assets."""
from collections import Counter, defaultdict
from functools import lru_cache
from io import BytesIO
import csv
import hashlib
import json
from pathlib import Path
import re

from PIL import Image
from functools import cache

PATHS = (
    'path','source_path','full_source_path','original_path','original_source_path','model_path',
    'leaf_path','leaf_full_source_path','blockstate_path','blockstate_source_path','png_path',
    'texture_path','asset_path','asset_relative_path','provider_path','geometry_source_path',
    'repo_path','repo_png_path','source_png_path','user_extraction_path','user_extract_png_path',
    'user_attested_extract_repo_path','user_supplied_asset_path','original_png_path',
    'mirror_model_json_path','source_model_path','blockstate_json_path','pinned_path',
    'file','filename','source_file','source_url','png','source','model_file',
)
RAW = ('json_text','raw_json_text','source_json','raw_json','raw_text','original_json_text','original_json',
       'original_JSON','JSON_data','original','content','source','body','body_base64')
SHA = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}',re.I)
IGNORED_DIGEST = re.compile(r'(rgba|palette|pixel|first_frame|atlas|parent|provider|blockstate|template|commit|tree|revision|frame|ledger_blob)',re.I)

# Explicit synonyms whose meanings agree with the renderer-independent source fields.
MODEL = {
    'parent': ('parent','parent_raw','raw_parent','leaf_parent_raw','leaf_parent_ref_raw','declared_parent',
               'parent_actual','actual_parent','parent_ref','parent_template','raw_parent_ref'),
    'own_elements': ('own_elements','own_element_count','own_elements_count','leaf_own_elements',
                     'leaf_own_element_declarations','own_elem_count'),
    'own_faces': ('own_faces','own_face_count','own_faces_count','own_face_declarations'),
    'own_explicit_uv': ('own_explicit_uv','own_uv_explicit'),
    'own_implicit_uv': ('own_implicit_uv','own_uv_implicit'),
}
STATE = {
    'variant_rules':('variant_rules','variant_rule_count','original_variant_key_count','variants_rules'),
    'multipart_rules':('multipart_rules','multipart_rule_count','original_multipart_rules','multipart_entries'),
    'source_choices':('original_choice_count','source_choice_count','original_model_choice_records','original_apply_count'),
}
PNG = {
    'width':('width','png_width','original_width','decoded_width','source_width','PNG_IHDR_width','image_width'),
    'height':('height','png_height','original_height','decoded_height','source_height','PNG_IHDR_height','image_height'),
    'rgba_sha256':('rgba_sha256','rgba8_sha256','RGBA_sha256','source_rgba_sha256'),
    'opaque':('opaque','opaque_pixels','opaque_255','alpha255','source_alpha255_pixels','fully_opaque_pixels'),
    'transparent':('transparent','transparent_pixels','alpha_zero','alpha_0','alpha_zero_pixels','source_alpha0_pixels'),
    'partial_alpha':('partial_alpha','partial_alpha_pixels','alpha_partial','source_partial_alpha_pixels'),
    'unique_rgba':('unique_rgba','unique_RGBA','unique_rgba_colors','source_unique_RGBA_colors'),
    'bit_depth':('bit_depth','png_bit_depth','PNG_IHDR_palette_bit_depth','source_bit_depth'),
    'color_type':('color_type','png_color_type','source_color_type'),
    'interlace':('interlace','interlace_method'),
}
META = {
    'asset_bytes':('bytes','file_bytes','source_bytes','source_tree_bytes','png_bytes','original_bytes','byte_length'),
}
MODEL_BARE = {'own_elements','own_faces','parent'}


def path_variants(value, directory):
    if not isinstance(value,str) or len(value)>900:
        return []
    value=value.replace('\\','/').strip()
    value=value.split('?',1)[0]
    choices=[value]
    if value.startswith('http') and '/1.21.11/' in value:
        choices.append('1.21.11/'+value.split('/1.21.11/',1)[1])
    if value.startswith('assets/'):
        choices.append('1.21.11/'+value)
    if value.startswith(('models/','textures/','blockstates/','items/','shaders/','atlases/')):
        choices.append('1.21.11/assets/minecraft/'+value)
    if value and '/' not in value and '.' in value:
        choices.append(str(directory/value))
    return choices


def rows_from_json(data):
    """Walk records whose object carries a path, stopping at captured source bodies."""
    stack=[('', data)]
    while stack:
        loc,value=stack.pop()
        if isinstance(value,dict):
            if any(isinstance(value.get(k),str) for k in PATHS):
                yield loc or '/',value
            for key,child in reversed(tuple(value.items())):
                if key not in RAW and key not in {'analysis','checks'} and isinstance(child,(list,dict)):
                    key=key.replace('~','~0').replace('/','~1')
                    stack.append((loc+'/'+key,child))
        elif isinstance(value,list):
            stack.extend((loc+'/'+str(i),row) for i,row in reversed(list(enumerate(value)))
                         if isinstance(row,(list,dict)))


def extract_observation(row):
    current=dict(row)
    if isinstance(row.get('analysis'),dict):
        current.update({k:v for k,v in row['analysis'].items() if k not in current})
    return current


def substantive(asset, raw):
    if asset.endswith('.png') and raw.startswith(b'\x89PNG\r\n\x1a\n'):
        with Image.open(BytesIO(raw)) as image:
            rgba=image.convert('RGBA')
            alpha=rgba.getchannel('A').histogram()
            return PNG,{'width':image.width,'height':image.height,'rgba_sha256':hashlib.sha256(rgba.tobytes()).hexdigest(),
                        'opaque':alpha[255],'transparent':alpha[0],'partial_alpha':sum(alpha[1:255]),
                        'unique_rgba':len(set(rgba.get_flattened_data() if hasattr(rgba,'get_flattened_data') else rgba.getdata())),'bit_depth':raw[24],'color_type':raw[25],'interlace':raw[28]},None
    if asset.endswith(('.json','.mcmeta')):
        data=json.loads(raw)
        if not isinstance(data,dict):
            return {},{},data
        if '/models/' in asset:
            elements=data.get('elements',[])
            faces=[f for e in elements for f in e.get('faces',{}).values()]
            return MODEL,{'parent':data.get('parent'),'own_elements':len(elements),'own_faces':len(faces),
                          'own_explicit_uv':sum('uv' in f for f in faces),'own_implicit_uv':sum('uv' not in f for f in faces)},data
        if '/blockstates/' in asset:
            variants=data.get('variants',{})
            multipart=data.get('multipart',[])
            rules=list(variants.values())+[r['apply'] for r in multipart if 'apply' in r]
            return STATE,{'variant_rules':len(variants),'multipart_rules':len(multipart),
                          'source_choices':sum(len(r) if isinstance(r,list) else 1 for r in rules)},data
        return {},{},data
    return {},{},None


def comparable(value, expected):
    if type(expected) is int:
        if type(value) is int:
            return value
        if isinstance(value,str) and re.fullmatch(r'-?[0-9]+',value):
            return int(value)
    elif isinstance(expected,str) and isinstance(value,str) and value.strip():
        if expected.startswith('minecraft:') and ':' not in value and '/' in value:
            return 'minecraft:'+value
        return value
    return None


def run(inventory, pending, pinned, io, bulk, out):
    stats=defaultdict(Counter)
    known={**{k:(v['git_blob_sha1'],int(v['bytes'])) for k,v in inventory.items()},**pinned}
    evidence=[]
    digest_by_path=defaultdict(set)

    @lru_cache(maxsize=8192)
    def source(asset):
        data=Path(asset).read_bytes()
        sha=bulk.blob(data)
        assert (sha,len(data))==known[asset], asset
        alternatives={sha,hashlib.sha256(data).hexdigest()}
        try:
            aliases,fields,body=substantive(asset,data)
        except (ValueError,TypeError,IndexError,OSError) as err:
            stats[asset]['source_parse_error']+=1
            aliases,fields,body={}, {},None
        return alternatives,aliases,fields,body

    for path in sorted(pending):
        meta=inventory[path]
        if meta['format'] not in {'JSON','TABLE'}:
            continue
        directory=Path(path).parent
        try:
            data=bulk.inflate(path,Path(path).read_bytes())
            if meta['format']=='JSON':
                doc=bulk.json_bytes(path)
                entries=rows_from_json(doc)
            else:
                h,table=bulk.table(data,'\t' if bulk.file_format(path)=='.tsv' else ',')
                entries=((str(i),dict(zip(h,r))) for i,r in enumerate(table,2))
        except (ValueError,UnicodeError,csv.Error,StopIteration):
            continue
        for loc,row in entries:
            digest_keys={k:v.lower() for k,v in row.items() if isinstance(v,str) and SHA.fullmatch(v)
                         and re.search(r'sha|hash|blob',k,re.I) and not IGNORED_DIGEST.search(k)}
            # A role-specific digest remains valid only alongside its matching path role.
            if not digest_keys and not any(isinstance(row.get(k),str) and SHA.fullmatch(row[k]) for k in ('blockstate_sha','blockstate_git_blob_sha','provider_sha')):
                continue
            candidates={}
            for key in PATHS:
                for asset in path_variants(row.get(key),directory):
                    if asset in known and asset!=path:
                        candidates.setdefault(asset,key)
            if not candidates:
                continue
            observation=extract_observation(row)
            for asset,key in candidates.items():
                known_sha=known[asset][0]
                specific={'blockstate_path':('blockstate_sha','blockstate_git_blob_sha','blockstate_source_sha'),
                          'blockstate_source_path':('blockstate_source_sha',),'blockstate_json_path':('blockstate_git_blob_sha',),
                          'provider_path':('provider_sha',),'geometry_source_path':('geometry_source_sha','geometry_sha')}
                digests=set(digest_keys.values())|{row[k].lower() for k in specific.get(key,()) if isinstance(row.get(k),str) and SHA.fullmatch(row[k])}
                if known_sha not in digests and not any(len(v)==64 for v in digests):
                    continue
                actual,aliases,fields,body=source(asset)
                anchor=sorted(actual&digests)
                if not anchor:
                    continue
                digest_by_path[path].add(asset)
                verdicts={}
                for metric,names in aliases.items():
                    expected=fields[metric]
                    for field in names:
                        observed=comparable(observation.get(field),expected)
                        if observed is not None:
                            verdicts[field]=[observed,expected]
                if body is not None:
                    for field in RAW:
                        value=row.get(field)
                        if isinstance(value,str) and value.lstrip().startswith(('{','[')):
                            try:
                                value=json.loads(value)
                            except ValueError:
                                continue
                        if isinstance(value,(dict,list)):
                            verdicts[field]=['PARSED_BODY_EQUAL' if io.js(value)==io.js(body) else 'PARSED_BODY_DIFFERS','PARSED_BODY_EQUAL']
                if asset in inventory and inventory[asset]['format']=='TABLE':
                    for field in ('data_rows','record_count'):
                        if field in row and type(row[field]) is int:
                            raw=bulk.inflate(asset,Path(asset).read_bytes())
                            cols,rows=bulk.table(raw,'\t' if bulk.file_format(asset)=='.tsv' else ',')
                            verdicts[field]=[row[field],len(rows)]
                if not verdicts:
                    continue
                matches=[f for f,(a,b) in verdicts.items() if type(a) is type(b) and a==b]
                substantive_matches=set(matches)-{'data_rows','record_count'}
                if substantive_matches:
                    stats[path]['matched_fields']+=len(substantive_matches)
                stats[path]['structural_matches']+=len(matches)-len(substantive_matches)
                stats[path]['compared_rows']+=1
                stats[path]['different_fields']+=len(verdicts)-len(matches)
                evidence.append((path,loc,asset,anchor[0],','.join(matches),io.js({k:v for k,v in verdicts.items() if k not in matches})))
    io.sliced(out,'source_comparison','path locator target asset_digest matching_fields differing_observations',evidence,limit=10000)
    io.write(out/'source_comparison_summary.csv','path agreeing_fields differing_fields compared_locators path_digest_anchors structural_matches',
             ((p,stats[p]['matched_fields'],stats[p]['different_fields'],stats[p]['compared_rows'],len(digest_by_path[p]),stats[p]['structural_matches'])
              for p in sorted(digest_by_path)))
    return stats,digest_by_path,evidence
