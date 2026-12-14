"""Compare whole bodies or field projections on an identified comparison target."""
from collections import Counter, defaultdict, deque
import hashlib
import re
from pathlib import Path

import align
from document_compare import semantic_lines
from readers import pointer, nodes, c

END_CODES=set('EVDFRNUX')
FIXED_VECTOR={'from','to','uv','origin','translation','rotation','scale','coords','coordinate',
              'bbox_min','bbox_max','extent','min','max','normal'}
TECHNICAL_CODE=re.compile(r'(?:return|def |class |import |\b(?:read|write|SELECT|CREATE|run|execute|load|png|sqlite|sha256)\b)',re.I)


def refine(before, comparison):
    # An earlier positive field stays as corroboration, while a new conflicting pair is retained.
    return comparison if comparison in 'EVD' else before


def table_shape(src, dst, a, b, documented):
    h,rows,repair=a
    hh,other,other_repair=b
    if h==hh and rows==other and rows:
        return 'IDENTICAL_PARSED_FIELDS', {n:n for n in range(2,len(rows)+2)},align.names(h),align.names(hh),True
    paired=align.align(a,b,src,dst,documented)
    if paired:
        lookup, lm, rm, _, full=paired
        return 'SCOPED_FIELDS_BY_ID',lookup,lm,rm,full
    return None


def table_rows(a,b,shape,raw):
    h,rows,repair=a
    rhs=b[1] if b else ()
    if shape:
        _,lookup,lm,rm,full=shape
        project={n:rm.get(k) for k,n in lm.items()}
    else:
        lookup={}
        project={}
    for loc,row in enumerate(rows,2):
        target=lookup.get(loc)
        if target:
            dest=rhs[target-2]
            codes=[('F' if project[i] is None else ('E' if align.literal(v,dest[project[i]]) else 'D'))
                   for i,v in enumerate(row)]
        else:
            codes=list(('R' if shape else 'N')*len(h))
        evidence=[]
        # A related ledger with a result is enough for this field. The independent
        # pinned source is checked on positions that lack a comparable value.
        missing=[i for i,ch in enumerate(codes) if ch in 'FRN']
        if missing:
            for index,token,asset,field in raw(dict(zip(h,row)),tuple(h[i] for i in missing)):
                n=h.index(index)
                codes[n]=refine(codes[n],token)
                evidence.append((n,asset,field))
        if repair.get(loc,'UNMODIFIED_ROW')!='UNMODIFIED_ROW':
            codes=['V' if x=='E' else x for x in codes]
        yield str(loc),str(target or ''),''.join(codes),evidence


def json_score(source,target,local):
    if c.js(source)==c.js(target):
        return 100000
    if not local or not isinstance(source,dict) or not isinstance(target,dict):
        return 0
    ls,rs=set(source),set(target)
    if not ls or len(ls&rs)*2<len(ls|rs):
        return 0
    identity_keys={'item_id','asset_id','source_path','png_path','model_path','blockstate_path',
                   'release_sha','source_sha','git_blob_sha','texture_id','state_id','case_id',
                   'case','campaign_id','receipt_id','dataset_id','label_id','snapshot_id'}
    identity=ls&rs&identity_keys
    if not identity or any(not isinstance(source[k],(str,int)) or source[k]=='' or source[k]!=target[k] for k in identity):
        return 0
    hits=0
    paired=set(ls&rs)
    for k in paired:
        a,b=source[k],target[k]
        if a in (None,'',[],{}) or b in (None,'',[],{}):
            continue
        if not isinstance(a,(dict,list)) and a==b and (not align.prior.ADMIN.search(k) or k in ('schema','scope','game_version')):
            hits+=1
    return hits if hits>=2 else 0


def match_list(a,b):
    if a==b:
        return {n:n for n in range(len(a))}
    if a and b and all(isinstance(v,dict) for v in a) and all(isinstance(v,dict) for v in b):
        for key in (*align.ID_FIELDS,'name','id','direction'):
            aa=[v.get(key) for v in a]
            bb=[v.get(key) for v in b]
            if any(not isinstance(v,(str,int)) or v=='' for v in aa+bb):
                continue
            if len(set(aa))==len(a) and len(set(bb))==len(b) and set(aa)&set(bb):
                target={k:i for i,k in enumerate(bb)}
                return {i:target[k] for i,k in enumerate(aa) if k in target}
    # Retain exact scalar or subtree equality, with occurrence order.
    exact=defaultdict(deque)
    for n,v in enumerate(b):
        exact[c.js(v)].append(n)
    result={}
    for n,v in enumerate(a):
        bucket=exact.get(c.js(v))
        if bucket:
            result[n]=bucket.popleft()
    return result


def json_nodes(source,target,has_target,raw):
    sentinel=object()
    def walk(value,other,loc,dest,absent,include,field='',parent=None,child=None):
        if include:
            if absent:
                code=absent
            elif type(value) is not type(other):
                code='D'
            elif isinstance(value,(dict,list)):
                code='E' if c.js(value)==c.js(other) else 'D'
            else:
                code='E' if align.literal(value,other) else 'D'
            extra=[]
            if code in 'FRNU' and parent is not None and not isinstance(value,(list,dict)):
                for field_name,token,asset,asset_field in raw(parent,(field,)):
                    code=refine(code,token)
                    extra.append((0,asset,asset_field))
            yield loc,dest or '',code,extra
        if isinstance(value,dict):
            type_match=isinstance(other,dict)
            for k,v in value.items():
                exists=type_match and k in other
                q='/'+pointer(k)
                child_dest=(dest or '')+q if exists else None
                yield from walk(v,other[k] if exists else sentinel,loc+q,child_dest,
                                absent or ('' if exists else 'F'),True,k,value)
        elif isinstance(value,list):
            indexes=match_list(value,other) if isinstance(other,list) else {}
            if isinstance(other,list) and field.lower() in FIXED_VECTOR and len(value)==len(other):
                indexes={n:n for n in range(len(value))}
            for n,v in enumerate(value):
                matched=n in indexes
                t=indexes.get(n,0)
                child_dest=(dest or '')+'/'+str(t) if matched else None
                yield from walk(v,other[t] if matched else sentinel,loc+'/'+str(n),child_dest,
                                absent or ('' if matched else ('U' if isinstance(other,list) else 'F')),True)
    yield from walk(source,target if has_target else sentinel,'','' if has_target else None,
                    '' if has_target else 'N',not isinstance(source,(dict,list)))


def document_lines(a,b,code):
    other=defaultdict(deque)
    for n,line in enumerate(b,1):
        text=line.rstrip('\r\n')
        if text.strip():
            other[text].append((n,line))
    exact=a==b and bool(a)
    substantive=set(n for n,_ in semantic_lines(a)) if not code else {
        n for n,line in enumerate(a,1) if len(line.strip())>=26 and TECHNICAL_CODE.search(line) and not line.lstrip().startswith(('import ','from ','def ','class '))}
    evidence=[]
    for n,line in enumerate(a,1):
        left=line.rstrip('\r\n')
        found=(n,b[n-1]) if exact else (other[left].popleft() if other.get(left) else None)
        verdict=('E' if line==found[1] else 'V') if found else ('R' if b else 'N')
        evidence.append((str(n),str(found[0]) if found else '',verdict,[]))
    score=sum(r[2] in 'EV' and int(r[0]) in substantive for r in evidence)
    return evidence, score if not code or score>=2 else 0,exact


def sql_rows(source,target):
    src_schema,src_tables=source
    dst_schema,dst_tables=target if target else ({},{})
    for (kind,name),desc in src_schema.items():
        other=dst_schema.get((kind,name))
        for n,key in enumerate(('table','definition')):
            code='E' if other and align.literal(desc[n],other[n]) else ('D' if other else ('F' if target else 'N'))
            yield c.js(['schema',kind,name,key]),c.js(['schema',kind,name,key]) if other else '',code,[]
    for name,(header,rows,meta) in src_tables.items():
        if name in dst_tables:
            h,rr,other_meta=dst_tables[name]
            key=meta[2] if meta[2] and meta[2]==other_meta[2] else ()
            left=tuple(header.index(k) for k in key)
            right=tuple(h.index(k) for k in key)
            by_pk=defaultdict(list)
            exact=defaultdict(deque)
            if key:
                for j,r in enumerate(rr,1):
                    by_pk[tuple(r[i] for i in right)].append(j)
            else:
                for j,r in enumerate(rr,1):
                    exact[r].append(j)
            selected={f:h.index(f) for f in header if f in h}
        else:
            h,rr,other_meta=(),(),None
            by_pk={}
            exact={}
            left=()
            selected={}
        for index,key in enumerate(('columns','foreign_keys','primary_key')):
            status=('E' if meta[index]==other_meta[index] else 'D') if other_meta else ('F' if target else 'N')
            loc=c.js(['meta',name,key])
            yield loc,loc if other_meta else '',status,[]
        for j,row in enumerate(rows,1):
            if left:
                hit=by_pk.get(tuple(row[p] for p in left),())
                n=hit[0] if len(hit)==1 else None
            else:
                q=exact.get(row) if header==h else None
                n=q.popleft() if q else None
            if n is not None:
                rhs=rr[n-1]
                statuses=''.join('F' if f not in selected else ('E' if row[i]==rhs[selected[f]] else 'D') for i,f in enumerate(header))
            else:
                statuses=('R' if name in dst_tables else ('F' if target else 'N'))*len(header)
            yield c.js(['row',name,j]),c.js(['row',name,n]) if n is not None else '',statuses,[]
