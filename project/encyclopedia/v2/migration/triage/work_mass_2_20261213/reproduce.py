"""Rebuild WORK-MASS-2 public results from the preserved working-tree inputs."""
from collections import Counter
from contextlib import closing, contextmanager
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys

import bulk_extra
import canonical
import focused
import historical
import material
import snapshots

M = Path('project/encyclopedia/v2/migration')
PRIOR = M / 'triage/work_mass_20261213'
OUT = Path(__file__).resolve().parent
BASE = '767070376a9f3ccf294da354e272798c990445c7'
REVISION = 'MC-ENC-MIGRATION-QUEUE-02A-WORK-MASS-2'
DB_SHA = 'cdf04fd7a434d1baa30fb869a3ac36843c95c9a709b812477e0ee517866531db'
sys.path.insert(0,str(PRIOR.resolve()))
import bulk
from reproduce_support import read as read_path, write, dump

js = bulk.js

def read(path):
    return read_path(Path(path))


def read_zip(path):
    with gzip.open(path,'rt', encoding='utf-8',newline='') as stream:
        yield from csv.DictReader(stream)


def write_zip(path, columns, rows):
    with path.open('wb') as stream, gzip.GzipFile(fileobj=stream, filename='', mode='wb',mtime=0) as packed:
        with io.TextIOWrapper(packed,encoding='utf-8',newline='') as text:
            w=csv.writer(text,lineterminator='\n')
            w.writerow(columns.split())
            w.writerows(rows)


def combine(inventory, new, direct, focused_paths, canonical_paths):
    previous = {r['path']:r for r in inventory}
    exclusions = list(read(PRIOR/'reread_exclusions.csv'))
    old_unfinished = {r['path']:r for r in read(PRIOR/'unfinished.csv')}
    states = Counter()
    stages = {}
    status_rows = []
    unfinished = []
    updates = []
    direct_paths={r['path'] for r in direct}
    independent_research={r['path'] for r in direct if r['state']!='DIRECT_NAVIGATION_REVIEW'}
    for path,r in previous.items():
        prior = r['content_scope']
        scope = new.get(path,prior)
        if prior=='FULL_SOURCE_FIELDS' or (prior=='PARTIAL_OR_TARGET_COMPARISON' and scope!='FULL_SOURCE_FIELDS') or prior=='BYTE_DUPLICATE_CHECK':
            scope=prior
        c_state = 'FULL_RESIDUAL_SCOPE_SEARCHED_FOLLOWUP' if path in canonical_paths else r['canonical_status']
        direct_review = path in direct_paths
        states[scope]+=1
        stage=stages.setdefault(r['stage'],Counter())
        stage['total']+=1
        stage[scope]+=1
        stage['direct_review']+=direct_review
        reason = old_unfinished.get(path,{}).get('next_content_action','')
        if scope=='PARTIAL_OR_TARGET_COMPARISON' and prior!=scope:
            reason='FOLLOW_UP_PARTIAL_OR_REPRESENTATIVE'
        elif scope=='FULL_SOURCE_FIELDS' and prior!=scope:
            reason='FOLLOW_UP_SEMANTIC_OR_CANONICAL'
        elif direct_review and scope=='STRUCTURE_OR_SIGNATURE_ONLY':
            reason='DIRECT_REVIEW_DONE_COMPARISON_OR_MIGRATION_PENDING'
        if reason:
            unfinished.append((path,reason,c_state))
        if scope!=prior or direct_review or path in focused_paths or path in canonical_paths:
            updates.append((path,r['git_blob_sha1'],prior,scope,int(direct_review),int(path in focused_paths),c_state))
        r=dict(r)
        r['content_scope']=scope
        r['canonical_status']=c_state
        status_rows.append((*r.values(),prior,int(direct_review),int(path in focused_paths)))
    base_columns=' '.join(inventory[0])
    write(OUT/'file_status.csv',base_columns+' previous_content_scope independent_direct_review focused_readback',status_rows)
    write(OUT/'unfinished.csv','path next_content_action canonical_status',unfinished)
    write(OUT/'new_inspections.csv','path git_blob_sha1 previous_content_scope content_scope independent_direct_review focused_readback canonical_status',updates)
    shutil.copyfile(PRIOR/'reread_exclusions.csv',OUT/'reread_exclusions.csv')
    base_links = list(read(PRIOR/'representative_links.csv'))
    new_links = list(read(OUT/'new_representative_links.csv'))
    write(OUT/'representative_links.csv','source_path target_path comparison checkpoint',
          ((r['source_path'],r['target_path'],r['comparison'],checkpoint) for records,checkpoint in ((base_links,'WORK-MASS-1'),(new_links,'WORK-MASS-2')) for r in records))
    inspected={row[0] for row in status_rows if row[8] in {'FULL_SOURCE_FIELDS','PARTIAL_OR_TARGET_COMPARISON'}}
    prior_content={p for p,r in previous.items() if r['content_scope'] in {'FULL_SOURCE_FIELDS','PARTIAL_OR_TARGET_COMPARISON'}}
    assert prior_content<=inspected and len(prior_content)==531 and len(states) <= 4
    priority = {p for p,r in previous.items() if r['queue']=='PRIMARY_REVIEW' and r['reread_excluded']=='0'}
    assert len(priority)==2498
    stage_order={'1-1':0,'1-2':1,'1-3':2,'1-4':3,'1-5':4,'other':5}
    ordered=sorted(priority-inspected,key=lambda p:(stage_order[previous[p]['stage']],p in direct_paths,p))
    write(OUT/'remaining_priority.csv','path stage git_blob_sha1 direct_review canonical_status',
          ((p,previous[p]['stage'],previous[p]['git_blob_sha1'],int(p in direct_paths),previous[p]['canonical_status']) for p in ordered))
    return {'listed':len(previous),'content_compared':len(inspected),'new_content_compared':len(inspected-prior_content),
            'without_content_comparison':len(previous)-len(inspected),'full_source_fields':states['FULL_SOURCE_FIELDS'],
            'partial_or_representative':states['PARTIAL_OR_TARGET_COMPARISON'],'hash_only':states['BYTE_DUPLICATE_CHECK'],
            'content_or_hash':len(inspected)+states['BYTE_DUPLICATE_CHECK'],'independent_direct_review':len(direct_paths),
            'independent_research_direct_review':len(independent_research),'direct_review_without_comparison':len(direct_paths-inspected),'duplicate_exclusions':len(exclusions),
            'priority_excluded':77,'priority_after_exclusions':len(priority),'priority_without_comparison':len(priority-inspected),
            'unfinished':len(unfinished),'whole_file_migration_certified':0,'stages':stages}


def main():
    db_path = Path(sys.argv[1]).resolve()
    with db_path.open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==DB_SHA
    inventory=list(read(PRIOR/'file_status.csv'))
    assert len(inventory)==2911 and len({r['path'] for r in inventory})==2911
    tree=subprocess.check_output(['git','rev-parse','HEAD:research'],text=True).strip()
    assert tree=='8376f54580c68aefef9300209a3f144abb2a91a8'
    current_blobs = {}
    for line in subprocess.check_output(['git','ls-tree','-rlz','HEAD','research']).decode().split('\0'):
        if line:
            details,path=line.split('\t',1)
            _,_,sha,size=details.split()
            current_blobs[path]=(sha,int(size))
    assert current_blobs=={r['path']:(r['git_blob_sha1'],int(r['bytes'])) for r in inventory}
    assert not subprocess.check_output(['git','status','--porcelain','--','research','project/encyclopedia/v2/data'])
    me=sys.modules[__name__]
    with closing(sqlite3.connect(db_path.as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        assert db.execute('select count(*) from mc_item').fetchone()==(56714,)
        assert not db.execute('pragma foreign_key_check').fetchall()
        a=focused.t6h(M,PRIOR,OUT,db,me)
        print('T6H',a,flush=True)
        b,provider_paths,models,pairs=focused.providers(M,PRIOR,OUT,db,me)
        texture,conflicts=focused.texture_conflicts(PRIOR,OUT,me)
        print('Provider and texture ledgers',b,texture,flush=True)
        repair,repairs=focused.repair(OUT,me)
        f=canonical.scan(db,PRIOR,OUT,me)
        print('Canonical',f,flush=True)
        excluded={r['source_path'] for r in read(PRIOR/'reread_exclusions.csv')}
        live_snapshots,snapshot_audit=snapshots.compare(db,inventory,excluded,OUT,me,bulk)
        print('Captured JSON',snapshot_audit,flush=True)
        material_states,material_audit=material.compare(db,inventory,OUT,me,bulk)
        print('Pinned material measurements',material_audit,flush=True)
        independent_states,independent_audit=focused.compare_independent(OUT,me,db)
        print('Independent source scopes',independent_audit,flush=True)
    difference_counts=sum((Counter(c) for c in b.values()), Counter())
    assert len(conflicts)==3
    for r in read(PRIOR/'conflicts.csv'):
        if 'GEOMETRY_PROVIDER_REUSE' in r['source_path']:
            status='DISTINCT_VERIFIED_LEAF_COHORTS' if all(b[e].get('AGGREGATE_DIFF_REVIEW',0)==0 for e in ('5','6')) else 'HOLD'
            conflicts.append((r['source_path'],r['representative'],r['differing_fields'],status,
                              f'{len(pairs)} shared provider identities; 240+240 disjoint models; see scoped count readback',
                              str(Path(r['source_path']).with_name('B_ENTRY'+Path(r['source_path']).parent.name[5:]+'_REPORT.md')),
                              str(Path(r['representative']).with_name('B_ENTRY'+Path(r['representative']).parent.name[5:]+'_REPORT.md'))))
    write(OUT/'conflicts.csv','path target prior_changed_fields verdict basis source_report target_report',conflicts)
    new,table_count,searched,comparisons,new_residual=bulk_extra.match(inventory,PRIOR,OUT,me,bulk)
    print('New ledger comparisons',table_count,searched,comparisons,new_residual,flush=True)
    d=bulk_extra.previous_residual(PRIOR,OUT,me,bulk)
    print('Prior residual classification',d,flush=True)
    historical_states,historical_audit=historical.compare(OUT,me,bulk)
    print('Historical SQLite',historical_audit,flush=True)
    mod_states,mod_audit=historical.compare_mods(OUT,me,bulk)
    print('Furniture research SQLite',mod_audit,flush=True)
    for scopes in (live_snapshots,material_states,historical_states,mod_states,independent_states):
        for p,state in scopes.items():
            if state=='FULL_SOURCE_FIELDS':
                new[p]=state
            else:
                new.setdefault(p,state)
    cache_path='research/vanilla_models/phase_1-2-B/entry10/SOURCE_JSON_CACHE_2360.json'
    new.setdefault(cache_path,'PARTIAL_OR_TARGET_COMPARISON')
    for p in provider_paths:
        new.setdefault(p,'PARTIAL_OR_TARGET_COMPARISON')
    for paths in provider_paths.values():
        for p in paths:
            new.setdefault(str(p),'PARTIAL_OR_TARGET_COMPARISON')
    for p in models:
        new.setdefault(str(p),'PARTIAL_OR_TARGET_COMPARISON')
    direct=list(read(OUT/'independent_direct_reviews.csv'))
    new_focused=set(provider_paths)|set(repairs)|{str(p) for p in models}|{cache_path}
    new_focused.update(str(p) for paths in provider_paths.values() for p in paths)
    new_focused.update(r['path'] for r in read(OUT/'t6h_history_provenance.csv'))
    new_focused.update(r[0] for r in conflicts)
    canonical_paths={r['path'] for r in read(OUT/'canonical_residual_summary.csv')}
    metrics=combine(inventory,new,direct,new_focused,canonical_paths)
    old_holds=list(read(PRIOR/'hold.csv'))
    write(OUT/'hold.csv','source_path representative old_reason detail current_disposition',
          ((r['source_path'],r['representative'],r['reason'],r['detail'],
            'READING_COPY_RECOVERED_OR_ROW_HOLD_SEE_CSV_STRUCTURE' if r['source_path'] in repairs else
            'PARTIAL_COMPARISON_ADDED_SEMANTIC_REVIEW_PENDING' if r['source_path'] in new else
            'HISTORIC_HOLD_RETAINED') for r in old_holds))
    dump(OUT/'audit.json',{'revision':REVISION,'comparison_base':BASE,'research_tree':tree,'canonical_sha256':DB_SHA,
        'metrics':metrics,'t6h':a,'providers':b,'provider_checks':difference_counts,'entry5_entry6_shared_providers':len(pairs),
        'texture_differences':texture,'conflict_dispositions':Counter(r[3] for r in conflicts),'csv_recovery':repair,
        'mass1_residual':d,'canonical':f,'snapshot_readback':snapshot_audit,'material_measurements':material_audit,'historical_sqlite_readback':historical_audit,'mod_sqlite_readback':mod_audit,'independent_research_evidence':independent_audit,'new_csv':{'candidate_files':table_count,'digest_identity_searched':searched,
        'directional_comparisons':comparisons,'remaining_relative_fields':new_residual},
        'private':{'checkpoints_opened':6,'published_payload':False,'report':'private_scope.md'}})
    print('Coverage',metrics,flush=True)

if __name__=='__main__':
    main()
