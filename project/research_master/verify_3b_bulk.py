"""Compare the preserved 3-B checkpoint and audit the updated database."""
import argparse
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import sqlite3


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def read_only(path):
    db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
    db.execute('PRAGMA cache_size=-65536')
    db.execute('PRAGMA temp_store=file')
    return db


def quote(name):
    return '"'+name.replace('"','""')+'"'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('reports',type=Path)
    args=parser.parse_args()
    base=args.root/'baseline.sqlite'
    work=args.root/'minecraft_research_master.sqlite'
    checkpoint=args.reports/'verification.json'
    audit=json.loads((args.reports/'audit.json').read_text())
    fingerprints={'baseline_sha256':digest(base),'database_sha256':digest(work)}
    assert all(audit[k]==v for k,v in fingerprints.items())
    baseline,result=read_only(base),read_only(work)
    objects=baseline.execute('SELECT name,type,sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name').fetchall()
    for name,kind,sql in objects:
        assert result.execute('SELECT type,sql FROM sqlite_master WHERE name=?',(name,)).fetchone()==(kind,sql),name
    receipt={**fingerprints,'schema_equal':len(objects),'row_comparison':{},'foreign_key_check':{}}
    if checkpoint.exists():
        old=json.loads(checkpoint.read_text())
        if all(old.get(k)==receipt[k] for k in (*fingerprints,'schema_equal')):
            receipt=old

    def save():
        pending=checkpoint.with_suffix('.tmp')
        pending.write_text(json.dumps(receipt,indent=2)+'\n')
        pending.replace(checkpoint)

    for name,kind,_ in objects:
        if kind!='table' or name in receipt['row_comparison']:
            continue
        table=quote(name)
        cols=baseline.execute(f'PRAGMA table_info({table})').fetchall()
        keys=sorted((c[5],c[1]) for c in cols if c[5])
        order=','.join(quote(key) for _,key in keys) or 'rowid'
        sql=f'SELECT * FROM {table} ORDER BY {order}'
        count=0
        for left,right in zip_longest(baseline.execute(sql),result.execute(sql)):
            if left!=right:
                raise ValueError(f'Existing row changed: {name}')
            count+=1
        receipt['row_comparison'][name]=count
        save()
        print('EQUAL',name,count,flush=True)

    for name, in result.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
        if name in receipt['foreign_key_check']:
            continue
        failures=result.execute(f'PRAGMA foreign_key_check({quote(name)})').fetchmany(10)
        assert not failures,(name,failures)
        receipt['foreign_key_check'][name]=0
        save()
    assert len(receipt['row_comparison'])==95 and len(receipt["foreign_key_check"])==98
    if receipt.get('integrity_check')!=['ok']:
        receipt['integrity_check']=[row[0] for row in result.execute('PRAGMA integrity_check')]
    assert receipt['integrity_check']==['ok']
    assert result.execute('SELECT code,sum(positions) FROM extraction_totals GROUP BY code').fetchall()==baseline.execute(
        'SELECT code,sum(positions) FROM extraction_totals GROUP BY code').fetchall()
    receipt['complete']=True
    save()
    print('PASS',flush=True)


if __name__=='__main__':
    main()
