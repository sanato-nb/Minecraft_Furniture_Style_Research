import sqlite3,sys,pathlib,hashlib,shutil
base,out=map(pathlib.Path,sys.argv[1:])
assert hashlib.file_digest(base.open('rb'),'sha256').hexdigest()=='09803299db597a47c5f8b6d0d3bad0f550a05435ff6c9f6f1302cb49189b3184'
assert not out.exists()
shutil.copyfile(base,out)
with sqlite3.connect(out) as c:
 c.execute('pragma foreign_keys=on')
 c.executescript((pathlib.Path(__file__).parent/'create_views.sql').read_text())
 print([r[0] for r in c.execute("select name from sqlite_master where type='view' and name like 'research_master_%' order by name")])
