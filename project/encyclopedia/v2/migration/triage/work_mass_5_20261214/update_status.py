"""Update the rolling manifest while retaining the previous checkpoints."""
import json
from pathlib import Path

directory=Path(__file__).resolve().parent
migration=directory.parents[1]
status_path=migration/'STATUS.json'
status=json.loads(status_path.read_text())
audit=json.loads((directory/'audit.json').read_text())
relative=directory.relative_to(migration).as_posix()
progress=audit['files']
counts=audit['values']
old_uid=audit['prior_values']
previous=status['coverage_audit']
if previous['checkpoint']=='WORK-MASS-4':
    status['historical_coverage_audits']['work_mass_4']=previous
status['revision']=audit['revision']
status['coverage_audit']={
    **previous,'checkpoint':'WORK-MASS-5','report':relative+'/audit.json',
    'unique_content_compared_files':progress['content_compared'],
    'unique_files_with_content_or_hash_comparison':progress['content_compared']+previous['additional_exact_blob_check_files'],
    'partial_or_target_only':progress['content_compared']-previous['complete_source_field_comparison'],
    'primary_without_content_comparison':progress['remaining_priority']+5,
    'primary_actionable_without_content_comparison':progress['remaining_priority'],
    'next_work_files':progress['unfinished'],
}
status['work_mass_5']={
    'baseline':audit['baseline'],'audit':relative+'/audit.json',
    'file_status':relative+'/file_status.csv',
    'value_catalog_base':status['work_mass_4']['audit'],
    'value_catalog_delta':relative+'/value_index_delta_01.csv.gz',
    'pending_base_residual_positions':sum(sum(audit['pending_input'][k].values()) for k in ('MASS-1','MASS-2','MASS-3')),
    'base_residual_resolved_by_exact_value':sum(audit['after'][k].get('D',0)+audit['after'][k].get('V',0) for k in ('MASS-1','MASS-2','MASS-3')),
    'verified_value_ids':old_uid+counts['new_values'],
    'source_positions':audit['prior_source_positions']+counts['added_source_positions'],
    'duplicate_source_positions':audit['prior_duplicate_sources']+counts['new_duplicate_sources'],
    'canonical':audit['canonical'],
}
status['next']=f"{relative}/remaining_priority.csv — {progress['next_priority_file']}; continue file readback and distinct residual field/scope checks."
status_path.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
