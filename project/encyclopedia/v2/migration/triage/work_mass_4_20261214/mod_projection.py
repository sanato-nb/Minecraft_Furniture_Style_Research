"""Reuse the already verified public 1-3 SQL projections as exact value-level links."""
from collections import Counter
import json
from pathlib import Path

import inputs as i

c=i.c
PREFIX='research/furniture_mods/phase_1-3/'
# Key columns are the original study identity, not mutable line numbers.
CONFIG={
 'C/mod_furniture_catalog.csv.gz':('model+geometry',('model_key','source_hash'),
                                  ('geometry_source_key','effective_elements','effective_faces')),
 'C/mod_model_elements.csv.gz':('element',('source_key','element_index'),
                              ('source_from','source_to','pivot','axis','angle','rescale','rotated_bbox')),
 'C/MODEL_FACES.csv.gz':('face',('source_key','element_index','direction'),
                        ('texture_slot','uv','uv_declared','uv_rotation','cullface','tintindex')),
 'D/D_BLOCKSTATES.csv':('state',('mod','state_id','source_sha'),('kind',)),
 'D/D_STATE_RULES.csv.gz':('rule+state',('mod','state_id','rule_index'),('source_selector','condition','apply_form')),
 'D/MODEL_STATE_ASSEMBLY.csv.gz':('option+state',('mod','state_id','rule_index','option_index'),
                                  ('reference_status','x','y','uvlock','weight','explicit_fields')),
}


def run(inv):
    evidence={r['path']:r for r in c.read(i.M2/'mod_sqlite_readback.csv')}
    model_index=PREFIX+'F/MODEL_SOURCE_INDEX.csv.gz'
    states_path=PREFIX+'D/D_BLOCKSTATES.csv'
    vanilla_index=PREFIX+'C/C_VANILLA_PARENTS.csv'
    vanilla={r['source_key'] for r in c.records(vanilla_index)}
    models={r['model_key']:r for r in c.records(model_index)}
    states={(r['mod'],r['state_id']):r for r in c.records(states_path)}
    manifest=[]
    summary=Counter()
    cleaned=[]
    for index,(rel,spec) in enumerate(CONFIG.items(),1):
        path=PREFIX+rel
        target,keys,fields=spec
        e=evidence[path]
        assert e['verdict'] in {'ALL_ROWS_SELECTED_FIELDS_MATCH','ALL_SOURCE_FIELDS_MATCH'}
        proved=set(json.loads(e['columns']))
        assert set(fields)<=proved and set(keys)<=proved
        expected=int(e['matched_rows'])
        assert expected==int(e['source_rows'])
        ids=set()
        n_fields=0
        blank=0
        rows=list(c.records(Path(path)))
        assert len(rows)==expected
        entries=[]
        for number,r in enumerate(rows,2):
            identity=tuple(r[k] for k in keys)
            assert identity not in ids,(path,identity)
            ids.add(identity)
            model_key=r.get('model_key',r.get('source_key',''))
            if model_key:
                assert model_key in models or model_key in vanilla,(path,model_key)
            elif 'state_id' in r:
                assert (r['mod'],r['state_id']) in states,(path,number)
            bits=0
            for k,name in enumerate(fields):
                if r[name]!='':
                    bits|=1<<k
                    n_fields+=1
                else:
                    blank+=1
            if bits:
                # The fixed address combines a typed identity with source pin and proof scope.
                entries.append((number,hex(bits)[2:]))
        filename=f'mod_projection_{index:02d}.csv.gz'
        c.pack(i.OUT/filename,'source_record verified_value_mask',entries)
        manifest.append((filename,path,inv[path]['git_blob_sha1'],e['historical_database'],target,i.js(keys),i.js(fields),expected,n_fields,blank))
        summary['source_rows']+=expected
        summary['already_proven_value_pairs_now_linked']+=n_fields
        summary['empty_cells_excluded']+=blank
        if set(rows[0])==proved and set(rows[0])==set(fields)|set(keys):
            cleaned.append(path)
    c.write(i.OUT/'mod_projection_manifest.csv','shard source_path source_git_blob representative_db sql_projection typed_key_fields verified_value_fields source_rows linked_value_positions empty_positions',manifest)
    c.dump(i.OUT/'mod_projection_audit.json',{'counts':summary,'full_typed_ledger_scopes_closed':cleaned,
           'proof':str(i.M2/'mod_sqlite_readback.csv'),'model_release_index':model_index,
           'state_release_index':states_path,'vanilla_provider_index':vanilla_index,
           'scope':'Prior MASS-2 validated CSV-to-public SQLite comparisons. Bits address original field positions in the manifest. Stable virtual ID is mod:<two-digit projection shard>:<source record>:<field name>, with source pin and study keys in the immutable manifest. State rule and option subjects also retain the pinned source state for their study. A row mask links to the verified projection, not 06B.'})
    return summary,cleaned
