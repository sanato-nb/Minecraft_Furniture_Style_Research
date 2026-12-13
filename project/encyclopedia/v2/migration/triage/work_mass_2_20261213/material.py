"""Compare prior PNG measurements on fixed texture IDs and file SHA-256."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

SHA256 = re.compile('[0-9a-f]{64}')
# Historical labels checked against the TEX01/TEX02 report and ledger definitions.
DIGESTS = (
    'sha256','png_sha256','source_SHA256','source_png_sha256','legacy_png_sha256',
    'prior_R001_SHA256','source_PNG_SHA256_against_live_STATE',
    'source_SHA256_prior_STATE_rechecked_R005','R001_bytes_sha256_verified',
    'PNG_SHA256_computed','actual_user_png_sha256_rehashed_in_R003','source_png_SHA256_direct_bytes',
)
FIELDS = {
    'width':'width','decoded_width':'width','height':'height','decoded_height':'height',
    'png_bytes':'png_bytes','bytes':'png_bytes','file_bytes':'png_bytes',
    'rgba_pixel_count':'pixels_total','rgba_pixels':'pixels_total',
}


def compare(db, inventory, out, io, bulk):
    measurements=defaultdict(dict)
    for item,payload in db.execute("select item_id,payload from mc_item where kind='observation'"):
        data=json.loads(payload)
        measure=data['material_measurement']
        key=(measure['texture_id'],measure['sha256'])
        assert key not in measurements
        measurements[key]=(item,measure)
    output=[]
    stats=Counter()
    per_file=defaultdict(Counter)
    for entry in inventory:
        path=entry['path']
        if (not path.startswith('research/vanilla_textures/by_stage/') or entry['format']!='TABLE'
            or entry['content_scope']!='STRUCTURE_OR_SIGNATURE_ONLY' or entry['reread_excluded']!='0'):
            continue
        h,rows=bulk.table(bulk.inflate(path,Path(path).read_bytes()),'\t' if bulk.file_format(path)=='.tsv' else ',')
        if 'texture_id' not in h or not set(DIGESTS)&set(h):
            continue
        comparisons=[(h.index(field),field,FIELDS[field]) for field in h if field in FIELDS]
        if not comparisons:
            continue
        sha_cols=[h.index(field) for field in DIGESTS if field in h]
        texture=h.index('texture_id')
        for number,row in enumerate(rows,2):
            sha_values={row[i] for i in sha_cols if SHA256.fullmatch(row[i])}
            if len(sha_values)!=1:
                continue
            digest,=sha_values
            hit=measurements.get((row[texture],digest))
            if not hit:
                continue
            item,measure=hit
            for pos,source_field,field in comparisons:
                if not re.fullmatch(r'[0-9]+',row[pos]):
                    continue
                source_value=int(row[pos])
                target_value=int(measure[field])
                state='PINNED_PNG_MEASUREMENT_EQUAL' if source_value==target_value else 'MEASUREMENT_SCOPE_OR_VALUE_REVIEW'
                stats[state]+=1
                per_file[path][state]+=1
                output.append((path,number,row[texture],digest,source_field,source_value,field,target_value,state,item))
    io.write(out/'material_measurement_readback.csv','path record texture_id png_sha256 source_field source_value canonical_field canonical_value verdict canonical_item',output)
    states={p:'PARTIAL_OR_TARGET_COMPARISON' for p,counts in per_file.items() if counts['PINNED_PNG_MEASUREMENT_EQUAL']}
    return states, {'fields':stats,'files':len(per_file)}
