"""Compare outstanding retained measurements and actual retained receipt excerpts."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import json
from pathlib import Path
import re

import inputs as i
from source_readback import rows_from_json, path_variants
from value_rules import typed

c=i.c
HEX=re.compile(r'[a-f0-9]{40}',re.I)
TECH=re.compile(r'element|provider|faces?|model|texture|rgba|alpha|geometry|pixel|uv|rule|model|state|parent|width|height|render|colormaps?|요소|모델|화소|텍스처|좌표|상속|면|회전',re.I)
ADMIN=re.compile(r'sha|blob|git|url|bytes|count_files|source_path|file_path|official_jar|^(?:path|kind|type|version|status|date|edition)$',re.I)
NAMES=('path','source_path','file','filename','repo_path','filepath','source_file','name','full_source_path','model_path','model','source_model','source_png_path','state_source_path')
FIRST=('first','first_row','first_record','first_data_row','first_csv_record','first_model','head_row')
LAST=('last','last_row','last_record','last_data_row','last_csv_record','last_model','tail_row')
MODEL_METRICS={
    'own_element_declarations':'own_elements','source_elements_declared':'own_elements',
    'own_face_declarations':'own_faces','source_faces_declared':'own_faces',
    'own_explicit_uv_face_declarations':'own_explicit_uv','own_implicit_uv_face_declarations':'own_implicit_uv',
    'own_elements_key_explicit':'key','own_rotated_element_declarations':'rotations',
    'own_zero_thickness_element_declarations':'flat','source_parent':'parent',
}
STATE_METRICS={
    'original_variant_rules':'variant_rules','variant_entries':'variant_rules',
    'original_multipart_keys':'multipart_rules','original_apply_entries':'model_choices',
    'source_model_choice_count':'model_choices','choice_records':'model_choices'
}


def fields_in(value):
    return {k for k,v in value.items() if TECH.search(k) and not ADMIN.search(k) and v not in ('',None)}


def records(data):
    stack=[('',data)]
    while stack:
        loc,v=stack.pop()
        if isinstance(v,dict):
            if any(isinstance(v.get(k),str) for k in NAMES):
                yield loc or '/',v
            for k,child in reversed(tuple(v.items())):
                if isinstance(child,(dict,list)) and k not in ('original_json','source_json','content','body'):
                    name=k.replace('~','~0').replace('/','~1')
                    stack.append((loc+'/'+name,child))
        elif isinstance(v,list):
            stack.extend((loc+'/'+str(j),item) for j,item in reversed(list(enumerate(v))) if isinstance(item,(dict,list)))


def run(inv,resolver):
    pending={p for p,r in inv.items() if r['content_scope'] not in {'FULL_SOURCE_FIELDS','PARTIAL_OR_TARGET_COMPARISON'}}
    links=defaultdict(Counter)
    evidence=[]
    known={r['git_blob_sha1']:[] for p,r in inv.items()}
    for p,r in inv.items():
        known[r['git_blob_sha1']].append(p)

    @lru_cache(maxsize=160)
    def research_payload(path):
        raw=Path(path).read_bytes()
        assert c.bulk.blob(raw)==inv[path]['git_blob_sha1']
        text=c.bulk.inflate(path,raw).decode('utf-8-sig')
        if inv[path]['format']=='TABLE':
            h,rows=c.bulk.table(text.encode(),'\t' if c.bulk.file_format(path)=='.tsv' else ',')
            return text,h,rows
        return text,(),[]

    def hit(path,loc,q,where,kind,fields):
        links[path,q][kind]+=len(fields)
        evidence.append((path,loc,q,where,kind,i.js(fields)))

    for p,meta in sorted(inv.items()):
        if meta['format']=='JSON':
            try:
                doc=c.bulk.json_bytes(p)
            except (ValueError,UnicodeError):
                continue
            iterator=records(doc)
        elif meta['format']=='TABLE' and p in pending:
            try:
                h,rows=c.bulk.table(c.bulk.inflate(p,Path(p).read_bytes()),'\t' if c.bulk.file_format(p)=='.tsv' else ',')
            except (ValueError,UnicodeError,csv.Error,StopIteration):
                continue
            if not set(h)&(MODEL_METRICS.keys()|STATE_METRICS.keys()):
                continue
            iterator=((str(j),dict(zip(h,row))) for j,row in enumerate(rows,2))
        else:
            continue
        for loc,r in iterator:
            digests={v.lower() for k,v in r.items() if isinstance(v,str) and HEX.fullmatch(v)
                     and re.search(r'(sha|blob|hash)',k,re.I)}
            if not digests:
                continue
            candidates={q for k in NAMES for q in path_variants(r.get(k),Path(p).parent)}
            targets={q for sha in digests for q in known.get(sha,()) if q in candidates and q!=p}
            if len(targets)==1 and (p in pending or targets&pending):
                q,=targets
                try:
                    text,h,rows=research_payload(q)
                except (ValueError,UnicodeError,csv.Error,StopIteration):
                    pass
                else:
                    exact={}
                    if rows:
                        for names,rowpos in ((FIRST,0),(LAST,len(rows)-1)):
                            actual=dict(zip(h,rows[rowpos]))
                            for k in names:
                                claim=r.get(k)
                                if isinstance(claim,dict) and fields_in(claim) and len(claim)>=3 and all(str(v)==actual.get(f) for f,v in claim.items()) and len(fields_in(claim))>=1:
                                    exact[k]=[rowpos+2,sorted(fields_in(claim))]
                    lines=text.splitlines()
                    verified_excerpts=[]
                    for k,part in (('body_prefix',lines[:15]),('body_suffix',lines[-15:]),('selected_supporting_lines',lines),('content_excerpt',lines)):
                        value=r.get(k)
                        if isinstance(value,str):
                            observations=value.splitlines()
                            # End fragments retained by older receipts can start or stop mid-field.
                            if k=='body_prefix':
                                observations=observations[:-1]
                            if k=='body_suffix':
                                observations=observations[1:]
                        elif isinstance(value,list):
                            observations=[v.get('text',v.get('line','')) if isinstance(v,dict) else v for v in value]
                        else:
                            continue
                        present=set(part)
                        candidates_text=[x.strip() for x in observations if isinstance(x,str) and len(x)>=36 and TECH.search(x)
                                         and not x.startswith(('#','path,','source_path,','schema,')) and re.search(r'[0-9]|minecraft:',x)]
                        source_lines={line.strip():j for j,line in enumerate(lines,1) if line in present}
                        matched=[source_lines[x] for x in candidates_text if x in source_lines]
                        if len(set(matched))>=2:
                            verified_excerpts.append((k,sorted(set(matched))))
                    if exact or verified_excerpts:
                        hit(p,loc,q,'original record or line','PINNED_RESEARCH_RECORD_CONTENT',{**exact,**dict(verified_excerpts)})
            if p not in pending or not (r.keys()&(MODEL_METRICS.keys()|STATE_METRICS.keys())):
                continue
            sources={q for q in candidates if q in resolver.pinned and q.endswith('.json')
                     and resolver.pinned[q][0] in digests and '/assets/' in q}
            if len(sources)!=1:
                continue
            q,=sources
            if '/models/' in q:
                body=resolver.json(q)
                own=resolver.own(q)
                elements=body.get('elements',[])
                known_values={**own,'key':'elements' in body,'rotations':sum('rotation' in e for e in elements),
                              'flat':sum(any(x==y for x,y in zip(e.get('from',()),e.get('to',()))) for e in elements)}
                aliases=MODEL_METRICS
            elif '/blockstates/' in q:
                known_values=resolver.states(q)
                aliases=STATE_METRICS
            else:
                continue
            matched={col:known_values[metric] for col,metric in aliases.items() if col in r
                     and known_values[metric] is not None and typed(r[col],known_values[metric])==known_values[metric]}
            if matched:
                hit(p,loc,q,'pinned asset JSON','PINNED_EXISTING_STATIC_MEASUREMENT',matched)

    c.pack(i.OUT/'new_file_readback_evidence.csv.gz','path record target target_locator method fields',evidence)
    c.write(i.OUT/'new_file_links.csv','path target matched_value_observations methods',
            ((p,q,sum(v.values()),i.js(v)) for (p,q),v in sorted(links.items())))
    checked={p for pair in links for p in pair if p in inv}
    return checked&pending


def empty_ledgers(resolver):
    a=Path('research/furniture_mods/phase_1-3/A')
    c1=Path('research/vanilla_models/phase_1-2-C/entry1')
    c5=Path('research/vanilla_models/phase_1-2-C/entry5')
    v52=Path('research/vanilla_models/v52')
    result=[]
    agree=json.loads((a/'A_INDEPENDENT_AUDIT.json').read_text())
    assert agree['errors']==0 and agree['A_completion']
    assert list(c.read(a/'A_UNRESOLVED.csv'))
    result.append((a/'A_INPUT_ISSUES.csv','EXPECTED_ZERO_INPUT_CHECK_ISSUES',a/'A_INDEPENDENT_AUDIT.json',
                   'Errors 0 and A completion true. A_UNRESOLVED.csv retains other open issues.'))
    assert '미해결 0행' in (c1/'C_ENTRY1_REPORT.md').read_text()
    result.append((c1/'UNRESOLVED.csv','EXPECTED_ZERO_UNRESOLVED_WITHIN_ENTRY1',c1/'C_ENTRY1_REPORT.md',
                   'Entry1 source scope explicitly records zero unresolved rows.'))
    unresolved=list(c.read(c5/'UNRESOLVED.csv'))
    verified={r['model'] for r in c.read(c5/'UNBOUND_TEMPLATE_EVIDENCE.csv')}
    assert len(unresolved)==590 and {r['model'] for r in unresolved}<=verified
    result.append((c5/'UNRESOLVED_NON_TEMPLATE.csv','EXPECTED_ZERO_NON_TEMPLATE_ONLY',c5/'UNRESOLVED.csv',
                   'All 590 unresolved rows name models in UNBOUND_TEMPLATE_EVIDENCE.csv. Template cases remain.'))
    prior=v52/'03_ORIGINAL_MODEL_JSON_BATCH_B_16.json'
    batch=json.loads(prior.read_text())['records']
    assert len(batch)==16
    for record in batch:
        asset=record['full_source_path']
        assert resolver.pinned[asset][0]==record['git_blob_sha']
        assert resolver.json(asset)==record['original_json']
        assert 'elements' not in record['original_json']
    for name in ('06_ORIGINAL_SOURCE_ELEMENTS_BATCH_B.csv','07_ORIGINAL_SOURCE_FACES_BATCH_B.csv'):
        result.append((v52/name,'EXPECTED_ZERO_OWN_DECLARATIONS_BATCH_B',prior,
                       'All 16 pinned Batch B leaves lack an elements key. This scope is own declarations; inherited applications remain in 05_EFFECTIVE_FACE_APPLICATIONS_394.csv.'))
    for path,_,_,_ in result:
        header,rows=i.document(str(path))
        assert header and not rows and len(header)>1
    c.write(i.OUT/'empty_ledger_verdicts.csv','path disposition evidence observation',result)
    return {str(x[0]) for x in result}
