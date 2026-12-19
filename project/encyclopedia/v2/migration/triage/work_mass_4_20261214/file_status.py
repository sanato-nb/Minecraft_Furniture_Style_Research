"""Reconcile file-level progress independently from research-value progress."""
from collections import Counter, defaultdict

import inputs as i

c=i.c
COMPARED={'FULL_SOURCE_FIELDS','PARTIAL_OR_TARGET_COMPARISON'}


def run(db,inv,compared,material_files,empties,closed,residual_by_file):
    exclusions={x['source_path']:x for x in c.read(i.M3/'reread_exclusions.csv')}
    role={r['path']:r['category'] for r in c.records(i.M3/'direct_review.csv.gz')}
    paths_in_catalog=Counter(dict(db.execute('select path,count(*) from eligible_observation group by path')))
    old_pending={r['path'] for r in c.read(i.M3/'unfinished.csv')}
    computed=[]
    unfinished=[]
    completed=[]
    priority=[]
    research_value_queue=[]
    holds=[]
    by_stage=defaultdict(Counter)
    base={}
    aspects=Counter()
    for p,r in sorted(inv.items()):
        prior=r['content_scope']
        content='PARTIAL_OR_TARGET_COMPARISON' if p in compared else prior
        residual_count=sum(residual_by_file[p].values())
        if p in exclusions:
            cleanup='PRIOR_VERIFIED_READ_ALIAS'
            evidence=exclusions[p]['basis']
        elif p in empties:
            cleanup='VERIFIED_EMPTY_IN_DOCUMENTED_SCOPE'
            evidence='empty_ledger_verdicts.csv'
        elif p in closed:
            cleanup='ALL_TYPED_RESEARCH_VALUES_LINKED'
            evidence='mod_projection_manifest.csv + full source-column proof from MASS-2'
        elif role.get(p) in {'CODE_SCHEMA','OPERATIONS','DIRECT_NAVIGATION_REVIEW'}:
            cleanup='OPERATIONAL_MATERIAL_OUTSIDE_VALUE_LEDGER'
            evidence='MASS-3 direct_review; preserve operational references'
        elif p in residual_by_file or paths_in_catalog[p]:
            cleanup='PARTIALLY_INDEXED_SCOPE_REVIEW_OPEN'
            evidence='value_sources + residual manifest'
        else:
            cleanup='IDENTITY_OR_SCOPE_REVIEW_OPEN'
            evidence='MASS-3 file status and direct review; no accepted whole-source disposition'
        scopes=(
            p,r['git_blob_sha1'],r['stage'],r['format'],r['priority'],prior,content,r['direct_review'],
            r['reread_excluded'],r['canonical_status'],paths_in_catalog[p],residual_count,cleanup,evidence,
        )
        computed.append(scopes)
        is_complete=cleanup in {'PRIOR_VERIFIED_READ_ALIAS','VERIFIED_EMPTY_IN_DOCUMENTED_SCOPE','ALL_TYPED_RESEARCH_VALUES_LINKED'}
        if is_complete:
            completed.append((p,cleanup,evidence))
        if p in old_pending and not is_complete:
            entry=(p,r['stage'],cleanup,r['canonical_status'],evidence)
            unfinished.append(entry)
            if cleanup!='OPERATIONAL_MATERIAL_OUTSIDE_VALUE_LEDGER':
                research_value_queue.append(entry)
        reasons={key:n for key,n in residual_by_file[p].items() if key in {'A','S','N','T','X'}}
        if reasons:
            holds.append((p,r['stage'],sum(reasons.values()),i.js(reasons)))
        if r['priority']=='PRIMARY_REVIEW' and p not in exclusions and p not in empties and content not in COMPARED:
            priority.append((p,r['stage'],r['git_blob_sha1'],r['format'],r['canonical_status'],cleanup))
        by_stage[r['stage']]['files']+=1
        by_stage[r['stage']]['content_compared']+=int(content in COMPARED)
        by_stage[r['stage']]['value_cleanup_completed']+=is_complete
        aspects[cleanup]+=1
        base[p]=(content,r['direct_review'])
    order={name:n for n,name in enumerate(('1-1','1-2','1-3','1-4','1-5','other'))}
    priority.sort(key=lambda x:(order[x[1]],x[3] not in {'TABLE','JSON'},x[0]))
    for _,stage,*_ in priority:
        by_stage[stage]['priority_pending']+=1
    c.write(i.OUT/'file_status.csv','path git_blob stage format priority previous_content_scope content_scope direct_review reread_excluded canonical_status indexed_static_positions prior_residual_positions cleanup_status evidence',computed)
    c.write(i.OUT/'completed_cleanup.csv','path disposition evidence',completed)
    c.write(i.OUT/'unfinished.csv','path stage disposition canonical_status evidence',unfinished)
    c.write(i.OUT/'remaining_priority.csv','path stage git_blob format canonical_status cleanup_disposition',priority)
    c.write(i.OUT/'new_content_comparison.csv','path stage basis',(
        (p,inv[p]['stage'],'material_model_readback.csv.gz' if p in material_files else 'new_file_links.csv') for p in sorted(compared)))
    c.write(i.OUT/'hold.csv','path stage held_positions verdict_counts',holds)
    c.pack(i.OUT/'research_value_queue.csv.gz','path stage disposition canonical_status evidence',research_value_queue)
    return {'files':len(inv),'files_actually_compared':sum(s[0] in COMPARED for s in base.values()),
            'new_files_compared':len(compared),
            'full_source_field_comparison':sum(s[0]=='FULL_SOURCE_FIELDS' for s in base.values()),
            'directly_reviewed_files':sum(s[1]=='1' for s in base.values()),
            'duplicate_hash_only_files':sum(s[0]=='BYTE_DUPLICATE_CHECK' for s in base.values()),
            'comparison_or_direct_review_union':sum(s[0] in COMPARED or s[1]=='1' for s in base.values()),
            'empty_ledgers_resolved_without_value_credit':len(empties),
            'cleaned_files':len(completed),'new_cleaned_files':len(completed)-len(exclusions),
            'full_research_value_partition_files':len(closed),
            'priority_without_content_comparison_raw':sum(
                r['priority']=='PRIMARY_REVIEW' and p not in exclusions and base[p][0] not in COMPARED for p,r in inv.items()),
            'priority_remaining_after_no_data_disposition':len(priority),'unfinished':len(unfinished),
            'research_value_files_remaining':len(research_value_queue),'files_with_residual_semantic_holds':len(holds),
            'cleanup_dispositions':aspects,'stage_breakdown':by_stage}
