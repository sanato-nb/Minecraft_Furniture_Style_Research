import sqlite3,csv,sys,pathlib
db=pathlib.Path(sys.argv[1])
c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
rows=c.execute("""select stage,contract,field,count(*),
 sum(representation='legacy_3C_3D_selected'),sum(representation='3F_recovered_semantic'),sum(representation='3D_pending')
 from research_master_address_status group by stage,contract,field order by stage,contract,field""").fetchall()
assert sum(r[3] for r in rows)==2366881 and sum(r[6] for r in rows)==11
assert len({tuple('' if v is None else v for v in r[:3]) for r in rows})==len(rows)==27246
with (db.parent/'topic_seed_inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['stage','existing_contract','existing_field','representative_addresses','legacy_selected','recovered_semantic','held']);w.writerows(rows)
print(len(rows))
