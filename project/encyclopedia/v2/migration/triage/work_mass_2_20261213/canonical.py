"""Locate residual values at verified 06B identities and their related records."""
from collections import Counter, defaultdict
import json
from pathlib import Path


def scan(db, prior, out, io):
    def fields(value, path=()):
        if isinstance(value, dict):
            for name, child in value.items():
                yield from fields(child, (*path,name))
        else:
            yield path, value

    targets = defaultdict(list)
    for r in io.read_zip(prior / 'canonical_residual.csv.gz'):
        targets[r['path']].append(r)
    wanted = {name for rows in targets.values() for r in rows for name, _ in json.loads(r['field_states'])}
    revision = 'MC-ENC-06B-VANILLA-PRIMARY-1'
    hypotheses = set()
    for path, entries in targets.items():
        if 'TEXTURE_150_SCOPE_LEDGER' in path:
            continue
        rows = list(io.read(path))
        for entry in entries:
            row = rows[int(entry['source_record'])-2]
            hypotheses.update(row[name] for name,_ in json.loads(entry['field_states']))
    literal_hits = defaultdict(list)
    objects = {}
    index = {}
    key_inventory = Counter()
    for item, kind, identity, payload in db.execute('select item_id,kind,natural_key,payload from mc_item where revision=?', (revision,)):
        data = json.loads(payload)
        exact_fields = []
        for path,value in fields(data):
            if path[-1] in wanted:
                exact_fields.append((path,value))
            if isinstance(value,str) and value in hypotheses:
                literal_hits[value].append((item,path))
        key_inventory.update(path[-1] for path,_ in exact_fields)
        objects[item] = kind, exact_fields
        if kind == 'model':
            row = data['B']
            identity = ('model',row['full_source_path'],row['git_blob_sha'])
        elif kind == 'observation':
            row = data['material_measurement']
            identity = ('material', data['material_scope']['item_id'], row['texture_id'],row['sha256'])
        elif kind == 'texture':
            row = data.get('png_audit', {})
            identity = ('texture',data['inventory']['path'],row.get('file_sha256'))
        else:
            continue
        assert identity not in index
        index[identity] = item, data

    adjacency = defaultdict(set)
    for a,b in db.execute('select from_id,to_id from mc_relation where revision=?',(revision,)):
        adjacency[a].add(b)
        adjacency[b].add(a)
    source_catalog = defaultdict(set)
    for path, blob in db.execute('select path,blob from mc_source_file'):
        source_catalog[blob].add(path)
    output = []
    per_file = defaultdict(Counter)
    for path, records in targets.items():
        rows = list(io.read(path))
        material = 'TEXTURE_150_SCOPE_LEDGER' in path
        for entry in records:
            number = int(entry['source_record'])
            row = rows[number-2]
            if material:
                identity = ('material',row['item_id'],row['texture_id'],row['v4_historical_sha256'])
            else:
                identity = ('model',row.get('model_path',row.get('source_path')),row.get('model_sha',row.get('git_blob_sha')))
            anchor = index.get(identity)
            for field,_ in json.loads(entry['field_states']):
                value = row[field]
                evidence = []
                state = 'CORRESPONDENCE_UNCERTAIN'
                checked = 0
                if anchor:
                    item,data = anchor
                    neighbors = adjacency[item] | {item}
                    checked = len(neighbors)
                    hits = [(other, name, seen) for other in sorted(neighbors) for name,seen in objects[other][1] if name[-1]==field]
                    exact = [(other,name,seen) for other,name,seen in hits if type(seen) is str and value==seen]
                    # A related item can carry a field for a different subject. A generic value is insufficient.
                    exact = [(other,name,seen) for other,name,seen in exact if other==item]
                    if exact:
                        evidence = exact
                        state = 'DIRECT_PRESENT' if any(name[0] in {'F_style','material_scope'} for _,name,_ in exact) else 'EQUIVALENT_AT_OTHER_LOCATION'
                    elif field=='user_supplied_asset_path':
                        measure = data['material_measurement']
                        scope = data['material_scope']
                        expected = measure['game_version'] + '/' + measure['source_path']
                        texture = index.get(('texture',value,row['v4_historical_sha256']))
                        if texture:
                            evidence = [(texture[0],['inventory','path'],value)]
                            state = 'EQUIVALENT_AT_OTHER_LOCATION'
                        elif expected == value and scope['v4_historical_sha256']==measure['sha256']:
                            evidence = [(item,['material_measurement','game_version','source_path'],expected)]
                            state = 'EXACTLY_RECONSTRUCTABLE'
                    elif material:
                        catalog_paths = sorted(source_catalog[value]) if len(value)==40 else []
                        evidence = [('source_catalog',[],p) for p in catalog_paths]
                        state = 'VERIFICATION_OR_PROVENANCE_LINK_MISSING'
                    else:
                        scoped_literals=[(other,name,value) for other,name in literal_hits[value] if other in neighbors]
                        if scoped_literals:
                            evidence=scoped_literals
                            state='CORRESPONDENCE_UNCERTAIN'
                        elif field.endswith(('_grade','_claim_grade')):
                            state='VERIFICATION_OR_PROVENANCE_LINK_MISSING'
                        else:
                            state='ABSENT_WITHIN_VERIFIED_06B_SCOPE' 
                per_file[path][state] += 1
                output.append((path,number,field,value,io.js(identity),anchor[0] if anchor else '',checked,state,io.js(evidence)))
    assert len(output)==4234
    io.write_zip(out / 'canonical_residual_verdicts.csv.gz','path source_record field original_value identity anchor related_items_checked verdict evidence',output)
    io.write(out / 'canonical_residual_summary.csv','path verdict count',((p,k,n) for p,c in per_file.items() for k,n in sorted(c.items())))
    return {'by_state':sum(per_file.values(),Counter()), 'payload_keys_seen':key_inventory,
            'exact_payload_keys_searched':sorted(wanted), 'records_searched':len(objects), 'hypothesis_literal_values_searched':len(hypotheses),
            'hypothesis_literal_value_locations':sum(map(len,literal_hits.values())),
            'relations_searched':sum(map(len,adjacency.values()))//2,
            'scope':'Natural keys with matching model/source SHA or pinned material item ID, texture ID and SHA256. Exact named payload fields across all records, then identity and one-hop relations. No inference that geometry tags preserve a transfer hypothesis.'}
