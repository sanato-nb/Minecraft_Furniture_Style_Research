"""Compare separate run outputs by explicit subjects inside one recorded research cohort."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import re

from ledger_compare import documents, valid_cell

SUBJECT_GROUPS=(
    ('model_path','leaf_path','source_model','model_ref','model_id','model','leaf'),
    ('texture_id','texture','png','texture_name','source_texture_id'),
    ('blockstate_path','blockstate','state_source_path'),
    ('state_id','syntactic_state_id'),
    ('case_id','case','sample_id'),
    ('item_id',),
    ('source_path','path','asset_relative_path'),
)
ROLES=(
    ('element_index','element','original_element_index'),('direction','face','face_side','face_direction'),
    ('frame','frame_index'),('texture_slot','slot'),('rule_index','source_rule_index'),
    ('option_index','alternative_index','choice_index'),('variant','variant_key','state_key'),
    ('x','rotation_x','block_x_rotation'),('y','rotation_y','block_y_rotation'),('role',),('world_face',),
    ('orientation','axis'),('property','properties'),('scope','measurement_scope'),('channel',),
)
FIELD_ALIASES=(
    ('own_element_count','own_elements','leaf_own_elements','original_own_elements'),
    ('own_face_count','own_faces','original_own_faces'),
    ('effective_elements','effective_element_instances','applied_element_count'),
    ('effective_faces','effective_face_declaration_refs','applied_face_count'),
    ('model_sha','model_git_sha','model_git_blob_sha','model_git_sha1'),
    ('leaf_sha','leaf_git_blob_sha','leaf_source_sha'),
    ('provider_sha','geometry_provider_sha','source_geometry_provider_sha'),
    ('png_width','source_png_width','original_width','decoded_width','width'),
    ('png_height','source_png_height','original_height','decoded_height','height'),
    ('original_bytes','png_bytes','file_bytes'),
    ('opaque_pixels','opaque','alpha_255','opaque_255'),
    ('transparent_pixels','transparent','alpha_0','alpha_zero'),
    ('partial_alpha_pixels','partial_alpha','alpha_partial'),
    ('source_from','original_from','raw_from','element_from'),
    ('source_to','original_to','raw_to','element_to'),
    ('raw_parent','leaf_parent_raw','leaf_parent_ref_raw','raw_parent_ref'),
)


def columns(headers):
    result={h:i for i,h in enumerate(headers)}
    for group in SUBJECT_GROUPS+ROLES+FIELD_ALIASES:
        present=[name for name in group if name in result]
        if len(present)==1:
            name,=present
            result[group[0]]=result.pop(name)
    return result


def folder(p):
    path=Path(p)
    container=path.parent
    if container.name in {'source_snapshots','source_batches','source_verification','rollup','face_shards',
                          'binary_batches','parents','references'}:
        container=container.parent
    return container


def valid_subject(v):
    return isinstance(v,str) and bool(re.fullmatch(r'[A-Za-z0-9_+./:|#-]{2,190}',v)) and not v.isdecimal()


def pair(a,b):
    p,af,ah,ar,al,ac=a
    q,bf,bh,br,bl,bc=b
    if p==q:
        return None
    common=set(ac)&set(bc)
    subjects=[x[0] for x in SUBJECT_GROUPS if x[0] in common]
    if not subjects:
        return None
    qualifying=[x[0] for x in ROLES if x[0] in common]
    metrics=sorted(f for f in common-set(subjects)-set(qualifying) if valid_cell(f,'value'))
    if not metrics:
        return None
    keys=tuple(subjects+qualifying)
    afields=[ac[k] for k in keys]
    bfields=[bc[k] for k in keys]
    mine=defaultdict(list)
    other=defaultdict(list)
    for i,r in enumerate(ar):
        k=tuple(r[x] for x in afields)
        if all(valid_subject(x) for x in k[:len(subjects)]):
            mine[k].append(i)
    for j,r in enumerate(br):
        k=tuple(r[x] for x in bfields)
        if all(valid_subject(x) for x in k[:len(subjects)]):
            other[k].append(j)
    joints=[(ii[0],other[k][0]) for k,ii in mine.items() if len(ii)==1 and len(other.get(k,()))==1]
    if not joints:
        return None
    idx=[(ac[f],bc[f]) for f in metrics]
    overlap=[]
    for i,j in joints:
        equal=[f for f,(x,y) in zip(metrics,idx) if ar[i][x]==br[j][y] and ar[i][x] not in ('',None)]
        if equal:
            overlap.append((i,j,equal))
    if not overlap:
        return None
    equal_fields=sum(len(item[2]) for item in overlap)
    return (len(overlap),equal_fields,len(keys),q), keys, overlap


def run(inv,pending,io,bulk,out):
    groups=defaultdict(list)
    for p,fmt,h,rows,loc in documents(inv,io,bulk):
        # The exact same documented round has a narrower scope than the stage-wide first pass.
        groups[folder(p)].append((p,fmt,h,rows,loc,columns(h)))
    evidence=[]
    links=[]
    residue=[]
    for group,members in sorted(groups.items(),key=lambda x:str(x[0])):
        if len(members)<2:
            continue
        for a in members:
            p,fmt,h,rows,locators,fields=a
            if p not in pending:
                continue
            best=None
            for b in members:
                hit=pair(a,b)
                if hit is not None and (best is None or hit[0]>best[0][0]):
                    best=(hit,b)
            if best is None:
                continue
            (score,keys,overlap),b=best
            q,_,hh,bb,ll,target_cols=b
            links.append((p,q,'SAME_ROUND_ENTITY_FIELD_PROJECTION',len(overlap),1))
            compared={i:(j,f) for i,j,f in overlap}
            scope_fields=sorted(fields.keys()&target_cols.keys())
            source_indices={fields[f] for f in scope_fields}
            absent=[h[i] for i in range(len(h)) if i not in source_indices]
            for i,row in enumerate(rows):
                if i not in compared:
                    residue.append((p,locators[i],q,'','NO_MATCHED_CONTENT','*','[]'))
                    continue
                j,same=compared[i]
                difference=[h[fields[f]] for f in scope_fields if row[fields[f]]!=bb[j][target_cols[f]]]
                if absent or difference:
                    residue.append((p,locators[i],q,ll[j],'PARTIAL_ROW',io.js(absent),io.js(difference)))
                evidence.append((p,locators[i],q,ll[j],io.js({key:row[fields[key]] for key in keys}),io.js(same)))
    io.sliced(out,'local_projection_evidence','path locator target target_locator shared_subject matching_fields',evidence)
    io.sliced(out,'local_projection_residual','path locator target target_locator disposition absent_columns differing_columns',residue)
    return links
