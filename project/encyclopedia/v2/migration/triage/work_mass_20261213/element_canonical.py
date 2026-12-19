"""Read the 06B faces that carry T6H element coordinates."""
from collections import Counter,defaultdict
import csv, json, sqlite3
from pathlib import Path
from reproduce_support import read,write,dump,blob

def compare(db_path, migration, destination):
    t6h=migration/'triage/historical_projection_02A_T6H'
    audit=json.loads((t6h/'audit.json').read_text())
    aliases=audit['field_aliases']
    faces=defaultdict(set)
    with sqlite3.connect(Path(db_path).resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as db:
        for item,payload in db.execute("select item_id,payload from mc_item where revision='MC-ENC-06B-VANILLA-PRIMARY-1' and kind='face'"):
            case=json.loads(payload)['C']
            key=tuple(case[k] for k in ('leaf_path','leaf_sha','geometry_path','geometry_sha','element_index'))
            faces[key].add((item,json.dumps(case['element_from']),json.dumps(case['element_to'])))
    rows=[];summary=Counter();file_states=defaultdict(Counter)
    entries=[x for x in audit['verified_blobs'] if x['path'].endswith('/ELEMENTS.csv')]
    for f in entries:
        assert blob(Path(f['path']).read_bytes())==f['sha']
        for i,r in enumerate(read(Path(f['path'])),2):
            m={aliases.get(k,k):v for k,v in r.items()}
            key=(m['leaf_path'],m['leaf_sha'],m['provider_path'],m['provider_sha'],int(m['element_index']))
            hits=faces.get(key,set())
            vals=(json.loads(m['raw_from']),json.loads(m['raw_to']))
            compare_values={(v,w) for _,v,w in hits}
            if not compare_values:
                state='NO_MATCHING_FACE_ELEMENT_KEY'
            elif len(compare_values)>1:
                state='MULTIPLE_FACE_COORDINATE_VALUES'
            else:
                a,b=next(iter(compare_values))
                state='COORDINATES_MATCH_IN_FACE' if (json.loads(a),json.loads(b))==vals else 'COORDINATES_DIFFER_IN_FACE'
            rows.append((f['path'],i,state,len(hits),min((x[0] for x in hits),default='')))
            file_states[f['path']][state]+=1
            summary[state]+=1
    assert len(rows)==5689
    write(destination/'element_face_readback.csv','source_path source_record state matching_faces example_canonical_item_id',rows)
    result={'rows':summary,'files':dict(file_states),'scope':'Read only. Exact leaf/provider paths and SHAs plus integer element index. Numeric from/to arrays only; face evidence may cover part of an element ledger.'}
    dump(destination/'element_face_audit.json',result)
    return result
