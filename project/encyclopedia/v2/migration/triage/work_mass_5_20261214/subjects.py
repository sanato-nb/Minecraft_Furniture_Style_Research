"""Pinned resource identity and exact, scope-aware readbacks."""
from collections import defaultdict
from functools import lru_cache
import json
import re
from pathlib import Path

import inputs as i
from value_rules import Static, typed, FACE
from material_readback import MODEL_NAMES, MODEL_SHA, STATE_NAMES, STATE_SHA, raw_name, original_array

ROOT = '1.21.11/assets/'
HEX = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}', re.I)
TEXTURE = ('png_path', 'texture_path', 'texture_file', 'source_path', 'source_png_path',
           'original_png_path', 'file_path', 'path', 'texture_id', 'asset_id', 'texture')
TEXTURE_SHA = ('png_sha', 'png_sha256', 'source_png_sha', 'original_png_git_blob_sha1',
               'png_git_blob_sha', 'git_blob_sha', 'git_blob_sha1', 'git_sha', 'source_sha',
               'source_git_blob_sha', 'sha', 'sha256', 'file_sha256', 'git_blob')
MODEL_PATH = (*MODEL_NAMES,'source_path','path','full_source_path','model_json','model_resource_path')
MODEL_PIN = (*MODEL_SHA,'model_git_sha','git_sha','source_git_blob_sha','source_git_sha','sha','git_blob')
STATE_PATH = (*STATE_NAMES,'path','asset_path')
STATE_PIN = (*STATE_SHA,'blockstate_source_sha','git_sha','sha','git_blob')
PROVIDER = ('provider_path', 'geometry_path','geometry_provider_path')
PROVIDER_PIN = ('provider_sha','geometry_sha','geometry_provider_sha','source_geometry_provider_sha')
MOD_ROOT = Path('research/furniture_mods/phase_1-3/B/source_verification')


def resource(value, folder):
    if not isinstance(value,str) or not value:
        return ()
    if folder == 'textures':
        if value.startswith(ROOT):
            return (value,)
        if value.startswith('assets/'):
            return ('1.21.11/'+value,)
        key=value.removeprefix('minecraft:').removeprefix('textures/').removesuffix('.png')
        if re.fullmatch(r'[a-z0-9_./-]+',key):
            return (ROOT+'minecraft/textures/'+key+'.png',)
        return ()
    return raw_name(value,folder)


def integer(record, *names):
    values={int(str(record[k])) for k in names if str(record.get(k,'')).isdigit()}
    return next(iter(values)) if len(values)==1 else None


def parse(value):
    if not isinstance(value,str):
        return value
    try:
        return json.loads(value)
    except ValueError:
        return value


def equal(value, expected):
    if type(expected) is bool and isinstance(value,str) and value.lower() in ('yes','no'):
        return (value.lower()=='yes')==expected
    if isinstance(expected,list):
        value=original_array(value) if isinstance(value,str) else value
        return value==expected and value is not None
    return typed(value,expected)==expected


class Resolver(Static):
    def __init__(self,pins):
        super().__init__(pins,i.c.bulk)
        c=i.c
        scopes={(r['mod_id'],r['family']):r['pinned_git_commit_or_jar_sha256']
                for r in c.read(MOD_ROOT/'B_FIXED_THREE_SOURCE_SCOPE.csv')}
        audit=json.loads((MOD_ROOT/'B_INDEPENDENT_SOURCE_RECOUNT.json').read_text())
        self.mods={}
        for mod,check in audit['per_mod'].items():
            assert check['hash_mismatches']==0 and check['invalid_json']==0
            source=MOD_ROOT/f'B_{mod}_SOURCE_BODIES.csv.gz'
            rows=list(c.records(source))
            assert len(rows)==check['paths']
            for row in rows:
                if row['parse']=='STRICT_JSON' and HEX.fullmatch(row['sha']):
                    self.mods[str(source),row['path'],row['sha']]=(mod,scopes[mod,row['family']],row['family'])

    def pin(self,row,names,shas,folder):
        hints={row[k].lower() for k in shas if isinstance(row.get(k),str) and HEX.fullmatch(row[k])}
        if not hints:
            return None
        paths={p for k in names for p in resource(row.get(k),folder) if p in self.pinned and '/'+folder+'/' in p}
        proven={p for p in paths if self.pinned[p][0] in hints or
                (any(len(h)==64 for h in hints) and self.read(p)[1] in hints)}
        return next(iter(proven)) if len(proven)==1 else None

    def subject(self,kind,asset,scope=()):
        return kind,asset,self.pinned[asset][0],tuple(scope)

    def identify(self,path,row,parent):
        mod=self.mods.get((path,row.get('path'),row.get('sha')))
        if mod:
            return ('mod_'+mod[2],row['path'],row['sha'],mod[:2]),None
        state=self.pin(parent or row,STATE_PATH,STATE_PIN,'blockstates')
        rule=integer(row,'rule_index')
        alt=integer(row,'alternative_index','option_index','choice_index')
        if state and rule is not None and alt is not None:
            choice=self.choice(state,rule,alt)
            if choice and self.choice_agrees(row,choice):
                kind,condition,*_=choice
                scope=(kind,i.js(condition),rule,alt)
                if parent and parent.get('state_id') and parent.get('property_key') is not None:
                    return self.subject('state_application',state,(*scope,parent['state_id'],parent['property_key'])),choice
                return self.subject('state_option',state,scope),choice
            # An application must retain its actually selected rule and model.
            return None,None
        if state and not any(k in row for k in ('model_path','model_sha')):
            return self.subject('blockstate',state),None
        model=self.pin(row,MODEL_PATH,MODEL_PIN,'models')
        if model:
            index=integer(row,'element','element_index','original_element_index')
            directions={row[k] for k in ('direction','face','face_direction','local_face','source_face','face_side')
                        if isinstance(row.get(k),str) and row[k] in FACE}
            if index is not None:
                provider=self.provider(model)
                if not provider:
                    return None,None
                if any(row.get(k) and provider not in resource(row[k],'models') for k in PROVIDER):
                    return None,None
                if any(row.get(k) and row[k] not in (self.pinned[provider][0],self.read(provider)[1]) for k in PROVIDER_PIN):
                    return None,None
                elements=self.json(provider)['elements']
                if index>=len(elements) or len(directions)>1:
                    return None,None
                scope=(provider,self.pinned[provider][0],index)
                element=elements[index]
                if directions:
                    direction,=directions
                    face=element.get('faces',{}).get(direction)
                    if not isinstance(face,dict):
                        return None,None
                    return self.subject('face',model,(*scope,direction)),(element,face)
                return self.subject('element',model,scope),(element,None)
            if directions or any(row.get(k) not in ('',None) for k in ('element','element_index','original_element_index')):
                return None,None
            return self.subject('model',model),None
        png=self.pin(row,TEXTURE,TEXTURE_SHA,'textures')
        if png:
            conditions=tuple((k,i.js(row[k])) for k in ('frame','frame_index','pixel_box','uv_region','region','mip_level','uv_rect','crop')
                             if row.get(k) not in ('',None))
            return self.subject('texture_region' if conditions else 'texture',png,conditions),None
        if state:
            return self.subject('blockstate',state),None
        return None,None

    @lru_cache(maxsize=32768)
    def choice(self,state,rule,alt):
        doc=self.json(state)
        if 'variants' in doc and 'multipart' not in doc:
            rules=list(doc['variants'].items())
            if rule>=len(rules):
                return None
            condition, options=rules[rule]
            kind='variant'
        elif 'multipart' in doc and 'variants' not in doc:
            rules=doc['multipart']
            if rule>=len(rules):
                return None
            condition,options=rules[rule].get('when',{}),rules[rule]['apply']
            kind='multipart'
        else:
            return None
        options=options if isinstance(options,list) else [options]
        if alt>=len(options):
            return None
        return kind,condition,len(options),options[alt]

    def choice_agrees(self,row,choice):
        kind,condition,_,model=choice
        expected=set(resource(model.get('model'),'models'))&self.pinned.keys()
        reported={p for k in ('model_path','model_ref') for p in resource(row.get(k),'models') if p in self.pinned}
        if len(expected)!=1 or expected!=reported:
            return False
        for k in ('rule_kind','rule_type'):
            if row.get(k) and str(row[k]).lower().rstrip('s')!=kind:
                return False
        for k in ('condition','variant_key','multipart_when_json'):
            if row.get(k) not in ('',None):
                given=row[k] if isinstance(condition,str) else parse(row[k])
                if given!=condition:
                    return False
        return True

    def claims(self,subject,detail,row,fields):
        kind,asset,sha,scope=subject
        if kind.startswith('mod_') or kind=='texture_region':
            return
        extras={}
        if kind in ('state_option','state_application'):
            # The source option owns the declaration; application-only qualifiers stay on the subject.
            kind='state_option'
            scope=scope[:4]
            rule,condition,n,option=detail
            expected_paths=set(resource(option.get('model'),'models'))&self.pinned.keys()
            model_path,=expected_paths
            extras.update(model_path=('model_path','path',model_path),
                          model_ref=('model_ref','resource reference',option['model']),
                          alternative_count=('alternative_count','count',n),
                          rule_index=('rule_index','index',scope[2]),
                          alternative_index=('alternative_index','index',scope[3]))
            for key in ('x','y','uvlock','weight'):
                for alias in (key+'_explicit',key+'_present'):
                    extras[alias]=(key+'_explicit','boolean',key in option)
                if key in option:
                    for alias in (key,key+'_value'):
                        extras[alias]=(key,'boolean' if key=='uvlock' else ('degrees' if key in ('x','y') else 'weight'),option[key])
        elif kind in ('face','element'):
            element,face=detail
            if face is not None:
                for name in ('uv','cullface','tintindex','rotation'):
                    extras[name+'_key_explicit']=(name+'_key_explicit','boolean',name in face)
                for source,metric,unit,key in (
                   ('uv_original_json','uv','model UV','uv'),('face_texture_original','texture','raw texture reference','texture'),
                   ('cullface_value','cullface','direction','cullface'),('tintindex_value','tintindex','index','tintindex'),
                   ('face_rotation_original','rotation','degrees','rotation'),('face_raw_json','face_declaration','JSON','')):
                    value=face if not key else face.get(key)
                    if value is not None:
                        extras[source]=(metric,unit,value)
        if kind=='model' and self.provider(asset):
            # These counts have an effective scope in the F-style schema, which supplies both identity columns.
            if 'F_queue_index' in row and row.get('geometry_provider_path') and row.get('geometry_provider_sha'):
                provider=self.provider(asset)
                if row['geometry_provider_path']==provider and row['geometry_provider_sha']==self.pinned[provider][0]:
                    scope=(provider,self.pinned[provider][0])
                    elements=self.json(provider)['elements']
                    faces=[v for e in elements for v in e.get('faces',{}).values()]
                    extras.update(element_count=('effective_element_instances','count',len(elements)),
                                  face_count=('effective_face_declaration_refs','count',len(faces)),
                                  UV_explicit=('effective_explicit_uv','count',sum('uv' in v for v in faces)),
                                  UV_key_absent=('effective_implicit_uv','count',sum('uv' not in v for v in faces)))
        for field in fields:
            value=i.lookup(row,field)
            if value is None or isinstance(value,str) and (not value.strip() or
                    value.upper().startswith(('UNRECORDED','UNVERIFIED','UNKNOWN','NOT_RECORDED'))):
                continue
            k=field.lower()
            extra=extras.get(field,extras.get(k))
            if extra:
                metric,unit,expected=extra
                ok=equal(value,expected) if not isinstance(expected,dict) else parse(value)==expected
                yield field,(kind,asset,sha,list(scope),metric,unit,expected),ok
                continue
            if kind not in ('model','face','element','texture','blockstate'):
                continue
            result,status=self.verdict(asset,sha,row,k,value)
            if result:
                # Use the existing typed model/face equivalence; the subject remains more specific for element coordinates.
                yield field,result,status=='MATCHED_PINNED_STATIC_VALUE'
