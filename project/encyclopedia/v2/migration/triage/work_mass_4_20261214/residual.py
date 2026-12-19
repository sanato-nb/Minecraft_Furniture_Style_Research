"""Resolve and preserve all comparative residual locations without duplicating original values."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

import inputs as i
from value_rules import IMAGE_FIELDS, MODEL_FIELDS, STATE_FIELDS, ELEMENT_FIELDS, FACE_FIELDS

c=i.c
HISTORY=re.compile(r'(?:^|_)(?:runtime|ingame|certified|certification|verified|verification|status|verdict|conclusion|approval|scope_complete)(?:_|$)',re.I)
PROVENANCE=re.compile(r'(?:^|_)(?:sha\d*|blob|gitsha|revision|checkpoint|commit|evidence|provenance|receipt|scope|entry|timestamp|date|origin)(?:_|$)|(?:asset|source|ledger|release|provider)_path',re.I)
UNKNOWN={'unknown','unconfirmed','unverified','n/a','na','not_checked','not_applicable','null','none','미확인','해당 없음'}
KNOWN_FIELDS=set().union(IMAGE_FIELDS,MODEL_FIELDS,STATE_FIELDS,ELEMENT_FIELDS,FACE_FIELDS)
LABELS={
    'D':'CONFIRMED_DUPLICATE_LINK_TO_REPRESENTATIVE',
    'V':'CONFIRMED_STATIC_VALUE_ONLY_ONE_RESEARCH_ORIGIN',
    'C':'PREVIOUS_DIRECT_CANONICAL_FIELD_CONFIRMED',
    'R':'EXACTLY_RECONSTRUCTABLE_PRIOR_T6H',
    'E':'CANONICAL_EQUIVALENT_PREVIOUSLY_FOUND',
    'I':'CANDIDATE_VALUE_ABSENT_IN_PREVIOUS_06B_SEARCH_SCOPE',
    'H':'PRESERVED_HISTORICAL_STATE_OR_REVISION_CONTEXT',
    'P':'PRESERVED_SOURCE_SCOPE_OR_EVIDENCE',
    'B':'EMPTY_OR_UNKNOWN_LITERAL',
    'X':'DIFFERS_FROM_VERIFIED_PINNED_SOURCE_FIELD',
    'A':'SUBJECT_ALIGNMENT_UNCERTAIN',
    'S':'SEMANTIC_REVIEW_REQUIRED',
    'N':'SCOPED_RESEARCH_VALUE_CANDIDATE_REQUIRES_SCOPE_REVIEW',
    'T':'SOURCE_LOCATOR_OR_FIELD_HOLD',
}


def iter_specs():
    yield ('MASS-1',i.M1/'residual.csv.gz','source_path','source_record','target_path','target_record','state',('source_fields',))
    yield ('MASS-2',i.M2/'new_comparison_residual.csv.gz','source_path','source_record','target_path','target_record','state',('fields',))
    for p in sorted(i.M3.glob('ledger_residual_*.csv.gz')):
        yield ('MASS-3',p,'source_path','source_locator','target_path','target_locator','state',('missing_source_fields','different_source_fields'))
    for p in sorted(i.M3.glob('local_projection_residual_*.csv.gz')):
        yield ('MASS-3-LOCAL',p,'path','locator','target','target_locator','disposition',('absent_columns','differing_columns'))


def fields(r,keys,original,path):
    result=[]
    for col in keys:
        if r[col]=='*':
            if c.bulk.file_format(path) in {'.csv','.tsv'}:
                result.extend(original)
            else:
                # MASS-3 documents() omitted null/non-tabular leaves and ordered fields by name.
                result.extend(sorted(f for f,v in original.items() if isinstance(v,(int,float,str,list,dict))))
        elif r[col]:
            result.extend(json.loads(r[col]))
    return result


def stage_evidence(db):
    observations={}
    for p,loc,f,fact,rep_path,rep_loc,rep_field,n in db.execute('''
      select o.path,o.locator,o.field,o.fact,r.path,r.locator,r.field,r.origin_count
      from eligible_observation o join representative r on r.fact=o.fact
    '''):
        observations[p,loc,f]= (('D' if (p,loc,f)!=(rep_path,rep_loc,rep_field) else 'V'),fact)
    inherited={}
    for p,loc,name,state,_ in db.execute('select * from prior_canonical'):
        inherited[p,loc,name]={
            'EQUIVALENT_AT_OTHER_LOCATION':'E',
            'ABSENT_WITHIN_VERIFIED_06B_SCOPE':'I',
            'VERIFICATION_OR_PROVENANCE_LINK_MISSING':'P',
        }[state]
    for p,loc,name,state,_ in db.execute('select * from prior_t6h'):
        inherited[p,loc,name]={
            'EXACTLY_RECONSTRUCTABLE_FROM_COORDINATES':'R',
            'SOURCE_EVIDENCE_CONTEXT':'P','HISTORICAL_VERIFICATION_STATUS':'H',
        }[state]
    direct={r[0] for r in db.execute('select path from prior_direct_scope')}
    return observations,inherited,direct


def run(db,inv,resolver):
    observations,inherited,direct=stage_evidence(db)
    anchors=defaultdict(set)
    for p,loc,asset,sha,matched,_ in i.receipts():
        if matched:
            anchors[p,loc].add((asset,sha))
    scope_pair={ (r['path'], r['target']):r['verdict'] for r in c.read(i.M2/'conflicts.csv') }
    by_round=defaultdict(Counter)
    by_file=defaultdict(Counter)
    receipts=[]
    verified_positions=set()
    conflict_positions={}
    observed_conflicts=set()
    outputs=[]
    linked_via_existing={}
    for phase,file,source,loc_col,target,tloc_col,state_col,field_cols in iter_specs():
        recount=Counter()
        out=[]
        for ordinal,r in enumerate(c.records(file),2):
            p,loc=r[source],r[loc_col]
            original=i.row(p,loc)
            names=fields(r,field_cols,original,p)
            decisions=[]
            unmatched=not r[tloc_col]
            candidates=anchors.get((p,loc),())
            pair_context=scope_pair.get((p,r[target]))
            for field in names:
                address=p,loc,field
                value=i.lookup(original,field)
                if address in inherited:
                    verdict=inherited[address]
                elif address in observations:
                    verdict,fact=observations[address]
                    if verdict=='D':
                        verified_positions.add(address)
                elif field not in original and value is None:
                    verdict='T'
                elif p in direct:
                    verdict='C'
                elif value is None or isinstance(value,str) and (not value.strip() or value.strip().lower() in UNKNOWN):
                    verdict='B'
                elif HISTORY.search(field) or pair_context in {'DOCUMENTED_REVISION_CONTEXT','DISTINCT_VERIFIED_LEAF_COHORTS'}:
                    verdict='H'
                elif PROVENANCE.search(field):
                    verdict='P'
                elif len(candidates)==1 and field in KNOWN_FIELDS:
                    asset,sha=next(iter(candidates))
                    typed,state=resolver.verdict(asset,sha,original,field,value)
                    if state=='DIFFERS_FROM_PINNED_SOURCE':
                        verdict='X'
                        conflict_positions[address]=(asset,sha,i.js(value),i.js(typed[-1]),r[target])
                        observed_conflicts.add(address)
                    elif state=='MATCHED_PINNED_STATIC_VALUE':
                        fid=i.digest(typed)
                        rep=db.execute('select path,locator,field from representative where fact=?',(fid,)).fetchone()
                        verdict='D' if rep and tuple(rep)!=address else 'N'
                        if verdict=='D':
                            verified_positions.add(address)
                            linked_via_existing[address]=fid
                    else:
                        verdict='A' if unmatched else 'S'
                elif unmatched:
                    verdict='A'
                elif len(candidates)==1:
                    verdict='N'
                else:
                    verdict='S'
                decisions.append(verdict)
            recount.update(decisions)
            by_file[p].update(decisions)
            out.append((ordinal,''.join(decisions)))
        filename='residual_'+str(len(receipts)+1).zfill(2)+'.csv.gz'
        c.pack(i.OUT/filename,'receipt_record verdict_codes',out)
        receipts.append((filename,phase,str(file),'|'.join(field_cols),len(out),sum(recount.values()),i.js(recount)))
        by_round[phase].update(recount)
    target={'MASS-1':426716,'MASS-2':179933,'MASS-3':1283933}
    for phase,count in target.items():
        assert sum(by_round[phase].values())==count,(phase,by_round[phase])
    c.write(i.OUT/'residual_manifest.csv','shard prior_checkpoint immutable_receipt field_lists receipt_rows field_positions disposition_counts',receipts)
    c.write(i.OUT/'residual_file_summary.csv','path occurrences disposition_counts',
            ((p,sum(x.values()),i.js(x)) for p,x in sorted(by_file.items())))
    c.pack(i.OUT/'residual_additional_representative_links.csv.gz','path locator field fact_sha256',
           ((*key,value) for key,value in sorted(linked_via_existing.items())))
    c.pack(i.OUT/'conflict_candidates.csv.gz','path locator field pinned_asset pin literal pinned_value earlier_target',
           ((*key,*row) for key,row in sorted(conflict_positions.items())))
    c.dump(i.OUT/'residual_audit.json',{'input_counts':target,'inputs_processed':sum(target.values()),
        'local_additional_positions':sum(by_round['MASS-3-LOCAL'].values()),
        'verdicts_by_checkpoint':by_round,
        'resolved_duplicate_source_locations_in_residual':len(verified_positions),
        'extra_residual_locations_linked_to_existing_representative':len(linked_via_existing),
        'differing_pinned_source_locations':len(observed_conflicts),
        'files_with_residual_positions':len(by_file),'receipt_codes':LABELS,
        'ordering':'Each receipt record addresses its immutable earlier CSV. Verdict codes follow the prior field lists in listed order. A * expands to the original CSV header or sorted non-null research JSON fields.'})
    return by_round,by_file,linked_via_existing
