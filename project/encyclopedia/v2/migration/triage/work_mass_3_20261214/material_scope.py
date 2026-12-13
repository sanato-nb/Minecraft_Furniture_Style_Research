"""Read static measurements through the pinned 150-asset and round metadata ledgers."""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from functools import lru_cache
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re

from PIL import Image

from source_readback import PATHS, SHA, path_variants, rows_from_json

CATALOG=Path('research/vanilla_textures/1-1_150_texture_numbered_task_ledger.csv')
PATTERN=re.compile(r'research/vanilla_textures/by_stage/(1-1-\d+)/')
DIRS={'down','up','north','south','west','east'}
SUBJECTS=('texture_id','texture_id_target','texture','png','texture_name','source_texture_id','name','id','block')
TEX_PROPERTIES={
    'width':('width','png_width','original_width','image_width','source_width','width_px','decoded_width','png_width_px','PNG_IHDR_width','texture_width'),
    'height':('height','png_height','original_height','image_height','source_height','height_px','decoded_height','png_height_px','PNG_IHDR_height','texture_height'),
    'pixels':('pixels_total','rgba_pixels','rgba_pixel_count','decoded_pixels','original_pixel_count','pixel_count','source_pixel_count','pixels'),
    'opaque':('opaque_255','alpha_255','alpha255','alpha255_pixels','opaque','opaque_pixels','fully_opaque_pixels','source_alpha255_pixels'),
    'transparent':('transparent','alpha0','alpha_0','alpha_zero','transparent_pixels','alpha_zero_pixels','source_alpha0_pixels'),
    'partial':('partial_alpha','alpha_partial','translucent_pixels','source_partial_alpha_pixels','partial_alpha_pixels'),
    'unique_rgba':('unique_rgba','unique_rgba_colors','unique_RGBA_colors','source_unique_RGBA_colors'),
    'unique_rgb':('unique_rgb','distinct_RGB_values','source_distinct_RGB_color_count','distinct_rgb_colors'),
    'mean_alpha':('mean_alpha','alpha_mean'),
    'rgba_sha256':('rgba_sha256','rgba8_sha256','RGBA_sha256'),
    'bit_depth':('bit_depth','png_bit_depth','PNG_IHDR_palette_bit_depth'),
    'color_type':('color_type','png_color_type','PNG_IHDR_color_type'),
    'file_bytes':('png_bytes','PNG_bytes','png_file_bytes'),
}
BOUNDARIES={'uv','texture','alpha','rgba','original','png','pixel','face','source','decoded'}
HISTORICAL={'png_sha','actual_sha','sha256','v4_sha256','file_sha256','source_sha256','source_png_sha256'}


def number(value):
    try:
        d=Decimal(str(value))
        return d if d.is_finite() else None
    except InvalidOperation:
        return None


def vector(text):
    if isinstance(text,list):
        try:
            return tuple(Fraction(str(x)) for x in text)
        except (ValueError,ZeroDivisionError):
            return None
    if not isinstance(text,str):
        return None
    try:
        return vector(json.loads(text)) if text.startswith('[') else tuple(Fraction(x) for x in text.replace('|',',').split(','))
    except (ValueError,ZeroDivisionError):
        return None


def normalize_name(x):
    if not isinstance(x,str):
        return ''
    return x.removeprefix('minecraft:').removeprefix('block/').removesuffix('.png')


def compare(inventory,pending,pinned,io,bulk,out):
    catalog={}
    for r in io.read(CATALOG):
        catalog[r['work_id'],r['texture_id']]=r
    assert len(catalog)==150

    @lru_cache(maxsize=512)
    def decode(path):
        raw=Path(path).read_bytes()
        assert bulk.blob(raw)==pinned[path][0]
        with Image.open(BytesIO(raw)) as image:
            rgba=image.convert('RGBA')
            pixels=list(rgba.getdata())
            hist=rgba.getchannel('A').histogram()
            return {'width':image.width,'height':image.height,'pixels':len(pixels),'opaque':hist[255],
                    'transparent':hist[0],'partial':sum(hist[1:255]),'unique_rgba':len(set(pixels)),
                    'unique_rgb':len({p[:3] for p in pixels}),'mean_alpha':sum(i*n for i,n in enumerate(hist))/len(pixels),
                    'rgba_sha256':hashlib.sha256(rgba.tobytes()).hexdigest(),'bit_depth':raw[24],
                    'color_type':raw[25],'file_bytes':len(raw),'digest':hashlib.sha256(raw).hexdigest()}
    output=[]
    summaries=defaultdict(Counter)
    for path in sorted(pending):
        match=PATTERN.match(path)
        if not match or inventory[path]['format'] not in {'TABLE','JSON'}:
            continue
        group=match[1]
        try:
            if inventory[path]['format']=='TABLE':
                header,rows=bulk.table(bulk.inflate(path,Path(path).read_bytes()),'\t' if bulk.file_format(path)=='.tsv' else ',')
                if not set(SUBJECTS)&set(header):
                    continue
                entries=((i,dict(zip(header,r))) for i,r in enumerate(rows,2))
            else:
                obj=bulk.json_bytes(path)
                entries=rows_from_json(obj)
        except (ValueError,UnicodeError,StopIteration):
            continue
        for loc,r in entries:
            direct_paths={p for field in PATHS for p in path_variants(r.get(field),Path(path).parent) if p in pinned and p.endswith('.png')}
            ids={normalize_name(r.get(field)) for field in SUBJECTS if (group,normalize_name(r.get(field))) in catalog}
            if direct_paths:
                candidates=[c for (stage,tid),c in catalog.items() if stage==group and '1.21.11/'+c['source_path'] in direct_paths]
                if len(candidates)!=1:
                    continue
                fixed=candidates[0]
            elif len(ids)==1:
                fixed=catalog[group,next(iter(ids))]
            else:
                continue
            if r.get('item_id') and r['item_id']!=fixed['item_id']:
                continue
            if any(r.get(field) for field in ('frame','frame_index','pixel_box','region','rectangle','uv_rect','mip_level','texture_a','texture_b')):
                continue
            asset='1.21.11/'+fixed['source_path']
            if asset not in pinned:
                continue
            current=decode(asset)
            if fixed['v4_source_sha256']!=current['digest']:
                continue
            digests={r[k].lower() for k in HISTORICAL if isinstance(r.get(k),str) and SHA.fullmatch(r[k])}
            if digests and not ({pinned[asset][0],current['digest']}&digests):
                continue
            matched=[]
            differing=[]
            for metric,labels in TEX_PROPERTIES.items():
                for k in labels:
                    if k not in r or r[k] in ('',None):
                        continue
                    # Counts from generic columns need an explicit whole-texture measurement context.
                    if k in ('pixels','width','height','opaque','transparent','partial_alpha') and not (
                        direct_paths or digests or any(a in r for a in ('texture_id','item_id'))
                    ):
                        continue
                    val=r[k]
                    expected=current[metric]
                    if isinstance(expected,str):
                        equal=val==expected
                    elif isinstance(expected,float):
                        # A row explicitly rounded to N decimal places is compared at N decimal places.
                        try:
                            old=number(val)
                            equal=old is not None and Decimal(str(expected)).quantize(Decimal(1).scaleb(old.as_tuple().exponent))==old
                        except InvalidOperation:
                            equal=False
                    else:
                        equal=number(val)==expected
                    if equal:
                        matched.append(k)
                    else:
                        differing.append((k,val,expected))
            if not matched and not differing:
                continue
            # A bare ID must independently agree on more than one metric, including a non-dimension value.
            evidence=bool(direct_paths or digests or (len(matched)>=2 and any(
                k not in TEX_PROPERTIES['width']+TEX_PROPERTIES['height'] for k in matched)))
            if not evidence:
                continue
            summaries[path]['matched_fields']+=len(matched)
            summaries[path]['differing_fields']+=len(differing)
            summaries[path]['rows']+=1
            output.append((path,loc,asset,fixed['item_id'],fixed['v4_source_sha256'],','.join(matched),io.js(differing)))
    io.sliced(out,'material_scope_readback','path locator asset fixed_item sha256 matching_fields differing_fields',output)
    io.write(out/'material_scope_summary.csv','path compared_rows matching_fields differing_fields',((p,s['rows'],s['matched_fields'],s['differing_fields']) for p,s in sorted(summaries.items())))
    return {p for p,s in summaries.items() if s['matched_fields']},output
