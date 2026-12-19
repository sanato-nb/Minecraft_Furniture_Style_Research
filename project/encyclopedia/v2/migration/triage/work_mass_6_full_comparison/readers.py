"""Read complete original bodies, with stable row and JSON node addresses."""
from collections import Counter
from contextlib import closing
import ast
import csv
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import tempfile

from PIL import Image
import common as c

REPAIR={
    'research/vanilla_textures/by_stage/1-1-05/TEX05-R004/SOURCE_LEDGER.csv':'TEX05-R004_SOURCE_LEDGER.csv',
    'research/vanilla_textures/by_stage/1-1-05/TEX05-R007/BLOCK_VS_TERRAIN_SHADER.csv':'TEX05-R007_BLOCK_VS_TERRAIN_SHADER.csv',
}


def unique(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):
        raise ValueError('duplicate JSON key')
    return obj


def invalid(value):
    raise ValueError('non-finite JSON value: '+value)


def decode(text):
    return json.loads(text,object_pairs_hook=unique,parse_constant=invalid)


def pointer(value):
    return str(value).replace('~','~0').replace('/','~1')


def nodes(data):
    """Preorder, insertion order retained. A non-root container is a field too."""
    def walk(value, loc):
        if loc or not isinstance(value,(dict,list)):
            yield loc,value
        if isinstance(value,dict):
            for k,v in value.items():
                yield from walk(v,loc+'/'+pointer(k))
        elif isinstance(value,list):
            for n,v in enumerate(value):
                yield from walk(v,loc+'/'+str(n))
    yield from walk(data,'')


def atom(value):
    if isinstance(value,bytes):
        return ('BLOB',value.hex())
    if isinstance(value,float) and not __import__('math').isfinite(value):
        return ('REAL',str(value))
    return (type(value).__name__,value)


def read_table(path, data, root):
    fmt=c.bulk.file_format(path)
    try:
        header,rows=c.bulk.table(data,'\t' if fmt=='.tsv' else ',')
        return header,rows,{}
    except ValueError:
        if path not in REPAIR:
            raise
    repair=root/'work_mass_2_20261213'/REPAIR[path]
    header,rows=c.bulk.table(repair.read_bytes())
    proof={int(r['physical_start']):r['state'] for r in c.records(repair.parent/'csv_structure.csv') if r['path']==path}
    if set(proof)!=set(range(2,len(rows)+2)):
        raise ValueError('repair line coverage differs')
    return header,rows,proof


def sqlite_body(data):
    with tempfile.NamedTemporaryFile() as f:
        f.write(data)
        f.flush()
        uri=Path(f.name).as_uri()+'?mode=ro&immutable=1'
        with closing(sqlite3.connect(uri,uri=True)) as db:
            if db.execute('pragma quick_check').fetchall()!=[('ok',)]:
                raise ValueError('SQLite quick_check')
            schema={}
            tab={}
            for kind,name,table,sql in db.execute("select type,name,tbl_name,sql from sqlite_schema order by type,name"):
                schema[kind,name]=(table,sql)
                if kind!='table':
                    continue
                q='"'+name.replace('"','""')+'"'
                headers=list(db.execute('pragma table_xinfo('+q+')'))
                cur=db.execute('select * from '+q)
                cols=tuple(x[0] for x in cur.description)
                by_name={r[1]:r for r in headers}
                keys=tuple(r[1] for r in sorted(headers,key=lambda x:x[5]) if r[5] and r[1] in cols)
                rows=tuple(tuple(atom(v) for v in row) for row in cur)
                if keys:
                    positions=tuple(cols.index(k) for k in keys)
                    rows=tuple(sorted(rows,key=lambda row:c.js([row[p] for p in positions])))
                else:
                    # Stable value order retains duplicates and works for tables shadowing rowid.
                    rows=tuple(sorted(rows,key=c.js))
                metadata=(headers,list(db.execute('pragma foreign_key_list('+q+')')),keys)
                tab[name]=(cols,rows,metadata)
            return schema,tab


def image_body(data):
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        image=im.convert('RGBA')
        return image.size,image.tobytes()


def read(path,root):
    raw=Path(path).read_bytes()
    byte_hash=c.bulk.blob(raw)
    data=c.bulk.inflate(path,raw)
    fmt=c.bulk.file_format(path)
    if fmt in ('.csv','.tsv'):
        return 'TABLE',read_table(path,data,root),byte_hash
    if fmt in ('.json','.jsonl'):
        text=data.decode('utf-8-sig')
        content=decode(text) if fmt=='.json' else {str(n):decode(line) for n,line in enumerate(text.splitlines(),1) if line.strip()}
        return 'JSON',content,byte_hash
    if fmt in ('.sqlite','.db'):
        return 'SQLITE',sqlite_body(data),byte_hash
    if fmt.lower() in ('.png','.jpg','.jpeg'):
        return 'IMAGE',image_body(data),byte_hash
    text=data.decode('utf-8-sig')
    if fmt=='.py':
        try:
            ast.parse(text,filename=path)
            note='PYTHON_AST_OK_WITHOUT_EXECUTION'
        except SyntaxError as err:
            note=f'PYTHON_AST_HOLD:{err.lineno}:{err.msg}'
    else:
        note='ALL_LINES_READ'
    return 'TEXT',(text.splitlines(keepends=True),note),byte_hash
