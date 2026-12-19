"""Match unused ledgers by source identity and retain unresolved residual locations."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import re

# A source digest by itself can identify shared bytes at distinct paths.
PROFILES = {
    'source_path': ('source_git_blob_sha','source_git_blob_sha1','git_blob_sha','git_blob_sha1','source_sha','sha256'),
    'full_source_path': ('git_blob_sha','git_blob_sha1','sha256'),
    'path': ('git_blob_sha','git_blob_sha1','sha','sha1','sha256'),
    'model_path': ('model_sha','git_blob_sha'),
    'model': ('model_sha',),
    'leaf_path': ('leaf_sha',),
    'leaf_full_source_path': ('leaf_git_blob_sha',),
    'provider_path': ('provider_sha',),
    'blockstate_path': ('blockstate_sha',),
    'blockstate_source_path': ('blockstate_source_sha',),
    'texture_id': ('sha256','v4_historical_sha256'),
    'png_path': ('png_sha','png_sha256','texture_sha'),
    'source_url': ('sha256',),
}
QUALIFIERS = (
    'edition','game_version','minecraft_version','release','mod','mod_id','mod_version',
    'provider_path','provider_sha','geometry_path','geometry_sha','state_id','source_rule_index',
    'rule_index','alternative_index','variant_key','face_index','element_index','original_element_index',
    'face_direction','direction','face','slot','texture_slot','frame','frame_index','sample_id','case_id',
    'measurement_method','evidence_type','model','model_path','leaf_path','item_id',
)
DIGEST = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})\Z')


def profile(headers, rows):
    """Use a unique digest-backed identity including shared row context."""
    for path, hashes in PROFILES.items():
        for sha in hashes:
            if path not in headers or sha not in headers:
                continue
            key = (path,sha,*(x for x in QUALIFIERS if x in headers and x not in (path,sha)))
            positions = [headers.index(k) for k in key]
            values = [tuple(row[i] for i in positions) for row in rows]
            if len(set(values)) != len(values) or any(not row[0] or not DIGEST.fullmatch(row[1]) for row in values):
                continue
            return key, values
    return (), []


def match(inventory, prior, out, io, bulk):
    excluded = {r['source_path'] for r in io.read(prior / 'reread_exclusions.csv')}
    previous = {r['path']:r['content_scope'] for r in inventory}
    targets = [r['path'] for r in inventory if r['format']=='TABLE' and r['path'] not in excluded]
    candidates = {p for p in targets if previous[p]=='STRUCTURE_OR_SIGNATURE_ONLY'}
    tables = {}
    inverted = defaultdict(lambda: defaultdict(set))
    keys = {}
    for path in targets:
        raw = bulk.inflate(path, Path(path).read_bytes())
        headers, rows = bulk.table(raw,'\t' if bulk.file_format(path)=='.tsv' else ',')
        if not rows:
            continue
        key, values = profile(headers, rows)
        if not key:
            continue
        tables[path] = headers, rows
        keys[path] = key, {value: n for n,value in enumerate(values)}
        for val in values:
            inverted[key][val].add(path)

    pairs, details, states, checked = [], [], {}, {}
    for path in sorted(candidates & tables.keys()):
        h,a = tables[path]
        key,mine = keys[path]
        hits = Counter(q for k in mine for q in inverted[key][k] if q != path)
        best = None
        for q, n in hits.most_common():
            hh,b = tables[q]
            shared = sorted(set(h)&set(hh)-set(key))
            if not shared:
                continue
            theirs = keys[q][1]
            positions = [(h.index(k),hh.index(k)) for k in shared]
            matches = [(i,theirs[k]) for k,i in mine.items() if k in theirs]
            same = sum(sum(a[i][x]==b[j][y] for x,y in positions) for i,j in matches)
            if not same:
                continue
            full = len(h)==len(key)+len(shared) and len(matches)==len(a) and same==len(a)*len(shared)
            score = (full, len(matches), same, len(shared), q)
            if best is None or score>best[0]:
                best = score,q,matches,shared
        checked[path] = (len(hits), len(a), io.js(key))
        if best is None:
            continue
        (full,matched,same,_,_),q,matches,shared = best
        hh,b = tables[q]
        compare = dict(matches)
        positions = {k:hh.index(k) for k in shared}
        residual_count = 0
        for i,row in enumerate(a):
            if i not in compare:
                details.append((path,i+2,q,'','NO_MATCHED_IDENTITY','*'))
                residual_count += len(h)
                continue
            j=compare[i]
            flags = defaultdict(list)
            for k,v in zip(h,row):
                if k in key:
                    continue
                if k not in positions:
                    flags['TARGET_COLUMN_ABSENT'].append(k)
                elif v!=b[j][positions[k]]:
                    flags['UNADJUDICATED_DIFFERENCE'].append(k)
            for state,fields in flags.items():
                residual_count += len(fields)
                details.append((path,i+2,q,j+2,state,io.js(fields)))
        label = 'FULL_SOURCE_FIELDS' if full else 'PARTIAL_OR_TARGET_COMPARISON'
        states[path] = label
        states.setdefault(q,'PARTIAL_OR_TARGET_COMPARISON')
        pairs.append((path,q,label,len(a),len(b),len(h),len(shared),matched,same,residual_count,io.js(key)))
    io.write(out / 'new_representative_links.csv','source_path target_path comparison source_rows target_rows source_fields compared_nonkey_fields matched_rows equal_nonkey_cells residual_fields key',pairs)
    io.write_zip(out / 'new_comparison_residual.csv.gz','source_path source_record target_path target_record state fields',details)
    io.write(out / 'cross_ledger_search.csv','path other_ledgers_sharing_key source_rows approved_key',((p,*row) for p,row in checked.items()))
    return states, len(candidates), len(checked), len(pairs), sum(row[9] for row in pairs)


def previous_residual(prior, out, io, bulk):
    cases = {r['source_path']:r for r in io.read(prior / 'independent_candidates.csv')}
    datasets = {}
    identities = {}
    for p in cases:
        h,rows=bulk.table(bulk.inflate(p,Path(p).read_bytes()),'\t' if bulk.file_format(p)=='.tsv' else ',')
        datasets[p] = h,rows
        identities[p] = profile(h,rows)
    counts = defaultdict(Counter)
    locations = defaultdict(set)
    occurrences = Counter()
    loc_rows = []
    history = []
    for r in io.read_zip(prior / 'residual.csv.gz'):
        p = r['source_path']
        h,rows = datasets[p]
        i = int(r['source_record'])-2
        row = dict(zip(h,rows[i]))
        names = h if r['source_fields']=='*' else json.loads(r['source_fields'])
        key,values=identities[p]
        classified=defaultdict(list)
        for field in names:
            if not row[field]:
                kind='EMPTY_SOURCE_CELL'
            elif re.search(r'(runtime|ingame|verified|verification|certif|evidence_grade|status)',field,re.I):
                kind='HISTORICAL_STATUS_CANDIDATE'
            elif re.search(r'(^|_)(sha[0-9]*|blob|source|provenance|revision|scope|entry|priority|evidence)(_|$)',field,re.I):
                kind='SOURCE_SCOPE_OR_EVIDENCE_CANDIDATE'
            elif r['state']=='NO_MATCHED_ROW':
                kind='SUBJECT_ALIGNMENT_UNCERTAIN'
            else:
                kind='VALUE_REQUIRES_SEMANTIC_REVIEW'
            if kind in {'HISTORICAL_STATUS_CANDIDATE','SOURCE_SCOPE_OR_EVIDENCE_CANDIDATE'}:
                history.append((p,i+2,field,kind))
            if key and row[field]:
                signature=(key,values[i],field,row[field])
                locations[signature].add(p)
                occurrences[signature]+=1
            counts[p][kind]+=1
            classified[kind].append(field)
        loc_rows.append((p,i+2,r['target_path'],r['target_record'],r['state'],io.js(classified)))
    total=sum(counts.values(),Counter())
    assert sum(total.values())==426716 and all(sum(counts[p].values())==int(r['residual_cells']) for p,r in cases.items())
    repeated = [(io.js(key),io.js(value),field,text,len(paths),occurrences[key,value,field,text],io.js(sorted(paths)))
                for (key,value,field,text),paths in locations.items() if len(paths)>1]
    repeated.sort()
    io.write_zip(out / 'mass1_residual_classification.csv.gz','source_path source_record target_path target_record prior_state field_groups',loc_rows)
    io.write_zip(out / 'residual_repeated_literals.csv.gz','identity_columns identity field value distinct_paths positions paths',repeated)
    io.write_zip(out / 'history_provenance_candidates.csv.gz','path source_record field category',history)
    io.write(out / 'independent_candidates.csv','path prior_representative residual_fields categories disposition',((p,r['representative'],r['residual_cells'],io.js(counts[p]),'PARTIALLY_ADJUDICATED_SEPARATELY' if 'PROVIDER_REUSE' in p or 'TEXTURE_150_SCOPE' in p else 'SEMANTIC_REVIEW_PENDING') for p,r in cases.items()))
    return {'counts':total, 'candidate_files':len(cases), 'repeated_literal_groups':len(repeated),
            'positions_in_repeated_literal_groups':sum(r[5] for r in repeated),
            'scope':'Repeated literals share a digest-backed subject and named column; semantic equivalence between releases is still conditional.'}
