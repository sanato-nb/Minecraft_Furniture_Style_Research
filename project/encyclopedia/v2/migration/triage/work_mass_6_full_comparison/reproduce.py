"""Full-population comparison with compact original-field dispositions."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import io
import json
import re
import sys
import gzip

OUT=Path(__file__).resolve().parent.relative_to(Path.cwd())
TRIAGE=OUT.parent
M3=TRIAGE/'work_mass_3_20261214'
M4=TRIAGE/'work_mass_4_20261214'
M5=TRIAGE/'work_mass_5_20261214'
BASE='d8831bf1eae4a6638accb90998dc87cc2d0fbcbb'
sys.path[:0]=[str(p.resolve()) for p in (M5,M4,M3)]
import common as c
import align
import readers
import compare
import visual
import material
import json_tables
import report_readback
import focused
from pinned import Readback
from subjects import Resolver

STATUSES={'E':'DIRECT_MATCH','V':'DOCUMENTED_REPRESENTATION_MATCH','D':'VALUE_DIFFERS',
          'F':'NO_TARGET_FIELD','R':'NO_TARGET_ROW','N':'NO_COMPARABLE_TARGET',
          'U':'SUBJECT_OR_CONDITION_UNCERTAIN','X':'FORMAT_OR_READ_FAILURE'}
COMPARED={'FULL_SOURCE_FIELDS','PARTIAL_OR_TARGET_COMPARISON'}
ASSET_NAME=re.compile(r'(?:(?:1\.21\.11/)?assets/[^\s`"<>;,|]+|research/[^\s`"<>;,|]+)')


class Shards:
    def __init__(self,out,prefix,header):
        self.out,self.prefix,self.header=out,prefix,header
        self.part=0
        self.close=None
        for old in out.glob(prefix+'_*.csv.gz'):
            old.unlink()

    def write(self,row):
        if self.close is None or self.gzip.fileobj.tell()>340000:
            self.finish()
            self.part+=1
            self.target=(self.out/f'{self.prefix}_{self.part:02d}.csv.gz').open('wb')
            self.gzip=gzip.GzipFile(fileobj=self.target,mode='wb',filename='',mtime=0)
            self.stream=io.TextIOWrapper(self.gzip,encoding='utf-8',newline='',write_through=True)
            self.writer=csv.writer(self.stream,lineterminator='\n')
            self.writer.writerow(self.header.split())
            self.close=self.stream.close
        self.writer.writerow(row)

    def finish(self):
        if self.close is not None:
            self.close()
            self.target.close()
            self.close=None


class Runs:
    def __init__(self,pid,writer):
        self.pid=pid
        self.writer=writer
        self.previous=None
        self.start=1
        self.count=0
        self.positions=0
        self.metrics=Counter()

    def append(self,loc,dest,codes,proof):
        if not codes:
            return
        signature=(('=' if loc==dest and dest else dest),codes,c.js(proof) if proof else '')
        self.metrics.update(codes)
        self.positions+=len(codes)
        if signature==self.previous:
            self.count+=1
        else:
            self.flush()
            self.previous=signature
            self.count=1

    def flush(self):
        if self.count:
            self.writer.write((self.pid,self.start,self.count,*self.previous))
            self.start+=self.count
            self.count=0


def existing_links(inv):
    prior=defaultdict(set)
    for p in (M3/'representative_links.csv.gz',M3/'new_ledger_links.csv',M4/'new_file_links.csv'):
        for r in c.records(p):
            src=r.get('source_path',r.get('path'))
            dst=r.get('target_path',r.get('target'))
            if src in inv and dst in inv and src!=dst:
                prior[src].add(dst)
                prior[dst].add(src)
    return prior


class Corpus:
    def __init__(self):
        self.inv={r['path']:r for r in c.read(M5/'file_status.csv')}
        orig={r['path']:(r['blob'],int(r['bytes'])) for r in c.read(Path('project/encyclopedia/v2/results/MC_ENC/04/research_file_inventory.csv'))}
        assert len(self.inv)==2911 and orig==c.tree(BASE,'research')
        assert {p:x[0] for p,x in orig.items()}=={p:r['git_blob'] for p,r in self.inv.items()}
        assert c.git('rev-parse','HEAD:research')==c.TREE
        assert c.git('rev-parse','HEAD:'+c.CANON)==c.CANON_BLOB
        assert not c.git('status','--porcelain','--','research','1.21.11',c.CANON)
        self.paths={p:n for n,p in enumerate(sorted(self.inv),1)}
        self.prior=existing_links(self.inv)
        self.bodies={}
        self.errors={}
        self.exact=defaultdict(list)
        self.families=defaultdict(list)
        self.folders=defaultdict(list)
        self.table_keys=defaultdict(set)
        self.samples={}
        self.trees=c.tree(BASE,'1.21.11/assets')
        self.resolver=Resolver(self.trees)
        self.pinned=Readback(self.resolver)
        self.visual=visual.audit(self.trees)
        self.assessed=None
        self.context={}
        self.refs=defaultdict(Counter)

    def load(self):
        for path in self.paths:
            try:
                kind,body,blob=readers.read(path,TRIAGE)
                assert blob==self.inv[path]['git_blob'],path
            except (ValueError,UnicodeError,csv.Error,StopIteration,OSError,RecursionError,RuntimeError) as error:
                self.errors[path]=(type(error).__name__,str(error)[:450])
                continue
            self.bodies[path]=kind,body
            self.families[kind,align.family(path)].append(path)
            self.folders[kind,str(Path(path).parent)].append(path)
            if kind=='TABLE':
                h,rs=body[:2]
                sample=align.score_key(path,h,rs)
                self.samples[path]=sample
                for key in sample:
                    self.table_keys[key].add(path)
                token=hashlib.sha256(c.js([h,rs]).encode()).digest()
            elif kind=='JSON':
                token=hashlib.sha256(c.js(body).encode()).digest()
            elif kind=='TEXT':
                token=hashlib.sha256(''.join(body[0]).encode()).digest()
                for n,line in enumerate(body[0],1):
                    for target in ASSET_NAME.findall(line):
                        dest=target.rstrip(').]}:')
                        if dest in self.inv or dest in self.trees:
                            self.refs[path][n]+=1
            elif kind=='IMAGE':
                token=(body[0],hashlib.sha256(body[1]).digest())
            else:
                continue
            self.exact[kind,token].append(path)
            self.context[path]=token
        print('Read whole bodies:',Counter(k for k,_ in self.bodies.values()),'holds:',len(self.errors),flush=True)

    def candidates(self,path,kind):
        recorded={p for p in self.prior[path] if self.bodies.get(p,('',))[0]==kind}
        family=set(self.families[kind,align.family(path)])
        near=set(self.folders[kind,str(Path(path).parent)])
        exact=set(self.exact.get((kind,self.context.get(path)),()))
        src=self.bodies[path][1]
        if kind=='TABLE':
            hints=Counter(q for k in self.samples[path] for q in self.table_keys[k] if q!=path)
            sh=set(src[0])
            chosen={}
            for q in (recorded|family|near|exact|{z for z,_ in hints.most_common(24)})-{path}:
                qh,rows,_=self.bodies[q][1]
                overlap=len(sh&set(qh))
                if q in exact or (overlap>=2 and (q in recorded or q in family or q in near or hints[q]>=2)):
                    chosen[q]=(q in exact,q in recorded,q in family,overlap==len(sh),hints[q],overlap)
            ordered=sorted(chosen,key=lambda q:(chosen[q],q),reverse=True)
            documented=recorded|family|exact
            discovery=[q for q in ordered if q not in documented][:14]
            return [q for q in ordered if q in documented or q in discovery]
        if kind=='SQLITE':
            return [
                q for q,(k,_) in self.bodies.items() if q!=path and k==kind and self.inv[q]['stage']==self.inv[path]['stage']]
        protected=(recorded|family|exact)-{path}
        nearby=sorted(near-protected-{path})[:24]
        return sorted(protected|set(nearby),key=lambda q:(q in exact,q in recorded,q in family,q),reverse=True)

    def raw_match(self,path,row,fields):
        # The original MASS-5 checker gates calculations by release pin and scope.
        subject,detail=self.resolver.identify(path,row,None)
        emitted=set()
        if subject and not subject[0].startswith('mod_'):
            for field,value,found in self.resolver.claims(subject,detail,row,fields):
                observed=row.get(field)
                token='E' if found and align.literal(observed,value[-1]) else ('V' if found else 'D')
                yield field,token,value[1],c.js([value[0],value[3],value[4],value[-1]] if token=='D' else [value[0],value[3],value[4]])
                emitted.add(field)
        yield from self.pinned.checks(path,row,set(fields)-emitted)

    def review(self,path):
        prior=self.inv[path]['content_scope']
        if path in self.errors:
            return 'FORMAT_HOLD','',False,False,{},iter([('','','X',[])])
        kind,body=self.bodies[path]
        candidates=self.candidates(path,kind)
        if prior=='FULL_SOURCE_FIELDS':
            h,rows,repair=body
            return 'PRIOR_FULL_EVIDENCE', '', True, True, {'columns':h,'records':len(rows),'prior_proof':str(M5/'file_status.csv')},iter(())
        if kind=='TABLE':
            h,rows,repair=body
            if path in (material.PAIR,material.MANIFEST):
                details={'columns':h,'records':len(rows),'repair_locations':repair}
                if path==material.PAIR:
                    return 'D1_PINNED_PNG_AND_MEASUREMENT_LEDGER',material.LEDGER,True,True,details,material.direct(self.resolver)
                return 'MANIFEST_READBACK_OF_PINNED_JSON_BYTES','',True,True,details,material.manifest(self.resolver)
            target=''
            shape=None
            best=()
            if rows:
                for q in candidates:
                    if self.context[q]==self.context[path] and self.bodies[q][1][:2]==body[:2]:
                        proof=compare.table_shape(path,q,body,self.bodies[q][1],True)
                    else:
                        proof=compare.table_shape(path,q,body,self.bodies[q][1],q in self.prior[path])
                    if proof:
                        _,matches,lm,rm,full=proof
                        if full and len(matches)==len(rows) and set(lm)<=set(rm):
                            target,shape=q,proof
                            break
                        score=(full,len(matches)*len(lm.keys()&rm.keys()),len(matches))
                        if score>best:
                            target,shape,best=q,proof,score
            meta={'columns':h,'records':len(rows),'repair_locations':repair}
            if not rows:
                return 'HEADER_ONLY_NO_RECORD_VALUES','',False,False,meta,iter(())
            r=lambda row,fs:self.raw_match(path,row,fs)
            data=compare.table_rows(body,self.bodies[target][1] if target else None,shape,r)
            return shape[0] if shape else 'PINNED_FIELDS_OR_NO_QUALIFIED_TARGET', target, bool(shape and shape[-1]),bool(shape),meta,data
        if kind=='JSON':
            target=''
            best=0
            for q in candidates:
                rhs=self.bodies[q][1]
                if self.context[q]==self.context[path] and c.js(body)==c.js(rhs):
                    target,best=q,100000
                    break
                score=compare.json_score(body,rhs,align.family(path)==align.family(q) or q in self.prior[path])
                if score>best:
                    target,best=q,score
            raw_cache={}
            def raw(row,fields):
                key=id(row)
                if key not in raw_cache:
                    raw_cache[key]={r[0]:r for r in self.raw_match(path,row,row.keys())}
                for f in fields:
                    if f in raw_cache[key]:
                        yield raw_cache[key][f]
            linked_tables=[(p,self.bodies[p][1]) for p in sorted(self.prior[path]) if self.bodies.get(p,('',))[0]=='TABLE']
            cross=json_tables.evidence(path,body,linked_tables) if linked_tables else {}
            def nodes():
                for locator,dst,code,extra in compare.json_nodes(body,self.bodies[target][1] if target else None,bool(target),raw):
                    if locator in cross and code in 'FRNU':
                        verdict,ledger,n,field=cross[locator]
                        yield locator,'',verdict,[(0,ledger,c.js([n,field]))]
                    else:
                        yield locator,dst,code,extra
            data=nodes()
            return 'JSON_PAIR_FULL_TRAVERSAL' if target else 'JSON_ALL_FIELDS_INVENTORIED',target,bool(target),bool(target),{'root_type':type(body).__name__},data
        if kind=='SQLITE':
            qualified=[]
            source=body[1]
            for q in candidates:
                rhs=self.bodies[q][1][1]
                shared=source.keys()&rhs.keys()
                n=sum(len(source[k][1]) for k in shared if source[k][0]==rhs[k][0])
                if n:
                    qualified.append((n,q))
            target=max(qualified)[1] if qualified else ''
            compare_db=self.bodies[target][1] if target else None
            metadata={'tables':{n:{'columns':v[0],'rows':len(v[1]),'primary_keys':v[2][2]} for n,v in source.items()}}
            return 'SQLITE_SCHEMA_AND_ALL_ROWS',target,bool(target),False,metadata,compare.sql_rows(body,compare_db)
        if kind=='IMAGE':
            dims,pixels=body
            peers=self.exact[kind,self.context[path]]
            target=next((q for q in peers if q!=path and self.bodies[q][1]==body),'')
            meta={'width':dims[0],'height':dims[1],'channels':4,'decoded_pixels':dims[0]*dims[1],
                  'prior_visual_evidence':str(M3/'visual_review.csv')}
            if path in self.visual:
                outcomes=self.visual[path]
                meta['sprite_order']='visual_tile_positions.csv'
                return 'VISUAL_SPRITE_PIXELS_TO_PINNED_ORIGINAL','',False,False,meta,(
                    (str(pos),'',code,[(0,asset,box)]) for pos,asset,box,_,_,code in outcomes)
            rows=[('whole RGBA','whole RGBA' if target else '', 'E' if target else 'N',[])]
            return 'DECODED_WHOLE_IMAGE_EQUAL' if target else 'WHOLE_IMAGE_DECODED_NO_PIXEL_PAIR',target,False,bool(target),meta,iter(rows)
        a,note=body
        target=''
        best=()
        best_rows=[]
        code=Path(path).suffix not in ('.md','.txt')
        checked_formats={q for q in candidates if (Path(q).suffix==Path(path).suffix or not code and Path(q).suffix in ('.md','.txt'))}
        for q in candidates:
            if q not in checked_formats:
                continue
            b,_=self.bodies[q][1]
            rows,score,exact=compare.document_lines(a,b,code)
            key=(exact,score)
            if (exact or score>0) and key>best:
                target,best,best_rows=q,key,rows
                if exact:
                    break
        if not target:
            best_rows,_,_=compare.document_lines(a,[],code)
        meta={'lines':len(a),'source_observation':note,'lines_with_pinned_local_references':len(self.refs[path])}
        return 'WHOLE_LINES_WITH_TEXT_PAIR' if target else 'WHOLE_BODY_LINES_WITHOUT_TEXT_PAIR',target,False,bool(target),meta,iter(best_rows)


def run(out):
    out.mkdir(parents=True,exist_ok=True)
    corpus=Corpus()
    corpus.load()
    global_stats=Counter()
    by_format=defaultdict(Counter)
    field_counts=Counter()
    groups=defaultdict(Counter)
    status=[]
    meta=[]
    differences=[]
    unmatched=[]
    incomplete=[]
    exact=[]
    na=[]
    additions=[]
    errors=[]
    independent=[]
    writer=Shards(out,'field_positions','file_id source_ordinal_start group_count target_locator disposition_codes pinned_evidence')
    for num,(path,pid) in enumerate(corpus.paths.items(),1):
        r=corpus.inv[path]
        stage=r['stage']
        previous=r['content_scope']
        method,target,full,comparison,detail,rows=corpus.review(path)
        fmt=corpus.bodies.get(path,(r['format'],None))[0]
        record=Runs(pid,writer)
        pairedrows=0
        reviewedrows=0
        absentrows=0
        for loc,dest,codes,proof in rows:
            if codes:
                reviewedrows+=1
                pairedrows+=int(any(ch in 'EVD' for ch in codes))
                absentrows+=int('R' in codes and all(ch in 'RFNU' for ch in codes))
            record.append(loc,dest,codes,proof)
        record.flush()
        counts=record.metrics
        fields=record.positions if fmt in ('TABLE','JSON','SQLITE') and method!='FORMAT_HOLD' else 0
        if fmt=='TABLE' and method!='FORMAT_HOLD':
            source_rows=detail['records']
            fields=source_rows*len(detail['columns'])
        elif fmt=='SQLITE':
            source_rows=sum(meta['rows'] for meta in detail['tables'].values())
        elif fmt=='JSON':
            source_rows=record.start-1
        else:
            source_rows=0
        comparison=comparison or bool(counts['E']+counts['V']+counts['D'])
        if fmt=='SQLITE' and not target:
            comparison=False
        complete=(full and previous=='FULL_SOURCE_FIELDS') or (full and comparison)
        content='FULL_SOURCE_FIELDS' if complete else ('PARTIAL_OR_TARGET_COMPARISON' if comparison or previous in COMPARED else previous)
        applicable=r['format'] not in ('TEXT','VISUAL') and method!='HEADER_ONLY_NO_RECORD_VALUES'
        final=('FULL_FIELDS' if complete else
               ('NON_APPLICABLE_WITH_CONTENT_PAIR' if comparison and not applicable else
                ('NON_APPLICABLE_REVIEW_OPEN' if not applicable else
                 ('PARTIAL_WITH_OPEN_POSITIONS' if comparison or previous in COMPARED else
                  ('FORMAT_HOLD' if path in corpus.errors else 'ALL_POSITIONS_RECORDED_NO_COMPARABLE_VALUE')))))
        if path in corpus.errors:
            errors.append((pid,path,*corpus.errors[path]))
        if method=='HEADER_ONLY_NO_RECORD_VALUES':
            validated={x['path'] for x in c.read(M4/'empty_ledger_verdicts.csv')}
            if path in validated:
                final='PRIOR_VERIFIED_EMPTY_LEDGER'
        if previous not in COMPARED and content in COMPARED:
            additions.append((pid,path,stage,content,target,method))
        if complete:
            exact.append((pid,path,stage,method,target,counts['D'],counts['F']+counts['R']+counts['N']+counts['U']))
        if content not in COMPARED or final=='PRIOR_VERIFIED_EMPTY_LEDGER':
            independent.append((pid,path,fmt,method,reviewedrows,len(corpus.refs[path]),
                                'VERIFIED_INDEPENDENT_EMPTY' if final=='PRIOR_VERIFIED_EMPTY_LEDGER' else 'FULL_BODY_INSPECTED_COMPARISON_OR_CLAIM_VERIFICATION_OPEN'))
        if not applicable:
            na.append((pid,path,method,final,target))
        if not complete and final!='PRIOR_VERIFIED_EMPTY_LEDGER' and not (method=='DECODED_WHOLE_IMAGE_EQUAL' or fmt=='TEXT' and bool(target) and corpus.bodies[path][1][0]==corpus.bodies[target][1][0]):
            incomplete.append((pid,path,stage,final,method,target,counts['F']+counts['R']+counts['N']+counts['U']+counts['X']))
        if counts['D']:
            differences.append((pid,path,counts['D'],target))
        if any(counts[k] for k in 'FRNUX'):
            unmatched.append((pid,path,*(counts[k] for k in 'FRNUX'),target))
        status.append((pid,path,r['git_blob'],stage,fmt,previous,content,final,method,target,
                       source_rows,fields,reviewedrows,pairedrows,absentrows,c.js(counts)))
        meta.append((pid,fmt,c.js(detail)))
        g=groups[stage]
        for metrics in (g,global_stats):
            metrics.update({'files':1,'before_comparison':int(previous in COMPARED),'after_comparison':int(content in COMPARED),
                            'before_full_fields':int(previous=='FULL_SOURCE_FIELDS'),'after_full_fields':int(complete),
                            'full_field_applicable':int(applicable),'source_rows_or_json_nodes':source_rows,
                            'source_fields':fields,'read_or_parse_holds':int(path in corpus.errors),
                            'format_non_applicable':int(not applicable),'fully_read_files':int(path not in corpus.errors),
                            'unpaired_field_applicable_files':int(applicable and content not in COMPARED),
                            'compared_rows_or_groups':pairedrows,'no_corresponding_rows':absentrows,
                            'nonapplicable_with_whole_body_equal':int(not applicable and (method=='DECODED_WHOLE_IMAGE_EQUAL' or fmt=='TEXT' and bool(target) and corpus.bodies[path][1][0]==corpus.bodies[target][1][0])),
                            'independent_verified_empty':int(final=='PRIOR_VERIFIED_EMPTY_LEDGER')})
        field_counts.update(counts)
        by_format[fmt].update(counts)
        if num%250==0:
            print(num,path,global_stats['after_comparison'],flush=True)
    writer.finish()
    focused.save(out,corpus.resolver,corpus.visual)
    c.write(out/'file_status.csv','id path git_blob stage format previous_content_scope content_scope outcome method comparison_target source_rows_or_json_nodes source_fields newly_enumerated_groups paired_groups wholly_unmatched_groups dispositions',status)
    c.pack(out/'field_schema.csv.gz','id format original_address_schema',meta)
    c.write(out/'new_content_comparison.csv','id path stage scope comparison_target method',additions)
    c.write(out/'full_field_comparison.csv','id path stage method comparison_target differing_fields missing_held_fields',exact)
    c.write(out/'differences.csv','id path differing_positions comparison_target',differences)
    c.write(out/'unmatched.csv','id path no_field no_row no_target uncertain parse_error comparison_target',unmatched)
    c.write(out/'non_applicable.csv','id path method outcome comparison_target',na)
    c.write(out/'unfinished.csv','id path stage outcome method comparison_target missing_held_positions',incomplete)
    c.write(out/'read_errors.csv','id path error_type detail',errors)
    c.write(out/'independent_review.csv','id path format method groups_read explicit_source_lines scope',independent)
    c.dump(out/'audit.json',{'revision':'MC-ENC-MIGRATION-QUEUE-02A-WORK-MASS-6-FULL-COMPARISON',
                             'baseline':BASE,'research_tree':c.TREE,'canonical_blob':c.CANON_BLOB,
                             'metrics':global_stats,'stages':dict(groups),
                             'new_position_counts':field_counts,'positions_by_format':by_format,'codes':STATUSES,
                             'image_contact_tiles':Counter(r[-1] for rr in corpus.visual.values() for r in rr),
                             'new_content_comparison_files':len(additions),'unfinished_files':len(incomplete),
                             'prior_full_field_evidence_reused':208,'prior_reference_manifests':[str(M5/'file_status.csv'),str(M3/'representative_links.csv.gz'),str(TRIAGE/'work_mass_2_20261213'/'representative_links.csv')],
                             'recovered_csv_files':len(readers.REPAIR)})
    a=report_readback.supplement(out)
    print(a['metrics'],dict(field_counts),a['supplemental_report_claims'],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    run(args.out)
