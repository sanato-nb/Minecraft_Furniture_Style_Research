"""Read exact recorded source locations using the preceding audit's readers."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys

T = Path('project/encyclopedia/v2/migration/triage')
M3 = T/'work_mass_3_20261214'
M2 = T/'work_mass_2_20261213'
M1 = T/'work_mass_20261213'
OUT = T/'work_mass_4_20261214'
BASE = 'dd624025803298c2b6e8cbeae8444d37577dd8bd'
sys.path.insert(0,str(M3.resolve()))
import common as c

js = c.js


def digest(value):
    return hashlib.sha256(js(value).encode()).hexdigest()


def inventory():
    rows={r['path']:r for r in c.read(M3/'file_status.csv')}
    baseline=c.tree(BASE,'research')
    assert len(rows)==2911 and baseline=={p:(r['git_blob_sha1'],int(r['bytes'])) for p,r in rows.items()}
    assert c.git('rev-parse',BASE+':research')==c.git('rev-parse','HEAD:research')==c.TREE
    assert c.git('rev-parse','HEAD:'+c.CANON)==c.CANON_BLOB
    assert not c.git('status','--porcelain','--','research','1.21.11',c.CANON)
    return rows


@lru_cache(maxsize=100)
def document(path):
    if c.bulk.file_format(path) in {'.csv','.tsv'}:
        return c.bulk.table(c.bulk.inflate(path,Path(path).read_bytes()),'\t' if c.bulk.file_format(path)=='.tsv' else ',')
    return c.bulk.json_bytes(path)


def row(path,loc):
    node=document(path)
    if c.bulk.file_format(path) in {'.csv','.tsv'}:
        schema,records=node
        ordinal=int(loc)
        if ordinal<2:
            raise IndexError((path,loc))
        return dict(zip(schema,records[ordinal-2],strict=True))
    for field in str(loc).removeprefix('/').split('/') if loc!='/' else ():
        field=field.replace('~1','/').replace('~0','~')
        node=node[int(field)] if isinstance(node,list) else node[field]
    if not isinstance(node,dict):
        raise ValueError((path,loc,'expected record'))
    return node


def lookup(row,field):
    if field in row:
        return row[field]
    child=row.get('analysis')
    return child.get(field) if isinstance(child,dict) else None


def receipts():
    for pattern in ('source_comparison_*.csv.gz','typed_asset_readback_*.csv.gz','material_scope_readback_*.csv.gz'):
        for shard in sorted(M3.glob(pattern)):
            for r in c.records(shard):
                asset=r.get('asset',r.get('target'))
                if asset.startswith('1.21.11/'):
                    yield (r['path'],r['locator'],asset,r.get('git_blob',r.get('asset_digest',r.get('sha256'))),
                           r['matching_fields'].split(',') if r['matching_fields'] else [],shard.name)


def export(name,columns,rows,chunk=35000):
    # The detailed records are compressed in order. Short relative names remain stable across reruns.
    batch=[]
    for row in rows:
        batch.append(row)
        if len(batch)==chunk:
            yield batch
            batch=[]
    if batch:
        yield batch
