import csv, hashlib, json
from collections import defaultdict

def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def write(p,columns,rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(columns.split());w.writerows(rows)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def archive_audits(m,inv):
    sources=set(); targets=set(); full=set(); aliases={}; byte=set(); seen=set()
    triage={p:('PREVIOUSLY_CLASSIFIED',None) for p in inv}
    t=m/'triage'
    for f in t.glob('*.csv'):
        for r in read(f):
            if r.get('priority'):triage[r['path']]=(r['priority'],r['original_migration_status'])
    for folder in ('migrated','hold','partial'):
        for f in (m/folder).glob('*manifest.csv'):
            for r in read(f):
                p=r.get('path')
                if p in inv and triage[p][1] is None:triage[p]=('PREVIOUSLY_CLASSIFIED',r['classification'])
    assert sum(x[0]=='PRIMARY_REVIEW' for x in triage.values())==2575
    assert sum(x[0]=='PREVIOUSLY_CLASSIFIED' for x in triage.values())==103
    def pin(p,h=None):
        assert p in inv,(p,h)
        if h:assert inv[p]['blob']==h,(p,h,inv[p]['blob'])
    def pair(p,q,ph=None,qh=None):
        pin(p,ph);pin(q,qh);sources.add(p);targets.add(q)
    for r in read(t/'exact_blob_aliases.csv'):
        p,q=r['path'],r['read_representative'];pin(p,r['git_blob_sha1']);pin(q,r['git_blob_sha1'])
        byte.add(p)
        if p!=q:aliases[p]=(q,'T1_EXACT_GIT_BLOB')
    for r in json.loads((m/'audits/02A_projection_audit.json').read_text())['files']:
        pair(r['source'],r['primary_source'],r['source_sha'],r['primary_sha'])
    manifests=sorted(t.glob('T[23]_*.csv'))+sorted(t.glob('historical_projection*/manifest.csv'))
    t6h=defaultdict(list)
    for f in manifests:
        for r in read(f):
            p,q=r['source_path'],r['retained_target']
            if q:
                pair(p,q,r['source_sha'],r['target_sha'])
            else:sources.add(p);pin(p,r['source_sha'])
            if 'T6H' in str(f):
                t6h[p].append(r)
            if r.get('action')=='REUSE_RETAINED_SOURCE_KEEP_PROVENANCE':
                full.add(p);aliases.setdefault(p,(q,f.parent.name if f.parent!=t else f.stem))
    for p,rows in t6h.items():
        if all(r['exact_rows']==r['rows'] for r in rows):
            full.add(p)
            # The three partition links are kept in the T6H manifest. The path below is the entry point.
            aliases[p]=(rows[0]['retained_target'],'T6H_FULL_PARTITION_SET_SEE_MANIFEST')
    for f in sorted(t.glob('content_dedup*/comparison.csv')):
        for r in read(f):
            pair(r['path'],r['target'],r['sha'],r['target_sha'])
        for r in read(f.with_name('read_aliases.csv')):
            p,q=r['path'],r['read_target'];full.add(p);aliases.setdefault(p,(q,f.parent.name))
    for r in read(t/'content_projection_02A_T5C/field_projection.csv'):
        pair(r['source_path'],r['target_path'],r['source_sha'],r['target_sha'])
    for f in t.glob('historical_projection*/audit.json'):
        for x in json.loads(f.read_text())['verified_blobs']:
            pin(x['path'],x['sha']);seen.add(x['path'])
    assert seen<=sources|targets,seen-(sources|targets)
    print('prior',len(sources),len(targets),len(sources|targets),len(byte-(sources|targets)),sum(triage[p][0]=='PRIMARY_REVIEW' for p in aliases),flush=True)
    assert (len(sources|targets),len(byte-(sources|targets)),sum(triage[p][0]=='PRIMARY_REVIEW' for p in aliases))==(143,11,76)
    return sources|targets,sources,targets,full,aliases,byte,triage
