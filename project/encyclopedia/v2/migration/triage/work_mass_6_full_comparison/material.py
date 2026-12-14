"""Reconcile the fixed D1 pairwise material ledger with its companion and pinned PNGs."""
from decimal import Decimal

import common as c

FOLDER='research/vanilla_textures/by_stage/1-1-01/TEX01-R001/'
PAIR=FOLDER+'D1_COMPARISONS.csv'
LEDGER=FOLDER+'SOURCE_LEDGER.csv'
MANIFEST=FOLDER+'SOURCE_JSON_SHA_MANIFEST.csv'


def png_measures(resolver,path):
    from PIL import Image
    with Image.open(path) as im:
        pixels=[(r,g,b) for r,g,b,a in im.convert('RGBA').getdata() if a!=0]
    n=len(pixels)
    if not n:
        return None
    luma=sum(Decimal(2126*r+7152*g+722*b)/10000 for r,g,b in pixels)/n
    hsv=sum((Decimal(max(v)-min(v))/max(v) if max(v) else Decimal(0) for v in pixels), Decimal(0))/n
    return luma,hsv


def direct(resolver):
    index={}
    for loc,r in enumerate(c.records(LEDGER),2):
        index[r['texture_id']]=(loc,r)
    by_id={}
    for kind,(loc,r) in index.items():
        asset=r['repo_png_path']
        if asset in resolver.pinned and resolver.read(asset)[0]==r['git_blob_sha1']:
            by_id[kind]=(asset,png_measures(resolver,asset))
    for n,r in enumerate(c.records(PAIR),2):
        names=(r['first_png'],r['second_png'])
        if not all(k in by_id and by_id[k][1] for k in names):
            yield str(n),'','NNNNN',[]
            continue
        a,b=[by_id[k] for k in names]
        expected=tuple((y-x).quantize(Decimal('0.0001')) for x,y in zip(a[1],b[1]))
        values=tuple(Decimal(r[k]) for k in ('second_minus_first_bt709_luma','second_minus_first_hsv_saturation'))
        flags=['V' if x==y else 'D' for x,y in zip(values,expected)]
        official='E' if r['official_jar_verified']==index[names[0]][1]['official_jar_authenticated']==index[names[1]][1]['official_jar_authenticated'] else 'D'
        yield str(n),'','EE'+''.join(flags)+official,[(2,a[0]+':'+b[0],str(expected[0])),
                                                       (3,a[0]+':'+b[0],str(expected[1])),
                                                       (4,LEDGER, str(index[names[0]][0])+':'+str(index[names[1]][0])+':official_jar_authenticated')]


def manifest(resolver):
    for n,r in enumerate(c.records(MANIFEST),2):
        path=r['repo_source_json']
        if path not in resolver.pinned:
            yield str(n),'','RRF',[]
            continue
        actual=resolver.read(path)[0]
        resolver.json(path)
        yield str(n),'','E'+('E' if actual==r['git_blob_sha1'] else 'D')+'F',[(1,path,actual)]
