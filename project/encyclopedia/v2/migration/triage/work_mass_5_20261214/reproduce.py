"""Extend the prior immutable ledgers by compact, source-addressed deltas."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import lzma
from pathlib import Path
import shutil
import sys
import tempfile
from itertools import zip_longest

OUT=Path(__file__).resolve().parent.relative_to(Path.cwd())
BASE='e2cd94fade3493ff6e302ec6b63d60aca25a0bbc'
M4=OUT.parent/'work_mass_4_20261214'
sys.path.insert(0,str(M4.resolve()))
import inputs as i
import residual
from subjects import Resolver
import canonical
import mod_subjects

c=i.c
PENDING=set('ASN')
SUMMARY='research/vanilla_textures/audits/2026-11-14_v42_scope_verification/SUMMARY.json'
COMPARED={'FULL_SOURCE_FIELDS','PARTIAL_OR_TARGET_COMPARISON'}


def parent_record(path,locator,row):
    if 'rule_index' not in row or 'blockstate_path' in row or '/model_options/' not in locator:
        return None
    return i.row(path,locator.split('/model_options/',1)[0])


def original_rows(path):
    if c.bulk.file_format(path) in ('.csv','.tsv'):
        header,rows=i.document(path)
        for n,row in enumerate(rows,2):
            yield str(n),dict(zip(header,row,strict=True))
        return
    def walk(node,loc,depth):
        if isinstance(node,dict):
            yield loc or '/',node
            for key,value in node.items():
                if isinstance(value,(dict,list)) and depth<12:
                    key=str(key).replace('~','~0').replace('/','~1')
                    yield from walk(value,loc+'/'+key,depth+1)
        elif isinstance(node,list) and depth<12:
            for n,value in enumerate(node):
                yield from walk(value,loc+'/'+str(n),depth+1)
    yield from walk(i.document(path),'',0)


def fact_tuple(r):
    return r['type'],r['asset'],r['asset_blob'],json.loads(r['typed_scope']),r['metric'],r['unit'],json.loads(r['value'])


class Index:
    def __init__(self):
        self.facts={}
        self.previous={}
        self.old_unconfirmed=set()
        for f in sorted(M4.glob('value_catalog_*.csv.gz')):
            for r in c.records(f):
                fid=r['fact_sha256']
                self.previous[fid]=r['id']
                self.facts[fid]=fact_tuple(r)
                if r['migration_status']=='UNCONFIRMED':
                    self.old_unconfirmed.add(fid)
        self.previous_positions=set()
        old_paths={r['id']:r['path'] for r in c.records(M4/'source_registry.csv.gz')}
        for f in sorted(M4.glob('value_sources_*.csv.gz')):
            for r in c.records(f):
                self.previous_positions.add((old_paths[r['source_id']],r['locator'],r['field']))
        self.ids={}
        self.subjects={}
        self.facts_by_path=defaultdict(dict)
        self.matches=defaultdict(set)
        self.conflicts={}
        self.ambiguous=set()
        self.new={}
        self.path_ids={p:n for n,p in enumerate(sorted(i.inventory()),1)}

    def subject_id(self,subject):
        if subject not in self.subjects:
            self.subjects[subject]=len(self.subjects)+1
        return self.subjects[subject]

    def add(self,path,loc,field,value):
        fid=i.digest(value)
        if fid not in self.ids:
            self.ids[fid]=len(self.ids)+1
        if fid not in self.facts:
            self.facts[fid]=value
            self.new[fid]=value
        address=(path,loc,field)
        previous=self.facts_by_path[path].setdefault((loc,field),fid)
        if previous!=fid:
            self.ambiguous.add(address)
        self.matches[fid].add(address)
        return self.ids[fid]

    def write(self,resolver):
        c.sliced(OUT,'subject_index','id stable_subject_sha256 kind asset blob qualifiers provider provider_blob',
                 ((n,i.digest(s),s[0],s[1],s[2],i.js(s[3]),*self.provider(resolver,s))
                  for s,n in self.subjects.items()),limit=16000)
        c.pack(OUT/'source_paths.csv.gz','id path',
               ((n,p) for p,n in self.path_ids.items()))
        c.sliced(OUT,'value_index_delta','id stable_value_sha256 kind asset blob qualifiers metric unit value representative_path_id locator field',
                 ((self.ids[fid],fid,*value[:3],i.js(value[3]),*value[4:6],i.js(value[6]),self.path_ids[p],loc,f)
                  for fid,value in self.new.items()
                  for locations in [self.matches[fid]-self.ambiguous]
                  if locations
                  for p,loc,f in [min(locations)]),limit=16000)
        c.pack(OUT/'prior_value_ids.csv.gz','id prior_value_id',
               ((n,self.previous[f]) for f,n in self.ids.items() if f in self.previous))
        new_locations=0
        duplicate_locations=0
        new_facts=0
        def source_links():
            nonlocal new_locations,duplicate_locations,new_facts
            for fid,origins in self.matches.items():
                relevant=sorted(origins-self.ambiguous-self.previous_positions)
                if not relevant:
                    continue
                is_new=fid in self.new
                new_locations+=len(relevant)
                new_facts+=int(is_new)
                duplicate_locations+=len(relevant)-int(is_new)
                for p,loc,field in relevant:
                    yield self.ids[fid],self.path_ids[p],loc,field
        c.sliced(OUT,'value_sources_delta','id path_id locator field',source_links(),limit=35000)
        c.pack(OUT/'conflicts.csv.gz','path_id locator field expected_value',
               ((self.path_ids[p],loc,f,i.js(v)) for (p,loc,f),v in sorted(self.conflicts.items())))
        return {'new_values':new_facts,'added_source_positions':new_locations,'new_duplicate_sources':duplicate_locations,
                'static_disagreement_positions':len(self.conflicts),'multiple_identity_conflicts':len(self.ambiguous)}

    @staticmethod
    def provider(resolver,s):
        if s[0] not in ('model','element','face'):
            return '',''
        provider=resolver.provider(s[1])
        return (provider,resolver.pinned[provider][0]) if provider else ('','')


def compare_row(index,resolver,path,loc,row,fields,prior_codes):
    subject,detail=resolver.identify(path,row,parent_record(path,loc,row))
    codes={j:code for j,code in enumerate(prior_codes) if code in PENDING}
    if subject is None:
        return 0,{},list(codes.values())
    sid=index.subject_id(subject)
    allowed=dict.fromkeys(fields[j] for j in codes)
    claims={}
    for field,value,ok in resolver.claims(subject,detail,row,allowed):
        if ok:
            claims[field]=('D' if i.digest(value) in index.previous else 'V',index.add(path,loc,field,value))
        else:
            claims[field]=('X',0)
            index.conflicts[path,loc,field]=value[-1]
    results={}
    for j in codes:
        field=fields[j]
        if field in claims:
            codes[j],fid=claims[field]
            if fid:
                results[j]=fid
        elif codes[j]=='A':
            codes[j]='S'
    return sid,results,list(codes.values())


def reviews(index,resolver):
    baseline=defaultdict(Counter)
    revised=defaultdict(Counter)
    identified=defaultdict(Counter)
    file_open=defaultdict(Counter)
    manifest=[]
    for shard,spec in zip(c.read(M4/'residual_manifest.csv'),residual.iter_specs(),strict=True):
        phase,fn,p,loc,_,_,_,cols=spec
        assert shard['immutable_receipt']==str(fn)
        changes=[]
        for row_number,pair in enumerate(zip_longest(c.records(fn),c.records(M4/shard['shard'])),2):
            receipt,states=pair
            assert row_number==int(states['receipt_record'])
            old=states['verdict_codes']
            if not PENDING.intersection(old):
                continue
            path,location=receipt[p],receipt[loc]
            row=i.row(path,location)
            fields=residual.fields(receipt,cols,row,path)
            assert len(old)==len(fields),(shard['shard'],row_number)
            sid,linked,codes=compare_row(index,resolver,path,location,row,fields,old)
            if sid:
                changes.append((row_number,sid,''.join(codes),';'.join(f'{j}={n}' for j,n in linked.items())))
            before=Counter(ch for ch in old if ch in PENDING)
            after=Counter(codes)
            if sid:
                identified[phase].update(before)
            baseline[phase].update(before)
            revised[phase].update(after)
            file_open[path].update(after)
        if changes:
            number=len(manifest)+1
            name=f'residual_delta_{number:02d}.csv.gz'
            c.pack(OUT/name,'receipt_record subject_id new_codes field_position_to_value_id',changes)
        else:
            name=''
        manifest.append((shard['shard'],shard['prior_checkpoint'],name,len(changes)))
    c.write(OUT/'residual_delta_manifest.csv','mass4_shard checkpoint delta_file changed_records',manifest)
    return baseline,revised,identified,file_open


def priority(index,resolver,paths):
    outcomes={}
    def evidence():
        for path in sorted(paths):
            counts=Counter()
            try:
                for loc,row in original_rows(path):
                    subject,detail=resolver.identify(path,row,parent_record(path,loc,row))
                    if subject is None:
                        continue
                    sid=index.subject_id(subject)
                    for f,value,ok in resolver.claims(subject,detail,row,row.keys()):
                        if ok:
                            cnt=index.add(path,loc,f,value)
                            counts['matches']+=1
                            yield index.path_ids[path],loc,sid,f,cnt
                        else:
                            counts['disagreements']+=1
                            index.conflicts[path,loc,f]=value[-1]
            except (UnicodeError,csv.Error,ValueError,KeyError,IndexError,StopIteration,TypeError) as err:
                counts['reader_hold']+=1
                counts['error_type']=type(err).__name__
            outcomes[path]=dict(counts)
    c.sliced(OUT,'priority_readbacks','path_id locator subject_id field value_id',evidence(),limit=30000)
    # This release audit records counts against two Git trees, without per-row asset pins.
    prefix='1.21.11/assets/minecraft/textures/block'
    found=i.row(SUMMARY,'/source_github_tree')
    assets=c.tree(BASE,prefix)
    expected={
        'root_extracted_dir_sha':c.git('rev-parse',BASE+':1.21.11'),
        'block_png_tree_sha':c.git('rev-parse',BASE+':'+prefix),
        'original_block_pngs':sum(p.endswith('.png') for p in assets),
        'original_block_sidecar_mcmeta':sum(p.endswith('.png.mcmeta') for p in assets),
    }
    c.write(OUT/'inventory_readback.csv','path locator field expected observed match',(
       (SUMMARY,'/source_github_tree',key,value,found[key],int(value==found[key])) for key,value in expected.items()))
    outcomes[SUMMARY]={'matches':sum(found[k]==v for k,v in expected.items()),
                       'disagreements':sum(found[k]!=v for k,v in expected.items())}
    c.pack(OUT/'priority_scan.csv.gz','path status',
           ((p,i.js(v)) for p,v in outcomes.items()))
    return outcomes


def file_status(priority_result,holds):
    compared={p for p,v in priority_result.items() if v.get('matches',0)>0 and not v.get('reader_hold')}
    former=list(c.read(M4/'file_status.csv'))
    out=[]
    for r in former:
        path=r['path']
        previous=r['content_scope']
        r['previous_content_scope']=previous
        if path in compared:
            r['content_scope']='PARTIAL_OR_TARGET_COMPARISON'
            r['evidence']='inventory_readback.csv' if path==SUMMARY else 'WORK-MASS-5 priority_readbacks'
        out.append((*r.values(),sum(holds[path][k] for k in PENDING),holds[path]['X']))
    c.write(OUT/'file_status.csv',' '.join(former[0])+' original_review_positions_still_open conflict_positions',out)
    c.write(OUT/'new_content_comparison.csv','path verified_positions differing_positions evidence',
            ((p,priority_result[p]['matches'],priority_result[p].get('disagreements',0),
              'inventory_readback.csv' if p==SUMMARY else 'priority_readbacks_*.csv.gz') for p in sorted(compared)))
    for name in ('completed_cleanup.csv','unfinished.csv','research_value_queue.csv.gz'):
        shutil.copyfile(M4/name,OUT/name)
    waiting=list(c.read(M4/'remaining_priority.csv'))
    pending=[tuple(r.values()) for r in waiting if r['path'] not in compared]
    c.write(OUT/'remaining_priority.csv',' '.join(waiting[0]),pending)
    count=sum(r['content_scope'] in COMPARED for r in former)
    return {'files':len(former),'content_compared':count,'new_content_compared':len(compared),
            'complete':85,'operational':141,'remaining_priority':len(pending),
            'unfinished':2800,'direct_review':1530,'union_content_or_direct_review':2906,
            'next_priority_file':pending[0][0]}


def run(database):
    index=Index()
    resolver=Resolver(c.tree(BASE,'1.21.11/assets'))
    old,after,identified,holds=reviews(index,resolver)
    print('Residual positions:',dict(after),flush=True)
    assert sum(map(Counter.total,(old[k] for k in ('MASS-1','MASS-2','MASS-3'))))==1290961
    assert old['MASS-3-LOCAL'].total()==41485
    assert all(old[k].total()==after[k].total() for k in old)
    paths={r['path'] for r in c.read(M4/'remaining_priority.csv')}
    scans=priority(index,resolver,paths)
    value_counts=index.write(resolver)
    file_counts=file_status(scans,holds)
    pending={f:index.facts[f] for f in index.old_unconfirmed|set(index.new) if index.matches[f]-index.ambiguous or f in index.old_unconfirmed}
    assert not index.ambiguous, index.ambiguous
    hits,known_paths=canonical.examine(database,pending,resolver)
    def value_key(fid):
        return '4:'+index.previous[fid] if fid in index.previous else '5:'+str(index.ids[fid])
    c.sliced(OUT,'canonical_positive_delta','value_key locator_evidence',
             ((value_key(fid),i.js(sorted(v))) for fid,v in sorted(hits.items(),key=lambda r:value_key(r[0]))),limit=20000)
    unconfirmed=pending.keys()-hits.keys()
    by_scope={f:pending[f][1] in known_paths for f in unconfirmed}
    c.pack(OUT/'unconfirmed_migration_values.csv.gz','value_key reason',
           ((value_key(f),'SEARCHED_ASSET_SCOPE_NEEDS_FIELD_EQUIVALENCE' if by_scope[f] else 'NO_SUBJECT_PATH_IN_QUERIED_06B')
            for f in sorted(unconfirmed,key=value_key)))
    c.pack(OUT/'migration_review_candidates.csv.gz','value_key kind disposition',
           ((value_key(f),pending[f][0],'NO_SUBJECT_PATH_IN_QUERIED_06B')
            for f in sorted(unconfirmed,key=value_key) if not by_scope[f]))
    c.pack(OUT/'new_independent_values.csv.gz','new_value_id subject_type',
           ((index.ids[f],index.new[f][0]) for f in index.new if len(index.matches[f]-index.ambiguous)==1))
    c.pack(OUT/'file_hold.csv.gz','path remaining_positions_by_code',
           ((p,i.js(v)) for p,v in sorted(holds.items()) if any(v[k] for k in (*PENDING,'X'))))
    audit={'revision':'MC-ENC-MIGRATION-QUEUE-02A-WORK-MASS-5','baseline':BASE,'research_tree':c.TREE,'canonical_blob':c.CANON_BLOB,
           'files':file_counts,'values':value_counts,'subjects':len(index.subjects),
           'pending_input':old,'after':after,'identified_input_positions':identified,
           'canonical':{'previous_unconfirmed_reviewed':len(index.old_unconfirmed),
                        'previous_unconfirmed_newly_matched':len(index.old_unconfirmed&hits.keys()),
                        'new_values_matched':len(hits.keys()-index.old_unconfirmed),
                        'total_positive':41159+len(hits),'unconfirmed':len(pending)-len(hits),
                        'prior_residual_dispositions_preserved':4234,
                        'no_subject_path_in_query':sum(not b for b in by_scope.values())},
           'prior_values':49471,'prior_source_positions':130048,'prior_duplicate_sources':80577,
           'prior_mod_value_pairs_preserved':785443,'mod_subject_projection':mod_subjects.integrate(OUT,M4,resolver),'priority_files_attempted':len(scans)}
    c.dump(OUT/'audit.json',audit)
    print(json.dumps(audit,ensure_ascii=False,indent=2),flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--canonical',type=Path)
    args=parser.parse_args()
    if args.canonical:
        run(args.canonical)
    else:
        with tempfile.TemporaryDirectory(prefix='mc-mass5-') as folder:
            db=Path(folder)/'canonical.sqlite'
            with lzma.open(c.CANON,'rb') as source,db.open('wb') as target:
                shutil.copyfileobj(source,target)
            run(db)

if __name__=='__main__':
    main()
