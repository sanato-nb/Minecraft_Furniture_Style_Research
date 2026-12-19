"""Find actual row projections across ledgers using scoped inverted indexes."""
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re

from source_readback import SHA, rows_from_json

COMMON_ALIASES = {
    'full_source_path':'source_path','leaf_full_source_path':'leaf_path',
    'leaf_git_blob_sha':'leaf_sha','source_git_blob_sha1':'source_git_blob_sha',
    'source_git_blob_sha':'source_git_blob_sha','model_git_blob_sha':'model_sha',
    'model_git_sha':'model_sha','model_git_sha1':'model_sha','blockstate_git_blob_sha':'blockstate_sha',
    'blockstate_source_path':'blockstate_path','blockstate_source_sha':'blockstate_sha',
    'face_direction':'direction','original_element_index':'element_index',
}
ID_LIST = (
    ('source_path','source_git_blob_sha'),('source_path','git_blob_sha'),('source_path','source_sha'),
    ('source_path','git_blob_sha1'),('source_path','sha'),('source_path','sha256'),
    ('path','git_blob_sha'),('path','git_blob_sha1'),('path','sha'),('path','source_sha'),
    ('path','sha256'),('path','expected_sha'),('path','expected_git_sha'),
    ('model_path','model_sha'),('leaf_path','leaf_sha'),('provider_path','provider_sha'),
    ('blockstate_path','blockstate_sha'),('texture_id','sha256'),
    ('texture_id','source_sha'),('texture_id','v4_historical_sha256'),
    ('png_path','png_sha'),('texture','sha256'),
)
PATH_ROLE = {
    'source_path':'asset','path':'asset','model_path':'model','leaf_path':'model',
    'provider_path':'provider','blockstate_path':'blockstate','texture_id':'texture',
    'texture':'texture','png_path':'asset',
}
QUALIFIERS = {
    'element_index','direction','face','local_face','world_face','slot','texture_slot','frame','frame_index',
    'case_id','sample_id','state_id','rule_index','option_index','alternative_index','source_rule_index',
    'variant','variant_key','property','properties','assignment','rotation_x','rotation_y','x','y',
    'index','neighbor_rot_ccw_deg','scope','mod','mod_version','measurement_method','evidence_type',
    'side','variant_property','element','part_order','role','publisher','minecraft','game_version',
}
NAMED = ('texture_id','item_id','mcell_id','leaf_path','model_path','model_id','model_ref','blockstate_path',
         'state_id','resource_id','source_path','asset_relative_path','png_path','path','case_id',
         'texture','model','block','leaf','source_model','blockstate','provider_path','sample_id')
KEY_FIELDS=set(NAMED)|{f for profile in ID_LIST for f in profile}
ADMIN = re.compile(r'(?:^|_)(?:sha\d*|hash|blob|path|id|status|verified|verification|priority|runtime|scope|note|index|version|edition|date|commit|url|ordinal|line|key|ref|entry|stage|check|source|evidence|matched|pass|kind)(?:_|$)',re.I)
EVIDENCE = re.compile(r'(element|geometry|pixel|alpha|rgba|width|height|opaque|transparent|uv|face|parent|rotation|texture|bounding|bbox|color|bounds|model|condition|selector|apply|terminal|sample|dimension|bytes|lineage|variant|part|frame|luma|density|shape|layout|seam|count)',re.I)


def scope(path):
    parts=Path(path).parts
    if 'by_stage' in parts:
        return '/'.join(parts[:parts.index('by_stage')+2])
    if len(parts)>2 and re.match(r'v\d+',parts[2]):
        return '/'.join(parts[:2])
    return '/'.join(parts[:3])


def family(path, bulk):
    stem=bulk.family(path)[1]
    stem=re.sub(r'\.(json|jsonl|tsv|gz|xz)$','',stem)
    return re.sub(r'(?i)(?:_\d{1,4}(?:_of_\d+)?)$','',stem)


def tidy(field,value):
    if isinstance(value,(list,dict)):
        return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
    if value is None:
        return None
    if isinstance(value,bool):
        return str(value).lower()
    if isinstance(value,(str,int,float)):
        return str(value)
    return None


def mapping(columns):
    values={}
    for i,name in enumerate(columns):
        key=COMMON_ALIASES.get(name,name)
        if key in values:
            return {name:i for i,name in enumerate(columns)}
        values[key]=i
    return values


def neutral_path(value):
    value=value.replace('\\','/')
    if value.startswith('1.21.11/assets/'):
        value=value.removeprefix('1.21.11/')
    return value


def keys(row, context, version, columns):
    """Return digest keys and exact within-scope research identifiers."""
    result=[]
    for path,sha in ID_LIST:
        p,d=row.get(path),row.get(sha)
        if not p or not d or not SHA.fullmatch(d):
            continue
        if PATH_ROLE[path]=='texture':
            # A texture ID can be reused by different game/mod releases.
            if not context.startswith('research/vanilla_textures'):
                continue
            p=p.removeprefix('minecraft:block/')
        else:
            p=neutral_path(p)
        result.append(('DIGEST',PATH_ROLE[path],p,d.lower()))
        if PATH_ROLE[path] in {'asset','model','blockstate'} and '/assets/' in '/'+p:
            result.append(('DIGEST','asset',p,d.lower()))
    scoped=tuple((name,row.get(name,'')) for name in NAMED if name in columns)
    if scoped and any(v for _,v in scoped):
        result.append(('DOCUMENTED_SCOPE_ID',context,version,scoped))
    return sorted(set(result))


def valid_cell(field,value):
    return value not in ('',None) and EVIDENCE.search(field) and not ADMIN.search(field)


def documents(inventory, io, bulk):
    for p,metadata in sorted(inventory.items()):
        fmt=metadata['format']
        if fmt not in {'TABLE','JSON'}:
            continue
        try:
            if fmt=='TABLE':
                h, data=bulk.table(bulk.inflate(p,Path(p).read_bytes()),'\t' if bulk.file_format(p)=='.tsv' else ',')
                yield p,fmt,h,data,list(range(2,2+len(data)))
            else:
                parsed=bulk.json_bytes(p)
                batches=defaultdict(list)
                for location,row in rows_from_json(parsed):
                    h=tuple(sorted(k for k,v in row.items() if tidy(k,v) is not None))
                    if len(h)>=4:
                        batches[h].append((location,tuple(tidy(k,row[k]) for k in h)))
                for h,batch in sorted(batches.items()):
                    if batch:
                        yield p,fmt,h,[r for _,r in batch],[loc for loc,_ in batch]
        except (ValueError,UnicodeError,csv.Error,StopIteration,OSError,RecursionError):
            continue


def compare(inventory, pending, io, bulk, out):
    data=[]
    samples=defaultdict(set)
    family_index=defaultdict(set)
    schema_index=defaultdict(set)
    sorted_schema={}
    aliases={}
    for path,fmt,h,rows,locators in documents(inventory,io,bulk):
        if not rows:
            continue
        names=mapping(h)
        stage=scope(path)
        name=family(path,bulk)
        doc_id=len(data)
        ds=(path,fmt,h,rows,locators,names,stage,name)
        data.append(ds)
        family_index[stage,name].add(doc_id)
        order=tuple(sorted(h))
        sorted_schema[doc_id]=order
        schema_index[inventory[path]['stage'],order].add(doc_id)
        if fmt=='TABLE':
            # Parsed-row equality can establish format aliases only within the same evidence directory.
            signatures=Counter(rows)
            checksum=hashlib.sha256(io.js(sorted(signatures.items())).encode()).hexdigest()
            aliases[doc_id]=(str(Path(path).parent),h,checksum)
        for index in sorted({i*(len(rows)-1)//19 for i in range(20)}):
            row=rows[index]
            values={f:row[i] for f,i in names.items()}
            for k in keys(values,stage,name,names):
                if k[0]=='DIGEST':
                    samples[k].add(doc_id)
    # Find a sufficient number of candidates before doing a single full-field comparison.
    candidate_counts=defaultdict(Counter)
    all_keys={}
    for j,(p,_,_,rows,_,names,stage,name) in enumerate(data):
        records=[]
        for i,row in enumerate(rows):
            values={f:row[v] for f,v in names.items() if f in KEY_FIELDS}
            rkeys=keys(values,stage,name,names)
            records.append(rkeys)
            for k in rkeys:
                if k[0]=='DIGEST' and len(samples.get(k,()))<=64:
                    for source in samples.get(k,()):
                        if j!=source and p!=data[source][0]:
                            candidate_counts[source][j]+=1
                            if data[source][0] not in pending and p in pending:
                                candidate_counts[j][source]+=1
        all_keys[j]=records

    def attempt(i,j, strict_schema):
        p,fmt,h,a,loc,names,stage,name=data[i]
        q,g,hh,b,ll,other,context,other_name=data[j]
        common=sorted(names.keys()&other.keys())
        if len(common)<3:
            return None
        first=[names[k] for k in common]
        last=[other[k] for k in common]
        ar=[tuple(r[x] for x in first) for r in a]
        br=[tuple(r[x] for x in last) for r in b]
        dsame=stage==context and name==other_name
        qual=sorted(set(common)&QUALIFIERS)
        anchor_idx={k:last for k,last in zip(common,last) if k in qual}
        source_idx={k:first for k,first in zip(common,first) if k in qual}
        rhs=defaultdict(list)
        for n,pairkeys in enumerate(all_keys[j]):
            for k in pairkeys:
                if k[0]=='DIGEST' or dsame:
                    qual_values=tuple(b[n][anchor_idx[f]] for f in qual)
                    rhs[k,qual_values].append(n)
        br_full=defaultdict(list)
        for n,row in enumerate(br):
            br_full[row].append(n)
        taken=set()
        matches={}
        for index,row in enumerate(ar):
            arow=a[index]
            kset=[k for k in all_keys[i][index] if k[0]=='DIGEST' or dsame]
            aqual=tuple(arow[source_idx[f]] for f in qual)
            candidates={n for k in kset for n in rhs.get((k,aqual),())}
            exact=[n for n in br_full.get(row,()) if n not in taken]
            # Exact within-scope literal rows retain the complete identifier and all shared values.
            hashes={k for k in kset if k[0]=='DIGEST'}
            named=any(arow[names[f]] for f in set(NAMED)&set(common))
            if not kset and not named:
                continue
            eligible_exact=[n for n in exact if n in candidates or (dsame or (strict_schema and stage==context)) and named]
            if eligible_exact:
                n=eligible_exact[0]
                matches[index]=n
                taken.add(n)
            elif len(candidates)==1 and (hashes or dsame):
                n,=candidates
                if n not in taken:
                    matches[index]=n
                    taken.add(n)
        if not matches:
            return None
        actual=sum(sum(x==y and (valid_cell(k,x) or (dsame and k not in NAMED and not ADMIN.search(k) and x not in ('',None))) for k,x,y in zip(common,ar[s],br[t])) for s,t in matches.items())
        if actual==0:
            return None
        full=(fmt==g=='TABLE' and set(h)==set(hh) and len(matches)==len(a) and all(ar[x]==br[y] for x,y in matches.items()) and stage==context)
        return (full,len(matches),actual,len(common),q), common, matches

    links=[]
    residues=[]
    states={}
    standings={}
    group_equivalent=defaultdict(list)
    for i,key in aliases.items():
        group_equivalent[key].append(i)
    skip=[]
    for i,(p,fmt,h,a,loc,names,stage,name) in enumerate(data):
        if p not in pending:
            continue
        options=set(family_index[stage,name])
        options.update(j for j,_ in candidate_counts[i].most_common(20))
        choices=schema_index[inventory[p]['stage'],sorted_schema[i]]
        # Scope restriction keeps identically named measurements from different runs distinct.
        options.update(j for j in choices if data[j][6]==stage)
        options.update(group_equivalent.get(aliases.get(i),()))
        best=None
        for j in sorted(options):
            q=data[j][0]
            if q==p:
                continue
            hit=attempt(i,j,sorted_schema[i]==sorted_schema[j])
            if not hit:
                continue
            result,common,matches=hit
            if best is None or result>best[0]:
                best=(result,j,common,matches)
        if best is None:
            continue
        (full,matched,substantive,_,q),j,common,matches=best
        _,g,hh,b,ll,other,context,other_name=data[j]
        state='FULL_SOURCE_FIELDS' if full else 'PARTIAL_OR_TARGET_COMPARISON'
        states[p]='FULL_SOURCE_FIELDS' if full else states.get(p,state)
        states.setdefault(q,'PARTIAL_OR_TARGET_COMPARISON')
        residual_count=0
        common_source={names[f] for f in common}
        for x,row in enumerate(a):
            if x not in matches:
                missing=list(h)
                different=[]
                target=''
                kind='NO_MATCHED_ROW'
            else:
                y=matches[x]
                target=ll[y]
                missing=[h[k] for k in range(len(h)) if k not in common_source]
                different=[h[names[f]] for f in common if row[names[f]]!=b[y][other[f]]]
                kind='MATCHED_ROW_RESIDUAL'
            if missing or different:
                residual_count+=len(missing)+len(different)
                residues.append((p,loc[x],q,target,kind,io.js(missing) if kind!='NO_MATCHED_ROW' else '*',io.js(different)))
        links.append((p,q,state,len(a),len(b),matched,substantive,residual_count,io.js(common)))
        if full and aliases.get(i)==aliases.get(j) and len(a)==len(b) and p!=q and fmt==g=='TABLE':
            # All columns and records match within one evidence directory; retain both original paths.
            if Path(p).name.removesuffix('.xz').removesuffix('.gz')==Path(q).name.removesuffix('.xz').removesuffix('.gz'):
                skip.append((p,q,'SAME_DIRECTORY_SAME_LEDGER_PARSED_ROWS'))
    io.write(out/'new_ledger_links.csv','source_path target_path verdict source_rows target_rows matched_rows substantive_equal_values residual_positions compared_columns',links)
    io.sliced(out,'ledger_residual','source_path source_locator target_path target_locator state missing_source_fields different_source_fields',residues)
    io.write(out/'projection_alias_candidates.csv','source_path target_path basis',skip)
    return states,links,residues,skip
