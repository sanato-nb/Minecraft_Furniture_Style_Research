"""Attach inherited field pairs to release-pinned study subjects without copying values."""
from collections import Counter
from pathlib import Path

import inputs as i

ROOT=Path('research/furniture_mods/phase_1-3')
c=i.c


def integrate(folder, mass4, resolver):
    models={}
    for r in c.records(ROOT/'F/MODEL_SOURCE_INDEX.csv.gz'):
        scope=(r['mod'],r['source_pin'],r['minecraft'],r['mod_version'])
        proof=ROOT/f'B/source_verification/B_{r["mod"]}_SOURCE_BODIES.csv.gz'
        body=resolver.mods.get((str(proof),r['source_path'],r['source_sha']))
        if body and body[:2]==scope[:2]:
            models[r['model_key']]=(r['source_path'],r['source_sha'],scope)
    # Retain the fixed study's reported version/hash for external vanilla parents. No 06B inference.
    for r in c.records(ROOT/'C/C_VANILLA_PARENTS.csv'):
        models[r['source_key']]=(r['path'],r['sha256'],('VANILLA_PROVIDER','',r['minecraft'],''))
    states={}
    versions={}
    for _,_,scope in models.values():
        if scope[0]!='VANILLA_PROVIDER':
            versions[scope[0]]=scope
    for r in c.records(ROOT/'D/D_BLOCKSTATES.csv'):
        scope=versions.get(r['mod'])
        proof=ROOT/f'B/source_verification/B_{r["mod"]}_SOURCE_BODIES.csv.gz'
        body=resolver.mods.get((str(proof),r['path'],r['source_sha']))
        if scope and body and body[:2]==scope[:2]:
            states[r['mod'],r['state_id']]=(r['path'],r['source_sha'],scope)
    counts=Counter()
    subjects={}
    manifest=[]
    for projection in c.read(mass4/'mod_projection_manifest.csv'):
        kind=projection['sql_projection']
        name=projection['shard']
        expected={int(r['source_record']):int(r['verified_value_mask'],16)
                  for r in c.records(mass4/name)}
        links=[]
        for n,r in enumerate(c.records(projection['source_path']),2):
            mask=expected.get(n,0)
            if not mask:
                continue
            pair_count=mask.bit_count()
            counts['input_pairs']+=pair_count
            if 'state_id' in r:
                anchor=states.get((r['mod'],r['state_id']))
                qualifiers=tuple(r[k] for k in ('rule_index','option_index') if k in r)
            else:
                anchor=models.get(r.get('model_key',r.get('source_key')))
                qualifiers=tuple(r[k] for k in ('element_index','direction') if k in r)
                if kind=='model+geometry':
                    provider=models.get(r['geometry_source_key'])
                    if provider:
                        qualifiers=(provider,)
                    else:
                        anchor=None
            if not anchor:
                counts['no_qualified_asset_pairs']+=pair_count
                continue
            identity=(kind,*anchor,qualifiers)
            sid=subjects.setdefault(identity,len(subjects)+1)
            counts['linked_pairs']+=pair_count
            links.append((n,sid))
        output='mod_subject_links_'+name.removeprefix('mod_projection_')
        c.pack(folder/output,'source_record qualified_subject_id',links)
        manifest.append((name,output,len(links)))
    c.write(folder/'mod_subject_manifest.csv','mass4_projection mass5_subject_links rows',manifest)
    counts['qualified_subjects']=len(subjects)
    anchors={}
    def indexed():
        for (kind,path,blob,scope,qualifiers),number in subjects.items():
            asset=(path,blob,scope)
            asset_id=anchors.setdefault(asset,len(anchors)+1)
            yield number,kind,asset_id,i.js(qualifiers)
    c.sliced(folder,'mod_subject_index','id kind asset_id qualifiers',indexed(),limit=50000)
    c.sliced(folder,'mod_subject_assets','id asset blob release_scope',
             ((n,path,blob,i.js(scope)) for (path,blob,scope),n in anchors.items()),limit=25000)
    assert counts['input_pairs']==785443
    return dict(counts)
