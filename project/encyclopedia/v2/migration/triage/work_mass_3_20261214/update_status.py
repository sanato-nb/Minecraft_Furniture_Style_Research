"""Publish the latest integrated metrics and preserve the named historic checkpoints."""
import json
from pathlib import Path
import sys
import common as c

status_path=c.M/'STATUS.json'
status=json.loads(status_path.read_text())
report=c.OUT/'audit.json'
audit=json.loads(report.read_text())
counts=audit['counts']
short_path=report.relative_to(c.M).as_posix()
historical=status.setdefault('historical_coverage_audits',{})
historical.setdefault('work_mass_1',status['coverage_audit'])
status.update(revision=audit['revision'],progress_metric='Latest integrated corpus coverage in coverage_audit; migration rates are separate.')
status['coverage_audit']={
    'checkpoint':audit['checkpoint'],'report':short_path,'total_research_files':counts['inventory'],
    'unique_content_compared_files':counts['content_compared'],
    'complete_source_field_comparison':counts['full_fields'],
    'partial_or_target_only':counts['partial_or_representative'],
    'additional_exact_blob_check_files':counts['hash_only'],
    'unique_files_with_content_or_hash_comparison':counts['content_or_duplicate_hash'],
    'direct_review':counts['direct_review'],'content_or_direct_review':counts['content_or_direct_review'],
    'primary_queue_initial':2575,'unique_primary_read_exclusions':counts['priority_reread_exclusions'],
    'primary_queue_remaining':counts['priority_remaining'],
    'primary_without_content_comparison':counts['priority_without_content'],
    'next_work_files':counts['unfinished'],
}
status['work_mass_3']={'audit':short_path,'baseline':audit['baseline'],
                       'file_status':str(c.OUT.relative_to(c.M)/'file_status.csv'),
                       'remaining_priority':str(c.OUT.relative_to(c.M)/'remaining_priority.csv'),
                       'unfinished':str(c.OUT.relative_to(c.M)/'unfinished.csv')}
if len(sys.argv)>1:
    status['work_mass_3']['prior_remote_checkpoint']=sys.argv[1]
status['next']=(str(c.OUT.relative_to(c.M)/'remaining_priority.csv')+
                ': continue first with uncovered phase 1-1 and preserve inherited residual queues for a separate semantic pass.')
c.dump(status_path,status)
