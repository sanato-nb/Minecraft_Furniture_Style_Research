"""Compare substantive observations in related reports and structured receipts."""
import ast
from collections import Counter, defaultdict
import difflib
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re

from ledger_compare import scope

REPORT_SUFFIXES={'.md','.txt'}
NUMBER=re.compile(r'(?<![\w.,/-])(?:[1-9][0-9]{0,2}(?:,[0-9]{3})+|[0-9]+)(?![\d.,%/-])')
METRICS={
    'model':r'(?<!role_)(?:model|모델|리프|leaf)',
    'blockstate':r'(?:block.?state|블록[ -]?상태|블록스테이트)',
    'png':r'(?:\bpng|_png|png_|텍스처 png)',
    'pixel':r'(?:pixel|화소|픽셀)',
    'uv':r'(?:\buv|_uv|uv_|자외선)',
    'alpha':r'(?:alpha|알파|투명도)',
    'face':r'(?:face|면[\s의을이]|[\d*]면\b)',
    'element':r'(?:element|요소|직육면체)',
    'slot':r'(?:slot|슬롯)',
    'texture':r'(?:texture|텍스처)',
    'row':r'(?:\brows?\b|_rows?|행\b|레코드)',
    'rotation':r'(?:rotat|회전)',
    'path':r'(?:path|경로)',
    'parent':r'(?:parent|provider|부모|제공자)',
    'frame':r'(?:frame|프레임)',
    'animation':r'(?:animation|애니메이션)',
    'shader':r'(?:shader|셰이더)',
    'applied':r'(?:applied|application|apply|적용)',
}
QUAL={
    'source':r'(?:original|source|원본|출처)',
    'unique':r'(?:unique|distinct|고유|서로 다른)',
    'explicit':r'(?:explicit|명시)',
    'implicit':r'(?:implicit|키 부재|명시되?지 않|생략)',
    'absolute_new':r'(?:\bnew\b|new_|신규|새로|새 )',
    'read':r'(?:read|reopen|직접 읽|직접 조회|재조회)',
    'matches':r'(?:match|일치|합치)',
    'missing':r'(?:missing|absent|unresolved|미해결|미확정|누락|없음)',
    'runtime':r'(?:runtime|ingame|런타임|인게임|실제 게임|엔진)',
    'static':r'(?:static|정적)',
    'verified':r'(?:verif|certifi|확인|검증)',
    'rotated':r'(?:rotat|회전)',
    'fixed':r'(?:fixed|pinned|고정)',
}
METRICS={k:re.compile(v,re.I) for k,v in METRICS.items()}
QUAL={k:re.compile(v,re.I) for k,v in QUAL.items()}
LIMITS=re.compile(r'(업로드하지|그대로|향후|다음 단계|제작 없음|안전 기준|계획|저작권|제외 범위|새 렌더 검증을 하지)',re.I)
TECHNICAL=re.compile(r'(?:\b(?:png|uv|rgba|model|blockstate|multipart|variants?|sha256|texture|shader)\b|텍스처|모델|좌표|요소|화소|회전|슬롯|아틀라스|블록상태|상속|렌더)',re.I)
MARKDOWN_LINK=re.compile(r'\]\(([^)]+)\)')


def labels(text, patterns):
    return {k for k,p in patterns.items() if p.search(text)}


def tokens(text):
    return re.findall(r'[a-z][a-z0-9_-]+|[가-힣]{2,}',text.lower())


def semantic_lines(lines):
    for num,line in enumerate(lines,1):
        line=MARKDOWN_LINK.sub(']',line).strip()
        line=re.sub(r'[\x60*]+','',line)
        if (len(line)<62 or not TECHNICAL.search(line) or LIMITS.search(line) or line.startswith('#')
            or len(set(tokens(line)))<10):
            continue
        if not (any(int(m.group().replace(',',''))>=4 for m in NUMBER.finditer(line))
                or re.search(r'(?:(?:[a-z0-9_]+:)?(?:assets|block|item|textures)/)[a-z0-9_/.]+',line)):
            continue
        yield num,' '.join(line.split())


def number_claims(lines):
    claims=[]
    for i,line in enumerate(lines,1):
        plain=MARKDOWN_LINK.sub(']',line.replace('*','').replace(chr(96),''))
        if plain.startswith(('#','>')) or LIMITS.search(plain) or len(plain)>1200:
            continue
        for match in NUMBER.finditer(plain):
            number=int(match.group().replace(',',''))
            if number<4:
                continue
            left=plain[max(0,match.start()-53):match.start()]
            right=plain[match.end():match.end()+25]
            snippet=(' '.join((left+' '+right).strip().split()))
            near=right[:12]
            if re.search(r'^\s*(?:[x×]|px|%|버전|일\b|KST)',near):
                continue
            concepts=labels(snippet,METRICS)
            qualifiers=labels(snippet,QUAL)
            if concepts and qualifiers:
                claims.append((i,number,concepts,qualifiers,snippet))
    return claims


def json_claims(data):
    stack=[((),data)]
    while stack:
        prefix,node=stack.pop()
        if not isinstance(node,dict):
            continue
        for field,value in sorted(node.items(),reverse=True):
            location=(*prefix,field)
            if isinstance(value,dict) and len(location)<4:
                stack.append((location,value))
            elif type(value) is int and value>=4 and not re.search(r'(?:sha|version|date|index|offset|range|percent)',field,re.I):
                full=' '.join(location)
                concepts=labels(full,METRICS)
                qualities=labels(full,QUAL)
                if concepts and qualities:
                    yield '/'+ '/'.join(location),value,concepts,qualities


def json_models(data):
    """Limit exact-format equality to nonempty captured research content."""
    if isinstance(data,dict):
        for k in ('records','rows','models','observations','sources','blockstates','elements','features','faces'):
            v=data.get(k)
            if isinstance(v,(list,dict)) and v:
                return True
        return sum(1 for _ in json_claims(data))>=2
    return isinstance(data,list) and len(data)>1 and isinstance(data[0],dict)


def run(inventory, pending, io, bulk, out):
    report={}
    recorded={}
    sibling=defaultdict(list)
    equal_json=defaultdict(list)
    equal_text=defaultdict(list)
    same_lines=defaultdict(list)
    ast_groups=defaultdict(list)
    for p,row in sorted(inventory.items()):
        fmt=row['format']
        path=Path(p)
        if fmt=='TEXT':
            if path.suffix in REPORT_SUFFIXES:
                lines=path.read_text(encoding='utf-8-sig').splitlines()
                report[p]=lines
                sibling[path.parent].append(p)
                if list(semantic_lines(lines)):
                    exact=hashlib.sha256('\n'.join(lines).encode()).hexdigest()
                    equal_text[scope(p),exact].append(p)
                for loc,value in semantic_lines(lines):
                    same_lines[scope(p),value].append((p,loc))
            elif path.suffix=='.py':
                try:
                    code=ast.parse(path.read_text(encoding='utf-8-sig'))
                except (SyntaxError,UnicodeError):
                    continue
                if len([x for x in ast.walk(code) if isinstance(x,ast.stmt)])>=12:
                    digest=hashlib.sha256(ast.dump(code,include_attributes=False).encode()).hexdigest()
                    ast_groups[scope(p),digest].append(p)
        elif fmt=='JSON':
            try:
                obj=bulk.json_bytes(p)
            except (ValueError,UnicodeError):
                continue
            recorded[p]=obj
            sibling[path.parent].append(p)
            if json_models(obj):
                digest=hashlib.sha256(io.js(obj).encode()).hexdigest()
                equal_json[scope(p),digest].append(p)

    pairs={}
    details=[]
    states={}
    def add(a,b,status,category,n,detail):
        if a==b or not ({a,b}&pending):
            return
        if status=='FULL_SOURCE_FIELDS':
            states[a]=states[b]=status
        else:
            states.setdefault(a,status)
            states.setdefault(b,status)
        pairs[a,b,category]=(a,b,status,category,n,detail)

    for collection,state,cat in ((equal_json,'FULL_SOURCE_FIELDS','PARSED_JSON_EQUAL'),
                                 (equal_text,'FULL_SOURCE_FIELDS','EXACT_TEXT_LINES_EQUAL'),
                                 (ast_groups,'PARTIAL_OR_TARGET_COMPARISON','IDENTICAL_PYTHON_AST')):
        for matches in collection.values():
            if len(matches)>1:
                target=min(matches,key=lambda p:(p in pending,p))
                for p in matches:
                    if p!=target:
                        add(p,target,state,cat,1,'entire typed body or syntax compared within the same study family')
    overlaps=defaultdict(list)
    for (_,line),hits in same_lines.items():
        for (a,n),(b,m) in combinations(sorted(set(hits)),2):
            if a!=b and ({a,b}&pending):
                overlaps[a,b].append((n,m,line))
    for (a,b),matches in sorted(overlaps.items()):
        substantive={match[2] for match in matches}
        if len(substantive)<2:
            continue
        add(a,b,'PARTIAL_OR_TARGET_COMPARISON','IDENTICAL_RESEARCH_STATEMENTS',len(substantive),'match of independent technical sentences within same research family')
        details.extend((a,str(i),b,str(j),'IDENTICAL_RESEARCH_STATEMENT',line) for i,j,line in matches)

    for p,lines in report.items():
        folder=Path(p).parent
        claimset=number_claims(lines)
        if not claimset:
            continue
        pfiles=[q for q in sibling[folder] if q in recorded and ({p,q}&pending)]
        for q in pfiles:
            indexed=defaultdict(list)
            for j,n,concepts,qual in json_claims(recorded[q]):
                indexed[n].append((j,concepts,qual))
            found=[]
            for i,n,c,qual,snippet in claimset:
                for j,d,qset in indexed.get(n,()):
                    same_subject=c&d
                    same_qualifiers=qual&qset
                    if not same_subject or not same_qualifiers or bool({'implicit','explicit','missing','runtime'}&(qset^qual)):
                        continue
                    if len(d)>1 and not d<=c:
                        continue
                    if len(same_subject)+len(same_qualifiers)<3:
                        continue
                    found.append((i,j,n,same_subject,same_qualifiers,snippet))
            # Two distinct numeric claims must be uniquely anchored on both sides.
            by_number=defaultdict(list)
            for hit in found:
                by_number[hit[2]].append(hit)
            exact=[v[0] for n,v in sorted(by_number.items()) if len({(r[0],r[1]) for r in v})==1]
            if len(exact)<2:
                continue
            add(p,q,'PARTIAL_OR_TARGET_COMPARISON','LOCAL_REPORT_TYPED_NUMERIC_CLAIMS',len(exact),'two or more uniquely matched numeric claims with unit and scope qualifiers')
            details.extend((p,str(i),q,j,'SCOPED_NUMERIC_CLAIM',io.js([n,sorted(c),sorted(qu),snip]))
                           for i,j,n,c,qu,snip in exact)
    io.write(out/'document_links.csv','source_path target_path verdict evidence_type matches basis',sorted(pairs.values()))
    io.sliced(out,'document_evidence','source_path source_locator target_path target_locator evidence_type evidence',details)
    return states,pairs,report,recorded
