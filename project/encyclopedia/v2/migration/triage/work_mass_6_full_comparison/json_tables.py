"""Typed cross-format checks for already linked JSON and tabular research records."""
from collections import defaultdict

import align
import readers
import common as c


def concise(value):
    if isinstance(value,str):
        return value
    if value is None:
        # An untyped CSV blank is not a JSON NULL comparison.
        return None
    return c.js(value)


def shaped(data):
    groups=defaultdict(list)
    for loc,node in readers.nodes(data):
        if not isinstance(node,dict):
            continue
        schema=tuple(sorted(node))
        if len(schema)>=3 and set(schema).intersection(align.ID_FIELDS):
            groups[schema].append((loc,node))
    if isinstance(data,dict):
        schema=tuple(sorted(data))
        if len(schema)>=3 and set(schema).intersection(align.ID_FIELDS):
            groups[schema].append(('',data))
    return groups


def evidence(path, body, linked_tables):
    hit={}
    for header,group in shaped(body).items():
        if not linked_tables or not group:
            continue
        source=[tuple(concise(node[f]) for f in header) for loc,node in group]
        for target,table in linked_tables:
            if len(set(align.names(header))&set(align.names(table[0])))<3:
                continue
            proof=align.align((header,source),table,path,target,True)
            if not proof:
                continue
            paired,lm,rm,_,_=proof
            for source_num,target_num in paired.items():
                loc,row=group[source_num-2]
                dst=table[1][target_num-2]
                for name in lm.keys()&rm.keys():
                    field=header[lm[name]]
                    if row[field] is None:
                        continue
                    x,y=row[field],dst[rm[name]]
                    if isinstance(x,str):
                        same=(x==y)
                    else:
                        try:
                            z=readers.decode(y)
                            same=type(x) is type(z) and c.js(x)==c.js(z)
                        except (ValueError,TypeError):
                            same=False
                    code=('E' if isinstance(x,str) else 'V') if same else 'D'
                    key=loc+'/'+readers.pointer(field)
                    candidate=(code,target,target_num,table[0][rm[name]])
                    if key not in hit or (hit[key][0]=='D' and same):
                        hit[key]=candidate
    return hit
