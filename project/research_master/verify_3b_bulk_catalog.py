import sqlite3,json,sys
from collections import Counter
from pathlib import Path
import cleanup_history as h
db=sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+'?mode=ro',uri=True)
sql="""SELECT x.contract,x.value_id,x.field,x.unit,c.value,
 e.fields,r.payload,x.section FROM org3bg_cleanup_address_evidence x
 JOIN cleanup_value c ON c.id=x.value_id JOIN extraction_section e USING(source_id,section)
 JOIN source_record r USING(source_id,section,locator)"""
stats=Counter()
bad=[]
keys={}
for contract,i,f,u,value,fields,row,sec in db.execute(sql):
    header=keys.setdefault(fields,{k:j for j,k in enumerate(json.loads(fields))}) if fields not in keys else keys[fields]
    j=header[f]
    value=json.loads(value)
    a=h.atoms(row)[j] if sec.startswith('table:') else json.loads(row)[j]
    if contract=='F_HISTORY_METRIC':
        wanted=h.UNITS.get(f,'count' if f in h.COUNTS else 'as recorded')
    else:
        wanted='recorded reference' if f in ('parent','parent_status','parent_path','texture_resource_ids') else 'count'
        if wanted=='count':
            a=int(a)
    if (type(value),value,wanted)!=(type(a),a,u):
        bad.append((contract,i,f,wanted,u))
    stats[contract]+=1
print(stats,len(bad),bad[:6])
assert not bad
(Path(sys.argv[2])/'catalog_literal_verification.json').write_text(json.dumps(dict(checked_links=stats,errors=0),indent=2)+'\n')
