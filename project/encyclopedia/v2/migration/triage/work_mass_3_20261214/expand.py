"""Extend the core audit with scoped aggregate, comparison and direct review evidence."""
from collections import defaultdict
from pathlib import Path
import hashlib
import sys

from PIL import Image

import common as c
import direct_review
import fixed_readbacks
import historical_readback
import local_projection
import scoped_aggregates
import residual_groups


def same_visual(inv,pending):
    decodes=defaultdict(list)
    for p,r in sorted(inv.items()):
        if r['format']=='VISUAL':
            with Image.open(p) as picture:
                img=picture.convert('RGBA')
                decodes[img.size,hashlib.sha256(img.tobytes()).hexdigest()].append(p)
    result=[]
    for (size,digest),files in sorted(decodes.items()):
        if len(files)>1:
            target=min(files,key=lambda p:(p in pending,p))
            result.extend((p,target,'MATCHED_DECODED_RGBA',size[0]*size[1],1) for p in files if p!=target and {p,target}&pending)
    return result


def all_compressed(inv,pending):
    families=defaultdict(list)
    packed=tuple(p for p in inv if p.endswith(('.gz','.xz')))
    stem_set={p.rsplit('.',1)[0] for p in packed}
    for p in sorted(stem_set|set(packed)):
        if p in inv:
            raw=c.bulk.inflate(p,Path(p).read_bytes())
            if raw:
                stem=p.rsplit('.',1)[0] if p.endswith(('.gz','.xz')) else p
                families[stem,hashlib.sha256(raw).hexdigest()].append(p)
    links=[]
    for (stem,sha),paths in sorted(families.items()):
        if len(paths)>1:
            q=min(paths,key=lambda p:(p in pending,p))
            links.extend((p,q,'EXACT_DECOMPRESSED_LEDGER',1,1) for p in sorted(paths) if p!=q and {p,q}&pending)
    c.write(c.OUT/'exact_decompressed_aliases.csv','source_path target_path basis',
            ((p,q,'SAME_LEDGER_EXACT_DECOMPRESSED_BYTES') for p,q,_,_,_ in links))
    return links


def run(inv):
    primary=c.OUT/'core_file_status.csv.gz'
    if not primary.exists():
        rows=list(c.read(c.OUT/'file_status.csv'))
        c.pack(primary,' '.join(rows[0]),(r.values() for r in rows))
    core={r['path']:r for r in c.records(primary)}
    pending={p for p,r in core.items() if r['content_scope'] not in {'FULL_SOURCE_FIELDS','PARTIAL_OR_TARGET_COMPARISON'}}
    links=[]
    for task in (
        lambda: local_projection.run(inv,pending,c,c.bulk,c.OUT),
        lambda: scoped_aggregates.compare(inv,pending,c.tree(c.BASE,'1.21.11'),c,c.bulk,c.OUT),
        lambda: historical_readback.compare(inv,pending,c,c.bulk,c.OUT),
        lambda: same_visual(inv,pending),
        lambda: all_compressed(inv,pending),
        lambda: fixed_readbacks.run(inv,pending,c.tree(c.BASE,'1.21.11'),c,c.bulk,c.OUT),
    ):
        additions=task()
        links.extend(additions)
        print('Independent comparison pass',len(additions),flush=True)
    c.write(c.OUT/'additional_comparisons.csv','path target method matched_locators target_content_compared',sorted(set(links)))
    compared={p for a,b,_,_,_ in links for p in (a,b)}
    reviewed_before={p for p,r in core.items() if r['direct_review']=='1'}
    summary=direct_review.run(inv,pending-compared-reviewed_before,c,c.bulk,c.OUT)
    c.dump(c.OUT/'direct_review_methods.json',{'automated_observation_categories':summary,
           'scope':'Actual sampled records, typed measurements, report clauses and code. Only displayed notes are asserted.',
           'visual':'Manual whole-image thumbnails for 64 public files; no new gameplay observation.'})
    c.dump(c.OUT/'pinned_repeated_values_audit.json',residual_groups.observation_groups(c.OUT,c,c.bulk))
    print('Repeated exact-source residual fields',residual_groups.run(inv,c,c.bulk,c.OUT),flush=True)
    return links


if __name__=='__main__':
    run(c.inventory())
