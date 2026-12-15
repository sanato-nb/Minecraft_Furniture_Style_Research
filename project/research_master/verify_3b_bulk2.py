"""Fingerprint every row of the immutable baseline and verify its preserved tables."""
import argparse
import hashlib
import json
import pickle
import sqlite3
from pathlib import Path

BASE = '6b3713320d81c640fdb71b788972c696a4debb3f9c6debb3884a0a750c24a66a'


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def quote(s):
    return '"'+s.replace('"','""')+'"'


def fingerprint(db,name):
    cols=db.execute(f'PRAGMA table_info({quote(name)})').fetchall()
    keys=[r[1] for r in sorted((r for r in cols if r[5]),key=lambda r:r[5])]
    order=','.join(map(quote,keys)) or 'rowid'
    h=hashlib.sha256(); n=0
    for row in db.execute(f'SELECT * FROM {quote(name)} ORDER BY {order}'):
        h.update(pickle.dumps(row,protocol=4))
        n+=1
    return [n,h.hexdigest()]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('db',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--baseline',action='store_true')
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    sha=digest(a.db)
    with sqlite3.connect(a.db.resolve().as_uri()+'?mode=ro',uri=True) as db:
        db.execute('PRAGMA cache_size=-40000')
        schema={n:[t,s] for n,t,s in db.execute(
            'SELECT name,type,sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name')}
        basefile=a.out/'baseline_fingerprints.json'
        if a.baseline:
            assert sha==BASE
            tables={name:fingerprint(db,name) for name,(t,_) in schema.items() if t=='table'}
            assert len(tables)==98
            basefile.write_text(json.dumps(dict(sha256=sha,schema=schema,tables=tables),indent=2)+'\n')
            return
        old=json.loads(basefile.read_text())
        assert old['sha256']==BASE and all(schema[n]==v for n,v in old['schema'].items())
        receipt=a.out/'verification.json'
        evidence=dict(baseline_sha256=BASE,database_sha256=sha,old_schema=len(old['schema']),equal_tables={},fk={})
        if receipt.exists():
            saved=json.loads(receipt.read_text())
            if saved['baseline_sha256']==BASE and saved['database_sha256']==sha:
                evidence=saved
        def save():
            tmp=receipt.with_suffix('.tmp')
            tmp.write_text(json.dumps(evidence,indent=2)+'\n')
            tmp.replace(receipt)
        for name,expected in old['tables'].items():
            if name not in evidence['equal_tables']:
                assert fingerprint(db,name)==expected,name
                evidence['equal_tables'][name]=expected[0]; save()
        for name,(kind,_) in schema.items():
            if kind=='table' and name not in evidence['fk']:
                assert db.execute(f'PRAGMA foreign_key_check({quote(name)})').fetchone() is None,name
                evidence['fk'][name]=0; save()
        assert len(evidence['equal_tables'])==98
        if 'integrity' not in evidence:
            assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
            evidence['integrity']='ok'
        evidence['complete']=True;save()


if __name__=='__main__':
    main()
