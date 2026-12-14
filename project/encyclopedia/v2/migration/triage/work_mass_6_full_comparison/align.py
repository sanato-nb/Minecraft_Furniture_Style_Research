"""Compare existing data with recorded or tightly scoped equivalents."""
from collections import Counter, defaultdict, deque
from functools import lru_cache
from pathlib import Path
import re

import common as c
import ledger_compare as prior

ID_FIELDS=(
    'asset_id','resource_id','item_id','texture_id','case_id','sample_id','state_id',
    'model_path','leaf_path','model_id','model_ref','blockstate_path','blockstate','block_id',
    'source_path','source_model_path','png_path','path','texture','model','leaf','block',
    'source_key','model_key','provider_path','source_selector','field_name','field','metric',
    'texture_name','leaf_model','geometry_source_key','record_id','test_id','entry_id',
)
QUALIFIERS=prior.QUALIFIERS|{'game','edition','version','game_version','loader','source_pin',
                           'role','kind','variant_id','condition','property_key','asset_type',
                           'face_direction','direction','axis','pixel_box','uv_region',
                           'material','family','method','measurement_scope','evidence_scope'}

MATCH=set('EV')
FIELD_RE=re.compile(r'(source|original|relative|actual|expected|model|png|blockstate|provider|texture|leaf|asset).*(path|ref|file|json)|(^path$)',re.I)
PIN_RE=re.compile(r'sha|hash|blob',re.I)
HASH=re.compile(r'[a-f\d]{40}|[a-f\d]{64}',re.I)


def family(path):
    return prior.scope(path),prior.family(path,c.bulk)


def scope(path):
    return prior.scope(path)


def contextual(src,dst):
    return Path(src).parent==Path(dst).parent or family(src)==family(dst)


def names(header):
    return prior.mapping(header)


def literal(a,b):
    return type(a) is type(b) and a==b


def usable(field,value):
    return field not in ID_FIELDS and not prior.ADMIN.search(field) and value not in ('',None,'N/A','UNKNOWN')


def coarse_id(header):
    n=names(header)
    return tuple(k for k in ID_FIELDS if k in n)


def sha_set(row,positions):
    return {row[p].lower() for p in positions if isinstance(row[p],str) and HASH.fullmatch(row[p])}


def align(lhs,rhs,src,dst,documented=False):
    h,a=lhs[:2]
    j,b=rhs[:2]
    lm,rm=names(h),names(j)
    shared=tuple(k for k in lm if k in rm)
    if not a or not b or not shared:
        return None
    local=contextual(src,dst)
    by_literal=defaultdict(deque)
    li,ri=tuple(lm[k] for k in shared),tuple(rm[k] for k in shared)
    # Exact projected rows are an allowed fallback only in the same evidence family.
    for n,row in enumerate(b,2):
        by_literal[tuple(row[i] for i in ri)].append(n)
    common_ids=[t for t in ID_FIELDS if t in shared]
    if not common_ids and (not local or set(h)!=set(j)):
        return None
    qualifiers=tuple(k for k in shared if k in QUALIFIERS and k not in common_ids and k not in ('x','y'))
    # Use the complete shared identity tuple to distinguish sibling roles, releases, cases and applications.
    identities=tuple(common_ids)+qualifiers
    left_key=tuple(lm[k] for k in identities)
    right_key=tuple(rm[k] for k in identities)
    left_phi=tuple(lm[k] for k in shared if PIN_RE.search(k))
    right_phi=tuple(rm[k] for k in shared if PIN_RE.search(k))
    def key(row,indices):
        return tuple(row[i] for i in indices)
    left_ids=Counter(key(row,left_key) for row in a)
    right_ids=defaultdict(list)
    for n,row in enumerate(b,2):
        right_ids[key(row,right_key)].append(n)
    used=set()
    linked={}
    for n,row in enumerate(a,2):
        k=key(row,left_key)
        has_identifier=any(k[x] for x in range(len(common_ids)))
        same=key(row,li)
        exact=by_literal.get(same)
        if exact and (has_identifier or local and set(h)==set(j)):
            while exact and exact[0] in used:
                exact.popleft()
            if exact and (local or documented or (sha_set(row,left_phi)&sha_set(b[exact[0]-2],right_phi))):
                target=exact.popleft()
                linked[n]=target
                used.add(target)
                continue
        candidates=right_ids.get(k,())
        if has_identifier and len(candidates)==1 and left_ids[k]==1 and candidates[0] not in used:
            dst_row=b[candidates[0]-2]
            lsha,rsha=sha_set(row,left_phi),sha_set(dst_row,right_phi)
            if (lsha and rsha and not lsha&rsha) or (not local and not (lsha&rsha or documented)):
                continue
            target=candidates[0]
            linked[n]=target
            used.add(target)
    if not linked:
        return None
    substantive=sum(1 for n,t in linked.items() for k in shared if usable(k,a[n-2][lm[k]])
                    and literal(a[n-2][lm[k]],b[t-2][rm[k]]))
    qualified=bool(substantive)
    if not qualified:
        return None
    # A documented pointer may identify a projection with only some rows in scope.
    # A family-paired ledger can inventory all absent rows if it shares a real row key.
    shared_observations={k for k in shared if k not in ID_FIELDS and not prior.ADMIN.search(k)}
    coverage=len(linked)/len(a)
    same_family=family(src)==family(dst)
    full_basis=bool(common_ids and (same_family or documented)
                    and len(shared_observations)>=2 and (coverage==1 or same_family and coverage>=0.75))
    return linked, lm, rm, substantive, full_basis


def score_key(path,h,rows):
    lookup=names(h)
    keys=tuple(lookup[k] for k in coarse_id(h))
    if not keys or not rows:
        return set()
    return {(scope(path),h[idx],rows[n][idx]) for n in {x*(len(rows)-1)//12 for x in range(13)}
            for idx in keys if isinstance(rows[n][idx],str) and len(rows[n][idx])>3}
