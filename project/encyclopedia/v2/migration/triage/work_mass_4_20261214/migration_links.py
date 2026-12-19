"""Look up approved positive projections and expose prior unresolved migration evidence."""
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3

import inputs as i
from value_rules import typed

c=i.c
DB_SHA='cdf04fd7a434d1baa30fb869a3ac36843c95c9a709b812477e0ee517866531db'
PNG={'width':'original_width','height':'original_height','bytes':'original_bytes','rgba_sha256':'RGBA_sha256',
     'opaque':'opaque','transparent':'transparent','partial_alpha':'partial_alpha','bit_depth':'bit_depth',
     'color_type':'color_type','interlace':'interlace'}
MODEL={'parent':'leaf_parent_ref_raw','own_elements':'leaf_own_element_declarations',
       'provider_path':'geometry_provider_path','provider_git_blob':'geometry_provider_sha',
       'effective_element_instances':'effective_element_instances'}
FACE={'uv':'original_uv','texture':'face_texture','cullface':'cullface_original',
      'from':'element_from','to':'element_to'}


def positive(db,canonical):
    grouped=defaultdict(list)
    for fid,kind,asset,sha,scope,metric,value in db.execute('''
      select f.id,kind,asset,git_blob,scope,measurement,value
      from fact f join representative r on r.fact=f.id
      where kind in ('model','texture','element','face')'''):
        grouped[asset,sha].append((fid,kind,json.loads(scope),metric,json.loads(value)))
    ready={}
    address=defaultdict(set)

    def same(got,expected):
        return got is not None and typed(got,expected)==expected

    with canonical.open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==DB_SHA
    uri=canonical.resolve().as_uri()+'?mode=ro&immutable=1'
    with closing(sqlite3.connect(uri,uri=True)) as source:
        # Query previously published model, texture and face projections only; preserve old absence verdicts.
        for item,kind,payload in source.execute("""select item_id,kind,payload from mc_item
              where revision='MC-ENC-06B-VANILLA-PRIMARY-1' and kind in ('model','texture','face')
              order by kind,item_id"""):
            data=json.loads(payload)
            if kind=='texture':
                inv=data['inventory']
                prior=data.get('png_audit',{})
                if prior.get('git_blob_sha')!=inv['sha']:
                    continue
                for fid,wanted,scope,field,value in grouped[inv['path'],inv['sha']]:
                    q=PNG.get(field)
                    if wanted=='texture' and q and same(prior.get(q),value):
                        address[fid].add((item,'/png_audit/'+q))
            elif kind=='model':
                inv=data['inventory']
                prior=data.get('geometry',{})
                if prior.get('git_blob_sha')!=inv['sha']:
                    continue
                for fid,wanted,scope,field,value in grouped[inv['path'],inv['sha']]:
                    q=MODEL.get(field)
                    if wanted!='model' or not q:
                        continue
                    if scope and scope!=[prior.get('geometry_provider_path'),prior.get('geometry_provider_sha')]:
                        continue
                    if same(prior.get(q),value):
                        address[fid].add((item,'/geometry/'+q))
            else:
                prior=data.get('C',{})
                for fid,wanted,scope,field,value in grouped[prior['leaf_path'],prior['leaf_sha']]:
                    if wanted not in {'element','face'} or len(scope)<3:
                        continue
                    if scope[:3]!=[prior['geometry_path'],prior['geometry_sha'],prior['element_index']]:
                        continue
                    if wanted=='face' and scope[-1]!=prior['direction']:
                        continue
                    q=FACE.get(field)
                    if q and same(prior.get(q),value):
                        address[fid].add((item,'/C/'+q))
                    elif field=='uv_key_explicit' and prior.get('uv_type') in {'explicit_source','implicit_source_absent'}:
                        if value==(prior['uv_type']=='explicit_source'):
                            address[fid].add((item,'/C/uv_type'))
    with db:
        db.executemany("update fact set migration='CONFIRMED_AT_EXISTING_06B_LOCATOR' where id=?",
                       ((fid,) for fid in sorted(address)))
    c.sliced(i.OUT,'canonical_positive_links','fact_sha256 prior_item_field_locators',
             ((fid,i.js(sorted(locators))) for fid,locators in sorted(address.items())),limit=14000)
    return {'positively_matched_candidates':len(address),'matching_item_field_locators':sum(map(len,address.values()))}


def prior_outputs(db):
    canonical={r['path'] for r in c.records(i.M2/'canonical_residual_verdicts.csv.gz')}
    c.pack(i.OUT/'prior_migration_queue.csv.gz','path locator field prior_verdict previous_evidence',db.execute(
        'select * from prior_canonical order by path,cast(locator as int),field'))
    c.write(i.OUT/'reconstruction.csv','path locator field prior_verdict supporting_face_item',db.execute(
        "select * from prior_t6h where verdict='EXACTLY_RECONSTRUCTABLE_FROM_COORDINATES' order by path,cast(locator as int),field"))
    c.pack(i.OUT/'historical_source_records.csv.gz','path locator field prior_verdict previous_evidence',db.execute('''
      select * from prior_t6h where verdict!='EXACTLY_RECONSTRUCTABLE_FROM_COORDINATES'
      union all
      select * from prior_canonical where verdict='VERIFICATION_OR_PROVENANCE_LINK_MISSING'
      order by path,locator,field'''))
    return {'prior_canonical_files':len(canonical),'prior_canonical_locations':4234,'retained_reconstructed_locations':1224,
            'prior_historical_and_source_locations':3320}
