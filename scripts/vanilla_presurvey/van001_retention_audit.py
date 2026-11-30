"""Read-only archive integrity audit and fail-closed retention assessment."""
import argparse, hashlib, json, sqlite3, stat, tempfile, zipfile
from collections import Counter
from contextlib import closing
from pathlib import Path, PurePosixPath

def req(ok, msg):
    if not ok: raise ValueError(msg)

def canonical(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)

def sha(v): return hashlib.sha256(v).hexdigest()

def logical(db):
    def enc(v):
        if isinstance(v, bytes): return ['blob', v.hex()]
        if isinstance(v, float): return ['real', v.hex()]
        if isinstance(v, int): return ['integer', str(v)]
        if v is None: return ['null', None]
        return ['text', v]
    out = {}
    for (name,) in db.execute("SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        cur = db.execute('SELECT * FROM "' + name.replace('"', '""') + '"')
        cols = [x[0] for x in cur.description]
        rows = sorted(canonical([enc(x) for x in row]) for row in cur)
        out[name] = {'rows': len(rows), 'sha256': sha(canonical({'columns': cols, 'rows': rows}).encode())}
    return {'app_id': db.execute('PRAGMA application_id').fetchone()[0], 'user_version': db.execute('PRAGMA user_version').fetchone()[0], 'tables': out}

def safe_name(n):
    p = PurePosixPath(n)
    return bool(n) and not p.is_absolute() and '\\' not in n and ':' not in n and all(v not in ('', '.', '..') for v in n.split('/'))

def retention(evidence, provenance, *, destination_approved=False, private=False, durable=False, recovery_verified=False):
    reasons = []
    if not evidence or any(v != 'ALLOWED' for v in evidence): reasons.append('EVIDENCE_RIGHTS_NOT_ALL_ALLOWED')
    if not provenance or any(v != 'ALLOWED' for v in provenance): reasons.append('RELEASE_PROVENANCE_NOT_ALL_ALLOWED')
    if not destination_approved: reasons.append('DESTINATION_NOT_APPROVED')
    if not private: reasons.append('PRIVATE_ACCESS_NOT_VERIFIED')
    if not durable: reasons.append('DURABLE_RETENTION_NOT_VERIFIED')
    if not recovery_verified: reasons.append('DESTINATION_RECOVERY_NOT_VERIFIED')
    return {'status': 'HOLD' if reasons else 'ELIGIBLE_FOR_SEPARATE_REVIEW', 'reasons': reasons, 'transfer_authorized': False}

def audit(path, expected):
    req(sha(path.read_bytes()) == expected, 'ZIP digest')
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory(prefix='van001-restore-') as temp:
        names = z.namelist()
        req(len(names) == len(set(names)) and all(safe_name(n) for n in names), 'unsafe or duplicate member')
        req(all(not stat.S_ISLNK(v.external_attr >> 16) for v in z.infolist()), 'symlink member')
        req(z.testzip() is None, 'ZIP CRC')
        raw = z.read('manifest.json'); m = json.loads(raw); b = m['manifest']
        data = z.read('fixture.sqlite'); req(sha(data) == m['db_sha256'], 'DB digest')
        locators = {v['locator'] for v in b['evidence']}
        req(len(locators) == len(b['evidence']) and all(safe_name(n) and n.startswith('evidence/') for n in locators), 'evidence locator')
        allowed = locators | {'fixture.sqlite', 'manifest.json', 'summary.json', 'events.jsonl'}
        req(set(names) <= allowed and locators <= set(names), 'unregistered or missing member')
        root = Path(temp)
        for n in names:
            p = root / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(z.read(n))
        for v in b['evidence']:
            body = (root / v['locator']).read_bytes()
            req(len(body) == v['byte_count'] and sha(body) == v['content_sha256'], 'evidence hash')
        with closing(sqlite3.connect((root / 'fixture.sqlite').as_uri() + '?mode=ro', uri=True)) as db:
            db.row_factory = sqlite3.Row
            req(db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok' and not db.execute('PRAGMA foreign_key_check').fetchall(), 'SQLite integrity')
            req([dict(v) for v in db.execute("SELECT type,name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name")] == b['schema'], 'schema')
            actual = logical(db); req(actual == b['logical_db'], 'logical DB')
            cols = ('evidence_id','content_sha256','byte_count','locator','storage_kind','rights_state')
            ev = [dict(v) for v in db.execute('SELECT ' + ','.join(cols) + ' FROM evidence_item ORDER BY evidence_id')]
            req(ev == b['evidence'], 'evidence DB identity')
            prov = [v[0] for v in db.execute('SELECT rights_state FROM release_provenance')]
            checkpoints = [dict(v) for v in db.execute('SELECT attempt_id,batch_no,next_position,result_evidence_id,result_sha256 FROM task_checkpoint ORDER BY attempt_id,batch_no')]
            byid = {v['evidence_id']: v for v in ev}; positions = {}
            for v in checkpoints:
                n, pos = positions.get(v['attempt_id'], (0,0))
                req(v['batch_no'] == n and 0 < v['next_position'] - pos <= 16 and byid[v['result_evidence_id']]['content_sha256'] == v['result_sha256'], 'checkpoint')
                positions[v['attempt_id']] = (n+1,v['next_position'])
            if 'cursor' in m: req(sum(v[1] for v in positions.values()) == m['cursor'], 'cursor')
            verdicts = dict(db.execute('SELECT status,count(*) FROM validation_result GROUP BY status').fetchall())
            req(sum(verdicts.values()) == sum(v[1] for v in positions.values()), 'result count')
            policy = retention([v['rights_state'] for v in ev], prov)
        if 'events.jsonl' in names: req(sha((root/'events.jsonl').read_bytes()) == m['extra']['policy_event_sha256'], 'events digest')
        return dict(zip_sha256=expected, manifest_sha256=sha(raw), db_sha256=m['db_sha256'], logical_sha256=sha(canonical(actual).encode()), tables=len(actual['tables']), evidence=len(ev), evidence_bytes=sum(v['byte_count'] for v in ev), rights=dict(Counter(v['rights_state'] for v in ev)), provenance_rows=len(prov), checkpoints=len(checkpoints), cursor=sum(v[1] for v in positions.values()), verdicts=verdicts, integrity='ok', foreign_key_violations=0, retention=policy)

def fixtures():
    opts=dict(destination_approved=True, private=True, durable=True, recovery_verified=True)
    for e,p in [([],['ALLOWED']),(['UNKNOWN'],['ALLOWED']),(['RESTRICTED'],['ALLOWED']),(['ALLOWED'],[]),(['ALLOWED'],['UNKNOWN'])]:
        req(retention(e,p,**opts)['status']=='HOLD','rights bypass')
    for k in opts:
        req(retention(['ALLOWED'],['ALLOWED'],**{**opts,k:False})['status']=='HOLD','destination bypass')
    req(retention(['ALLOWED'],['ALLOWED'],**opts)['status']=='ELIGIBLE_FOR_SEPARATE_REVIEW' and not retention(['ALLOWED'],['ALLOWED'],**opts)['transfer_authorized'],'approval bypass')
    for n in ('../x','/x','evidence/../x','evidence//x','evidence/./x','C:/x','evidence\\x'):
        req(not safe_name(n),'unsafe name')
    return 17

if __name__ == '__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('zip',type=Path); ap.add_argument('--sha256',required=True); a=ap.parse_args()
    print(canonical({'synthetic_controls':fixtures(),'audit':audit(a.zip,a.sha256)}))
