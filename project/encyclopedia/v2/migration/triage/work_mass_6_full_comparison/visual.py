"""Compare contact-sheet sprite pixels with their pinned first-frame PNGs."""
from collections import defaultdict
import io
from pathlib import Path

from PIL import Image, ImageChops

import readers

ROOT=Path('research/vanilla_models/phase_1-2-F')


def source_rows(directory,n):
    if n==6:
        for r in readers.c.records(directory/'F3_FIRST_FRAME_PIXEL_AUDIT.csv'):
            yield int(r['index'])-1,r['path'],r['source_git_sha']
    else:
        index=readers.decode((directory/'index.json').read_text())
        for pos,r in enumerate(index):
            if isinstance(r,str):
                yield pos,r,''
            else:
                yield int(r['index']),r['png_path'],r['png_sha']


def audit(pins):
    images={}
    for n in range(1,7):
        directory=ROOT/f'entry{n}'/'visual_contact'
        nx,ny,dx,dy,top,w=(8,6,165,170,4,112) if n<=2 else ((8,6,150,130,5,84) if n<=5 else (7,6,180,156,18,112))
        sheets={}
        for f in sorted(directory.glob('contact_*.png')):
            with Image.open(f) as im:
                sheets[int(f.stem.rsplit('_',1)[1])]=(str(f),im.convert('RGB'))
        selected=defaultdict(list)
        for pos,asset,sha in source_rows(directory,n):
            sheet=pos//(nx*ny)+1
            if sheet not in sheets:
                continue
            path,im=sheets[sheet]
            x=(pos%nx)*dx
            y=(pos//nx%ny)*dy
            if asset not in pins:
                selected[path].append((pos,asset,'',0,0,'N'))
                continue
            blob=pins[asset][0]
            raw=Path(asset).read_bytes()
            if (sha and sha!=blob) or readers.c.bulk.blob(raw)!=blob:
                selected[path].append((pos,asset,'',0,0,'U'))
                continue
            with Image.open(io.BytesIO(raw)) as img:
                rgba=img.convert('RGBA')
            frame=rgba.crop((0,0,rgba.width,min(rgba.height,rgba.width)))
            # Entries use three sheet layouts. Permit only fixed small placement rounding
            # and integer nearest-neighbour scale; record the exact confirmed rectangle.
            best=None
            for size in dict.fromkeys((w,w//frame.width*frame.width,w-16)):
                if size<=0:
                    continue
                thumb=frame.resize((size,size),Image.Resampling.NEAREST)
                alpha=thumb.getchannel('A')
                mask=alpha.point([0]*255+[255])
                total=mask.histogram()[255]
                if not total:
                    continue
                opaque=Image.new('RGB',thumb.size)
                opaque.paste(thumb,mask=mask)
                for xoff in (0,-1,1,-2,2):
                    for yoff in (0,-1,1,-2,2):
                        x0=x+(dx-size)//2+xoff
                        y0=y+top+yoff
                        box=(x0,y0,x0+size,y0+size)
                        crop=im.crop(box)
                        compared=Image.new('RGB',crop.size)
                        compared.paste(crop,mask=mask)
                        diff=ImageChops.difference(compared,opaque)
                        if diff.getbbox() is None:
                            best=(box,total,size*size)
                            break
                    if best:
                        break
                if best:
                    break
            if best:
                box,total,region=best
                selected[path].append((pos,asset,readers.c.js(box),total,region,'V'))
            else:
                selected[path].append((pos,asset,'',0,0,'U'))
        images.update(selected)
    return images
