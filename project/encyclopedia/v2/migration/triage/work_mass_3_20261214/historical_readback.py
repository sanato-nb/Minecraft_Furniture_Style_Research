"""Read existing v5–v8 tables without rebuilding or changing a database."""
from collections import Counter
from contextlib import closing
import sqlite3
from pathlib import Path

SPECS={
    'v5':{'01':'models','02':'elements','03':'blockstates','04':'sources','05':'texture_stats_v4'},
    'v6':{'01':'model_additions_v6','02':'state_additions_v6','03':'uv_faces_v6',
          '05':'state_examples_v6','06':'research_issues_v6','10':'sources'},
    'v7':{'01':'assembly_cases_v7','02':'assembly_parts_v7','03':'assembly_primitives_v7',
          '04':'connected_sources_v7','05':'connected_geometry_v7'},
    'v8':{'01':'special_block_evidence_v8','02':'special_texture_metadata_v8',
          '03':'texture_atlases_v8','04':'rendering_conclusions_v8'},
}
ALIASES={
    'source_geometry_model':'geometry_model','git_blob_sha1':'sha1','source_sha1':'sha1',
    'validation':'check','primitive_count':'elements','primitive_boxes_json':'boxes_json','observation':'note',
    'applied_model_count':'model_parts','zero_thickness_primitive_count':'zero_thickness_elements',
    'bounds_from_json':'bound_min','bounds_to_json':'bound_max',
    'part_ordinal':'part_order','selected_model':'model','source_rule_ordinal':'source_rule_index',
    'x_rotation':'x_rot','y_rotation':'y_rot','from_rotated_json':'bound_min','to_rotated_json':'bound_max',
    'primitive_ordinal':'element_index','unrotated_from_json':'source_from','unrotated_to_json':'source_to',
    'rotated_from_json':'rotated_from','rotated_to_json':'rotated_to',
}


def compare(inv,pending,io,bulk,out):
    evidence=[]
    links=[]
    for release,tables in SPECS.items():
        root=Path('research/vanilla_models')/release
        target,=root.glob('*.sqlite')
        with closing(sqlite3.connect(target.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            assert db.execute('pragma integrity_check').fetchone()==('ok',)
            for prefix,table in tables.items():
                paths=list(root.glob(prefix+'_*.csv'))
                if len(paths)!=1:
                    continue
                path,=paths
                if str(path) not in pending and str(target) not in pending:
                    continue
                fields,rows=bulk.table(path.read_bytes())
                case_aliases=dict(ALIASES)
                if table=='assembly_cases_v7':
                    case_aliases['primitive_count']='geometry_elements'
                if table=='assembly_parts_v7':
                    case_aliases['primitive_count']='element_count'
                metadata=db.execute(f'pragma table_info({table})').fetchall()
                common=[]
                for _,c,dt,_,_,primary in metadata:
                    field=c if c in fields else case_aliases.get(c)
                    if field in fields:
                        common.append((c,fields.index(field),primary))
                if len(common)<3 or not all(any(c==m[1] for c,_,_ in common) for m in metadata if m[-1]):
                    continue
                expressions=','.join(name for name,_,_ in common)
                counter=Counter(tuple('' if v is None else str(v) for v in row) for row in db.execute(f'select {expressions} from {table}'))
                matched=0
                for i,row in enumerate(rows,2):
                    lookup=tuple(row[j] for _,j,_ in common)
                    if counter[lookup]:
                        counter[lookup]-=1
                        matched+=1
                    else:
                        evidence.append((path,target,table,'UNMATCHED_SOURCE_ROW',i,len(common),io.js([fields[i] for _,i,_ in common])))
                if not matched:
                    continue
                verdict='ALL_SOURCE_COLUMNS' if len(fields)==len(common) and matched==len(rows) else 'PARTIAL_SOURCE_COLUMNS'
                links.append((str(path),str(target),'HISTORICAL_SQLITE_'+verdict,matched,1))
                evidence.append((path,target,table,verdict,matched,len(common),io.js([fields[i] for _,i,_ in common])))
    io.write(out/'historical_readback.csv','path database table verdict source_record_or_matched_rows comparable_fields source_columns',evidence)
    return links
