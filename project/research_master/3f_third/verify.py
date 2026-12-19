import sqlite3,json,sys,pathlib
P=pathlib.Path
out,prior,base=map(P,sys.argv[1:])
c=sqlite3.connect(out.resolve().as_uri()+'?mode=ro',uri=True)
c.execute('pragma cache_size=-200000')
c.execute('attach ? as old',(prior.resolve().as_uri()+'?mode=ro',));c.execute('attach ? as b',(base.resolve().as_uri()+'?mode=ro',))
q={
'root_population':'select count(*) from root',
'structured_roots':'select count(*) from selected',
'payload_rows':'select count(*) from payload',
'newly_recovered':"select count(*) from selected where origin='3F_existing_source_recovery_third'",
'missing_reason':'select reason,count(*) from unstructured_root group by reason',
'by_stage':'''select src.stage,count(*),sum(s.sid is not null),sum(coalesce(s.origin='3F_existing_source_recovery_third',0)) from root r join source src using(sid) left join selected s using(sid,sec,loc,col,ptr) group by src.stage''',
'addresses_with_structured_root':'''select count(*) from b.address_representative r join selected s on (r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr)=(s.sid,s.sec,s.loc,s.col,s.ptr)''',
'address_population':'select count(*) from b.address_state',
'held_3i':'select count(*) from b.held',
'pending_3d':'''select count(*) from b.address_state where outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')''',
'source_citation_rows':'select count(*) from source_citation',
'source_citation_pairs':'select count(*) from (select distinct doc_sid,target_sid from source_citation)',
'old_selected_missing':'select count(*) from (select * from old.selected except select * from main.selected)',
'old_payload_missing':'select count(*) from (select * from old.payload except select * from main.payload)',
'old_root_missing':'select count(*) from (select * from old.root except select * from main.root)',
'old_citation_missing':'select count(*) from (select * from old.source_citation except select * from main.source_citation)',
'new_old_overlap':"select count(*) from main.selected s join old.selected o using(sid,sec,loc,col,ptr) where s.origin='3F_existing_source_recovery_third'",
 'new_context_value_mismatch':"""select count(*) from payload p join root r using(sid,sec,loc,col,ptr) left join recovery3_context rc on rc.sid=p.sid and rc.sec=p.sec and rc.loc=json_extract(p.condition_json,'$.context_locator') where p.origin='3F_existing_source_recovery_third' and (rc.sid is null or (p.sec!='json' and (json_extract(rc.context_json,'$.values['||p.col||']') is not json_extract(p.value_json,'$') or json_extract(rc.context_json,'$.columns['||p.col||']') is not r.field)))""",
'new_pending_overlap':"""select count(*) from selected s join root r using(sid,sec,loc,col,ptr) where s.origin='3F_existing_source_recovery_third' and r.outcome in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope')""",
'recovered_sources':'select count(*) from recovery3_source',
'recovered_rows':'select count(*) from recovery3_context',
'integrity':'pragma main.integrity_check',
'foreign_key_violations':'select count(*) from pragma_foreign_key_check'
}
metrics={}
for k,v in q.items():
 rows=c.execute(v).fetchall(); metrics[k]=rows[0][0] if len(rows)==1 and len(rows[0])==1 else rows;print(k,metrics[k],flush=True)
for k in ('old_selected_missing','old_payload_missing','old_root_missing','old_citation_missing','new_old_overlap','new_context_value_mismatch','new_pending_overlap','foreign_key_violations'):assert metrics[k]==0,(k,metrics[k])
assert metrics['missing_reason']==[('3D_pending',11)]
assert metrics['integrity']=='ok' and metrics['structured_roots']==2275182+metrics['newly_recovered']
(out.parent/'verification.json').write_text(json.dumps(metrics,indent=2,ensure_ascii=False))
