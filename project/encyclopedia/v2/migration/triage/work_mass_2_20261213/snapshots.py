"""Compare captured source JSON bodies to other carriers and typed 06B records."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

SHA = re.compile('[0-9a-f]{40}')
RAW_KEYS = ('json_text','raw_json_text','source_json','raw_text','original_json_text')
SHA_KEYS = ('git_blob_sha','sha','expected_git_sha','git_sha','git_blob_sha1','source_sha')


def records(data):
    if isinstance(data,list):
        yield from enumerate(data,1)
    elif isinstance(data,dict):
        for name in ('sources','records','models','blockstates','files','assets'):
            rows=data.get(name)
            if isinstance(rows,list):
                yield from ((f'{name}/{i}',row) for i,row in enumerate(rows))


def source_choices(body):
    rules = list(body.get('variants',{}).values())
    rules.extend(part['apply'] for part in body.get('multipart',[]) if 'apply' in part)
    return [option for rule in rules for option in (rule if isinstance(rule,list) else [rule])
            if isinstance(option,dict) and isinstance(option.get('model'),str)]


def asset_model(ref):
    ns,name=ref.split(':',1) if ':' in ref else ('minecraft',ref)
    return f'1.21.11/assets/{ns}/models/{name}.json'


def compare(db, inventory, excluded, out, io, bulk):
    canonical = {}
    model_data = {}
    applications = defaultdict(set)
    for item,kind,payload in db.execute("select item_id,kind,payload from mc_item where kind in ('model','asset','application')"):
        data=json.loads(payload)
        if kind=='application':
            a=data['D']
            if not {'blockstate_path','blockstate_sha','model_path'} <= a.keys():
                continue
            applications[a['blockstate_path'],a['blockstate_sha']].add(a['model_path'])
        else:
            info=data['inventory']
            key=info['path'],info['sha']
            canonical[key]=item
            if kind=='model':
                model_data[key]=data.get('geometry',{})
    carriers=defaultdict(dict)
    rows=[]
    by_file=defaultdict(Counter)
    for file in inventory:
        path=file['path']
        if file['format']!='JSON' or file['stage']!='1-2' or path in excluded or '/phase_1-2-' not in path:
            continue
        doc=bulk.json_bytes(path)
        for location,r in records(doc):
            if not isinstance(r,dict):
                continue
            p=r.get('path',r.get('source_path',r.get('model_path')))
            sha=next((r[k] for k in SHA_KEYS if isinstance(r.get(k),str) and SHA.fullmatch(r[k])),None)
            if not isinstance(p,str) or '/assets/' not in p or not sha:
                continue
            text=next((r[k] for k in RAW_KEYS if isinstance(r.get(k),str)),None)
            body=r.get('content')
            raw_verified=False
            if text is not None:
                try:
                    body=json.loads(text)
                except json.JSONDecodeError:
                    continue
                raw_verified=bulk.blob(text.encode('utf-8'))==sha
                if not raw_verified:
                    by_file[path]['EMBEDDED_TEXT_SHA_DIFFERS']+=1
                    rows.append((path,location,p,sha,'EMBEDDED_TEXT_SHA_DIFFERS','',''))
                    continue
            elif r.get('git_sha_computed')!=sha or r.get('connector_git_sha')!=sha:
                continue
            if not isinstance(body,dict) or not (('/models/' in p) or '/blockstates/' in p):
                continue
            serialized=io.js(body)
            carriers[p,sha].setdefault(path,[]).append((location,serialized,raw_verified))
            item=canonical.get((p,sha),'')
            if not item:
                continue
            model=model_data.get((p,sha),{})
            if model and 'leaf_own_element_declarations' in model:
                expected={'own_element_count':len(body.get('elements',[])), 'parent':body.get('parent') or None}
                target={'own_element_count':model['leaf_own_element_declarations'], 'parent':model.get('leaf_parent_ref_raw') or None}
                # Compare exactly the source's own declarations. Effective inherited counts have separate semantics.
                state='06B_MODEL_OWN_DECLARATIONS_MATCH' if expected==target else '06B_MODEL_OWN_DECLARATIONS_DIFFER'
                rows.append((path,location,p,sha,state,item,io.js([expected,target])))
                by_file[path][state]+=1
            if '/blockstates/' in p and (p,sha) in applications:
                raw_refs={asset_model(o['model']) for o in source_choices(body)}
                db_refs=applications[p,sha]
                shared=raw_refs&db_refs
                state='06B_STATE_MODEL_REFERENCE_SET_EQUAL' if raw_refs==db_refs else '06B_STATE_MODEL_REFERENCE_SET_OVERLAPS' if shared else '06B_STATE_MODEL_REFERENCE_SET_DISJOINT'
                rows.append((path,location,p,sha,state,item,io.js([len(raw_refs),len(db_refs),len(shared),sorted(raw_refs-db_refs),sorted(db_refs-raw_refs)])))
                by_file[path][state]+=1
    snapshot_links = []
    for (asset,sha),files in sorted(carriers.items()):
        if len(files)<2:
            continue
        values={value for occurrences in files.values() for _,value,_ in occurrences}
        has_raw=any(verified for occurrences in files.values() for _,_,verified in occurrences)
        verdict=(
            'CAPTURED_BODIES_MATCH_WITH_HASHED_TEXT_ANCHOR' if len(values)==1 and has_raw else
            'CAPTURED_PARSED_VALUES_MATCH' if len(values)==1 else 'CAPTURED_BODIES_DIFFER'
        )
        for path,locations in sorted(files.items()):
            by_file[path][verdict]+=1
            snapshot_links.append((path,asset,sha,verdict,io.js([r[0] for r in locations]),io.js(sorted(files.keys()-{path}))))
    io.write_zip(out/'snapshot_canonical_readback.csv.gz','path locator asset_path asset_blob verdict canonical_item detail',rows)
    io.write_zip(out/'snapshot_representative_links.csv.gz','path asset_path asset_blob verdict locators other_paths',snapshot_links)
    io.write(out/'snapshot_file_summary.csv','path verdict count',((p,k,n) for p,c in sorted(by_file.items()) for k,n in sorted(c.items())))
    states={path:'PARTIAL_OR_TARGET_COMPARISON' for path, results in by_file.items()
            if any(k!='EMBEDDED_TEXT_SHA_DIFFERS' for k in results)}
    return states, {'result_files':len(by_file),'comparison_files':len(states),'rows_by_state':sum(by_file.values(),Counter())}
