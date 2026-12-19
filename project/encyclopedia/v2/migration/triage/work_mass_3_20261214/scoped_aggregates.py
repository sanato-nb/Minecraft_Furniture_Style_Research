"""Check explicit cohort counters against retained subject, status and measurement rows."""
from collections import Counter, defaultdict
from functools import lru_cache
import csv
import json
from pathlib import Path
import re

from source_readback import rows_from_json, SHA, path_variants

SUBJECTS={
    'models':('model_path','source_model','model_id','model_ref','leaf_path','selected_model','model','leaf'),
    'textures':('texture_id','png_path','texture_path','texture','png'),
    'states':('blockstate_path','blockstate_source_path','state_id','blockstate'),
    'assets':('source_path','full_source_path','asset_relative_path','path'),
}
LIMITED={
    'unique_model_count':'models','distinct_model_count':'models','unique_models':'models','unique_model_paths':'models','unique_model_refs':'models',
    'unique_leaf_models':'models','leaf_model_count':'models','unique_leaf_count':'models','selected_models':'models',
    'unique_texture_count':'textures','unique_textures':'textures','textures_unique':'textures','unique_png_count':'textures','unique_pngs':'textures',
    'unique_png_paths':'textures','distinct_png_paths':'textures','source_texture_count':'textures','fixed_source_png':'textures',
    'unique_blockstate_paths':'states','distinct_blockstates':'states','unique_states':'states','blockstate_count':'states',
    'unique_source_paths':'assets','distinct_source_paths':'assets','unique_original_paths':'assets',
}
FLAGS={
    'explicit_uv':('uv_declared','source_explicit_uv','explicit_uv','uv_key_explicit','source_uv_key_present','original_uv_declared'),
    'implicit_uv':('uv_declared','source_explicit_uv','explicit_uv','uv_key_explicit','source_uv_key_present','original_uv_declared'),
    'in_game':('ingame_verified','in_game_verified','actual_ingame_verified','ingame_static_verified','runtime_verified','actual_game_verified'),
    'sha_match':('sha_matched_v4','sha_match','source_sha_match','content_sha_matched','sha256_matches_v4','git_blob_sha_match'),
}
FLAG_NAMES={
    'explicit_uv_faces':'explicit_uv','faces_explicit_uv':'explicit_uv','source_explicit_uv_faces':'explicit_uv',
    'implicit_uv_faces':'implicit_uv','faces_implicit_uv':'implicit_uv','source_implicit_uv_faces':'implicit_uv',
    'ingame_static_render_verified_count':'in_game','ingame_verified_count':'in_game','ingame_static_verified_count':'in_game',
    'source_sha_matched_count':'sha_match','source_sha_matches':'sha_match','v4_sha_matched':'sha_match',
    'sha_match_count':'sha_match','sha_matches':'sha_match',
}
MEASURE_SUM={
    'opaque_pixels':('opaque_pixels','alpha_255','opaque_255','opaque'),
    'transparent_pixels':('transparent_pixels','alpha_zero','alpha_0','transparent'),
    'partial_alpha_pixels':('partial_alpha_pixels','alpha_partial','partial_alpha'),
    'rgba_pixels':('rgba_pixels','decoded_pixels','rgba_pixel_count','pixels_total'),
}
SUM_NAMES={
    'opaque_pixels_total':'opaque_pixels','total_opaque_pixels':'opaque_pixels',
    'total_transparent_pixels':'transparent_pixels','transparent_pixels_total':'transparent_pixels',
    'total_partial_alpha_pixels':'partial_alpha_pixels','partial_alpha_pixels_total':'partial_alpha_pixels',
    'total_rgba_pixels':'rgba_pixels','checked_rgba_pixels':'rgba_pixels','original_rgba_pixels_verified':'rgba_pixels',
    'total_pixels':'rgba_pixels','png_pixels_total':'rgba_pixels',
}
RECEIPT_PROOFS={
    'pass','all_pass','passed','verified','source_sha_valid','errors','failures','mismatches',
    'source_sha_match','official_jar_authenticated','ingame_verified','runtime_renderer_verified','ingame_static_render_verified',
}


def bool_value(value):
    if value in ('true','True','YES','yes','1'):
        return True
    if value in ('false','False','NO','no','0'):
        return False
    return None


def research_plural(values):
    return len(values)>0 and all(len(x)>1 and not x.isdecimal() for x in values)


def claims(doc):
    stack=[((),doc)]
    while stack:
        loc,item=stack.pop()
        if not isinstance(item,dict):
            continue
        for k,v in item.items():
            key=k.lower()
            full=(*loc,k)
            if isinstance(v,dict) and len(full)<4:
                stack.append((full,v))
            elif type(v) is int and v>0:
                if key in LIMITED:
                    yield '/'+ '/'.join(full),('distinct',LIMITED[key]),v
                if key in FLAG_NAMES:
                    yield '/'+ '/'.join(full),('flag',FLAG_NAMES[key]),v
                if key in SUM_NAMES:
                    yield '/'+ '/'.join(full),('sum',SUM_NAMES[key]),v


def pick_column(headers,options):
    return next((h for h in options if h in headers),None)


def count_table(headers,rows):
    h=tuple(headers)
    type_hints=set(headers)
    subjects={}
    stats={}
    for k,names in SUBJECTS.items():
        name=pick_column(h,names)
        if name is None:
            continue
        values={row[h.index(name)] for row in rows if row[h.index(name)]}
        if research_plural(values):
            subjects[k]=(name,values)
            if k!='assets' or any('/' in v for v in values):
                stats['distinct',k]=(len(values),name)
    for k,names in FLAGS.items():
        name=pick_column(h,names)
        if name is None:
            continue
        if k in {'explicit_uv','implicit_uv'} and not (type_hints&{'face','direction','face_side','element_index'}):
            continue
        values=[bool_value(row[h.index(name)]) for row in rows]
        if values and None not in values:
            stats['flag',k]=(sum(v==(k!='implicit_uv') for v in values),name)
    for k,names in MEASURE_SUM.items():
        name=pick_column(h,names)
        if name is None or 'textures' not in subjects or len(subjects['textures'][1])!=len(rows):
            continue
        if type_hints&{'frame','frame_index','pixel_box','element_index','face','source_uv','uv_region'}:
            continue
        values=[row[h.index(name)] for row in rows]
        if values and all(x.isdecimal() for x in values):
            stats['sum',k]=(sum(map(int,values)),name)
    return stats


def type_path(p):
    return ('model' if '/models/' in p else 'blockstate' if '/blockstates/' in p else
            'texture' if p.endswith('.png') and '/textures/' in p else '')


def compare(inv,pending,pinned,io,bulk,out):
    table_index=defaultdict(list)
    notes=[]
    compare_outputs=[]
    comparisons=[]
    already=set()
    for p,row in sorted(inv.items()):
        if row['format']!='TABLE':
            continue
        try:
            h,rows=bulk.table(bulk.inflate(p,Path(p).read_bytes()),'\t' if bulk.file_format(p)=='.tsv' else ',')
        except (ValueError,UnicodeError,csv.Error,StopIteration):
            continue
        result=count_table(h,rows)
        if result:
            table_index[Path(p).parent].append((p,result))

    @lru_cache(maxsize=128)
    def target_content(p):
        if inv[p]['format']=='JSON':
            return bulk.json_bytes(p)
        if inv[p]['format']=='TABLE':
            h,rows=bulk.table(bulk.inflate(p,Path(p).read_bytes()),'\t' if bulk.file_format(p)=='.tsv' else ',')
            return h,rows
        return None

    for p in sorted(inv):
        if inv[p]['format']!='JSON':
            continue
        try:
            data=bulk.json_bytes(p)
        except (ValueError,UnicodeError):
            continue
        pairs=defaultdict(list)
        for loc,k,value in claims(data):
            choices=[(q,table[k][1]) for q,table in table_index[Path(p).parent]
                     if k in table and table[k][0]==value]
            # Ambiguity is retained for the independent-scope queue.
            if len(choices)==1:
                q,column=choices[0]
                if {p,q}&pending:
                    pairs[q].append((loc,k,value,column))
        for q,items in sorted(pairs.items()):
            distinct_types={item[1] for item in items}
            if len(distinct_types)<2:
                continue
            comparisons.append((p,q,'SAME_ROUND_VALUE_BASED_AGGREGATES',len(items),1))
            notes.extend((p,loc,q,col,kind+':'+unit,value) for loc,(kind,unit),value,col in items)
            already.update((p,q))

        if p not in pending:
            continue
        for loc,obj in rows_from_json(data):
            candidates={q for k in ('path','file','filename','source_path','source_file','name')
                        for q in path_variants(obj.get(k),Path(p).parent) if q in inv and q!=p}
            digests={v.lower() for k,v in obj.items() if isinstance(v,str) and SHA.fullmatch(v) and re.search('sha|blob|hash',k,re.I)}
            discussed={q for q in candidates if inv[q]['git_blob_sha1'] in digests}
            if len(discussed)!=1:
                continue
            q,=discussed
            try:
                current=target_content(q)
            except (ValueError,UnicodeError,csv.Error,StopIteration):
                continue
            if bulk.blob(Path(q).read_bytes())!=inv[q]['git_blob_sha1']:
                continue
            checks=[]
            if isinstance(current,dict):
                for k in sorted(RECEIPT_PROOFS&current.keys()&obj.keys()):
                    val=obj[k]
                    if type(val) is type(current[k]) and (isinstance(val,(bool,int)) or isinstance(val,list) and not val):
                        if val==current[k]:
                            checks.append((k,val))
            elif inv[q]['format']=='TABLE' and current is not None:
                h,rows=current
                if not rows:
                    continue
                for names,actual in [(('first','first_row','first_record'),rows[0]),(('last','last_row','last_record'),rows[-1])]:
                    for k in names:
                        nominal=obj.get(k)
                        if isinstance(nominal,dict) and len(nominal)>=3 and all(str(nominal[x])==actual[h.index(x)] for x in nominal if x in h) and set(nominal)<=set(h):
                            checks.append((k,nominal))
                        elif isinstance(nominal,(tuple,list)) and len(nominal)==len(h) and len(h)>=3 and tuple(map(str,nominal))==actual:
                            checks.append((k,nominal))
                        elif isinstance(nominal,str) and ',' in nominal and len(h)>=3:
                            try:
                                parsed=next(csv.reader([nominal],strict=True))
                            except (csv.Error,StopIteration):
                                continue
                            if tuple(parsed)==actual:
                                checks.append((k,parsed))
            if checks:
                comparisons.append((p,q,'PINNED_RECEIPT_ACTUAL_VALUES',len(checks),1))
                compare_outputs.append((p,loc,q,io.js(checks)))
    io.write(out/'aggregate_readback.csv','path locator target source_column measurement_kind equal_value',notes)
    io.sliced(out,'receipt_readback','path locator target matched_values',compare_outputs)
    return sorted(set(comparisons))
