"""Read back pinned public 1-4 and 1-5 source ledgers from historical SQLite."""
from collections import Counter
from contextlib import closing
import csv
import hashlib
import lzma
from pathlib import Path
import shutil
import sqlite3
import tempfile

MODS = Path('research/furniture_mods')
COMPARISON = MODS/'phase_1-5'
UV = MODS/'phase_1-4'
COMPARISON_TABLES = {
    'study_case':'B/CASES.csv',
    'application':'B/APPLICATIONS.csv',
    'element':'B/ELEMENTS.csv',
    'face':'B/FACES.csv.xz',
    'face_frame':'B/ANIMATION_FRAMES.csv.xz',
    'finding':'C/CROSS_CATEGORY_FINDINGS.csv',
    'parent_exception':'D/PARENT_EXCEPTIONS.csv',
    'state_exception':'D/STATE_EXCEPTIONS.csv',
    'texture_exception':'D/TEXTURE_EXPOSURE.csv',
    'runtime_check':'D/RUNTIME_CHECKS.csv',
    'phase2_handoff':'E/PHASE2_HANDOFF.csv',
}
UV_TABLES = {
    'missing_sprite_runtime':'E_followup/MISSING_SPRITE_RUNTIME.csv',
    'alternate_sprite_runtime':'E_followup/ALTERNATE_SPRITE_RUNTIME.csv',
    'alternate_sprite_model_binding':'E_followup/ALTERNATE_SPRITE_MODEL_BINDING.csv',
    'oak_chair_runtime_binding':'E_followup/OAK_CHAIR_RUNTIME_BINDING.csv',
    'atlas_probe':'E_followup/ATLAS_RUNTIME.tsv',
    'texture_exception':'entry04/TEXTURE_EXCEPTION_REVIEW.csv',
    'alternate_asset':'entry04/ALTERNATE_ASSET_CANDIDATES.csv',
    'prior_face':'entry04/PRIOR_FACE_LINKS.csv.xz',
}


UV_ALIASES = {
    'texture_exception': {'blockstate_option_faces':'blockstate_option_face_instances',
                          'blockstate_models':'models_with_direct_state_option'},
    'alternate_asset': {'path':'candidate_path','rationale':'basis'},
    'prior_face': {'ledger_path':'ledger','ledger_row':'row'},
}


def typed(value, datatype):
    if value is None:
        return None
    if datatype in {'INT','INTEGER','REAL'}:
        if value=='':
            return None
        return float(value) if datatype=='REAL' else int(value)
    return str(value)


def compare(out, io, bulk):
    rows=[]
    states={}
    zero_rows=[]
    for root, dbrel, specs in [(COMPARISON,'E/comparison.sqlite.xz',COMPARISON_TABLES),
                              (UV,'E_followup/research_texture_uv_runtime.sqlite.xz',UV_TABLES)]:
        dbpath=root/dbrel
        with tempfile.NamedTemporaryFile() as tmp:
            with lzma.open(dbpath,'rb') as orig:
                shutil.copyfileobj(orig,tmp)
            tmp.flush()
            with closing(sqlite3.connect(Path(tmp.name).as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
                assert db.execute('pragma integrity_check').fetchone()==('ok',)
                assert not db.execute('pragma foreign_key_check').fetchall()
                for table, relative in specs.items():
                    path=root/relative
                    raw=path.read_bytes()
                    h,records=bulk.table(bulk.inflate(str(path),raw),'\t' if relative.endswith('.tsv') else ',')
                    columns=list(db.execute(f'pragma table_info({table})'))
                    receipt='DOCUMENTED_EXPORT_OR_LOCAL_DB_LINK'
                    if root==COMPARISON:
                        pins=db.execute('select git_blob_sha1,sha256 from source_artifact where path=?',(str(path),)).fetchall()
                        if pins:
                            assert pins==[(bulk.blob(raw),hashlib.sha256(raw).hexdigest())]
                            receipt='SOURCE_ARTIFACT_DIGEST_MATCH'
                    common=[]
                    for _,name,datatype,required,_,pk in columns:
                        src=UV_ALIASES.get(table,{}).get(name,name) if root==UV else name
                        if src=='case_id' and src not in h and 'case' in h:
                            src='case'
                        if src in h:
                            common.append((name,h.index(src),datatype,required,pk))
                    selected=', '.join(f'"{name}"' for name,*_ in common)
                    if not common or not all(any(c[0]==k[1] for c in common) for k in columns if k[-1]):
                        rows.append((path,dbpath,table,receipt,'KEY_COLUMNS_REQUIRE_MAPPING',len(records),0,0,0,io.js([])))
                        continue
                    literal=[]
                    for record in records:
                        values=[]
                        for name,i,datatype,required,_ in common:
                            value=record[i]
                            if not required and name in {'case_id','entry02_rgba_sha256'} and not value:
                                value=None
                            values.append(typed(value,datatype))
                        literal.append(tuple(values))
                    target=Counter(db.execute(f'select {selected} from {table}'))
                    source=Counter(literal)
                    matched=sum((source&target).values())
                    status='ALL_SOURCE_COLUMNS_MATCH' if matched==len(records) and len(h)==len(common) else 'PARTIAL_SOURCE_COLUMNS_MATCH' if matched==len(records) else 'PARTIAL_ROWS_MATCH' if matched else 'NO_MATCHED_COMPARABLE_ROWS'
                    if matched:
                        states[str(path)]='FULL_SOURCE_FIELDS' if status=='ALL_SOURCE_COLUMNS_MATCH' else 'PARTIAL_OR_TARGET_COMPARISON'
                        states[str(dbpath)]='PARTIAL_OR_TARGET_COMPARISON'
                    rows.append((path,dbpath,table,receipt,status,len(records),sum(target.values()),matched,len(common),io.js([c[0] for c in common])))
                if root==UV:
                    zero_sql="""select p.ledger_path,p.ledger_row,p.texture_id,p.uv,z.outcome,z.source_pixel_box,z.frame0_rgba_sha256
                        from prior_face p join prior_zero_uv_support z using(ledger_path,ledger_row)
                        where p.finding='BOTH_ZERO_UV_NO_PIXELS' and p.entry02_rgba_sha256 is null order by p.ledger_path,p.ledger_row"""
                    archived=list(db.execute(zero_sql))
                    keys={(str(r[2]),r[3]) for r in archived}
                    source_path=UV/'C_followup/UV_SOURCE_SUPPORT.csv.xz'
                    with lzma.open(source_path,'rt',encoding='utf-8',newline='') as stream:
                        support={(r['texture_id'],r['uv']):(ordinal,r['outcome'],r['pixel_box'],r['rgba_sha256'])
                                 for ordinal,r in enumerate(csv.DictReader(stream),2)
                                 if (r['texture_id'],r['uv']) in keys and r['frame']=='0' and r['outcome'] in {'LINE_SUPPORT','POINT_SUPPORT'}}
                    for ledger,row,texture,uv,outcome,box,sha in archived:
                        ordinal,*expected=support[str(texture),uv]
                        assert expected==[outcome,box,sha]
                        zero_rows.append((ledger,row,texture,uv,outcome,box,sha,source_path,ordinal))
                    assert Counter(r[4] for r in zero_rows)=={'LINE_SUPPORT':172,'POINT_SUPPORT':4}
                    states[str(source_path)]='PARTIAL_OR_TARGET_COMPARISON'
    io.write(out/'historical_zero_uv_readback.csv','prior_path prior_record texture_id uv outcome pixel_box frame0_rgba_sha256 support_path support_record',zero_rows)
    io.write(out/'historical_sqlite_readback.csv','path database table source_receipt verdict source_rows database_rows exactly_matched_rows comparable_columns columns',rows)
    return states, {'tables_by_state':Counter(r[4] for r in rows),'source_rows':sum(r[5] for r in rows),'matched_rows':sum(r[7] for r in rows),'zero_uv_followup':Counter(r[4] for r in zero_rows)}


def compare_mods(out, io, bulk):
    phase=MODS/'phase_1-3'
    database=phase/'F/furniture_research.sqlite.xz'
    # Each SELECT follows the column mapping in the tracked 1-3-F loader.
    specs=[
        ('C/mod_furniture_catalog.csv.gz',
         'model_key mod model_id path source_hash geometry_status geometry_source_key effective_elements effective_faces',
         '''select m.model_key,m.source_id,m.resource_id,m.path,m.sha,m.static_grade,g.provider_key,g.element_instances,g.face_instances
            from model m join geometry g using(model_key)'''),
        ('C/mod_model_elements.csv.gz',
         'source_key element_index source_from source_to pivot axis angle rescale rotated_bbox',
         'select provider_key,element_index,source_from,source_to,pivot,axis,angle,rescale,rotated_bbox from element'),
        ('C/MODEL_FACES.csv.gz',
         'source_key element_index direction texture_slot uv uv_declared uv_rotation cullface tintindex',
         'select provider_key,element_index,direction,slot,uv,uv_declared,uv_rotation,cullface,tintindex from face'),
        ('D/D_BLOCKSTATES.csv','mod state_id path source_sha kind','select source_id,state_id,path,sha,kind from state'),
        ('D/D_STATE_RULES.csv.gz','mod state_id rule_index source_selector condition apply_form',
         'select s.source_id,s.state_id,r.rule_index,r.selector,r.condition,r.form from rule r join state s on s.id=r.state_id'),
        ('D/MODEL_STATE_ASSEMBLY.csv.gz','mod state_id rule_index option_index reference_status x y uvlock weight explicit_fields',
         '''select s.source_id,s.state_id,o.rule_index,o.option_index,o.target_status,o.x,o.y,
            case when o.uvlock=1 then 'true' else 'false' end,o.weight,o.explicit_fields
            from option o join state s on s.id=o.state_id'''),
        ('E/E_SAMPLE_METRICS.csv','case category mod state_id state bbox front_fill_pct side_fill_pct top_fill_pct',
         '''select n.id,n.category,s.source_id,s.state_id,n.assignment,n.bbox,n.front_fill,n.side_fill,n.top_fill
            from sample n join state s on s.id=n.state_id'''),
        ('E/CATEGORY_EVIDENCE.csv','case rule_index option_index','select sample_id,rule_index,option_index from sample_option'),
        ('../v24/chair_remaining_39_original_json_geometry_audit.csv',
         'model_ref source_path git_blob_sha parent_template parent_git_blob_sha inherited_element_instances inherited_face_instances',
         '''select m.resource_id,m.path,m.sha,p.resource_id,p.sha,g.element_instances,g.face_instances
            from model m join geometry g using(model_key) join model p on p.model_key=g.provider_key where m.source_id='AF' '''),
    ]
    output=[]
    states={}
    with tempfile.NamedTemporaryFile() as tmp:
        with lzma.open(database,'rb') as source:
            shutil.copyfileobj(source,tmp)
        tmp.flush()
        with closing(sqlite3.connect(Path(tmp.name).as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
            assert db.execute('pragma integrity_check').fetchone()==('ok',)
            assert not db.execute('pragma foreign_key_check').fetchall()
            for relative, header, query in specs:
                path=(phase/relative).resolve().relative_to(Path.cwd())
                columns=header.split()
                headers, rows=bulk.table(bulk.inflate(str(path),path.read_bytes()))
                positions=[headers.index(k) for k in columns]
                source=Counter(tuple(row[i] for i in positions) for row in rows)
                raw=db.execute(query).fetchall()
                indexed=Counter()
                for row in raw:
                    normalized=[]
                    for name,value in zip(columns,row):
                        if isinstance(value,float):
                            normalized.append(value)
                        else:
                            normalized.append('' if value is None else str(value))
                    indexed[tuple(normalized)]+=1
                floating=[i for i in range(len(columns)) if any(isinstance(row[i],float) for row in indexed)]
                normalized_source=Counter()
                for row,n in source.items():
                    key=tuple(float(value) if i in floating and value else value for i,value in enumerate(row))
                    normalized_source[key]+=n
                matched=sum((normalized_source&indexed).values())
                state='ALL_SOURCE_FIELDS_MATCH' if matched==len(rows) and len(columns)==len(headers) else 'ALL_ROWS_SELECTED_FIELDS_MATCH' if matched==len(rows) else 'PARTIAL_ROW_MATCH' if matched else 'NO_MATCH'
                output.append((path,database,state,len(rows),matched,len(columns),io.js(columns)))
                if matched:
                    states[str(path)]='FULL_SOURCE_FIELDS' if state=='ALL_SOURCE_FIELDS_MATCH' else 'PARTIAL_OR_TARGET_COMPARISON'
            prior_texture = {}
            for p,sha,n,v,rid in db.execute('''select p.ledger,p.ledger_blob_sha,p.ledger_line,p.prior_sha,t.resource_id
                        from prior_texture p join texture t ON t.id=p.texture_id where p.prior_sha=t.sha'''):
                prior_texture.setdefault((p,sha),[]).append((n,v,rid))
            prior_links=[]
            name_columns={'AF':('texture', 'another_furniture'), 'HC':('name', 'handcrafted')}
            for path,sha in sorted(prior_texture):
                file=Path(path)
                assert bulk.blob(file.read_bytes())==sha
                fields,rows=bulk.table(file.read_bytes())
                counts=Counter()
                for i,value,resource in sorted(prior_texture[path,sha]):
                    row=dict(zip(fields,rows[i-2]))
                    prefix=resource.split(':')[0]
                    field=next(k for k,namespace in name_columns.values() if namespace==prefix)
                    label='PINNED_TEXTURE_SHA_AND_ID_MATCH' if resource.endswith('/'+row[field]) or resource.split(':',1)[1]==row[field] or resource==row[field] else 'CHECK_TEXTURE_ALIAS'
                    if value not in row.values():
                        label='CHECK_TEXTURE_HASH'
                    counts[label]+=1
                    prior_links.append((path,i,resource,value,label))
                if counts['PINNED_TEXTURE_SHA_AND_ID_MATCH']:
                    states[path]='PARTIAL_OR_TARGET_COMPARISON'
            io.write(out/'mod_prior_texture_readback.csv','path source_record resource_id git_blob verdict',prior_links)
    states[str(database)]='PARTIAL_OR_TARGET_COMPARISON'
    io.write(out/'mod_sqlite_readback.csv','path historical_database verdict source_rows matched_rows compared_columns columns',output)
    return states, {'files':len(states),'table_rows':sum(x[3] for x in output),'matched_table_rows':sum(x[4] for x in output),
                    'table_verdicts':Counter(x[2] for x in output),'prior_texture_verdicts':Counter(r[4] for r in prior_links)}
