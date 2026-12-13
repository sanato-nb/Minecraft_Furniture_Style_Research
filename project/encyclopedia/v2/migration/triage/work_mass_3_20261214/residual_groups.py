"""Reconcile repeated source cells by exact pinned origin, without merging different rounds."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path


def run(inv,io,bulk,out):
    groups=defaultdict(dict)

    @lru_cache(maxsize=256)
    def table(p):
        return bulk.table(bulk.inflate(p,Path(p).read_bytes()),'\t' if bulk.file_format(p)=='.tsv' else ',')

    def add(path,loc,fields,checkpoint):
        if path not in inv or inv[path]['format']!='TABLE' or not loc.isdigit():
            return
        names,rows=table(path)
        if not 2<=int(loc)<=len(rows)+1:
            raise ValueError((path,loc,'source record out of range'))
        row=groups[path].setdefault(int(loc),{})
        for column in (names if fields=='*' else json.loads(fields)):
            if column not in names:
                raise ValueError((path,loc,column))
            row[column]=row.get(column,0)|checkpoint

    for source,tag,columns in (
        (io.FIRST/'residual.csv.gz',1,('source_path','source_record','source_fields')),
        (io.PREVIOUS/'new_comparison_residual.csv.gz',2,('source_path','source_record','fields')),
    ):
        for r in io.records(source):
            add(*(r[k] for k in columns),tag)
    for data in sorted(out.glob('ledger_residual_*.csv.gz')):
        for r in io.records(data):
            for f in ('missing_source_fields','different_source_fields'):
                add(r['source_path'],r['source_locator'],r[f],4)
    for data in sorted(out.glob('local_projection_residual_*.csv.gz')):
        for r in io.records(data):
            for f in ('absent_columns','differing_columns'):
                add(r['path'],r['locator'],r[f],8)
    result=[]
    counts=Counter()
    for path,records in sorted(groups.items()):
        for number,fields in sorted(records.items()):
            repeated={field:mask for field,mask in fields.items() if mask.bit_count()>1}
            if not repeated:
                continue
            h,rows=table(path)
            source_record=dict(zip(h,rows[number-2]))
            values={k:[mask,hashlib.sha256(source_record[k].encode()).hexdigest()] for k,mask in sorted(repeated.items())}
            for mask in repeated.values():
                counts[mask]+=1
            result.append((path,inv[path]['git_blob_sha1'],number,io.js(values)))
    io.sliced(out,'repeated_source_cells','path source_git_blob record field_round_mask_value_sha256',result)
    io.dump(out/'residual_group_audit.json',{'repeated_exact_source_cells_by_mask':counts,
             'rows_with_repeated_observations':len(result),'round_mask':{'1':'MASS-1','2':'MASS-2','4':'MASS-3 ledgers','8':'MASS-3 same-round projections'},
             'identity':'Same original research path, Git blob, logical record, field and literal value digest. Different research rounds or paths are not collapsed.'})
    return sum(counts.values())


def observation_groups(out, io, bulk):
    """Index literal repetitions on a proven asset while keeping distinct observation scopes."""
    @lru_cache(maxsize=90)
    def table_for(path):
        names,values=bulk.table(bulk.inflate(path,Path(path).read_bytes()),'\t' if bulk.file_format(path)=='.tsv' else ',')
        return names,values

    @lru_cache(maxsize=40)
    def raw_json(path):
        return bulk.json_bytes(path)

    def get_row(path,location):
        if bulk.file_format(path) in {'.csv','.tsv'}:
            h,rows=table_for(path)
            return dict(zip(h,rows[int(location)-2]))
        node=raw_json(path)
        for key in location.strip('/').split('/') if location.strip('/') else ():
            key=key.replace('~1','/').replace('~0','~')
            node=node[int(key)] if isinstance(node,list) else node[key]
        return node

    occurrences=defaultdict(set)
    for pattern in ('source_comparison_*.csv.gz','typed_asset_readback_*.csv.gz','material_scope_readback_*.csv.gz'):
        for shard in sorted(out.glob(pattern)):
            for row in io.records(shard):
                fields=row['matching_fields'].split(',')
                if not any(fields):
                    continue
                path=row['path']
                locator=row['locator']
                asset=row.get('target',row.get('asset'))
                digest=row.get('git_blob',row.get('asset_digest',row.get('sha256')))
                body=get_row(path,locator)
                for field in fields:
                    if field in {'data_rows','record_count',''}:
                        continue
                    value=body.get(field,body.get('analysis',{}).get(field) if isinstance(body.get('analysis'),dict) else None)
                    if isinstance(value,(int,float,str,bool)) and value!='':
                        value_hash=hashlib.sha256(io.js(value).encode()).hexdigest()
                        occurrences[asset,digest,field,value_hash].add((path,locator))
    groups=[]
    for k,v in sorted(occurrences.items()):
        if len({p for p,_ in v})>1:
            groups.append((*k,len(v),io.js(sorted(v))))
    io.sliced(out,'pinned_repeated_values','asset digest field source_literal_sha256 occurrences original_paths_and_locators',groups)
    return {'groups':len(groups),'positions':sum(r[4] for r in groups),
            'meaning':'Same source asset, pinned digest, field and exact source literal. Research paths and locators are retained; this is a candidate index.'}
