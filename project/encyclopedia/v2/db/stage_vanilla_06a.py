"""Stage report-derived vanilla candidates in a disposable SQLite.
No approval row, no writes to either encyclopedia database, no raw asset reads."""
import csv, hashlib, json, sqlite3, tempfile, collections, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[2]
DIR=ROOT/'results/MC_ENC/06A'
M=json.loads((DIR/'manifest.json').read_text())
REL='minecraft:java:1.21.11'
def enc(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def blob(p):
    x=p.read_bytes()
    return hashlib.sha1(('blob '+str(len(x))+'\0').encode()+x).hexdigest()
def require(c,msg):
    if not c:raise ValueError(msg)
def load_rows(g):
    for f in M['groups']:
        if f['group']!=g:continue
        p=REPO/f['path'];require(blob(p)==f['blob'],'source pin '+str(p))
        with p.open(encoding='utf-8-sig',newline='') as stream:
            rr=list(csv.DictReader(stream))
        require(f['expected_rows'] is None or len(rr)==f['expected_rows'],'row count '+str(p))
        require(all(None not in x and all(v is not None for v in x.values()) for x in rr),'malformed '+str(p))
        receipts.append({'group':g,'path':f['path'],'blob':f['blob'],'rows':len(rr)})
        for i,x in enumerate(rr,2):yield f,x,i
def pick(x,fields):
    return {k:(x[k] if x[k]!='' else None) for k in fields.split() if k in x}
def no_raw(x):
    # Preserve source strings/unknowns; no implicit numeric coercion or default rotations.
    return {k:(v if v!='' else None) for k,v in x.items()}
def first(x,*keys):
    return next((x[k] for k in keys if x.get(k)),None)
def idfor(kind,key):
    return kind+':'+hashlib.sha256(enc([REL,kind,key]).encode()).hexdigest()[:32]
def add(kind,key,group,payload,f,x,ordinal,locator):
    k=enc(key); ident=idfor(kind,key)
    row=db.execute('select payload from candidate where id=?',(ident,)).fetchone()
    data=json.loads(row[0]) if row else {}
    require(group not in data, 'duplicate group '+group+' '+k)
    data[group]=payload
    if row:db.execute('update candidate set payload=? where id=?',(enc(data),ident))
    else:db.execute('insert into candidate values(?,?,?,?)',(ident,kind,k,enc(data)))
    loc=enc({'key':locator,'csv_record_ordinal':ordinal-1})
    db.execute('insert into evidence values(?,?,?,?,?)',(ident,group,f['path'],f['blob'],loc))
    group_counts[group]+=1
    return ident
def connect(a,b,kind,required=True):
    if not db.execute('select 1 from candidate where id=?',(b,)).fetchone():
        missing[kind]+=1
        require(not required,'missing '+kind+' '+b)
        return
    db.execute('insert or ignore into relation values(?,?,?)',(a,kind,b))
def known(kind,key):
    return db.execute('select 1 from candidate where id=?',(idfor(kind,key),)).fetchone() is not None
def src_model(path,digest):
    require(path in inventory and inventory[path][0]=='model','unknown model '+str(path))
    if digest:require(inventory[path][1]==digest,'model SHA '+path)
def stage(consume=None):
    global receipts,group_counts,missing,db,inventory
    receipts=[];group_counts=collections.Counter();missing=collections.Counter();inventory={}
    target=ROOT/'data/minecraft_encyclopedia.sqlite';history=ROOT/'data/encyclopedia.sqlite'
    if not target.exists():target=ROOT/'data/minecraft_encyclopedia.structure.sqlite'
    before=[blob(target),blob(history)]
    require(before==[M['baseline_blob'],'c6d014bc13e50f9836f8910acb1eb3ca80095aad'],'baseline')
    with tempfile.TemporaryDirectory() as td:
        db=sqlite3.connect(Path(td)/'candidate.sqlite')
        db.executescript('''PRAGMA foreign_keys=ON;
        CREATE TABLE candidate(id TEXT PRIMARY KEY,kind TEXT NOT NULL,natural_key TEXT NOT NULL,payload TEXT NOT NULL CHECK(json_valid(payload)),UNIQUE(kind,natural_key));
        CREATE TABLE evidence(id TEXT REFERENCES candidate,field_group TEXT,source_path TEXT,blob TEXT,locator TEXT,PRIMARY KEY(id,field_group,source_path,locator));
        CREATE TABLE relation(source TEXT REFERENCES candidate,kind TEXT,target TEXT REFERENCES candidate,PRIMARY KEY(source,kind,target));''')
        for f,x,i in load_rows('inventory'):
            path=x['path'];require(path not in inventory,'duplicate inventory '+path)
            kind='model' if '/models/block/' in path else 'texture' if path.endswith('.png') else 'asset' if '/blockstates/' in path else None
            require(kind is not None,'unknown inventory type '+path)
            inventory[path]=(kind,x['sha'])
            add(kind,[path],'inventory',no_raw(x),f,x,i,{'path':path})
        for f,x,i in load_rows('png'):
            p=first(x,'source_path','path');require(inventory.get(p)==('texture',first(x,'expected_git_blob_sha','git_blob_sha')),'PNG identity '+str(p))
            add('texture',[p],'png_audit',no_raw(x),f,x,i,{'source_path':p})
        for f,x,i in load_rows('mcmeta'):
            p=x['png_path'];require(known('texture',[p]),'mcmeta texture '+p)
            add('texture',[p],'animation_metadata',no_raw(x),f,x,i,{'mcmeta_path':x['mcmeta_path']})
        ms={}
        for f,x,i in load_rows('material_scope'):
            k=(x['texture_id'],x['material_family'],x['v4_historical_sha256']);require(k not in ms,'material identity')
            ms[k]=(f,x,i)
        for f,x,i in load_rows('material'):
            k=(x['texture_id'],x['family'],x['sha256']);require(k in ms,'material join')
            sf,s,si=ms.pop(k);key=['material',s['item_id']]
            rid=add('observation',key,'material_measurement',no_raw(x),f,x,i,dict(zip(['texture_id','family','sha256'],k)))
            add('observation',key,'material_scope',pick(s,'stage_id stage_revision_at_integration stage_latest_live_revision item_id material_family texture_id v4_historical_sha256 original_v4_measurement_blob_sha stage_item_evidence_status_at_integration_pin source_scope_complete_at_pinned_reference source_scope_complete_latest_live official_client_jar_SHA1_required actual_ingame_verified animation_source_study_latest_live'),sf,s,si,{'item_id':s['item_id']})
            connect(rid,idfor('texture',[s['user_supplied_asset_path']]),'MEASURES_TEXTURE')
        require(not ms,'missing material metric rows')
        for g in ('B','geometry','F_style'):
            for f,x,i in load_rows(g):
                p=first(x,'full_source_path','model_path','source_path');digest=first(x,'git_blob_sha','model_sha')
                src_model(p,digest)
                data=no_raw(x)
                if g=='F_style':
                    data={k:v for k,v in data.items() if 'furniture_transfer' not in k and 'furniture_reuse' not in k}
                add('model',[p],g,data,f,x,i,{'model_path':p,'sha':digest})
        for f,x,i in load_rows('C'):
            p=x['leaf_path'];src_model(p,x['leaf_sha']);key=[p,int(x['element_index']),x['direction']]
            rid=add('face',key,'C',no_raw(x),f,x,i,{'leaf_path':p,'element_index':x['element_index'],'direction':x['direction']})
            connect(rid,idfor('model',[p]),'FACE_OF_MODEL')
            if x['png_path']:connect(rid,idfor('texture',[x['png_path']]),'REFERENCED_TEXTURE',False)
        for f,x,i in load_rows('erratum'):
            p=x['model_path'];key=[p,int(x['element_index']),x['direction']]
            require(known('face',key),'erratum face')
            rid=add('face',key,'C_erratum',no_raw(x),f,x,i,{'model_path':p,'element_index':x['element_index'],'direction':x['direction']})
            connect(rid,idfor('texture',[x['png_path']]),'CORRECTED_TEXTURE')
        states=set()
        for f,x,i in load_rows('D'):
            path=first(x,'blockstate_source_path','blockstate_path')
            if not path:path='1.21.11/assets/minecraft/blockstates/'+x['block']+'.json'
            require(inventory.get(path,(None,))[0]=='asset','unknown blockstate '+path)
            h=first(x,'blockstate_source_sha','blockstate_git_sha','blockstate_sha')
            if h:require(inventory[path][1]==h,'state sha '+path)
            sid=x['state_id'];key=[path,sid];rule=first(x,'source_rule_index','rule_index');choice=first(x,'alternative_index','choice_index')
            require(rule is not None and choice is not None,'missing D key')
            if tuple(key) not in states:
                states.add(tuple(key))
                rid=add('state',key,'D_state_identity',{'source_path':path,'syntactic_state_id':sid,'registered_state_verified':None},f,x,i,{'state_id':sid,'rule':rule,'choice':choice})
                connect(rid,idfor('asset',[path]),'STATE_OF_ASSET')
            rid=add('application',key+[int(rule),int(choice)],'D',no_raw(x),f,x,i,{'state_id':sid,'rule':rule,'choice':choice})
            connect(rid,idfor('state',key),'APPLICATION_OF_STATE')
            if x.get('model_path'):connect(rid,idfor('model',[x['model_path']]),'APPLIED_MODEL',False)
        for f,x,i in load_rows('exception'):
            p=x['model_path'];src_model(p,x['model_sha'])
            rid=add('exception',['E',p],'E_exception',no_raw(x),f,x,i,{'model_path':p})
            connect(rid,idfor('model',[p]),'EXCEPTION_OF_MODEL')
        for f,x,i in load_rows('runtime'):
            # Historical outcomes preserve report-defined state & scene, no new runtime claim.
            key=['E_runtime',x['model'],x['model_sha'],x['state'],x['scene']]
            add('runtime',key,'E_runtime',no_raw(x),f,x,i,{'model':x['model'],'state':x['state'],'scene':x['scene']})
        db.commit()
        counts=dict(db.execute('select kind,count(*) from candidate group by kind'))
        require(counts.get('model')==2390 and counts.get('texture')==1111 and counts.get('asset')==1168,'inventory totals')
        for k,n in [('face',23090),('application',19440),('observation',150),('exception',86),('runtime',86)]:
            require(counts.get(k)==n,'count '+k+': '+str(counts.get(k)))
        for g,n in [('png_audit',1111),('B',2390),('geometry',2360),('F_style',2390),('C_erratum',6),('animation_metadata',99)]:
            require(group_counts[g]==n,'group count '+g+': '+str(group_counts[g]))
        require(db.execute('pragma integrity_check').fetchone()[0]=='ok' and not db.execute('pragma foreign_key_check').fetchall(),'scratch integrity')
        digest=hashlib.sha256()
        for table,order in [('candidate','id'),('evidence','id,field_group,source_path,locator'),('relation','source,kind,target')]:
            for row in db.execute('select * from '+table+' order by '+order):digest.update((enc(row)+'\n').encode())
        examples={}
        for name,kind,key in [('oak_slab','model',['1.21.11/assets/minecraft/models/block/oak_slab.json']),('oak_planks','texture',['1.21.11/assets/minecraft/textures/block/oak_planks.png']),('material','observation',['material','1-1-01-001'])]:
            row=db.execute('select payload from candidate where id=?',(idfor(kind,key),)).fetchone()
            if row:
                data=json.loads(row[0]);examples[name]={'groups':list(data),'selected':{g:{k:v for k,v in x.items() if k in ('width','height','mean_luma','luma_std','direction_ratio_vertical_over_horizontal','raw_bbox_min','raw_bbox_max','effective_element_instances','effective_face_declaration_refs','runtime_verified','actual_ingame_verified')} for g,x in data.items()}}
        result={'status':'SCRATCH_CANDIDATES_READY_PENDING_APPROVAL','manifest_blob':blob(DIR/'manifest.json'),'counts':counts,'group_counts':dict(group_counts),'candidate_total':sum(counts.values()),'evidence_rows':db.execute('select count(*) from evidence').fetchone()[0],'relation_rows':db.execute('select count(*) from relation').fetchone()[0],'unresolved_optional_relations':dict(missing),'source_receipts':receipts,'candidate_digest_sha256':digest.hexdigest(),'examples':examples,'scratch_integrity':'ok','scratch_fk_violations':0,'canonical_rows_written':0,'limits':'CSV source strings preserved, empty values null; no new pixel/render analysis; explicit field conversion and approval publication still separate; source observations remain historical. No raw assets or candidate DB committed.'}
        if consume is not None:consume(db,result)
        db.close()
    require(before==[blob(target),blob(history)],'canonical mutation')
    return result
if __name__=='__main__':print(json.dumps(stage(),ensure_ascii=False,indent=2))
