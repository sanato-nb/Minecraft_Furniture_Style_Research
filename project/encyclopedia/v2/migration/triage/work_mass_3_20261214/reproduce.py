"""Reproduce public WORK-MASS-3 content evidence and aggregate the existing checkpoints."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

import asset_geometry
import common as c
import document_compare
import ledger_compare
import material_scope
import source_readback

REVISION='MC-ENC-MIGRATION-QUEUE-02A-WORK-MASS-3'
FULL='FULL_SOURCE_FIELDS'
PARTIAL='PARTIAL_OR_TARGET_COMPARISON'
HASH='BYTE_DUPLICATE_CHECK'
OPEN='STRUCTURE_OR_SIGNATURE_ONLY'
COMPARED={FULL,PARTIAL}


def merge_states(data, states, methods, role):
    for p,state in data.items():
        if state==FULL or p not in states:
            states[p]=state
        methods[p].add(role)


def summarize(inv, pending, args):
    out=c.OUT
    methods=defaultdict(set)
    result={}
    for path,field,method in [('source_comparison_summary.csv','agreeing_fields','PINNED_PUBLIC_ASSET'),
                              ('typed_asset_summary.csv','agreeing_fields','EXPLICIT_TYPED_ASSET_FIELDS'),
                              ('material_scope_summary.csv','matching_fields','FIXED_MATERIAL_MEASUREMENT')]:
        merge_states({r['path']:PARTIAL for r in c.read(out/path) if int(r[field])},
                     result,methods,method)
    links=[]
    data_counts=Counter()
    directional_sources=set()
    directional_targets=set()
    for filename,category in [('new_ledger_links.csv','CROSS_LEDGER'),('document_links.csv','DOCUMENT_COMPARISON')]:
        for r in c.read(out/filename):
            p,q,state=r['source_path'],r['target_path'],r['verdict']
            data_counts[category]+=1
            directional_sources.add(p)
            directional_targets.add(q)
            relevant_target=FULL if r.get('evidence_type') in {'PARSED_JSON_EQUAL','EXACT_TEXT_LINES_EQUAL'} else PARTIAL
            merge_states({p:state},result,methods,category)
            merge_states({q:relevant_target},result,methods,'REPRESENTATIVE_FOR_'+category)
            links.append((p,q,state,r.get('evidence_type',category),'WORK-MASS-3',filename))
    extra=out/'additional_comparisons.csv'
    if 'expanded' in args and extra.exists():
        for r in c.read(extra):
            p,q=r['path'],r['target']
            method=r['method']
            state=FULL if method in {'EXACT_DECOMPRESSED_LEDGER','HISTORICAL_SQLITE_ALL_SOURCE_COLUMNS'} else PARTIAL
            merge_states({p:state},result,methods,method)
            if q in inv and r['target_content_compared']=='1':
                merge_states({q:PARTIAL},result,methods,'REPRESENTATIVE_FOR_'+method)
            directional_sources.add(p)
            if q in inv:
                directional_targets.add(q)
            links.append((p,q,state,method,'WORK-MASS-3','additional_comparisons.csv'))
            data_counts[method]+=1
    current_sources={p for p in result if any(not x.startswith('REPRESENTATIVE_FOR_') for x in methods[p])}
    representative=set(directional_targets)
    for pattern in ('source_comparison_*.csv.gz','typed_asset_readback_*.csv.gz','material_scope_readback_*.csv.gz'):
        for shard in sorted(out.glob(pattern)):
            for r in c.records(shard):
                p,target=r['path'],r.get('target',r.get('asset'))
                matched=r['matching_fields'].split(',')
                reason=next((x for x in ('PINNED_PUBLIC_ASSET','EXPLICIT_TYPED_ASSET_FIELDS','FIXED_MATERIAL_MEASUREMENT') if x in methods[p]),'')
                if reason and any(x not in {'','data_rows','record_count'} for x in matched):
                    item=(p,target,PARTIAL,reason,'WORK-MASS-3',shard.name.split('_0')[0])
                    if not links or links[-1]!=item:
                        links.append(item)
    new_links=sorted(set(links))
    c.pack(out/'new_comparison_links.csv.gz','source_path target_path comparison method checkpoint evidence',new_links)
    inherited=[(r['source_path'],r['target_path'],r['comparison'],'PRIOR_AUDIT',r.get('checkpoint','MASS-2'),'work_mass_2_20261213/representative_links.csv')
               for r in c.read(c.PREVIOUS/'representative_links.csv')]
    c.pack(out/'representative_links.csv.gz','source_path target_path comparison method checkpoint evidence',(*inherited,*new_links))

    old_exclusions={r['source_path']:r for r in c.read(c.PREVIOUS/'reread_exclusions.csv')}
    groups=defaultdict(list)
    for p,r in inv.items():
        groups[r['git_blob_sha1']].append(p)
    exclusions=dict(old_exclusions)
    newly_excluded=[]
    for sha,paths in groups.items():
        if len(paths)<2:
            continue
        roots=[p for p in paths if p not in old_exclusions]
        if len(roots)<2:
            continue
        target=min(roots,key=lambda p:(p in pending,p))
        for p in sorted(set(roots)-{target}):
            exclusions[p]={'source_path':p,'source_blob':sha,'target_path':target,'target_blob':sha,'basis':'IDENTICAL_PINNED_GIT_BLOB'}
            newly_excluded.append(p)
    candidate_aliases=list(c.read(out/'projection_alias_candidates.csv'))
    if 'expanded' in args and (out/'exact_decompressed_aliases.csv').exists():
        candidate_aliases+=list(c.read(out/'exact_decompressed_aliases.csv'))
    for row in candidate_aliases:
        p,q=row['source_path'],row['target_path']
        if p in exclusions or q in exclusions or (p<q and q in pending and row['basis']=='SAME_DIRECTORY_SAME_LEDGER_PARSED_ROWS'):
            continue
        exclusions[p]={'source_path':p,'source_blob':inv[p]['git_blob_sha1'],'target_path':q,
                       'target_blob':inv[q]['git_blob_sha1'],'basis':row['basis']}
        newly_excluded.append(p)
    c.write(out/'reread_exclusions.csv','source_path source_blob target_path target_blob basis',
            (tuple(r[k] for k in ('source_path','source_blob','target_path','target_blob','basis')) for p,r in sorted(exclusions.items())))
    old_direct={r['path']:r for r in c.read(c.PREVIOUS/'independent_direct_reviews.csv')}
    direct=dict(old_direct)
    if 'expanded' in args:
        for p in ('direct_review_observations.csv.gz','visual_review.csv','additional_direct_notes.csv'):
            if (out/p).exists():
                for r in c.records(out/p):
                    direct.setdefault(r['path'],r)
    c.pack(out/'direct_review.csv.gz','path category locator detail checkpoint',
           ((p,r.get('category',r.get('state')),r.get('locator',r.get('evidence','')),r.get('detail',r.get('basis','')),
             'WORK-MASS-2' if p in old_direct else 'WORK-MASS-3') for p,r in sorted(direct.items())))

    old_unfinished={r['path']:r for r in c.read(c.PREVIOUS/'unfinished.csv')}
    stage_order={s:i for i,s in enumerate(('1-1','1-2','1-3','1-4','1-5','other'))}
    priority_initial={p for p,r in inv.items() if r['queue']=='PRIMARY_REVIEW'}
    queue=priority_initial-set(exclusions)
    status=[]
    inspected=[]
    holds=[]
    unfinished=[]
    compare_paths=set()
    full_paths=set()
    hash_only=set()
    stage=defaultdict(Counter)
    reasons=Counter()
    for p in sorted(inv):
        r=inv[p]
        prior=r['content_scope']
        current=result.get(p,prior)
        if prior==FULL:
            current=FULL
        if current not in COMPARED and p in newly_excluded and exclusions[p]['basis']=='IDENTICAL_PINNED_GIT_BLOB':
            current=HASH
        if current in COMPARED:
            compare_paths.add(p)
        if current==FULL:
            full_paths.add(p)
        if current==HASH:
            hash_only.add(p)
        if p in exclusions:
            reason='REUSE_PINNED_REPRESENTATIVE'
        elif p not in old_unfinished and r['canonical_status']=='ALL_FIELDS_CONFIRMED_AT_DIRECT_LOCATORS':
            reason='PRIOR_DIRECT_CANONICAL_SCOPE_COMPLETE'
        elif current==PARTIAL:
            reason='FOLLOWUP_SCOPE_OR_MEANING'
        elif current==FULL:
            reason='CANONICAL_OR_SCOPE_CONFIRMATION_PENDING'
        elif p in direct:
            reason='DIRECT_REVIEW_ONLY_NO_ACCEPTED_REPRESENTATIVE'
        elif r['format']=='TABLE' and r['records_or_lines']=='0':
            reason='HEADER_ONLY_NO_DATA_ROWS'
        elif r['format']=='PARSE_HOLD':
            reason='ORIGINAL_PARSE_HELD_READING_COPY_EXISTS'
        else:
            reason={'VISUAL':'VISUAL_REVIEW_PENDING','JSON':'NO_ACCEPTED_CROSS_FILE_LINK','TEXT':'DOCUMENT_OR_SOURCE_SEMANTICS_PENDING',
                    'TABLE':'NO_APPROVED_ROW_ALIGNMENT','SQLITE':'SQLITE_FIELD_ALIGNMENT_PENDING'}.get(r['format'],'INSUFFICIENT_EVIDENCE')
        if p in old_unfinished and p not in exclusions:
            unfinished.append((p,r['stage'],reason,r['canonical_status']))
        if current not in COMPARED and p not in exclusions:
            holds.append((p,r['stage'],r['format'],reason, int(p in direct)))
        values=(p,r['git_blob_sha1'],r['bytes'],r['stage'],r['queue'],r['format'],prior,current,
                int(p in direct),int(p in representative),int(p in exclusions),r['canonical_status'],reason,
                '|'.join(sorted(methods[p])))
        status.append(values)
        if (current in COMPARED and p in pending) or p in newly_excluded or (p in direct and p not in old_direct):
            inspected.append(values)
        stage[r['stage']]['inventory']+=1
        stage[r['stage']]['content_compared']+=current in COMPARED
        stage[r['stage']]['priority_uncompared']+=p in queue and current not in COMPARED
        stage[r['stage']]['direct_review']+=p in direct
        reasons[reason]+=1
    header='path git_blob_sha1 bytes stage priority format previous_content_scope content_scope direct_review actual_representative reread_excluded canonical_status next_action methods'
    c.write(out/'file_status.csv',header,status)
    c.write(out/'new_inspections.csv',header,inspected)
    c.write(out/'hold.csv','path stage format disposition direct_review',holds)
    c.write(out/'unfinished.csv','path stage next_action canonical_status',unfinished)
    c.write(out/'remaining_priority.csv','path stage git_blob_sha1 format canonical_status',
            ((p,inv[p]['stage'],inv[p]['git_blob_sha1'],inv[p]['format'],inv[p]['canonical_status'])
             for p in sorted(queue-compare_paths,key=lambda p:(stage_order[inv[p]['stage']],p in direct,p))))
    c.pack(out/'independent_research.csv.gz','path category checkpoint next_review',
           ((p,r.get('category',r.get('state')),'WORK-MASS-2' if p in old_direct else 'WORK-MASS-3','REUSE_SCOPE_OR_LOOK_FOR_SEMANTIC_PEER')
            for p,r in sorted(direct.items()) if r.get('category',r.get('state')) not in {'NAVIGATION','DIRECT_NAVIGATION_REVIEW','CODE_SCHEMA','OPERATIONS'}))
    meaning=[(p,reason,cstate) for p,_,reason,cstate in unfinished if reason in {'FOLLOWUP_SCOPE_OR_MEANING','DIRECT_REVIEW_ONLY_NO_ACCEPTED_REPRESENTATIVE'}]
    c.write(out/'semantic_followup.csv','path reason canonical_status',meaning)

    baseline=set(inv)-pending
    missing_definition=Counter()
    relative=0
    for f in sorted(out.glob('ledger_residual_*.csv.gz')):
        for row in c.records(f):
            missing_definition[row['state']]+=1
    relative=sum(int(r['residual_positions']) for r in c.read(out/'new_ledger_links.csv'))
    assert len(baseline)==793 and baseline<=compare_paths
    direct_categories=Counter(r.get('category',r.get('state')) for r in direct.values())
    independent_count=sum(v for k,v in direct_categories.items() if k not in {'NAVIGATION','DIRECT_NAVIGATION_REVIEW','CODE_SCHEMA','OPERATIONS'})
    counts={'inventory':len(inv),'content_compared':len(compare_paths),'new_content_compared':len(compare_paths&pending),
          'full_fields':len(full_paths),'partial_or_representative':len(compare_paths-full_paths),
          'hash_only':len(hash_only),'content_or_duplicate_hash':len(compare_paths|hash_only),
          'comparable_representative_this_round':len(representative&compare_paths),
          'new_actual_directional_sources':len(directional_sources&pending&compare_paths),
          'new_actual_directional_targets':len(directional_targets&pending&compare_paths),
          'independent_research_direct_review':independent_count,'direct_review_categories':dict(direct_categories),
          'direct_review':len(direct),'new_direct_review':len(set(direct)-old_direct.keys()),
          'content_or_direct_review':len(compare_paths|set(direct)),
          'without_content':len(inv)-len(compare_paths),'without_content_or_direct_review':len(inv)-len(compare_paths|set(direct)),
          'all_reread_exclusions':len(exclusions),'new_reread_exclusions':len(newly_excluded),
          'priority_reread_exclusions':len(priority_initial&set(exclusions)),
          'priority_remaining':len(queue),'priority_without_content':len(queue-compare_paths),
          'semantic_queue':len(meaning),'whole_file_canonical_migration_confirmed':0,'whole_file_canonical_migration_unconfirmed':len(inv),
          'unfinished':len(unfinished),'stage_breakdown':dict(stage)}
    audit={'revision':REVISION,'checkpoint':'2_EXPANDED' if 'expanded' in args else '1_CORE',
           'baseline':c.BASE,'preserved_research_tree':c.TREE,'preserved_canonical_blob':c.CANON_BLOB,
           'counts':counts,'comparison_methods':data_counts,'dispositions':reasons,
           'new_ledger_relative_cells':relative,'new_ledger_residual_locator_groups':missing_definition,
           'open_prior_residuals':{'MASS-1':426716,'MASS-2':179933},
           'legacy_queue_count':2806,'legacy_queue_definition':'MASS-2 operational queue basis retained, including its 26 completed direct canonical scopes; any newly verified exclusion is removed.',
           'protected_scope':'Public research only. The canonical, source tree, prior audit, and private data are independent.'}
    if 'expanded' in args:
        groups=out/'residual_group_audit.json'
        if groups.exists():
            audit['exact_repeated_source_cells']=json.loads(groups.read_text())
        repeated=out/'pinned_repeated_values_audit.json'
        if repeated.exists():
            audit['pinned_repeated_value_candidates']=json.loads(repeated.read_text())
        audit['core_checkpoint_audit_path']='core_file_status.csv.gz'
    c.dump(out/'audit.json',audit)
    print(io_stats(counts),flush=True)
    return audit


def io_stats(counts):
    return {k:v for k,v in counts.items() if k!='stage_breakdown'}


def main(args):
    inv=c.inventory()
    pending={p for p,r in inv.items() if r['content_scope'] not in COMPARED}
    pinned=c.tree(c.BASE,'1.21.11')
    c.OUT.mkdir(exist_ok=True)
    if 'cached' not in args:
        source_readback.run(inv,pending,pinned,c,c.bulk,c.OUT)
        asset_geometry.compare(inv,pending,pinned,c,c.bulk,c.OUT)
        material_scope.compare(inv,pending,pinned,c,c.bulk,c.OUT)
        ledger_compare.compare(inv,pending,c,c.bulk,c.OUT)
        document_compare.run(inv,pending,c,c.bulk,c.OUT)
    if 'expanded' in args and 'cached' not in args:
        import expand
        expand.run(inv)
    summarize(inv,pending,args)


if __name__=='__main__':
    main(sys.argv[1:])
