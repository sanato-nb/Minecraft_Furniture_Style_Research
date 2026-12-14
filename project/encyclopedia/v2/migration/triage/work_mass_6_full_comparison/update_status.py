"""Record the latest coverage without rewriting previous audit categories."""
from pathlib import Path
import csv
import json

folder=Path(__file__).resolve().parent
migration=folder.parents[1]
target=migration/'STATUS.json'
status=json.loads(target.read_text())
a=json.loads((folder/'audit.json').read_text())
n=a['metrics']
old=status['coverage_audit']
if old.get('checkpoint')!='WORK-MASS-6-FULL-COMPARISON':
    status['historical_coverage_audits']['work_mass_5']=old
scope=folder.relative_to(migration).as_posix()
def records(path):
    with path.open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))
paths={r['path']:r for r in records(folder/'file_status.csv')}
prior=records(folder.parent/'work_mass_5_20261214'/'file_status.csv')
compared={'PARTIAL_OR_TARGET_COMPARISON','FULL_SOURCE_FIELDS'}
hash_only=sum(r['content_scope']=='BYTE_DUPLICATE_CHECK' for r in paths.values())
still_primary=sum(r['priority']=='PRIMARY_REVIEW' and r['reread_excluded']!='1' and
                  paths[r['path']]['content_scope'] not in compared for r in prior)
empty=n['independent_verified_empty']
status['revision']=a['revision']
status['coverage_audit']={**old,'checkpoint':'WORK-MASS-6-FULL-COMPARISON','report':scope+'/audit.json',
    'unique_content_compared_files':n['after_comparison'],'complete_source_field_comparison':n['after_full_fields'],
    'partial_or_target_only':n['after_comparison']-n['after_full_fields'],
    'additional_exact_blob_check_files':hash_only,
    'unique_files_with_content_or_hash_comparison':n['after_comparison']+hash_only,
    'content_or_direct_review':sum(r['direct_review']=='1' or paths[r['path']]['content_scope'] in compared for r in prior),
    'primary_without_content_comparison':still_primary,
    'primary_actionable_without_content_comparison':still_primary-empty,
    'fully_read_bodies':n['fully_read_files'],'full_field_applicable':n['full_field_applicable'],
    'full_comparison_followup_files':a['unfinished_files'],
}
status['work_mass_6_full_comparison']={'baseline':a['baseline'],'audit':scope+'/audit.json',
                                      'file_status':scope+'/file_status.csv','remaining':scope+'/unfinished.csv',
                                      'fixed_files':2911,'actual_content_paired_files':n['after_comparison'],
                                      'raw_full_field_files':n['after_full_fields'],'field_applicable_files':n['full_field_applicable'],
                                      'whole_bodies_read':n['fully_read_files'],'existing_full_field_proof':208,
                                      'issue_statuses_written':a['new_position_counts']}
next_file=next(r["path"] for r in paths.values() if r["stage"]=="1-1" and r["format"]=="TABLE" and r["content_scope"] not in compared)
status['next']=scope+'/unfinished.csv — '+next_file
target.write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
