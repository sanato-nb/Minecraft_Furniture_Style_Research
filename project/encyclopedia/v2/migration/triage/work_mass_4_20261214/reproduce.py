"""Rebuild the WORK-MASS-4 evidence and logical candidate index."""
import argparse
from pathlib import Path
import lzma
import shutil
import tempfile

import catalog
import inputs as i


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--catalog-only',action='store_true')
    parser.add_argument('--canonical',type=Path)
    parser.add_argument('--scratch',type=Path)
    args=parser.parse_args()
    def run(folder):
        folder.mkdir(parents=True,exist_ok=True)
        dbpath=folder/'catalog.sqlite'
        if dbpath.exists():
            raise FileExistsError(dbpath)
        db, inv, resolver=catalog.build(dbpath)
        if args.catalog_only:
            counts=catalog.finish_catalog(db,inv)
            i.c.dump(i.OUT/'value_catalog_audit.json',dict(counts))
            print(dict(counts),flush=True)
            db.close()
            return
        import residual, remaining, migration_links, mod_projection, file_status, material_readback
        canonical=args.canonical
        if canonical is None:
            canonical=folder/'readonly-06B.sqlite'
            with lzma.open(i.c.CANON,'rb') as src, canonical.open('xb') as dst:
                shutil.copyfileobj(src,dst)
        published=migration_links.positive(db,canonical)
        old=migration_links.prior_outputs(db)
        counts=catalog.finish_catalog(db,inv)
        i.c.dump(i.OUT/'value_catalog_audit.json',dict(counts))
        print('Typed catalogue:',dict(counts),flush=True)
        rounds,by_file,extra=residual.run(db,inv,resolver)
        print('Residual source positions:',{k:sum(v.values()) for k,v in rounds.items()},flush=True)
        mod,closed=mod_projection.run(inv)
        print('Previously confirmed mod-value projections:',mod,flush=True)
        compared=remaining.run(inv,resolver)
        priority_material={p for p,r in inv.items() if r['stage']=='1-1' and r['priority']=='PRIMARY_REVIEW'
                           and r['content_scope'] not in file_status.COMPARED and p not in compared}
        material_files, material_counts=material_readback.run(inv,resolver,priority_material)
        empties=remaining.empty_ledgers(resolver)
        files=file_status.run(db,inv,compared|material_files,material_files,empties,closed,by_file)
        audit={'revision':'MC-ENC-MIGRATION-QUEUE-02A-WORK-MASS-4','checkpoint':'2_RESIDUAL_AND_MIGRATION_CANDIDATES',
               'baseline':i.BASE,'research_tree':i.c.TREE,'canonical_blob':i.c.CANON_BLOB,
               'file_progress':files,'typed_values':dict(counts),'canonical_positive_projection':published,
               'priority_material_readback':material_counts,
               'prior_migration_and_reconstruction':old,'inherited_mod_value_links':mod,
               'extra_representative_links_from_residuals':len(extra),
               'new_value_review_positions_avoidable':counts['same_value_additional_source_positions']+len(extra),
               'whole_file_canonical_migration_certified':0}
        i.c.dump(i.OUT/'audit.json',audit)
        print('Cumulative file progress:',files,flush=True)
        db.close()
    if args.scratch:
        run(args.scratch.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix='mc-mass4-') as folder:
            run(Path(folder))


if __name__=='__main__':
    main()
