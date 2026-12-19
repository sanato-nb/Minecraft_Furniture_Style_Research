import sqlite3,json,pathlib,sys,csv
P=pathlib.Path
out,base=map(P,sys.argv[1:]);c=sqlite3.connect(out.resolve().as_uri()+'?mode=ro',uri=True)
c.execute('pragma cache_size=-200000');c.execute('attach ? as old',(base.resolve().as_uri()+'?mode=ro',))
q={
'root_population':'select count(*) from root',
'payload_rows':'select count(*) from payload',
'selected_values':'select count(*) from selected',
'raw_recovered_values':"select count(*) from selected where origin like '3F_existing%'",
'normalized_values':'select count(*) from semantic_value',
'named_scope_rows':'select count(*) from semantic_scope',
'linked_definition_sources':'select count(*) from semantic_source',
'general_unstructured':'select count(*) from unstructured_root where reason!="3D_pending"',
'held_3d':'select count(*) from unstructured_root where reason="3D_pending"',
'all_value_condition_source_invalid':"""select count(*) from selected s join payload p using(sid,sec,loc,col,ptr,origin,origin_key) left join source src using(sid) where not json_valid(p.condition_json) or not json_valid(p.value_json) or src.sid is null or src.path is null or length(src.blob)!=40 or s.value_type is not json_type(p.value_json) or s.condition_type is not json_type(p.condition_json)""",
'normalized_nonrecovered':"select count(*) from semantic_value where origin not like '3F_existing%'",
'normalized_not_selected':"select count(*) from semantic_value v left join selected s using(sid,sec,loc,col,ptr,origin,origin_key) where s.sid is null",
'invalid_normalized_json':"select count(*) from semantic_value where not json_valid(normalized_json)",
'invalid_scope_json':"select count(*) from semantic_scope where not json_valid(scope_json) or not json_valid(evidence_json)",
'scope_ref_missing':"""select count(*) from semantic_scope sc, json_each(sc.evidence_json,'$.rows') j left join semantic_source ss on ss.sid=json_extract(j.value,'$[0]') where ss.sid is null""",
'previous_root_missing':'select count(*) from (select * from old.root except select * from main.root)',
'previous_payload_missing':'select count(*) from (select * from old.payload except select * from main.payload)',
'previous_selection_missing':'select count(*) from (select * from old.selected except select * from main.selected)',
'previous_citation_missing':'select count(*) from (select * from old.source_citation except select * from main.source_citation)',
'by_stage':"""select src.stage,count(*),sum(v.sid is not null) from selected s join source src using(sid) left join semantic_value v using(sid,sec,loc,col,ptr) where s.origin like '3F_existing%' group by src.stage""",
'by_semantic_type':'select semantic_type,count(*) from semantic_value group by semantic_type order by count(*) desc',
'source_citation_rows':'select count(*) from source_citation',
'integrity':'pragma main.integrity_check',
'foreign_key_violations':'select count(*) from pragma_foreign_key_check'
}
m={}
for k,s in q.items():
 r=c.execute(s).fetchall();m[k]=r[0][0] if len(r)==1 and len(r[0])==1 else r;print(k,m[k],flush=True)
for k in ('general_unstructured','all_value_condition_source_invalid','normalized_nonrecovered','normalized_not_selected','invalid_normalized_json','invalid_scope_json','scope_ref_missing','previous_root_missing','previous_payload_missing','previous_selection_missing','previous_citation_missing','foreign_key_violations'):assert m[k]==0,(k,m[k])
assert m['integrity']=='ok' and m['selected_values']==2366870 and m['held_3d']==11
with (out.parent/'remaining_semantic_by_source.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['sid','stage','path','remaining_recovered_values']);w.writerows(c.execute("""select sid,src.stage,src.path,count(*) from selected s join source src using(sid) left join semantic_value v using(sid,sec,loc,col,ptr) where s.origin like '3F_existing%' and v.sid is null group by sid order by count(*) desc"""))
(out.parent/'verification.json').write_text(json.dumps(m,indent=2,ensure_ascii=False))
