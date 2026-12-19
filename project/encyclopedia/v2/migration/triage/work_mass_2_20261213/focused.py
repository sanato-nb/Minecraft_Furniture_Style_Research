"""Recheck the public T6H residual, provider scopes and two malformed ledgers."""
from collections import Counter, defaultdict
from decimal import Decimal
import csv
import json
from pathlib import Path

B = Path('research/vanilla_models/phase_1-2-B')
TEXTURE = Path('research/vanilla_textures')
REPAIR = TEXTURE / 'by_stage/1-1-05'


def t6h(migration, prior, out, db, io):
    root = migration / 'triage/historical_projection_02A_T6H'
    audit = json.loads((root / 'audit.json').read_text())
    aliases = audit['field_aliases']
    model_context = {}
    for item, payload in db.execute("select item_id,payload from mc_item where kind='model'"):
        data = json.loads(payload)
        model_context[data['B']['full_source_path'], data['B']['git_blob_sha']] = item, data
    face = {}
    for item, payload in db.execute("select item_id,payload from mc_item where kind='face' order by item_id"):
        data = json.loads(payload)['C']
        face.setdefault(item, data)
    indexes = {
        (r['source_path'], int(r['source_record'])): r['example_canonical_item_id']
        for r in io.read_zip(prior / 'element_face_readback.csv.gz')
    }
    source_paths = {
        int(Path(f['path']).parent.name[5:]): f['path']
        for f in audit['verified_blobs'] if f['path'].endswith('/ELEMENTS.csv')
    }
    sources = {entry: list(io.read(path)) for entry, path in source_paths.items()}
    targets = {
        priority: list(io.read(B / 'entry10' / f'ELEMENTS_{priority}_ALL.csv'))
        for priority in ('P1', 'P2', 'P3')
    }
    keys = ('leaf_path', 'leaf_sha', 'provider_path', 'provider_sha', 'element_index')
    counts = Counter()
    output = []
    for row in io.read(migration / 'partial/T6H_residual_row_index.csv'):
        entry = int(row['source_entry'])
        number = int(row['source_record'])
        path = source_paths[entry]
        original = sources[entry][number-2]
        normalized = {aliases.get(k, k): value for k, value in original.items()}
        priority = row['target_priority']
        target = targets[priority][int(row['target_record'])-2]
        assert all(normalized[k] == target[k] for k in keys)
        face_item = indexes[path, number]
        coordinates = face[face_item]
        assert tuple(str(coordinates[k]) for k in ('leaf_path', 'leaf_sha', 'geometry_path', 'geometry_sha', 'element_index')) == tuple(normalized[k] for k in keys)
        model_item, model = model_context[normalized['leaf_path'], normalized['leaf_sha']]
        for field, _, _ in json.loads(row['residual_field_target_state']):
            value = original[field]
            alternate = ''
            if field == 'zero_thickness':
                start = json.loads(normalized['raw_from'], parse_float=Decimal)
                end = json.loads(normalized['raw_to'], parse_float=Decimal)
                axes = ''.join(axis for axis, a, b in zip('xyz', start, end) if a == b)
                assert axes == target['zero_thickness_axes']
                assert start == json.loads(json.dumps(coordinates['element_from']), parse_float=Decimal)
                assert end == json.loads(json.dumps(coordinates['element_to']), parse_float=Decimal)
                state = 'EXACTLY_RECONSTRUCTABLE_FROM_COORDINATES' if value == str(bool(axes)).lower() else 'CONFLICT'
                alternate = str(bool(axes)).lower()
                note = 'coordinate equality on at least one axis; original boolean retained'
            elif field in ('runtime_certified', 'source_runtime_certified', 'source_only_no_runtime'):
                state = 'HISTORICAL_VERIFICATION_STATUS'
                alternate = io.js(model.get('geometry', {}).get('runtime_verified'))
                note = '06B model-level runtime flag is contextual; no equivalent entry-scoped element certification asserted'
            else:
                state = 'SOURCE_EVIDENCE_CONTEXT'
                alternate = target['inherited']
                note = 'leaf/provider and inheritance survive; original assertion about source declaration is retained'
            counts[state] += 1
            output.append((path, number, field, value, state, alternate, priority, row['target_record'], face_item, model_item, note))
    assert sum(counts.values()) == 3000
    io.write_zip(out / 't6h_fields.csv.gz', 'path source_record field original_value state related_value target_priority target_record face_item model_item basis', output)
    io.write(out / 't6h_history_provenance.csv', 'path source_record field original_value state related_value target_priority target_record face_item model_item basis', (r for r in output if r[4] in {'HISTORICAL_VERIFICATION_STATUS','SOURCE_EVIDENCE_CONTEXT'}))
    return counts


def providers(migration, prior, out, db, io):
    aliases = json.loads((migration / 'triage/historical_projection_02A_T6H/audit.json').read_text())['field_aliases']
    provider_fields = {
        2: 'path sha element_count original_face_declarations leaf_models_using',
        3: 'path sha element_count source_faces leaf_models_using own_leaf_models',
        4: 'path git_blob_sha original_elements original_face_declarations entry4_leaf_instances entry4_own_leaf_references',
        5: 'path sha original_elements original_faces leaf_users own_leaf',
        6: 'path sha original_element_count original_face_count leaf_users own_leaf_users',
        7: 'path sha source_element_count source_face_count leaf_applications own_leaf_applications',
        8: 'path sha original_elements original_face_declarations leaf_application_count own_leaf_count',
        10: 'provider_path provider_sha element_declarations face_declarations leaf_applied_instances',
    }
    details = []
    summary = {}
    evidence = {}
    scoped = {}
    cache_path = B / 'entry10/SOURCE_JSON_CACHE_2360.json'
    cache = {(r['path'],r['sha']):r['source'] for r in json.loads(cache_path.read_text())['source_records']}
    for entry, columns in provider_fields.items():
        directory = B / f'entry{entry}'
        p = directory / 'GEOMETRY_PROVIDER_REUSE.csv'
        element_paths = sorted(directory.glob('ELEMENTS_P?_ALL.csv')) if entry == 10 else [directory / 'ELEMENTS.csv']
        assert element_paths
        leaves = defaultdict(set)
        declarations = defaultdict(dict)
        for e in element_paths:
            for original in io.read(e):
                r = {aliases.get(k, k): v for k, v in original.items()}
                provider = r['provider_path'], r['provider_sha']
                leaf = r['leaf_path'], r['leaf_sha']
                leaves[provider].add(leaf)
                index = r['element_index']
                faces = int(r['face_count'])
                assert declarations[provider].setdefault(index, faces) == faces
        scoped[entry] = leaves
        seen = set()
        counts = Counter()
        for n, row in enumerate(io.read(p), 2):
            path, sha, *values = [row[k] for k in columns.split()]
            key = path, sha
            assert key not in seen
            seen.add(key)
            derived = [len(declarations[key]), sum(declarations[key].values()), len(leaves[key])]
            if len(values) == 4:
                derived.append(int(key in leaves[key]))
            original = list(map(int, values))
            provider_source = cache.get(key)
            cached_counts = ''
            if provider_source is not None:
                elements = provider_source['elements']
                cached_counts = io.js([len(elements),sum(len(e.get('faces',{})) for e in elements)])
                assert json.loads(cached_counts) == original[:2]
                counts['SOURCE_CACHE_DECLARATIONS_MATCH'] += 1
            label = 'REPRODUCED_FROM_SCOPED_ELEMENTS' if original == derived else 'AGGREGATE_DIFF_REVIEW'
            counts[label] += 1
            details.append((str(p), n, path, sha, io.js(original), io.js(derived), label, cached_counts, io.js(list(map(str, element_paths)))))
        assert seen == set(declarations)
        summary[str(entry)] = dict(counts)
        evidence[str(p)] = element_paths
    left, right = scoped[5], scoped[6]
    model_paths = [B / f'entry{i}/MODEL_GEOMETRY.csv' for i in (5,6)]
    model_rows = [list(io.read(path)) for path in model_paths]
    for entry, rows in zip((5,6), model_rows):
        modeled = defaultdict(set)
        for row in rows:
            if row['geometry_provider_path']:
                modeled[row['geometry_provider_path'],row['geometry_provider_sha']].add((row['full_source_path'],row['git_blob_sha']))
                assert row['parent_chain_paths'].split(';')[0] == row['full_source_path']
                assert row['geometry_provider_path'] in row['parent_chain_paths'].split(';')
                pos = row['parent_chain_paths'].split(';').index(row['geometry_provider_path'])
                assert row['parent_chain_shas'].split(';')[pos] == row['geometry_provider_sha']
        assert dict(modeled) == dict(scoped[entry])
    model_ids = [{(r['full_source_path'],r['git_blob_sha']) for r in rows} for rows in model_rows]
    assert list(map(len,model_ids)) == [240,240] and not model_ids[0]&model_ids[1]
    io.write(out / 'provider_readback.csv', 'path source_record provider_path provider_sha original_counts recalculated_counts state cached_source_counts evidence', details)
    provider_pairs = []
    for path, sha in sorted(left.keys() & right.keys()):
        key = path, sha
        assert not left[key] & right[key]
        provider_pairs.append((path,sha,len(left[key]),len(right[key]),io.js(sorted(left[key])),io.js(sorted(right[key]))))
    io.write(out / 'provider_entry5_entry6.csv', 'provider_path provider_sha entry5_count entry6_count entry5_leaf_keys entry6_leaf_keys', provider_pairs)
    return summary, evidence, model_paths, provider_pairs


def texture_conflicts(prior, out, io):
    paths = sorted(TEXTURE.glob('integrations/v4*/TEXTURE_150_SCOPE_LEDGER.csv'))
    identity = ('stage_id','texture_id','user_supplied_asset_path','v4_historical_sha256')
    versions = {str(path): {tuple(row[k] for k in identity): (n,row) for n,row in enumerate(io.read(path),2)} for path in paths}
    assert len(versions)==3 and all(len(data)==150 for data in versions.values())
    assert len(set.intersection(*(set(rows) for rows in versions.values()))) == 150
    output = []
    summary = Counter()
    reviewed = []
    for conflict in io.read(prior / 'conflicts.csv'):
        src, dst = conflict['source_path'], conflict['representative']
        if src not in versions:
            continue
        group = Counter()
        for key, (n, row) in versions[src].items():
            m, other = versions[dst][key]
            for field, value in row.items():
                if value == other[field]:
                    continue
                stage = row['stage_id']
                state = {'1-1-01': 'WOOD_COMPLETION_STATUS_CORRECTION',
                         '1-1-02': 'STONE_PIN_ADVANCES_R015_TO_R017'}.get(stage, 'UNEXPECTED_VALUE_DIFFERENCE')
                group[state] += 1
                output.append((src,n,dst,m,io.js(key),field,value,other[field],state))
        assert sum(group.values()) == int(conflict['differing_fields'])
        summary.update(group)
        reviewed.append((src,dst,sum(group.values()),'DOCUMENTED_REVISION_CONTEXT' if not group['UNEXPECTED_VALUE_DIFFERENCE'] else 'HOLD',io.js(group),str(Path(src).with_name('REPORT.md')),str(Path(dst).with_name('REPORT.md'))))
    io.write(out / 'texture_revision_differences.csv', 'path source_record target target_record identity field original_value target_value state', output)
    return summary, reviewed


def repair(out, io):
    specs = [
        (REPAIR / 'TEX05-R004/SOURCE_LEDGER.csv', 10, 3,
         {3: 'directory(source=block,prefix=block/)', 4: 'Sampler0,optional_ALPHA_CUTOUT_discard,apply_fog', 5: 'vertex_lightmap_color,UV0_to_texCoord0,ModelViewMat'}),
        (REPAIR / 'TEX05-R007/BLOCK_VS_TERRAIN_SHADER.csv', 2, 2,
         {2: 'texture(Sampler0,texCoord0)'}),
    ]
    audit = []
    for path, middle, tail, expected in specs:
        records = []
        with path.open(encoding='utf-8-sig',newline='') as stream:
            reader = csv.reader(stream,strict=True)
            header = next(reader)
            assert len(set(header)) == len(header) and all(header)
            last = reader.line_num
            for row in reader:
                first, last = last+1, reader.line_num
                state = 'UNMODIFIED_ROW'
                width = len(row)
                if width != len(header):
                    text = ','.join(row[middle:-tail])
                    valid_tail = (
                        all(x in {'true','false'} for x in row[-tail:])
                        if tail==3 else row[-tail:]==['sampleNearest_textureGrad_or_conditional_sampleRGSS_textureLod','shader_static_only']
                    )
                    if text != expected.get(first) or not valid_tail:
                        audit.append((str(path),first,last,width,len(header),'HOLD','ambiguous field boundary'))
                        continue
                    row = row[:middle] + [text] + row[-tail:]
                    state = 'UNQUOTED_COMMA_RECOVERED'
                assert len(row) == len(header)
                records.append((first,last,*row))
                audit.append((str(path),first,last,width,len(header),state,header[middle] if state.startswith('UNQUOTED') else ''))
        filename = path.parent.name + '_' + path.name
        io.write(out / filename, 'physical_start physical_end ' + ' '.join(header), records)
    io.write(out / 'csv_structure.csv', 'path physical_start physical_end input_width header_width state detail',audit)
    return Counter(row[5] for row in audit), [str(spec[0]) for spec in specs]


def compare_independent(out, io, db):
    """Recalculate public findings that were not covered by the first audit."""
    rows=[]
    links={}
    v7=Path('research/vanilla_models/v7')
    archive=next(v7.glob('*.sqlite'))
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect(archive.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as old:
        assert old.execute('pragma integrity_check').fetchone()==('ok',)
        for prefix,table in (('02_','assembly_parts_v7'),('03_','assembly_primitives_v7')):
            source=next(v7.glob(prefix+'*.csv'))
            ledger=list(io.read(source))
            db_rows=Counter(tuple(str(x) for x in r) for r in old.execute(f'select * from {table}'))
            original=Counter(tuple(r.values()) for r in ledger)
            equal=sum((db_rows&original).values())
            assert equal==len(ledger)==sum(db_rows.values())
            links[str(source)]='FULL_SOURCE_FIELDS'
            rows.append((source,archive,len(ledger),equal,'INDEPENDENT_HISTORICAL_ASSEMBLY_SCOPE','Original ordered model parts or rotated elements are retained in the v7 SQLite table '+table))
    links[str(archive)]='PARTIAL_OR_TARGET_COMPARISON'
    door_dir=TEXTURE/'by_stage/1-1-11/TEX11-R006'
    pairs=door_dir/'DOOR_HALF_ALIGNMENT.csv'
    instances=door_dir/'ROTATED_MODEL_INSTANCES.csv'
    selected=defaultdict(list)
    for r in io.read(instances):
        if r['kind']=='door':
            selected[r['state_id']].append(r)
    total=equal=0
    door_rows=[]
    for r in io.read(pairs):
        total+=1
        lower,=selected[r['lower_state_id']]
        upper,=selected[r['upper_state_id']]
        footprint=tuple(lower[k] for k in ('world_x_min','world_z_min','world_x_max','world_z_max'))==tuple(upper[k] for k in ('world_x_min','world_z_min','world_x_max','world_z_max'))
        rotation=lower['block_y_rotation']==upper['block_y_rotation']
        contact=(lower['world_y_max'],upper['world_y_min'])==('16','0')
        actual=(r['pair_key'],lower['model_ref'],upper['model_ref'],lower['block_y_rotation'],upper['block_y_rotation'],lower['world_y_max'],upper['world_y_min'],*(str(x).lower() for x in (footprint,rotation,contact,footprint and rotation and contact)))
        expected=tuple(r[k] for k in ('pair_key','lower_model','upper_model','lower_y_rotation','upper_y_rotation','lower_top_local_y','upper_bottom_local_y','xz_footprint_match','rotation_match','vertical_contact_at_block_boundary','source_geometry_pair_aligned'))
        matched=actual==expected
        equal+=matched
        door_rows.append((*actual,lower['model_source_sha'],upper['model_source_sha'],int(matched)))
    assert total==112
    io.write(out/'door_geometry_readback.csv','pair_key lower upper lower_rotation upper_rotation top bottom footprint_equal rotation_equal boundary_contact pair_aligned lower_sha upper_sha agrees_with_scope_ledger',door_rows)
    links.update({str(pairs):'PARTIAL_OR_TARGET_COMPARISON',str(instances):'PARTIAL_OR_TARGET_COMPARISON'})
    rows.append((pairs,instances,total,equal,'INDEPENDENT_DOOR_GEOMETRY_SCOPE','Static projected bounds and source model SHA; no visual or seam assertion'))
    source=TEXTURE/'by_stage/1-1-09/TEX09-R002/STATIC_FACE_RESOLUTION_70.csv'
    faces=defaultdict(list)
    for item,payload in db.execute("select item_id,payload from mc_item where kind='face'"):
        f=json.loads(payload)['C']
        key=(f['leaf_path'],f['leaf_sha'],f['element_index'],f['direction'])
        faces[key].append((item,f))
    total=matched=0
    details=[]
    for i,r in enumerate(io.read(source),2):
        total+=1
        path='1.21.11/assets/minecraft/models/block/'+r['selected_model']+'.json'
        hits=faces[path,r['model_git_sha1'],int(r['element_index']),r['face']]
        expected='minecraft:block/'+r['resolved_texture_id']
        values=[(item,f['face_texture'],f['resolved_texture'],f.get('slot_chain') or '') for item,f in hits]
        exact=[v for v in values if v[1]==r['texture_slot'] and v[2]==expected]
        inherited=[v for v in values if v[2]==expected and r['texture_slot'].removeprefix('#') in v[3].split('>')]
        matched+=bool(exact or inherited)
        state='SLOT_AND_TEXTURE_MATCH' if exact else 'SLOT_CHAIN_AND_TEXTURE_MATCH' if inherited else 'IDENTITY_OR_SELECTION_HOLD'
        details.append((i,path,r['model_git_sha1'],r['element_index'],r['face'],r['texture_slot'],expected,state,io.js(values)))
    assert total==70
    io.write(out/'static_face_scope_readback.csv','source_record model_path model_sha element_index face expected_slot expected_texture state readback',details)
    if matched:
        links[str(source)]='PARTIAL_OR_TARGET_COMPARISON'
    rows.append((source,'06B face.C',total,matched,'INDEPENDENT_STATIC_FACE_SCOPE','Matched subset only; previous PNG samples and unresolved model face identities retained'))
    io.write(out/'independent_confirmed.csv','path evidence source_rows matched_rows disposition scope',rows)
    return links, {'source_rows':sum(r[2] for r in rows),'matched_rows':sum(r[3] for r in rows),'groups':len(rows)}
