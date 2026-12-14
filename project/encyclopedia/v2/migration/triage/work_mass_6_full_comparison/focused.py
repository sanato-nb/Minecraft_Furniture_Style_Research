"""Reproduce the PNG contact and TEX01-R001 comparison checkpoint."""
from pathlib import Path
import sys

OUT=Path(__file__).resolve().parent.relative_to(Path.cwd())
T=OUT.parent
sys.path[:0]=[str((T/p).resolve()) for p in ('work_mass_5_20261214','work_mass_4_20261214','work_mass_3_20261214')]
import common as c
from subjects import Resolver

import visual
import material


def save(out,resolver,images):
    c.write(out/'visual_tile_positions.csv','path tile_index original_png matched_box opaque_pixels_confirmed tile_pixels verdict',
            ((p,*r) for p,rows in sorted(images.items()) for r in rows))
    c.write(out/'TEX01_R001_fields.csv','path record dispositions comparison_locations',
            ((path,loc,codes,c.js(proof))
             for path,readback in ((material.PAIR,material.direct),(material.MANIFEST,material.manifest))
             for loc,_,codes,proof in readback(resolver)))


if __name__=='__main__':
    resolver=Resolver(c.tree('d8831bf1eae4a6638accb90998dc87cc2d0fbcbb','1.21.11/assets'))
    save(OUT,resolver,visual.audit(resolver.pinned))
