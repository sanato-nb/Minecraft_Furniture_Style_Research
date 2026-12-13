"""Reuse the pinned audit readers and deterministic result writers."""
import csv
import gzip
import hashlib
import io
from pathlib import Path
import subprocess
import sys

M = Path('project/encyclopedia/v2/migration')
T = M/'triage'
PREVIOUS = T/'work_mass_2_20261213'
FIRST = T/'work_mass_20261213'
OUT = T/'work_mass_3_20261214'
BASE = '8f5fafec58482edbeb57753044bd03489fbc78a2'
SOURCE = '6c1bafb67af2038d579595e4cb8a33c38200ecad'
TREE = '8376f54580c68aefef9300209a3f144abb2a91a8'
CANON = 'project/encyclopedia/v2/data/minecraft_encyclopedia.sqlite.xz'
CANON_BLOB = '8b92737040b64893e512bddb2af49edac7ce0fd2'
sys.path.insert(0,str(FIRST.resolve()))
import bulk
from reproduce_support import read, write, dump

js = bulk.js
git = bulk.git


def tree(revision, prefix):
    result={}
    for record in subprocess.check_output(['git','ls-tree','-rlz',revision,prefix]).decode().split('\0'):
        if record:
            tag,path=record.split('\t',1)
            mode,kind,sha,size=tag.split()
            if kind=='blob':
                result[path]=(sha,int(size))
    return result


def inventory():
    assert git('rev-parse',SOURCE+':research')==git('rev-parse','HEAD:research')==TREE
    assert git('rev-parse','HEAD:'+CANON)==CANON_BLOB
    assert not git('status','--porcelain','--','research','1.21.11',CANON)
    data={r['path']:r for r in read(PREVIOUS/'file_status.csv')}
    assert len(data)==2911 and tree(BASE,'research')=={p:(r['git_blob_sha1'],int(r['bytes'])) for p,r in data.items()}
    return data


def records(path):
    if Path(path).suffix=='.gz':
        with gzip.open(path,'rt',encoding='utf-8',newline='') as src:
            yield from csv.DictReader(src)
    else:
        yield from read(Path(path))


def slices_name(name, counter):
    return f'{name}_{counter:02d}.csv.gz'


def pack(path, columns, rows):
    with path.open('wb') as dst,gzip.GzipFile(fileobj=dst,mode='wb',filename='',mtime=0) as gz:
        with io.TextIOWrapper(gz,encoding='utf-8',newline='') as stream:
            writer=csv.writer(stream,lineterminator='\n')
            writer.writerow(columns.split())
            writer.writerows(rows)


def sliced(folder, name, columns, rows, limit=8500):
    """Split stable compressed files for Git transfer and line-oriented inspection."""
    for prev in folder.glob(name+'_*.csv.gz'):
        prev.unlink()
    batch=[]
    batch_size=0
    count=0
    for row in rows:
        size=sum(len(str(x).encode()) for x in row)
        if batch and (len(batch)>=limit or batch_size+size>1100000):
            count+=1
            pack(folder/slices_name(name,count),columns,batch)
            batch=[]
            batch_size=0
        batch.append(row)
        batch_size+=size
    if batch or not count:
        pack(folder/slices_name(name,count+1),columns,batch)


def checksum(folder):
    results=[]
    for path in sorted(folder.iterdir()):
        if path.is_file() and path.name!='SHA256SUMS':
            results.append(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}')
    (folder/'SHA256SUMS').write_text('\n'.join(results)+'\n',encoding='utf-8')
