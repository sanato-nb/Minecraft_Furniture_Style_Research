"""Extract and classify actual research observations with inspectable source locations."""
import ast
from collections import Counter
import csv
import json
from pathlib import Path
import re

from document_compare import TECHNICAL, semantic_lines
from ledger_compare import NAMED, valid_cell
from source_readback import rows_from_json

RESEARCH=re.compile(r'texture|pixel|uv|geometry|rgba|model|blockstate|mesh|face|render|source|텍스처|화소|모델|근거|형상|면|상속|렌더|원본|검증',re.I)
OPS=re.compile(r'next|scope|readme|사용|재현|진행|이관|준비|범위|단계|검증',re.I)
EVIDENCE_FIELDS=re.compile(r'(source|asset|path|sha|blob|verification|evidence|origin|status|provenance|grade|limit|boundary|runtime|scope|match)',re.I)
ATOMS=re.compile(r'^[+-]?[0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?$|^(?:\[|\{)|^(?:minecraft:|[^/]+/assets/)',re.I)


def observed_value(value):
    return isinstance(value,str) and 1<len(value)<270 and (ATOMS.search(value) or len(value)>9)


def table_sample(path,h,rows):
    if not rows:
        return None
    subjects=[i for i,f in enumerate(h) if f in NAMED or EVIDENCE_FIELDS.search(f)]
    measurements=[i for i,f in enumerate(h) if valid_cell(f,'x')]
    if not subjects and not measurements:
        return None
    observations=[]
    substantive=0
    for i in sorted({q*(len(rows)-1)//20 for q in range(21)}):
        row=rows[i]
        relevant=[j for j in measurements if observed_value(row[j])]
        anchors=[j for j in subjects if row[j] and observed_value(row[j])]
        if not relevant and not anchors:
            continue
        substantive+=bool(relevant)
        selected=[j for j in dict.fromkeys((*anchors[:3],*relevant[:6]))]
        observations.append((i+2,{h[j]:row[j][:180] for j in selected}))
    if not observations:
        return None
    category='MEASUREMENT' if substantive else 'PROVENANCE_OR_HISTORICAL_STATUS'
    return category, observations


def json_sample(obj):
    facts=[]
    stack=[((),obj)]
    while stack and len(facts)<12:
        prefix,item=stack.pop()
        if isinstance(item,dict):
            for k,v in item.items():
                loc=(*prefix,k)
                if not isinstance(v,(dict,list)) and (RESEARCH.search(k) or EVIDENCE_FIELDS.search(k)) and v not in ('',None):
                    if isinstance(v,(int,float,bool)) or isinstance(v,str) and 2<len(v)<240:
                        facts.append(('/'+'/'.join(map(str,loc)),v))
                if len(prefix)<5 and isinstance(v,(dict,list)):
                    stack.append((loc,v))
        elif isinstance(item,list):
            indices=sorted({0,len(item)//2,len(item)-1}) if item else []
            for j in reversed(indices):
                stack.append(((*prefix,j),item[j]))
    if not facts:
        return None
    category='MEASUREMENT_OR_SOURCE_OBSERVATION' if any(RESEARCH.search(k) for k,v in facts) else 'PROVENANCE_OR_HISTORICAL_STATUS'
    return category,facts[:9]


def document_review(path,lines):
    if not lines:
        return None
    relevant=list(semantic_lines(lines))
    if relevant:
        return 'RESEARCH_REPORT',[(n,line[:300]) for n,line in (relevant[:3]+relevant[-1:] if len(relevant)>3 else relevant)]
    selected=[]
    for i,line in enumerate(lines,1):
        if len(line)>30 and (RESEARCH.search(line) or OPS.search(line)) and not line.startswith(('http','[!')):
            selected.append((i,line[:220]))
    if not selected:
        return None
    is_operational=bool(re.search(r'next|progress|readme|handoff|reproduc|instructions|plan|scope',Path(path).stem,re.I))
    return ('OPERATIONS' if is_operational else 'PROVENANCE_OR_HISTORICAL_STATUS'), selected[:3]


def code_review(path,lines):
    text='\n'.join(lines)
    suffix=Path(path).suffix
    if suffix=='.py':
        try:
            root=ast.parse(text)
        except SyntaxError:
            return None
        claims=[]
        for stmt in root.body:
            if isinstance(stmt,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                callees=sorted({node.func.attr for node in ast.walk(stmt) if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)})
                claims.append((stmt.lineno,stmt.name,callees[:8]))
        if claims:
            return 'CODE_SCHEMA',claims[:6]
    elif suffix in {'.sql','.java','.sh','.js','.mcfunction','.svg'}:
        reason=re.compile(r'CREATE\s+(?:TABLE|VIEW)|\b(?:class|function|SELECT|INSERT|python|java|execute|setblock|summon|python3)\b|<svg',re.I)
        matches=[(i,line.strip()[:150]) for i,line in enumerate(lines,1) if reason.search(line)]
        if matches:
            return 'CODE_SCHEMA',matches[:6]
    return None


def run(inv,pending,io,bulk,out):
    selected=[]
    failures=[]
    for path in sorted(pending):
        r=inv[path]
        kind=r['format']
        p=Path(path)
        try:
            if kind=='TABLE':
                h,rows=bulk.table(bulk.inflate(path,p.read_bytes()),'\t' if bulk.file_format(path)=='.tsv' else ',')
                found=table_sample(path,h,rows)
            elif kind=='JSON':
                found=json_sample(bulk.json_bytes(path))
            elif kind=='TEXT':
                lines=p.read_text(encoding='utf-8-sig').splitlines()
                found=document_review(path,lines) if p.suffix in {'.md','.txt'} else code_review(path,lines)
            else:
                continue
        except (ValueError,UnicodeError,csv.Error,StopIteration,OSError) as error:
            failures.append((path,type(error).__name__,str(error)[:140]))
            continue
        if found:
            category,details=found
            selected.append((path,category,'SAMPLED_ACTUAL_RECORD_VALUES',io.js(details)))
    io.pack(out/'direct_review_observations.csv.gz','path category locator detail',selected)
    io.write(out/'direct_review_parse_hold.csv','path error detail',failures)
    return Counter(r[1] for r in selected)
