"""Resolve one comparison group to its immutable source and target values."""
import argparse
import json
from pathlib import Path
import sys
from itertools import islice

OUT=Path(__file__).resolve().parent.relative_to(Path.cwd())
sys.path.insert(0,str((OUT.parent/'work_mass_3_20261214').resolve()))
import common as c
import readers
import compare
import align


def json_value(data,pointer):
    value=data
    if pointer:
        for token in pointer.removeprefix('/').split('/'):
            token=token.replace('~1','/').replace('~0','~')
            value=value[int(token)] if isinstance(value,list) else value[token]
    return value


def sql_group(db,address):
    group,*code=json.loads(address)
    schemas,tables=db
    if group=='schema':
        kind,name,field=code
        return {field:schemas[kind,name][('table','definition').index(field)]}
    name,selector=code
    columns,rows,meta=tables[name]
    if group=='meta':
        return {selector:meta[('columns','foreign_keys','primary_key').index(selector)]}
    return dict(zip(columns,rows[selector-1],strict=True))


def locate(fmt,body,group):
    if fmt=='TABLE':
        header,rows,_=body
        return str(group+1),dict(zip(header,rows[group-1],strict=True))
    if fmt=='JSON':
        loc,value=next(islice(readers.nodes(body),group-1,None))
        return loc,{'node':value}
    if fmt=='SQLITE':
        loc,*_=next(islice(compare.sql_rows(body,None),group-1,None))
        return loc,sql_group(body,loc)
    if fmt=='TEXT':
        return str(group),{'line':body[0][group-1]}
    return str(group),{'image_dimensions':body[0]}


def verdict(file,group):
    for shard in sorted(OUT.glob('field_positions_*.csv.gz')):
        for r in c.records(shard):
            if r['file_id']!=file:
                continue
            start=int(r['source_ordinal_start'])
            if start<=group<start+int(r['group_count']):
                return r
    raise ValueError('No new comparison group. Check the prior full-field evidence, empty ledger or reader hold.')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('path')
    parser.add_argument('group',type=int,help='One-based source group ordinal')
    args=parser.parse_args()
    if args.group<1:
        parser.error('group must be positive')
    report=next(r for r in c.read(OUT/'file_status.csv') if r['path']==args.path)
    result=verdict(report['id'],args.group)
    fmt,body,_=readers.read(args.path,OUT.parent)
    locator,original=locate(fmt,body,args.group)
    target=report['comparison_target']
    destination=result['target_locator']
    if destination=='=':
        destination=locator
    other=None
    if target and destination:
        _,content,_=readers.read(target,OUT.parent)
        if fmt=='TABLE':
            h,rows,_=content
            other=dict(zip(h,rows[int(destination)-2],strict=True))
        elif fmt=='JSON':
            other={'node':json_value(content,destination)}
        elif fmt=='SQLITE':
            other=sql_group(content,destination)
        elif fmt=='TEXT':
            other={'line':content[0][int(destination)-1]}
    print(json.dumps({'source_path':args.path,'source_locator':locator,'source':original,
                      'target_path':target,'target_locator':destination,'target':other,
                      'verdict_codes':result['disposition_codes'],
                      'pinned_evidence':json.loads(result['pinned_evidence']) if result['pinned_evidence'] else []},
                     ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
