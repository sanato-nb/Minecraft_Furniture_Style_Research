"""Restore private bulk7 parts into exact SQLite. Requires zstd on PATH."""
import hashlib,json,pathlib,subprocess,sys,zipfile,shutil
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.'); m=json.loads((root/'manifest.json').read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
zst=root/m['archive']['name']; db=root/'minecraft_research_master.sqlite'; assert not zst.exists() and not db.exists()
with zst.open('wb') as o:
 for r in m['parts']:
  f=root/r['name'];assert f.stat().st_size==r['bytes'] and sha(f)==r['sha256']
  with zipfile.ZipFile(f) as z,z.open(r['piece']) as i:shutil.copyfileobj(i,o)
assert zst.stat().st_size==m['archive']['bytes'] and sha(zst)==m['archive']['sha256']
subprocess.run(['zstd','-d',str(zst),'-o',str(db)],check=True)
assert db.stat().st_size==m['database_bytes'] and sha(db)==m['database_sha256']; print('RESTORED EXACT SHA',db)
