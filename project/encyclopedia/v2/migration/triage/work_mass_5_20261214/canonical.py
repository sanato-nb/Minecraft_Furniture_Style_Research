"""Read-only 06B checks against explicit payload fields and exact derivations."""
from collections import defaultdict
from contextlib import closing
import json
import sqlite3

from migration_links import DB_SHA, PNG, MODEL, FACE
from subjects import equal
import hashlib
from inputs import js

MODEL_EXTRA={'own_faces':'effective_face_declaration_refs',
             'effective_face_declaration_refs':'effective_face_declaration_refs'}
STYLE={'effective_explicit_uv':'UV_explicit','effective_implicit_uv':'UV_key_absent'}
FACE_EXTRA={'rotation':'face_rotation_original','tintindex':'tintindex'}


def examine(path, facts, resolver):
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==DB_SHA
    model=defaultdict(list)
    for fid,(kind,asset,sha,scope,metric,unit,value) in facts.items():
        model[asset,sha].append((fid,kind,scope,metric,value))
    hits=defaultdict(set)
    known_paths=set()
    def add(fid,item,address,status='DIRECT'):
        hits[fid].add((status,item,address))
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        for item,kind,payload in db.execute("select item_id,kind,payload from mc_item where revision='MC-ENC-06B-VANILLA-PRIMARY-1' order by item_id"):
            data=json.loads(payload)
            if kind in ('model','texture'):
                inv=data['inventory']
                known_paths.add(inv['path'])
                projections=model.get((inv['path'],inv['sha']),())
                for fid,wanted,scope,metric,value in projections:
                    if wanted!=kind:
                        continue
                    if kind=='texture':
                        audit=data.get('png_audit',{})
                        if audit.get('git_blob_sha')!=inv['sha']:
                            continue
                        q=PNG.get(metric,{'file_sha256':'file_sha256'}.get(metric))
                        if q and audit.get(q) is not None and equal(audit[q],value):
                            add(fid,item,'/png_audit/'+q)
                        if metric=='pixels' and all(type(audit.get(k)) is int for k in ('original_width','original_height')):
                            if audit['original_width']*audit['original_height']==value:
                                add(fid,item,'/png_audit/original_width × original_height','EXACT_DERIVATION')
                    if kind=='model':
                        g=data.get('geometry',{})
                        fs=data.get('F_style',{})
                        if g.get('git_blob_sha')!=inv['sha']:
                            continue
                        provider=[g.get('geometry_provider_path'),g.get('geometry_provider_sha')]
                        if scope and scope!=provider:
                            continue
                        q=MODEL.get(metric)
                        if metric=='effective_face_declaration_refs':
                            q=MODEL_EXTRA[metric]
                        if metric=='own_faces' and provider==[inv['path'],inv['sha']]:
                            q=MODEL_EXTRA[metric]
                        if q and g.get(q) is not None and equal(g[q],value):
                            add(fid,item,'/geometry/'+q)
                        q=STYLE.get(metric)
                        if q and scope==provider and [fs.get('geometry_provider_path'),fs.get('geometry_provider_sha')]==scope:
                            if fs.get(q) is not None and equal(fs[q],value):
                                add(fid,item,'/F_style/'+q,'EQUIVALENT_SCOPED_FIELD')
            elif kind=='face':
                f=data.get('C',{})
                known_paths.add(f.get('leaf_path'))
                projections=model.get((f.get('leaf_path'),f.get('leaf_sha')),())
                for fid,wanted,scope,metric,value in projections:
                    if wanted not in ('element','face') or scope[:3]!=[f.get('geometry_path'),f.get('geometry_sha'),f.get('element_index')]:
                        continue
                    if wanted=='face' and scope[-1]!=f.get('direction'):
                        continue
                    q=FACE.get(metric,FACE_EXTRA.get(metric))
                    if q and f.get(q) is not None and equal(f[q],value):
                        add(fid,item,'/C/'+q)
                    if metric=='uv_key_explicit' and f.get('uv_type') in ('explicit_source','implicit_source_absent'):
                        if value==(f['uv_type']=='explicit_source'):
                            add(fid,item,'/C/uv_type','EXACT_DERIVATION')
            elif kind=='state':
                known_paths.add(data.get('D_state_identity',{}).get('source_path'))
            elif kind=='asset':
                known_paths.add(data.get('inventory',{}).get('path'))
            elif kind=='application':
                a=data.get('D',{})
                key=(a.get('blockstate_path'),a.get('blockstate_sha'))
                known_paths.add(key[0])
                projections=model.get(key,())
                if not projections or type(a.get('rule_index')) is not int or type(a.get('alternative_index')) is not int:
                    continue
                opt=resolver.choice(key[0],a['rule_index'],a['alternative_index'])
                if not opt or not resolver.choice_agrees(a,opt):
                    continue
                typ, condition, _, _=opt
                for fid,wanted,scope,metric,value in projections:
                    if wanted!='state_option' or scope!=[typ,js(condition),a['rule_index'],a['alternative_index']]:
                        continue
                    if metric in ('rule_index','alternative_index','model_path') and equal(a[metric],value):
                        add(fid,item,'/D/'+metric)
    return hits,known_paths
