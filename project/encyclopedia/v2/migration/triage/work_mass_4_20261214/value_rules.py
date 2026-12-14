"""Conservative typed equivalence for already recorded static-source observations."""
from collections import defaultdict
from functools import lru_cache
from io import BytesIO
import hashlib
import json
from pathlib import Path
import re

from PIL import Image
from source_readback import PNG
from inputs import js

FACE={'up','down','north','south','west','east'}
IMAGE_FIELDS={name:key for key,aliases in PNG.items() for name in aliases}
IMAGE_FIELDS.update({'alpha0':'transparent','alpha255':'opaque','alpha_255':'opaque',
                     'png_bytes':'bytes','PNG_bytes':'bytes','rgba_pixels':'pixels',
                     'full_rgba_pixels':'pixels','rgba_pixel_count':'pixels','original_bytes':'bytes'})
MODEL_FIELDS={
    'parent':'parent','parent_actual':'parent','raw_parent':'parent','source_parent':'parent',
    'own_element_count':'own_elements','own_elements':'own_elements','source_own_elements':'own_elements',
    'own_face_count':'own_faces','own_faces':'own_faces','own_explicit_uv':'own_explicit_uv',
    'own_implicit_uv':'own_implicit_uv','own_uv_explicit':'own_explicit_uv','own_uv_implicit':'own_implicit_uv',
    'provider_path':'provider_path','geometry_path':'provider_path','geometry_provider_path':'provider_path',
    'provider_sha':'provider_git_blob','geometry_sha':'provider_git_blob','geometry_provider_sha':'provider_git_blob',
    'effective_element_instances':'effective_element_instances',
}
ELEMENT_FIELDS={'from':'from','original_from':'from','source_from':'from','raw_from':'from',
                'to':'to','original_to':'to','source_to':'to','raw_to':'to',
                'rotation_json':'rotation','rotation_raw_json':'rotation'}
FACE_FIELDS={'cullface':'cullface','texture_raw':'texture','face_texture':'texture',
             'uv_key_explicit':'uv_key_explicit','source_explicit_uv':'uv_key_explicit',
             'original_uv':'uv','source_uv':'uv','explicit_uv_rect':'uv'}
STATE_FIELDS={
    'multipart_rules':'multipart_rules','original_multipart_rules':'multipart_rules',
    'variants_rules':'variant_rules','variant_rules':'variant_rules','original_variant_key_count':'variant_rules',
    'original_choice_count':'model_choices','source_choice_count':'model_choices',
}
CONTEXT_RE=re.compile(r'(?:^|_)(?:runtime|ingame|verified|certified|matched|verified_by)(?:_|$)',re.I)


def typed(observed,expected):
    if type(expected) is bool:
        if type(observed) is bool:
            return observed
        return {'true':True,'false':False,'1':True,'0':False}.get(str(observed).lower())
    if type(expected) is int:
        return int(observed) if re.fullmatch(r'-?[0-9]+',str(observed)) else None
    if isinstance(expected,(dict,list)):
        try:
            return json.loads(observed) if isinstance(observed,str) else observed
        except ValueError:
            return None
    if isinstance(expected,str) and isinstance(observed,str):
        if expected.startswith('minecraft:') and ':' not in observed and '/' in observed:
            return 'minecraft:'+observed
        if expected.startswith('1.21.11/assets/') and observed.startswith('assets/'):
            return '1.21.11/'+observed
        return observed
    return None


class Static:
    def __init__(self, pinned, bulk):
        self.pinned=pinned
        self.bulk=bulk

    @lru_cache(maxsize=8500)
    def read(self,asset):
        data=Path(asset).read_bytes()
        blob=self.bulk.blob(data)
        assert (blob,len(data))==self.pinned[asset],asset
        return blob,hashlib.sha256(data).hexdigest(),data

    @lru_cache(maxsize=7500)
    def json(self,asset):
        return json.loads(self.read(asset)[2])

    @lru_cache(maxsize=3000)
    def png(self,asset):
        raw=self.read(asset)[2]
        with Image.open(BytesIO(raw)) as pic:
            rgba=pic.convert('RGBA')
            alpha=rgba.getchannel('A').histogram()
            flat=rgba.get_flattened_data() if hasattr(rgba,'get_flattened_data') else rgba.getdata()
            return {'width':pic.width,'height':pic.height,'pixels':pic.width*pic.height,'bytes':len(raw),
                    'rgba_sha256':hashlib.sha256(rgba.tobytes()).hexdigest(),'opaque':alpha[255],
                    'transparent':alpha[0],'partial_alpha':sum(alpha[1:255]),'unique_rgba':len(set(flat)),
                    'bit_depth':raw[24],'color_type':raw[25],'interlace':raw[28]}

    @lru_cache(maxsize=9000)
    def provider(self,asset):
        seen=set()
        while asset in self.pinned and asset not in seen:
            seen.add(asset)
            tree=self.json(asset)
            if not isinstance(tree,dict):
                return None
            if 'elements' in tree:
                return asset
            parent=tree.get('parent')
            if not isinstance(parent,str):
                return None
            namespace,sep,part=parent.partition(':')
            if not sep:
                namespace,part='minecraft',namespace
            asset=f'1.21.11/assets/{namespace}/models/{part}.json'
        return None

    @lru_cache(maxsize=4000)
    def own(self,asset):
        doc=self.json(asset)
        elements=doc.get('elements',[])
        faces=[face for e in elements for face in e.get('faces',{}).values()]
        return {'parent':doc.get('parent'),'own_elements':len(elements),'own_faces':len(faces),
                'own_explicit_uv':sum('uv' in f for f in faces),'own_implicit_uv':sum('uv' not in f for f in faces)}

    @lru_cache(maxsize=1900)
    def states(self,asset):
        node=self.json(asset)
        variant=node.get('variants',{})
        multi=node.get('multipart',[])
        rules=[*variant.values(),*(r['apply'] for r in multi if 'apply' in r)]
        return {'multipart_rules':len(multi),'variant_rules':len(variant),
                'model_choices':sum(len(r) if isinstance(r,list) else 1 for r in rules)}

    def verdict(self,asset,digest,record,field,value):
        """Return stable subject, measurement, unit, and normalized value, or a typed hold."""
        if asset not in self.pinned or not asset.startswith('1.21.11/assets/'):
            return None,'ASSET_OUTSIDE_PINNED_PUBLIC_CORPUS'
        if value is None or value=='':
            return None,'EMPTY_OR_UNAVAILABLE'
        # Real blob verification is required. The SHA256 alternative is accepted only for these same bytes.
        sha=self.pinned[asset][0]
        if sha!=digest and (len(digest)!=64 or digest!=self.read(asset)[1]):
            return None,'ASSET_DIGEST_MISMATCH'
        source=asset
        qualifier=[]
        unit='count'
        expected=None
        if asset.endswith('.png') and field in IMAGE_FIELDS:
            if any(record.get(k) not in ('',None) for k in ('frame','frame_index','pixel_box','uv_region','region','mip_level','uv_rect','crop')):
                return None,'FRAME_OR_REGION_SCOPE_UNCERTAIN'
            metric=IMAGE_FIELDS[field]
            expected=self.png(asset)[metric]
            unit={'width':'px','height':'px','pixels':'px','opaque':'px','transparent':'px','partial_alpha':'px',
                  'rgba_sha256':'sha256','bit_depth':'bits','color_type':'PNG IHDR enum','interlace':'PNG IHDR enum','bytes':'bytes'}.get(metric,'count')
            kind='texture'
        elif '/models/' in asset and asset.endswith('.json'):
            if field in MODEL_FIELDS:
                kind='model'
                metric=MODEL_FIELDS[field]
                if metric in self.own(asset):
                    expected=self.own(asset)[metric]
                    if metric=='parent':
                        unit='resource reference'
                else:
                    provider=self.provider(asset)
                    if provider is None:
                        return None,'UNRESOLVED_INHERITANCE'
                    chain_identity=provider,self.pinned[provider][0]
                    qualifier=[*chain_identity]
                    if metric=='provider_path':
                        expected=provider
                        unit='path'
                    elif metric=='provider_git_blob':
                        expected=chain_identity[1]
                        unit='git blob'
                    else:
                        expected=len(self.json(provider)['elements'])
            elif field in ELEMENT_FIELDS or field in FACE_FIELDS:
                provider=self.provider(asset)
                if provider is None:
                    return None,'UNRESOLVED_INHERITANCE'
                for recorded in ('provider_sha','geometry_provider_sha','geometry_sha','source_geometry_provider_sha'):
                    v=record.get(recorded)
                    if isinstance(v,str) and re.fullmatch('[0-9a-f]{40}',v) and self.pinned[provider][0]!=v:
                        return None,'PROVIDER_SCOPE_MISMATCH'
                indices={int(str(record[k])) for k in ('element_index','element','original_element_index')
                         if k in record and str(record[k]).isdigit()}
                if len(indices)!=1:
                    return None,'ELEMENT_INDEX_UNCERTAIN'
                index,=indices
                elements=self.json(provider)['elements']
                if not 0<=index<len(elements):
                    return None,'ELEMENT_INDEX_OUTSIDE_PROVIDER'
                element=elements[index]
                # Retain leaf identity as part of the research subject. Applied face quantities can differ by leaf.
                qualifier=[provider,self.pinned[provider][0],index]
                kind='element'
                if field in ELEMENT_FIELDS:
                    metric=ELEMENT_FIELDS[field]
                    expected=element.get(metric)
                    unit='model coordinates' if metric in {'from','to'} else 'rotation JSON'
                else:
                    dirs={record[k] for k in ('direction','face','face_direction','side','face_side','local_face','source_face')
                          if isinstance(record.get(k),str) and record[k] in FACE}
                    if len(dirs)!=1:
                        return None,'FACE_DIRECTION_UNCERTAIN'
                    direction,=dirs
                    face=element.get('faces',{}).get(direction)
                    if face is None:
                        return None,'FACE_MISSING_AT_PIN'
                    qualifier.append(direction)
                    kind='face'
                    metric=FACE_FIELDS[field]
                    expected='uv' in face if metric=='uv_key_explicit' else face.get(metric)
                    unit={'uv':'model UV','uv_key_explicit':'boolean','cullface':'direction','texture':'raw texture reference'}[metric]
            else:
                return None,'SEMANTIC_FIELD_NOT_APPROVED'
        elif '/blockstates/' in asset and asset.endswith('.json') and field in STATE_FIELDS:
            kind='blockstate'
            metric=STATE_FIELDS[field]
            expected=self.states(asset)[metric]
        else:
            return None,'SEMANTIC_FIELD_NOT_APPROVED'
        if expected is None:
            return None,'NO_EXPLICIT_SOURCE_VALUE'
        normalized=typed(value,expected)
        if normalized is None:
            return None,'TYPED_VALUE_UNCERTAIN'
        # JSON positions normalize numeric spelling through JSON comparison, retaining exact literal separately.
        if normalized!=expected:
            return (kind,source,sha,qualifier,metric,unit,expected),'DIFFERS_FROM_PINNED_SOURCE'
        return (kind,source,sha,qualifier,metric,unit,expected),'MATCHED_PINNED_STATIC_VALUE'
