"""Rebuild the work index without modifying the canonical database or original assets."""
from pathlib import Path
import tempfile

import catalog
import inputs as i


def main():
    with tempfile.TemporaryDirectory(prefix='mc-mass4-') as folder:
        db, inv, resolver=catalog.build(Path(folder)/'catalog.sqlite')
        counts=catalog.finish_catalog(db,inv)
        i.c.dump(i.OUT/'value_catalog_audit.json',dict(counts))
        db.close()
        print(dict(counts),flush=True)


if __name__=='__main__':
    main()
