"""Read back narrowly specified retained observations with their original release scope."""
from collections import Counter, defaultdict
from io import BytesIO
import csv
import json
from pathlib import Path
import re

from PIL import Image
from source_readback import path_variants, rows_from_json, SHA

V=Path('research/vanilla_textures/by_stage')
ROOT=Path('1.21.11/assets/minecraft')
T=ROOT/'textures/block'


def run(inv,pending,pinned,io,bulk,out):
    links=[]
    results=[]

    def verified(path):
        raw=Path(path).read_bytes()
        assert bulk.blob(raw)==pinned[str(path)][0],path
        return raw

    def picture(path):
        image=Image.open(BytesIO(verified(path)))
        return image.convert('RGBA')

    def match(p,q,kind,loc,want,got):
        exact=want==got
        results.append((p,q,kind,loc,io.js(want),io.js(got),int(exact)))
        if exact:
            links.append((str(p),str(q),kind,1,int(str(q) in inv)))

    a=V/'1-1-10/TEX10-R004/COLORMAP_SAMPLE_PIXELS.csv'
    shots={}
    for n,r in enumerate(io.read(a),2):
        asset=ROOT/'textures/colormap'/f"{r['colormap']}.png"
        if asset not in shots:
            shots[asset]=picture(asset)
        red,green,blue,_=shots[asset].getpixel((int(r['x']),int(r['y'])))
        match(a,asset,'FIXED_COLORMAP_RGB_SAMPLE',n,r['rgb'].upper(),f'#{red:02X}{green:02X}{blue:02X}')

    a=V/'1-1-04/TEX04-R008/GREEN_RGB_4_LEVELS.csv'
    asset=T/'green_wool.png'
    image=picture(asset)
    for n,r in enumerate(io.read(a),2):
        rgb=tuple(int(r[c]) for c in ('r','g','b'))
        xy=[tuple(map(int,s.split(':'))) for s in r['coordinates_x_colon_y'].split('|')]
        actual=sorted((x,y) for y in range(image.height) for x in range(image.width) if image.getpixel((x,y))[:3]==rgb)
        match(a,asset,'FIXED_PALETTE_POSITION_LIST',n,[int(r['pixel_count']),sorted(xy)],[len(actual),actual])

    a=V/'1-1-05/TEX05-R007/TERRAIN_IMPORT_GRAPH.csv'
    for n,r in enumerate(io.read(a),2):
        importer=ROOT/'shaders/core'/r['importer']
        target=ROOT/'shaders/include'/r['dependency']
        script=verified(importer).decode()
        verified(target)
        imports=set(re.findall(r'#moj_import\s+<minecraft:([^>]+)>',script))
        match(a,importer,'DECLARED_SHADER_IMPORT',n,r['found_in_user_extract']=='true',r['dependency'] in imports)

    a=V/'1-1-07/TEX07-R004/7_DISPLAY_CONTEXTS.csv'
    for n,r in enumerate(io.read(a),2):
        source=r['inherited_from']
        body=json.loads(verified(source))
        display=body['display'][r['display_context']]
        expected=[list(map(float,r[k+'_xyz'].split(';'))) for k in ('rotation','translation','scale')]
        actual=[display[k] for k in ('rotation','translation','scale')]
        match(a,source,'PINNED_DISPLAY_TRANSFORMS',n,[expected,r['gui_light_in_shared_base']],[actual,body['gui_light']])

    a=V/'1-1-03/TEX03-R001/ALPHA_MASKS.txt'
    by_texture={r['texture_id']:r for r in io.read(a.with_name('SOURCE_LEDGER.csv'))}
    texture=None
    for line_no,line in enumerate(a.read_text().splitlines(),1):
        if line.startswith('## '):
            texture=line.removeprefix('## ').strip()
            y=0
        if re.fullmatch('[01]{16}',line) and texture:
            source=by_texture[texture]
            asset='1.21.11/'+source['source_path']
            assert pinned[asset][0]==source['source_git_blob_sha1']
            if asset not in shots:
                shots[asset]=picture(asset)
            observed=''.join({0:'0',255:'1'}.get(shots[asset].getpixel((x,y))[3],'?') for x in range(16))
            match(a,asset,'PINNED_ALPHA_MASK',line_no,line,observed)
            y+=1

    directory=V/'1-1-09/TEX09-R007'
    expected_paths=('dirt','grass_block_side','podzol_side','grass_block_snow')
    soil={Path(r['source_path']).stem:r for r in io.read(directory/'SOURCE_LEDGER.csv') if r['source_path'].endswith('.png')}
    imgs=[]
    for name in expected_paths:
        source=soil[name]
        assert pinned[source['source_path']][0]==source['git_blob_sha1']
        imgs.append(picture(source['source_path']))
    target=soil['dirt']['source_path']
    samples=directory/'DIRT_SIDE_RGB_SAMPLES.csv'
    for i,r in enumerate(io.read(samples),2):
        xy=int(r['x']),int(r['y'])
        known=[list(x.getpixel(xy)[:3]) for x in imgs]
        expect=[list(map(int,r[col].split('|'))) for col in ('dirt_rgb','grass_side_rgb','podzol_side_rgb','snow_side_rgb')]
        match(samples,target,'PINNED_SOIL_RGB_SAMPLES',i,expect,known)
    continuous=directory/'DIRT_SIDE_CONTINUOUS_LOWER_BOUNDARY.csv'
    for i,r in enumerate(io.read(continuous),2):
        x=int(r['x'])
        got=[]
        for component in imgs[1:]:
            y=16
            while y and component.getpixel((x,y-1))==imgs[0].getpixel((x,y-1)):
                y-=1
            got.append(y)
        fields=['grass_side_earliest_continuous_dirt_match_y_through_15','podzol_side_earliest_continuous_dirt_match_y_through_15','snow_side_earliest_continuous_dirt_match_y_through_15']
        match(continuous,target,'ORIGINAL_CONTINUOUS_BOUNDARY',i,[int(r[k]) for k in fields],got)

    a=Path('research/furniture_mods/phase_1-3/followup/RUNTIME_SUMMARY.json')
    observations=a.with_name('D_OBSERVED_STATES.csv')
    observed={(r['minecraft'],r['test'],r['selected_property_values']) for r in io.read(observations)}
    match(a,observations,'RUNTIME_STATE_OBSERVATION_IDENTITIES','/distinct_state_observations',json.loads(a.read_text())['distinct_state_observations'],len(observed))

    coverage=Path('research/furniture_mods/phase_1-5/C/CATEGORY_COVERAGE.csv')
    findings=coverage.with_name('CROSS_CATEGORY_FINDINGS.csv')
    index=defaultdict(list)
    for r in io.read(findings):
        index[r['category']].append(r['finding_id'])
    for i,r in enumerate(io.read(coverage),2):
        match(coverage,findings,'CROSS_CATEGORY_FINDING_MEMBERSHIP',i,sorted(r['findings'].split('|')),sorted(index[r['category']]))

    # Current committed class metadata and JSON sidecar observations.
    aliases={'class_file_major_version':'major','class_major_version':'major','class_file_minor_version':'minor',
             'mipmap_strategy':'mipmap_strategy','animation_declared':'animation_declared','is_animated':'animation_declared',
             'source_frametime':'frametime','animation_frametime':'frametime','source_interpolate':'interpolate',
             'animation_interpolate':'interpolate'}
    for path in sorted(pending):
        fmt=inv[path]['format']
        if fmt not in {'TABLE','JSON'}:
            continue
        try:
            if fmt=='TABLE':
                h,rows=bulk.table(bulk.inflate(path,Path(path).read_bytes()),'\t' if bulk.file_format(path)=='.tsv' else ',')
                if not set(h)&aliases.keys():
                    continue
                entries=((i,dict(zip(h,r))) for i,r in enumerate(rows,2))
            else:
                entries=rows_from_json(bulk.json_bytes(path))
        except (ValueError,UnicodeError,csv.Error,StopIteration):
            continue
        for loc,r in entries:
            if not set(r)&aliases.keys():
                continue
            digest={v.lower() for k,v in r.items() if isinstance(v,str) and SHA.fullmatch(v) and re.search(r'sha|blob|hash',k,re.I)}
            choices=set()
            for k,v in r.items():
                if isinstance(v,str) and v.endswith(('.class','.mcmeta')):
                    choices.update(p for p in (*path_variants(v,Path(path).parent),'1.21.11/'+v)
                                   if p in pinned and pinned[p][0] in digest)
            if len(choices)!=1:
                continue
            source,=choices
            raw=verified(source)
            if source.endswith('.class') and raw.startswith(b'\xca\xfe\xba\xbe'):
                data={'minor':int.from_bytes(raw[4:6],'big'),'major':int.from_bytes(raw[6:8],'big')}
            else:
                try:
                    body=json.loads(raw)
                except ValueError:
                    continue
                animation=body.get('animation')
                data={'animation_declared':isinstance(animation,dict)}
                if isinstance(animation,dict):
                    data.update({k:animation[k] for k in ('frametime','interpolate') if k in animation})
                if 'mipmap_strategy' in body.get('texture',{}):
                    data['mipmap_strategy']=body['texture']['mipmap_strategy']
            for k,v in aliases.items():
                if k in r and v in data:
                    expected=data[v]
                    recorded=r[k]
                    if isinstance(expected,bool):
                        same=str(recorded).lower()==str(expected).lower()
                    else:
                        same=str(recorded)==str(expected)
                    match(path,source,'PINNED_METADATA_VALUES',str(loc)+'/'+k,True,same)
    io.sliced(out,'fixed_readback','path target method source_locator old_value matched_value equal',results)
    counter=Counter((p,q,method,compared) for p,q,method,_,compared in links)
    return [(p,q,method,n,compared) for (p,q,method,compared),n in sorted(counter.items()) if {p,q}&pending]
