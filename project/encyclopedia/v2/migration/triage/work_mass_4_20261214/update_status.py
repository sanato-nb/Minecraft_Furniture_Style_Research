"""Update the integrated checkpoint while preserving earlier audit metrics."""
import json
import sys

import inputs as i

first=sys.argv[1]
c=i.c
p=c.M/'STATUS.json'
status=json.loads(p.read_text())
data=json.loads((i.OUT/'audit.json').read_text())
files=data['file_progress']
val=data['typed_values']
prior=status['coverage_audit']
if prior.get('checkpoint')!='WORK-MASS-4':
    status.setdefault('historical_coverage_audits',{}).setdefault('work_mass_3',prior)
scope=i.OUT.relative_to(c.M)
status['revision']=data['revision']
status['coverage_audit']={
    **prior, 'checkpoint':'WORK-MASS-4',
    'report':str(scope/'audit.json'),'unique_content_compared_files':files['files_actually_compared'],
    'complete_source_field_comparison':files['full_source_field_comparison'],
    'partial_or_target_only':files['files_actually_compared']-files['full_source_field_comparison'],
    'additional_exact_blob_check_files':files['duplicate_hash_only_files'],
    'unique_files_with_content_or_hash_comparison':files['files_actually_compared']+files['duplicate_hash_only_files'],
    'direct_review':files['directly_reviewed_files'],'content_or_direct_review':files['comparison_or_direct_review_union'],
    'primary_without_content_comparison':files['priority_without_content_comparison_raw'],
    'primary_actionable_without_content_comparison':files['priority_remaining_after_no_data_disposition'],
    'next_work_files':files['unfinished'],
}
status['work_mass_4']={
    'checkpoint':data['checkpoint'],'baseline':i.BASE,'first_remote_checkpoint':first,
    'audit':str(scope/'audit.json'),'file_status':str(scope/'file_status.csv'),
    'completed_cleanup':str(scope/'completed_cleanup.csv'),'remaining_priority':str(scope/'remaining_priority.csv'),
    'research_value_queue':str(scope/'research_value_queue.csv.gz'),'residual_audit':str(scope/'residual_audit.json'),
    'verified_value_ids':val['verified_value_ids'],
    'new_same_value_source_positions_avoidable':data['new_value_review_positions_avoidable'],
    'previously_compared_csv_sqlite_scalar_pairs':data['inherited_mod_value_links']['already_proven_value_pairs_now_linked'],
    'canonical_matched_value_ids':val['CONFIRMED_AT_EXISTING_06B_LOCATOR'],'canonical_unconfirmed_value_ids':val['UNCONFIRMED'],
}
next_file=next(c.read(i.OUT/'remaining_priority.csv'))['path']
status['next']=f'{scope}/remaining_priority.csv — {next_file}. Continue scoped residual and unconfirmed migration review with the normalized value index.'
c.dump(p,status)
