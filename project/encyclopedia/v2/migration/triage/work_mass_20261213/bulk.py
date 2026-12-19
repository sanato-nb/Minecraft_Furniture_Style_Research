"""Compare immutable public research ledgers and inspect the 06B read-only DB."""
from collections import Counter,defaultdict
import csv,difflib,gzip,hashlib,itertools,json,lzma,re,sqlite3,subprocess,sys,tempfile
from pathlib import Path
from reproduce_support import archive_audits, blob, dump, write
from element_canonical import compare as compare_element_coordinates

V=Path('project/encyclopedia/v2')
M=V/'migration'
O=M/'triage/work_mass_20261213'
BASE='009eeab4fa42e930d5a6c639054962aa25f55174'
SOURCE='6c1bafb67af2038d579595e4cb8a33c38200ecad'
REV='MC-ENC-MIGRATION-QUEUE-02A-WORK-MASS-1'
CANON='MC-ENC-06B-VANILLA-PRIMARY-1'
EMPTY='UNVERIFIED'
def read(p):
    with Path(p).open(encoding='utf-8-sig',newline='') as stream:
        yield from csv.DictReader(stream)
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def git(*a):return subprocess.check_output(['git',*a],text=True).strip()
def snapshot():
    inv={x['path']:x for x in read(V/'results/MC_ENC/04/research_file_inventory.csv')}
    tree={}
    for record in subprocess.check_output(['git','ls-tree','-rlz',BASE,'research']).split(b'\0'):
        if not record:continue
        tag,p=record.decode().split('\t',1)
        mode,kind,sha,size=tag.split()
        assert mode in ('100644','100755') and kind=='blob'
        tree[p]=(sha,int(size))
    assert len(inv)==2911 and tree=={p:(x['blob'],int(x['bytes'])) for p,x in inv.items()}
    assert git('rev-parse',BASE+':research')==git('rev-parse',SOURCE+':research')
    return inv
def file_format(p):
    parts=Path(p).suffixes
    if parts[-1:] in (['.xz'],['.gz']):
        parts=parts[:-1]
    return parts[-1] if parts else ''
def table(data,sep=','):
    lines=csv.reader(data.decode('utf-8-sig').splitlines(keepends=True),delimiter=sep,strict=True)
    h=tuple(next(lines)); rows=list(map(tuple,lines))
    if not h or '' in h or len(h)!=len(set(h)) or any(len(x)!=len(h) for x in rows):
        raise ValueError('empty or duplicate header, or irregular CSV record')
    return h,rows
def family(p):
    f=Path(p); stem=re.sub(r'(?i)\.csv(?:\.(?:xz|gz))?$','',f.name).lower()
    stem=re.sub(r'(?:_batch_?\d+(?:_of_\d+)?|_part_?\d+(?:_of_\d+)?)$','',stem)
    stem=re.sub(r'_(?:p[123]_)?all(?:_\d+)?$','',stem)
    stem=re.sub(r'_\d{2,6}$','',stem)
    context=tuple(x for x in f.parts[:-1] if not re.fullmatch(r'v\d+(?:[_-].*)?|entry_?\d+|batch_?\d+',x,re.I))
    return context,stem
# Ordered from narrow release-and-provenance identities to explicit ledger keys.
# A key must be nonempty, unique on both sides, and shared by at least one row.
KEYS=[('leaf_path','leaf_sha','provider_path','provider_sha','element_index','direction'),
      ('leaf_path','leaf_sha','element_index','direction'),
      ('blockstate_source_path','blockstate_source_sha','state_id','source_rule_index','alternative_index'),
      ('model_path','model_sha','element_index'),('model_path','model_sha'),
      ('source_path','source_git_blob_sha'),('source_path','expected_git_blob_sha'),
      ('texture_id','family','sha256'),('edition','game_version','source_path','sha256'),
      ('path','sha256'),('path','sha'),('case_id',),('sample_id',),('item_id',)]
def aligned(a,b,h,hh):
    for key in KEYS:
        if not set(key)<=set(h)&set(hh):continue
        ia=[h.index(k) for k in key];ib=[hh.index(k) for k in key]
        ka=[tuple(x[i] for i in ia) for x in a];kb=[tuple(x[i] for i in ib) for x in b]
        if not all(all(x) for x in itertools.chain(ka,kb)) or len(set(ka))!=len(a) or len(set(kb))!=len(b):continue
        loc={k:i for i,k in enumerate(kb,2)}
        if set(ka)&loc.keys():return key,[loc.get(k,0) for k in ka]
    return (),[]
def sqlite_info(data):
    with tempfile.NamedTemporaryFile() as f:
        f.write(data); f.flush()
        with sqlite3.connect(Path(f.name).as_uri()+'?mode=ro&immutable=1',uri=True) as db:
            if db.execute('pragma quick_check').fetchone()!=('ok',):raise ValueError('SQLite quick_check')
            schemas={}
            for name,sql in db.execute("select name,sql from sqlite_schema where type='table' and name not like 'sqlite_%' order by name"):
                q='"'+name.replace('"','""')+'"'
                headers=list(db.execute('pragma table_info('+q+')'))
                result=db.execute('select * from '+q)
                def cell(value):
                    if isinstance(value,bytes):return ['blob',value.hex()]
                    return [type(value).__name__,value]
                rows=Counter(hashlib.sha256(js([cell(v) for v in row]).encode()).hexdigest() for row in result)
                schemas[name]=(sql,headers,rows)
            return schemas
def inflate(p,b):
    if p.endswith('.xz'):return lzma.decompress(b)
    if p.endswith('.gz'):return gzip.decompress(b)
    return b

def json_bytes(p):
    text=inflate(p,Path(p).read_bytes()).decode('utf-8-sig')
    return json.loads(text) if file_format(p)=='.json' else [json.loads(z) for z in text.splitlines() if z.strip()]

def json_diff(a,b,path=()):
    if type(a) is not type(b):
        yield path,'TYPE_CHANGED'
    elif isinstance(a,dict):
        for k in sorted(a.keys()|b.keys()):
            child=(*path,k)
            if k not in a:yield child,'TARGET_ONLY'
            elif k not in b:yield child,'SOURCE_ONLY'
            else:yield from json_diff(a[k],b[k],child)
    elif isinstance(a,list):
        for i,(x,y) in enumerate(zip(a,b)):
            yield from json_diff(x,y,(*path,i))
        if len(a)!=len(b):yield path,('SOURCE_LIST_LONGER' if len(a)>len(b) else 'TARGET_LIST_LONGER')
    elif a!=b:
        yield path,'VALUE_CHANGED'

def describe(p,b):
    b=inflate(p,b)
    fmt=file_format(p)
    if fmt in ('.csv','.tsv'):
        h,rows=table(b,'\t' if fmt=='.tsv' else ',')
        return ('TABLE',len(rows),js(h)),(h,rows)
    if fmt in ('.sqlite','.db'):
        d=sqlite_info(b)
        return ('SQLITE',sum(sum(x[2].values()) for x in d.values()),js({k:[x[1],sum(x[2].values())] for k,x in d.items()})),d
    if fmt in ('.json','.jsonl'):
        def unique(pairs):
            d=dict(pairs)
            if len(d)!=len(pairs):raise ValueError('duplicate JSON key')
            return d
        def decode(s):return json.loads(s,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
        s=b.decode('utf-8-sig')
        d=decode(s) if fmt=='.json' else [decode(z) for z in s.splitlines() if z.strip()]
        return ('JSON',len(d) if isinstance(d,(list,dict)) else 1,js(sorted(d) if isinstance(d,dict) else [type(d).__name__])),(type(d).__name__,hashlib.sha256(js(d).encode()).hexdigest())
    if fmt in ('.md','.txt','.py','.sql','.js','.sh','.java','.svg','.mcfunction'):
        lines=b.decode('utf-8-sig').splitlines(keepends=True)
        return ('TEXT',len(lines),''),lines if fmt in ('.md','.txt') else None
    if b.startswith(b'\x89PNG\r\n\x1a\n') and len(b)>=24:
        return ('VISUAL',0,f'{int.from_bytes(b[16:20],"big")}x{int.from_bytes(b[20:24],"big")}'),None
    if b.startswith(b'\xff\xd8'):return ('VISUAL',0,'JPEG SOI'),None
    return ('OTHER',0,''),None

def canonical(inv,tables,path):
    h=hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
    assert h=='cdf04fd7a434d1baa30fb869a3ac36843c95c9a709b812477e0ee517866531db'
    connection=sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    assert connection.execute('pragma integrity_check').fetchone()==('ok',)
    assert not connection.execute('pragma foreign_key_check').fetchall()
    count=connection.execute('select count(*) from mc_item where revision=?',(CANON,)).fetchone()[0]
    assert count==56714
    catalog=connection.execute('select path,blob from mc_source_file').fetchall()
    evidence=defaultdict(lambda:defaultdict(list))
    for p,b,loc,field,item,payload in connection.execute('''
        select s.path,s.blob,l.locator,e.field_path,i.item_id,i.payload
        from mc_item_evidence e join mc_source_locator l on l.id=e.locator_id
        join mc_source_file s on s.id=l.source_id join mc_item i on i.revision=e.revision and i.item_id=e.item_id
        where e.revision=? order by s.path,l.locator,e.field_path,i.item_id''',(CANON,)):
        if p in tables and b==inv[p]['blob']:
            ordinal=json.loads(loc).get('csv_record_ordinal')
            if isinstance(ordinal,int):
                value=json.loads(payload).get(field)
                if isinstance(value,dict):evidence[p][ordinal+1].append((item,field,value))
    sys.path.insert(0,str((V/'db').resolve()))
    from publish_vanilla_06b import convert
    conversions=Counter()
    output=[];residual=[];summary={}
    for p,b in catalog:
        if p not in tables or b!=inv[p]['blob']:
            output.append((p,b,'PROVENANCE_ONLY',0,0,0,0,0,0,0));continue
        headers,rows=tables[p]; n=Counter()
        assert evidence[p].keys()<=set(range(2,len(rows)+2))
        for number,row in enumerate(rows,2):
            refs=evidence[p].get(number,[])
            n['locator_rows']+=bool(refs)
            for field,value in zip(headers,row):
                vals=[data[field] for _,_,data in refs if field in data]
                # Pinned 06A's documented conversion sends only empty string to JSON null.
                expected=convert(field,value if value!='' else None,conversions)
                state=('EXACT' if any(type(v) is str and v==value for v in vals)
                    else 'EMPTY_ENCODED_AS_NULL' if value=='' and None in vals
                    else 'DOCUMENTED_TYPED_CONVERSION' if any(js(v)==js(expected) for v in vals)
                    else 'DIFFERS_IN_LINKED_PAYLOAD' if vals else 'FIELD_ABSENT_IN_LINKED_PAYLOAD' if refs else 'ROW_LOCATOR_ABSENT')
                n[state]+=1
                if state not in ('EXACT','EMPTY_ENCODED_AS_NULL','DOCUMENTED_TYPED_CONVERSION'):
                    residual.append((p,number,field,state))
        assert sum(v for k,v in n.items() if k!='locator_rows')==len(headers)*len(rows)
        n['rows']=len(rows);summary[p]=n
        state='PARTIAL_LINKED_PAYLOAD' if any(n[k] for k in ('DIFFERS_IN_LINKED_PAYLOAD','FIELD_ABSENT_IN_LINKED_PAYLOAD','ROW_LOCATOR_ABSENT')) else 'ALL_FIELDS_CONFIRMED_AT_DIRECT_LOCATORS'
        output.append((p,b,state,len(rows),n['locator_rows'],n['EXACT'],n['EMPTY_ENCODED_AS_NULL'],n['DOCUMENTED_TYPED_CONVERSION'],n['FIELD_ABSENT_IN_LINKED_PAYLOAD']+n['ROW_LOCATOR_ABSENT'],n['DIFFERS_IN_LINKED_PAYLOAD']))
    write(O/'canonical_readback.csv','path blob state source_rows rows_with_evidence exact_fields documented_empty_to_null documented_typed_conversion absent_at_direct_locator different_at_direct_locator',output)
    compact=defaultdict(list)
    for p,n,f,state in residual:compact[p,n].append([f,state])
    write(O/'canonical_residual.csv','path source_record field_states',((p,n,js(fields)) for (p,n),fields in compact.items()))
    return h,summary,output

def main():
    O.mkdir(exist_ok=True)
    inv=snapshot()
    prior,prior_sources,prior_targets,prior_full,old_alias,hash_only,triage=archive_audits(M,inv)
    tables={}; docs={}; objects={}; sql={}; struct={}; hashes=defaultdict(list); errors={}
    for p,item in inv.items():
        raw=Path(p).read_bytes()
        assert len(raw)==int(item['bytes']) and blob(raw)==item['blob'],p
        hashes[hashlib.sha256(raw).hexdigest()].append(p)
        try: meta,value=describe(p,raw)
        except (UnicodeError,ValueError,csv.Error,StopIteration,lzma.LZMAError,OSError,EOFError,sqlite3.Error,RecursionError) as e:
            errors[p]=f'{type(e).__name__}: {e}'
            struct[p]=('PARSE_HOLD',0,'');continue
        struct[p]=meta
        mapping={'TABLE':tables,'TEXT':docs,'JSON':objects,'SQLITE':sql}.get(meta[0])
        if mapping is not None and value is not None:mapping[p]=value

    content=set(prior); sources=set(prior_sources); targets=set(prior_targets)
    complete=set(prior_full); partial=set(prior)-complete
    new_alias={}; comparison=[]; residual=[]; holds=[]; distinct=[]; history=[]; conflict=[]
    for sha,paths in hashes.items():
        if len(paths)<2:continue
        assert len({inv[p]['blob'] for p in paths})==1
        target=min(paths,key=lambda p:(p in old_alias, p not in prior, p))
        for p in paths:
            if p!=target and p not in old_alias:
                new_alias[p]=(target,'BYTE_IDENTICAL_SHA256_AND_GIT_BLOB')
    for p,problem in errors.items():holds.append((p,'', 'PARSE_HOLD',problem))
    groups=defaultdict(list)
    for p in tables:groups[family(p)].append(p)
    # Expand beyond filenames by looking up exact full-row anchors in phase/schema groups.
    schemas=defaultdict(list)
    for p,(h,rows) in tables.items():
        if len(h)>=3 and rows:
            schemas[(inv[p]['stage'],tuple(sorted(h)))].append(p)
    neighboring=defaultdict(set)
    for (_,columns),pp in schemas.items():
        if len(pp)<2:continue
        anchors=defaultdict(set)
        sample={}
        for p in pp:
            h,rows=tables[p]
            positions=[h.index(k) for k in columns]
            sample[p]={tuple(rows[i][j] for j in positions) for i in {n*(len(rows)-1)//15 for n in range(16)}}
            for anchor in sample[p]:anchors[anchor].add(p)
        # Check anchors against all rows so disjoint report ordering does not hide overlaps.
        hits=defaultdict(Counter)
        for q in pp:
            h,rows=tables[q]
            positions=[h.index(k) for k in columns]
            for row in rows:
                value=tuple(row[j] for j in positions)
                for p in anchors.get(value,()):
                    if p!=q:hits[p][q]+=1
        for p in pp:
            for q,n in hits[p].most_common(8):
                if n>=min(2,len(sample[p])):neighboring[p].add(q)
    for p in sorted(tables):
        group=sorted(set(groups[family(p)])|neighboring[p])
        if len(group)<2:continue
        if p in prior or p in old_alias or p in new_alias:continue
        h,a=tables[p]
        if not a:continue
        best=None
        for q in group:
            if q==p or q in old_alias or q in new_alias:continue
            hh,b=tables[q]
            if not b:continue
            common=[k for k in h if k in hh]
            if not common:continue
            ia=[h.index(k) for k in common];ib=[hh.index(k) for k in common]
            ar=[tuple(row[i] for i in ia) for row in a];br=[tuple(row[i] for i in ib) for row in b]
            n=sum((Counter(ar)&Counter(br)).values())
            k,m=aligned(a,b,h,hh)
            keyed=sum(bool(x) for x in m)
            if not n and not keyed:continue
            score=(int(n==len(a) and len(common)==len(h)),int(bool(keyed)),max(keyed,n)/len(a),len(common),len(b),q)
            if best is None or score>best[0]:best=(score,q,common,n,k,m,ar,br)
        if best is None:
            holds.append((p,'','NO_VERIFIED_ROW_PAIR','Exact shared-column row or approved unique key did not match within ledger family'))
            continue
        _,q,common,n,key,match,ar,br=best
        hh,b=tables[q]; target_index={x:i for i,x in enumerate(hh)}
        full=n==len(a) and len(common)==len(h)
        acceptable_target=('all' in Path(q).stem.lower() and (bool(key) or set(h)==set(hh))
            and len(b)>len(a) and Path(q).parent==Path(p).parent and len(a)>1 and family(p)==family(q))
        if full and acceptable_target and q not in old_alias and q not in new_alias:
            new_alias[p]=(q,'FULL_EXACT_MULTISET_IN_EXPLICIT_SAME_DIRECTORY_AGGREGATE')
        state='FULL_FIELD_PROJECTION' if full else 'PARTIAL_EXACT_KEYED' if key else 'PARTIAL_LITERAL_ROW_OVERLAP'
        if full:complete.add(p)
        else:partial.add(p)
        # Without an approved unique key, only exact full-column/shared-column tuple occurrence is aligned.
        if not key:
            occurrences=defaultdict(list)
            for j,row in reversed(list(enumerate(br,2))):occurrences[row].append(j)
            match=[occurrences[x].pop() if occurrences[x] else 0 for x in ar]
        field_count=0; different_count=0
        for i,(row,j) in enumerate(zip(a,match),2):
            if not j:
                residual.append((p,i,q,'','*','NO_MATCHED_ROW'))
                field_count+=len(h)
                continue
            fields=[k for k,val in zip(h,row) if k not in target_index or b[j-2][target_index[k]]!=val]
            missing=[k for k in fields if k not in target_index]
            different=[k for k in fields if k in target_index]
            if missing:residual.append((p,i,q,j,js(missing),'FIELD_ABSENT'))
            if different:residual.append((p,i,q,j,js(different),'DIFFERENT_VALUE_OR_REPRESENTATION'))
            field_count+=len(fields);different_count+=len(different)
        if field_count and full:
            raise AssertionError((p,q,'keyed and exact-multiset projections disagree'))
        if field_count:distinct.append((p,q,field_count,'RESIDUAL_RELATIVE_TO_REPRESENTATIVE','residual.csv.gz'))
        if different_count:conflict.append((p,q,different_count,'UNADJUDICATED_VALUE_OR_REPRESENTATION_DIFF','residual.csv.gz'))
        if field_count and group and p.rsplit('/',1)[0]!=q.rsplit('/',1)[0]:
            history.append((p,q,field_count,'REVISION_DIFFERENCES_REQUIRE_CONTEXT'))
        comparison.append((p,q,state,len(a),len(b),len(h),len(common),n,sum(bool(x) for x in match),field_count,js(key)))
        content.update((p,q));sources.add(p);targets.add(q)
    doc_comparisons=[];json_changes=[]
    for dataset in (docs,objects):
        g=defaultdict(list)
        for p in dataset:g[family(p)].append(p)
        for pp in g.values():
            for p,q in zip(sorted(pp),sorted(pp)[1:]):
                if p in old_alias or p in new_alias or inv[p]['blob']==inv[q]['blob']:continue
                a,b=dataset[p],dataset[q]
                if dataset is docs:
                    if len(a)+len(b)>12000:continue
                    sm=difflib.SequenceMatcher(a=a,b=b,autojunk=False)
                    blocks=[(tag,i+1,j,k+1,l) for tag,i,j,k,l in sm.get_opcodes() if tag!='equal']
                    state='DOCUMENT_EXACT_LINE_DIFF'
                    doc_comparisons.append((p,q,state,js(blocks)))
                    if blocks:history.append((p,q,len(blocks),'DOCUMENT_CHANGED_LINE_RANGES'))
                else:
                    state='JSON_PARSED_EQUAL' if a==b else 'JSON_PARSED_VALUES_DIFFER'
                    changes=Counter();examples=[]
                    if a!=b:
                        for path,change in json_diff(json_bytes(p),json_bytes(q)):
                            changes[change]+=1
                            if len(examples)<100:examples.append([path,change])
                    if changes:json_changes.append((p,q,js(changes),js(examples)))
                    doc_comparisons.append((p,q,state,''))
                content.update((p,q));sources.add(p);targets.add(q);partial.update((p,q))

    db_comparisons=[]
    for p,q in itertools.combinations(sorted(sql),2):
        if not (sql[p].keys() & sql[q].keys()):continue
        fa,fb=sql[p],sql[q]
        for name in sorted(fa.keys()|fb.keys()):
            a=fa.get(name);b=fb.get(name)
            if a is None or b is None:
                db_comparisons.append((p,q,name,'TABLE_ONE_SIDE_ONLY',sum(a[2].values()) if a else 0,sum(b[2].values()) if b else 0,0))
                continue
            state='TYPED_ROW_MULTISET' if a[1]==b[1] else 'COLUMN_SCHEMA_DIFF'
            db_comparisons.append((p,q,name,state,sum(a[2].values()),sum(b[2].values()),sum((a[2]&b[2]).values()) if a[1]==b[1] else 0))
        content.update((p,q));sources.add(p);targets.add(q);partial.update((p,q))

    canonical_sha,canon,canon_output=canonical(inv,tables,Path(sys.argv[1]))
    direct_ok=0
    for p,b,state,*_ in canon_output:
        if p in inv and inv[p]['blob']==b and p in canon:
            content.add(p);direct_ok+=1
            if state=='ALL_FIELDS_CONFIRMED_AT_DIRECT_LOCATORS':complete.add(p)
            else:partial.add(p)
    face_readback=compare_element_coordinates(sys.argv[1],M,O)
    sources.update(canon)
    sources.update(face_readback['files'])
    canonical_registered={p:(b,s) for p,b,s,*_ in canon_output}
    canonical_states={}
    for p in inv:
        old=triage[p][1]
        direct=canonical_registered.get(p)
        canonical_states[p]=direct[1] if direct and direct[0]==inv[p]['blob'] else (
            'PARTIAL_FACE_COORDINATES_CONFIRMED' if face_readback['files'].get(p,{}).get('COORDINATES_MATCH_IN_FACE') else
            'NO_EXPLICIT_ELEMENT_RECORD_OR_SOURCE_PATH' if p in prior and re.search(r'/phase_1-2-B/entry\d+/ELEMENTS(?:_P[123]_ALL)?\.csv$',p)
            else 'PRIVATE_REPORTED' if old in ('PRIVATE_AUDIT_REPORTED','PRIVATE_RESIDUAL_REPORTED') else EMPTY)
    all_alias=old_alias|new_alias
    byte_checked=hash_only|{p for paths in hashes.values() if len(paths)>1 for p in paths}
    assert not all_alias.keys()-inv.keys()
    remaining=[p for p in inv if p not in content and p not in all_alias]
    pending={p for p in inv if triage[p][0]=='PRIMARY_REVIEW' and p not in all_alias}
    unfinished=[p for p in inv if p not in all_alias and (p not in complete or canonical_states[p]!='ALL_FIELDS_CONFIRMED_AT_DIRECT_LOCATORS')]
    errors={p:r for p,r in errors.items()}
    write(O/'file_status.csv','path git_blob_sha1 bytes stage prior_class queue format records_or_lines content_scope reread_excluded canonical_status',(
        (p,inv[p]['blob'],inv[p]['bytes'],inv[p]['stage'],triage[p][1],triage[p][0],struct[p][0],struct[p][1],
        'FULL_SOURCE_FIELDS' if p in complete else 'PARTIAL_OR_TARGET_COMPARISON' if p in content else 'BYTE_DUPLICATE_CHECK' if p in byte_checked else 'STRUCTURE_OR_SIGNATURE_ONLY',
        int(p in all_alias),canonical_states[p]) for p in inv))
    write(O/'structure.csv','path document_structure',((p,x[2]) for p,x in struct.items() if x[2]))
    write(O/'reread_exclusions.csv','source_path source_blob target_path target_blob basis',(
        (p,inv[p]['blob'],q,inv[q]['blob'],basis) for p,(q,basis) in sorted(all_alias.items())))
    write(O/'representative_links.csv','source_path target_path comparison source_rows target_rows source_fields common_fields exact_multiset_overlap aligned_rows residual_fields key',comparison)
    write(O/'residual.csv','source_path source_record target_path target_record source_fields state',residual)
    write(O/'independent_candidates.csv','source_path representative residual_cells scope location',distinct)
    write(O/'conflicts.csv','source_path representative differing_fields state location',conflict)
    write(O/'history.csv','source_path representative changed_items scope',history)
    write(O/'hold.csv','source_path representative reason detail',holds)
    write(O/'document_json_comparison.csv','source_path target_path state changed_line_ranges_old_and_new',doc_comparisons)
    write(O/'json_field_differences.csv','source_path target_path difference_counts sample_paths_and_states',json_changes)
    write(O/'historical_sqlite_comparison.csv','source_path target_path table_name state source_rows target_rows exact_typed_rows',db_comparisons)
    write(O/'unfinished.csv','path next_content_action canonical_status',(
        (p,'CONTENT_COMPARISON_NEEDED' if p in remaining else 'FOLLOW_UP_PARTIAL_OR_REPRESENTATIVE' if p not in complete else 'CANONICAL_VALUE_READBACK_NEEDED',canonical_states[p])
        for p in unfinished))
    audit=dict(revision=REV,baseline=BASE,source_commit=SOURCE,total=2911,listed=2911,blob_verified=2911,
        baseline_content=len(prior),content_compared=len(content),unique_directional_sources=len(sources),unique_directional_targets=len(targets),complete_source_field_comparison=len(complete),
        partial_or_target_only=len(content-complete),byte_duplicate_check_only=len(byte_checked-content),
        content_or_duplicate_hash=len(content|byte_checked),without_content=len(inv)-len(content),
        previous_primary_excluded=sum(triage[p][0]=='PRIMARY_REVIEW' for p in old_alias),
        primary_excluded=sum(triage[p][0]=='PRIMARY_REVIEW' for p in all_alias),primary_remaining=len(pending),
        new_exclusions=len(new_alias),all_exclusions=len(all_alias),csv_pairs=len(comparison),
        docs_json_pairs=len(doc_comparisons),json_pairs_with_field_diffs=len(json_changes),historical_sqlite_files=len(sql),historical_sqlite_table_pairs=len(db_comparisons),
        residue_fields=sum(r[9] for r in comparison),independent_candidate_paths=len(distinct),
        semantic_independent_confirmed=0,conflict_candidate_paths=len(conflict),held_unique_paths=len({x[0] for x in holds}),
        format_counts=Counter(x[0] for x in struct.values()),format_errors=errors,unfinished_paths=len(unfinished),
        canonical=dict(revision=CANON,sha256=canonical_sha,records=56714,source_registry_rows=len(canon_output),
        direct_field_sources=direct_ok,counts_by_status=Counter(canonical_states.values()),
        exact_fields=sum(x['EXACT'] for x in canon.values()),documented_empty_as_null=sum(x['EMPTY_ENCODED_AS_NULL'] for x in canon.values()),
        documented_typed_value_matches=sum(x['DOCUMENTED_TYPED_CONVERSION'] for x in canon.values()),
        fields_absent_in_direct_payload=sum(x['FIELD_ABSENT_IN_LINKED_PAYLOAD'] for x in canon.values()),
        fields_without_direct_row_locator=sum(x['ROW_LOCATOR_ABSENT'] for x in canon.values()),
        differing_values_in_direct_payload=sum(x['DIFFERS_IN_LINKED_PAYLOAD'] for x in canon.values()),
        element_source_paths_without_explicit_element_record=13, element_sources_with_partial_face_coordinates=sum(s=='PARTIAL_FACE_COORDINATES_CONFIRMED' for s in canonical_states.values()),
        element_face_coordinate_readback=face_readback['rows'],whole_file_migration_certified=0))
    for name in ('structure','residual','canonical_residual','json_field_differences','element_face_readback'):
        csv_path=O/(name+'.csv')
        output=csv_path.with_suffix('.csv.gz')
        with output.open('wb') as raw, gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as compressed:
            compressed.write(csv_path.read_bytes())
        assert gzip.decompress(output.read_bytes())==csv_path.read_bytes()
        csv_path.unlink()
    audit['stage_breakdown']={stage:dict(total=sum(x['stage']==stage for x in inv.values()),
        content=sum(inv[p]['stage']==stage for p in content),uncompared_queue=sum(inv[p]['stage']==stage for p in pending-content))
        for stage in sorted({x['stage'] for x in inv.values()})}
    dump(O/'audit.json',audit)
    print(json.dumps({k:v for k,v in audit.items() if k!='format_errors'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
