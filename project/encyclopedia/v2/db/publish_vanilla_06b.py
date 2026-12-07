"""Publish only the exact approved 06A derived batch on a disposable copy; seal then atomic replace."""
import argparse, collections, hashlib, json, lzma, math, os, re, shutil, sqlite3, tempfile
from pathlib import Path
from contextlib import closing
import stage_vanilla_06a as s
from mc_encyclopedia import ROOT, NEW, OLD, open_ro, index, search, norm
D=ROOT/'results/MC_ENC/06B'
A=json.loads((D/'approval.json').read_text())
M=s.M
BATCH=A['batch_id']; REV=A['revision']; REL=s.REL
REPO='sanato-nb/Minecraft_Furniture_Style_Research'
APPROVAL_REF='results/MC_ENC/06B/approval.json'
EXPECTED={'model':2390,'texture':1111,'asset':1168,'state':9193,'application':19440,'face':23090,'observation':150,'exception':86,'runtime':86}
require=s.require; enc=s.enc
INTEGER=set(('bytes index width height bit_depth color_type interlace opaque_pixels transparent_pixels partial_alpha_pixels unique_alpha_values animation_physical_frames pixels_total visible_pixels unique_rgb_visible png_bytes parent_chain_depth leaf_own_element_declarations effective_element_instances effective_face_declaration_refs effective_cullface_declaration_refs zero_thickness_elements rotated_elements outside_0_16_elements inverted_elements F_queue_index applied_element_count applied_face_refs_from_B C_applied_face_refs_prior zero_thickness_element_count thin_element_count_le_1 rotated_element_count inverted_element_count outside_0_16_element_count C_explicit_UV_faces_prior C_implicit_UV_key_absent_faces_prior C_face_png_bound_refs_prior C_unbound_template_faces_prior D_prior_crosswalk_citations C_texture_slot_links_F C_unique_face_png_paths_F D_state_model_links_F D_unique_syntactic_state_ids_F D_unique_blockstate_paths_F D_rows_without_x_y_uvlock_flags_F F_direct_source_PNG_count D_original_rule_choice_count_F element_index source_rule_index rule_index alternative_index choice_index x_value y_value face_rotation_original C_applied_faces_existing_per_model C_bound_face_count_existing_per_model C_unbound_face_count_existing_per_model D_new_model_geometry_or_texture_credit D_rule_option_refs general_elements_source scene x y z').split())
FLOAT=set(('visible_pct fully_opaque_pct mean_alpha dominant_pct_visible mean_luma luma_std mean_saturation adjacent_horizontal_delta adjacent_vertical_delta direction_ratio_vertical_over_horizontal left_right_seam_delta top_bottom_seam_delta shannon_entropy_colors_bits element_axis_min_thickness element_axis_max_thickness').split())
BOOL=set(('source_sha_match animated binary_fetched B_parent_chain_source_verified no_claim_of_UV_PNG_state_runtime_validation original_F_json_direct_read original_F_json_SHA_matches leaf_declares_elements D_direct_selected runtime_verified UV_PNG_blockstate_verified new_model_identity_credit uv_x_reversed uv_y_reversed x_explicit y_explicit uvlock_explicit uvlock_value source_scope_complete_at_pinned_reference source_scope_complete_latest_live actual_ingame_verified registered_state_verified').split())
ARRAY3=set(('raw_bbox_min raw_bbox_max bbox_min bbox_max bbox_extent element_from element_to').split())
ARRAY4={'original_uv'}
ARRAY_TEXT={'parent_chain_paths','parent_chain_shas','F_direct_source_PNG_paths'}
TRUE={'true','yes'}; FALSE={'false','no'}
# No generic type guessing: literal enum / hash / path / prose stays string.
# Legacy nonnumeric or sentinel values remain exact source tokens, not defaulted.
UNKNOWN={'UNKNOWN','UNVERIFIED','NOT_TESTED','N/A','NA','NOT_APPLICABLE','UNKNOWN_NOT_REVIEWED_IN_B','NOT_IN_B_SAMPLE','NOT_PRESENT','NO_SIDECAR'}
def convert(k,v,counters):
    if v is None:
        counters['null_preserved']+=1; return None
    if not isinstance(v,str):return v
    if v.upper() in UNKNOWN or v.upper().startswith(('UNKNOWN_','UNVERIFIED_','NOT_APPLICABLE_')):
        counters['status_tokens_preserved']+=1; return v
    if k in BOOL:
        x=v.strip().casefold()
        if x in TRUE|FALSE:
            counters['boolean']+=1;return x in TRUE
    elif k in INTEGER and re.fullmatch(r'-?[0-9]+',v):
        counters['integer']+=1;return int(v)
    elif k in FLOAT and re.fullmatch(r'-?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?',v):
        n=float(v)
        if math.isfinite(n):counters['number']+=1;return n
    elif k in ARRAY3|ARRAY4|ARRAY_TEXT:
        try:a=json.loads(v)
        except (ValueError,TypeError):a=None
        if isinstance(a,list) and ((k in ARRAY_TEXT and all(isinstance(x,str) for x in a)) or (k not in ARRAY_TEXT and len(a)==(3 if k in ARRAY3 else 4) and all(type(x) in (int,float) and math.isfinite(x) for x in a))):
            counters['array']+=1;return a
    if k in BOOL|INTEGER|FLOAT|ARRAY3|ARRAY4|ARRAY_TEXT:counters['typed_field_source_token_preserved']+=1
    return v
def kind_status(k):
    return {'observation':'CALCULATED','runtime':'OBSERVED','face':'SOURCE','model':'SOURCE','texture':'SOURCE','asset':'SOURCE','state':'CALCULATED','application':'CALCULATED','exception':'OBSERVED'}[k]
# Status is record's primary basis, not promotion of every embedded source field.
def topics(kind,data):
    if kind=='face':return [('uv','DIRECT'),('shape','SUPPORT')]
    if kind in ('state','application'):return [('state','DIRECT')]
    if kind in ('exception','runtime'):return [('state','SUPPORT'),('function','SUPPORT')]
    if kind=='model':
        return [('shape','DIRECT'),('format','SUPPORT')] if 'geometry' in data else [('format','DIRECT')]
    if kind=='texture':return [('color','SUPPORT')]
    if kind=='observation':
        f=data.get('material_scope',{}).get('material_family','') or ''
        t=[('color','DIRECT')]
        for word,topic in [('목재','wood'),('금속','metal'),('직물','fabric'),('양털','fabric'),('유리','glass')]:
            if word in f:t.append((topic,'DIRECT'))
        return sorted(set(t))
    return [('state','SUPPORT')] if kind=='asset' else []
def raw_or_excluded(k,v):
    if re.search(r'(furniture_transfer|furniture_reuse|raw_(json|png|jar|bytes)|base64|private_storage)',k,re.I):return True
    if isinstance(v,str) and (re.search(r'(project[ _-]*zomboid|좀보이드|PZ_Tile_Analysis|Minecraft_Furniture_Research_Storage)',v,re.I) or v.startswith(('data:image/','data:application/'))):return True
    return False
def compact_empty_links(db):
    # The 05 logical schema, constraints and triggers are retained. WITHOUT ROWID
    # eliminates the duplicate rowid b-tree for composite-primary-key links.
    changed=[]
    for table in ('mc_item_evidence','mc_relation','mc_item_topic'):
        require(db.execute('select count(*) from '+table).fetchone()[0]==0,'not empty '+table)
        ddl=db.execute("select sql from sqlite_master where type='table' and name=?",(table,)).fetchone()[0]
        depend=[x[0] for x in db.execute("select sql from sqlite_master where tbl_name=? and type in ('index','trigger') and sql is not null order by type,name",(table,))]
        require(ddl.rstrip().endswith('STRICT'),'unexpected table DDL '+table)
        # Retain same columns, constraints, primary key, indexes and triggers.
        db.execute('drop table '+table)
        db.execute(ddl.rstrip()+', WITHOUT ROWID')
        for sql in depend:db.execute(sql)
        changed.append(table)
    # Unique(source_id,kind,locator) already provides the exact same lookup.
    db.execute('drop index mc_locator_lookup')
    # 8192 byte pages reduce fragmentation from wide JSON rows.
    db.execute('pragma page_size=8192')
    db.execute('vacuum')
    return changed
def count(db,t):return db.execute('select count(*) from '+t).fetchone()[0]
def readback(db):
    return {'counts':dict(db.execute('select kind,count(*) from mc_available_item where revision=? group by kind',(REV,))),
      'items':count(db,'mc_available_item'),'evidence':count(db,'mc_item_evidence'),'relations':count(db,'mc_relation'),'topics':count(db,'mc_item_topic'),
      'source_files':count(db,'mc_source_file'),'locators':count(db,'mc_source_locator'),'sealed_batches':db.execute("select count(*) from mc_batch where status='SEALED'").fetchone()[0],
      'synthesis_publications':count(db,'publication'),'integrity':db.execute('pragma integrity_check').fetchone()[0],
      'fk_violations':len(db.execute('pragma foreign_key_check').fetchall())}
def verify_db(db,receipt):
    rr=readback(db)
    require(rr['counts']==receipt['published_counts'],'published kind counts')
    for k in ('items','evidence','relations','topics','source_files','locators','sealed_batches','synthesis_publications','integrity','fk_violations'):
        require(rr[k]==receipt['readback'][k],'readback mismatch '+k)
    require(rr['integrity']=='ok' and rr['fk_violations']==0 and rr['sealed_batches']==1,'published integrity')
    require(not db.execute("select 1 from mc_available_item where release_key<>? or batch_id<>? limit 1",(REL,BATCH)).fetchone(),'scope')
    require(not db.execute("select 1 from mc_item i where not exists(select 1 from mc_item_evidence e where e.revision=i.revision and e.item_id=i.item_id) limit 1").fetchone(),'evidence')
    # Exact field-level payload/evidence/relation digest over published rows.
    digest=hashlib.sha256()
    for q in [
      "select item_id,kind,natural_key,payload,status,reason from mc_available_item order by item_id",
      "select e.item_id,e.field_path,s.path,s.blob,l.locator from mc_item_evidence e join mc_source_locator l on l.id=e.locator_id join mc_source_file s on s.id=l.source_id order by e.item_id,e.field_path,s.path,l.locator",
      "select from_id,kind,to_id from mc_relation order by from_id,kind,to_id"]:
        for row in db.execute(q):digest.update((enc(row)+'\n').encode())
    require(digest.hexdigest()==receipt['published_digest_sha256'],'published semantic digest')
    return rr
def migrate():
    require(A['approved'] is True and BATCH==M['id'] and A['destination']==M['destination'],'approval scope')
    require(s.blob(s.DIR/'manifest.json')==A['manifest_blob'] and len(M['groups'])==33,'manifest pin')
    require(s.blob(OLD)==A['historical_blob'],'historical pin')
    receipt_path=D/'execution.json'
    # Existing packed publication: verify exact SQLite bytes and semantic digest without changing the repo.
    packed=NEW.with_suffix('.sqlite.xz')
    if packed.exists() and not NEW.exists():
        require(receipt_path.exists(),'packed receipt missing')
        old=json.loads(receipt_path.read_text())
        require(hashlib.sha256(packed.read_bytes()).hexdigest()==old['packed_sha256'],'packed hash')
        with tempfile.TemporaryDirectory() as td:
            restored=Path(td)/NEW.name
            with lzma.open(packed,'rb') as src, restored.open('wb') as dst:shutil.copyfileobj(src,dst)
            require(s.blob(restored)==old['published_blob'],'restored blob')
            with closing(open_ro(restored)) as db:verify_db(db,old)
        print('MCENC06B_PACKED_IDEMPOTENT '+enc({'items':old['readback']['items'],'blob':old['published_blob']}))
        return old
    # Idempotent re-run of sealed publication; never insert again.
    if s.blob(NEW)!=A['baseline_blob']:
        require(receipt_path.exists(),'unexpected baseline')
        old=json.loads(receipt_path.read_text())
        require(s.blob(NEW)==old['published_blob'],'existing publication hash')
        with closing(open_ro(NEW)) as db:verify_db(db,old)
        print('MCENC06B_IDEMPOTENT '+enc({'items':old['readback']['items'],'blob':old['published_blob']}))
        return old
    D.mkdir(parents=True,exist_ok=True)
    before=s.blob(NEW); hist=s.blob(OLD); result={}
    with tempfile.TemporaryDirectory(dir=NEW.parent) as td:
        out=Path(td)/'minecraft_encyclopedia.sqlite'
        shutil.copy2(NEW,out)
        def consume(src,staged):
            require(staged['candidate_digest_sha256']==A['candidate_digest_sha256'],'candidate digest')
            require(staged['counts']==EXPECTED and staged['candidate_total']==56714 and staged['evidence_rows']==65220 and staged['relation_rows']==92989,'candidate scope')
            allowed={x['path']:x['blob'] for x in M['groups']}
            require(len(allowed)==33,'source scope')
            counters=collections.Counter();held=[];held_groups=[]; topic_rows=0
            with closing(sqlite3.connect(out)) as db:
                db.execute('pragma foreign_keys=on')
                require(count(db,'mc_item')==0 and count(db,'mc_batch')==0,'baseline empty')
                optimized=compact_empty_links(db)
                ids=set(x[0] for x in db.execute('select id from mc_topic'))
                # All inserts in one transaction. No direct writes to the actual baseline.
                with db:
                    db.execute('insert into mc_batch values(?,?,?,?,?)',(BATCH,REV,APPROVAL_REF,A['manifest_blob'],'APPROVED'))
                    file_ids={}
                    for path,blob in sorted(allowed.items()):
                        require(path.startswith('research/vanilla_') and path.endswith('.csv'),'non-approved source')
                        cur=db.execute('insert into mc_source_file(repository,ref,path,blob,rights) values(?,?,?,?,?)',(REPO,A['input_head'],path,blob,'APPROVED_DERIVED'))
                        file_ids[path]=cur.lastrowid
                    for item,kind,key,payload in src.execute('select * from candidate order by id'):
                        data=json.loads(payload)
                        invalid=[(g,k) for g,fields in data.items() for k,v in fields.items() if raw_or_excluded(k,v)]
                        if invalid:
                            held.append(item);held_groups.append({'item_id':item,'fields':invalid,'reason':'OUTSIDE_APPROVED_SCOPE_OR_RAW_CONTENT'});continue
                        typed={g:{k:convert(k,v,counters) for k,v in fields.items()} for g,fields in data.items()}
                        # Preserve every group and key, all nulls, and exact nonnumeric source values.
                        require(all(set(typed[g])==set(data[g]) for g in data),'lost field')
                        require(all(typed[g][k] is None for g,x in data.items() for k,v in x.items() if v is None),'lost null')
                        db.execute('insert into mc_item values(?,?,?,?,?,?,?,?,?)',(REV,item,BATCH,kind,REL,key,enc(typed),kind_status(kind),None))
                        for topic,rel in topics(kind,typed):
                            require(topic in ids,'topic missing')
                            db.execute('insert or ignore into mc_item_topic values(?,?,?,?)',(REV,item,topic,rel))
                    heldset=set(held)
                    loc_ids={};ev=0;rel=0
                    for item,g,path,blob,loc in src.execute('select * from evidence order by id,field_group,source_path,locator'):
                        if item in heldset:continue
                        require(allowed.get(path)==blob,'source blob mismatch')
                        kk=(file_ids[path],loc)
                        if kk not in loc_ids:
                            cur=db.execute("insert into mc_source_locator(source_id,kind,locator) values(?,'CSV_KEY',?)",kk);loc_ids[kk]=cur.lastrowid
                        db.execute('insert into mc_item_evidence values(?,?,?,?)',(REV,item,g,loc_ids[kk]));ev+=1
                    for a,k,z in src.execute('select * from relation order by source,kind,target'):
                        if a in heldset or z in heldset:continue
                        db.execute('insert into mc_relation values(?,?,?,?)',(REV,a,k,z));rel+=1
                    require(count(db,'mc_available_item')==0,'draft visible')
                    require(count(db,'mc_item')+len(held)==56714,'item accounting')
                    require(count(db,'mc_item_evidence')==ev and count(db,'mc_relation')==rel,'edge accounting')
                    if not held:require(ev==65220 and rel==92989,'edge totals')
                    db.execute("update mc_batch set status='SEALED' where batch_id=?",(BATCH,))
                    # Deliberate failed write must be rejected; transaction still valid.
                    try:db.execute("update mc_item set reason='tamper' where revision=? and item_id=(select min(item_id) from mc_item)",(REV,))
                    except sqlite3.IntegrityError:pass
                    else:raise ValueError('sealed mutation permitted')
                rr=readback(db);require(rr['integrity']=='ok' and rr['fk_violations']==0,'output integrity')
                require(rr['items']==56714-len(held),'sealed item count')
                digest=hashlib.sha256()
                for q in [
                  "select item_id,kind,natural_key,payload,status,reason from mc_available_item order by item_id",
                  "select e.item_id,e.field_path,s.path,s.blob,l.locator from mc_item_evidence e join mc_source_locator l on l.id=e.locator_id join mc_source_file s on s.id=l.source_id order by e.item_id,e.field_path,s.path,l.locator",
                  "select from_id,kind,to_id from mc_relation order by from_id,kind,to_id"]:
                    for row in db.execute(q):digest.update((enc(row)+'\n').encode())
                examples={}
                for name,kind,key in [('oak_slab','model',['1.21.11/assets/minecraft/models/block/oak_slab.json']),('oak_planks','texture',['1.21.11/assets/minecraft/textures/block/oak_planks.png']),('material','observation',['material','1-1-01-001'])]:
                    rid=s.idfor(kind,key)
                    row=db.execute('select payload from mc_available_item where item_id=?',(rid,)).fetchone()
                    require(row is not None,'missing sample '+name)
                    v=json.loads(row[0])
                    examples[name]={'id':rid,'fields':{g:{k:z for k,z in x.items() if k in ('width','height','mean_luma','luma_std','direction_ratio_vertical_over_horizontal','raw_bbox_min','raw_bbox_max','effective_element_instances','effective_face_declaration_refs','runtime_verified','actual_ingame_verified')} for g,x in v.items()},'evidence':db.execute('select count(*) from mc_item_evidence where item_id=?',(rid,)).fetchone()[0]}
                require(examples['oak_slab']['fields']['geometry']['raw_bbox_max']==[16,8,16],'typed slab')
                require(examples['oak_planks']['fields']['png_audit']['width']==16,'typed png')
                require(examples['material']['fields']['material_measurement']['mean_luma']==133.7241,'typed mean')
                require(examples['material']['fields']['material_scope']['actual_ingame_verified'] is False,'no game promotion')
                result.update({'batch':BATCH,'revision':REV,'manifest_blob':A['manifest_blob'],'approval_ref':APPROVAL_REF,'candidate_digest_sha256':staged['candidate_digest_sha256'],'candidate_count':56714,'published_counts':rr['counts'],'held':held_groups,'readback':rr,'conversion':dict(counters),'published_digest_sha256':digest.hexdigest(),'examples':examples,'checks':{'exact_candidate_digest':True,'draft_hidden':True,'sealed_mutation_rejected':True,'all_published_items_have_evidence':True,'historical_db_unchanged':True,'no_raw_assets_copied':True},'limits':'Published record primary basis is not an all-field validation. Historical SOURCE/CALCULATED/OBSERVED and explicit tokens retained. Untyped/ambiguous values remain source strings. Actual source evidence rows are linked by group; no new game/visual research. No global license certification.'})
                # Compact DB before publishing; normal SQLite, no LFS or compression.
                db.execute('vacuum')
                result['physical_storage']={'without_rowid':optimized,'removed_redundant_index':'mc_locator_lookup','page_size':db.execute('pragma page_size').fetchone()[0]}
                result['physical_storage']['largest_btrees']=[{'name':n,'bytes':z} for n,z in db.execute("select name,sum(pgsize) from dbstat group by name order by sum(pgsize) desc limit 15")]
            with closing(open_ro(out)) as db:verify_db(db,result)
        s.stage(consume)
        require(s.blob(NEW)==before and s.blob(OLD)==hist,'baseline modified during stage')
        print('MCENC06B_SIZE '+enc({'bytes':out.stat().st_size,'physical':result.get('physical_storage')}),flush=True)
        # Actual named SQLite is materialized in the worktree; Git transport is losslessly packed below.
        result['published_blob']=s.blob(out);result['published_sha256']=hashlib.sha256(out.read_bytes()).hexdigest();result['published_bytes']=out.stat().st_size
        result['historical_blob']=hist;result['baseline_blob']=before
        result['execution_run']=os.environ.get('GITHUB_RUN_ID');result['execution_head']=os.environ.get('GITHUB_SHA')
        result['status']='SEALED_APPROVED_PRIMARY_BATCH' if not result['held'] else 'SEALED_APPROVED_SUBSET_WITH_HOLD'
        os.replace(out,NEW)
    require(s.blob(NEW)==result['published_blob'] and s.blob(OLD)==hist,'final hashes')
    receipt_path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with closing(open_ro(NEW)) as db:verify_db(db,result)
    print('MCENC06B_RESULT '+enc(result))
    return result
def pack():
    # Lossless repository transport; the canonical logical SQLite filename and contents do not change.
    receipt_path=D/'execution.json'
    rr=json.loads(receipt_path.read_text())
    require(s.blob(NEW)==rr['published_blob'],'pack source')
    out=NEW.with_suffix('.sqlite.xz')
    with NEW.open('rb') as src,lzma.open(out,'wb',preset=6) as dst:shutil.copyfileobj(src,dst)
    require(out.stat().st_size<99_000_000,'packed file too large')
    with tempfile.TemporaryDirectory() as td:
        restored=Path(td)/NEW.name
        with lzma.open(out,'rb') as src,restored.open('wb') as dst:shutil.copyfileobj(src,dst)
        require(s.blob(restored)==rr['published_blob'] and hashlib.sha256(restored.read_bytes()).hexdigest()==rr['published_sha256'],'lossless restoration')
        with closing(open_ro(restored)) as db:verify_db(db,rr)
    rr.update({'repository_transport':str(out.relative_to(ROOT)),'logical_database':str(NEW.relative_to(ROOT)),'packed_blob':s.blob(out),'packed_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'packed_bytes':out.stat().st_size,'lossless_restore_verified':True,'prior_failed_runs':[47828809141,47829084157]})
    receipt_path.write_text(json.dumps(rr,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('MCENC06B_PACKED '+enc({'bytes':rr['packed_bytes'],'blob':rr['packed_blob'],'restored_bytes':rr['published_bytes'],'restored_blob':rr['published_blob'],'restored_sha256':rr['published_sha256']}))
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--pack']:pack()
    elif not sys.argv[1:]:migrate()
    else:raise SystemExit('usage: publish_vanilla_06b.py [--pack]')
