"""Parameter-bound, revision-aware reads; no independent mutable index."""
import argparse,json
from init_db import connect
def subject(db,revision,subject_ref):
    return db.execute("SELECT f.record_id,f.field_id,f.value_status,f.value_json,f.reason FROM field_slot f JOIN record r USING(revision_id,record_id) WHERE f.revision_id=? AND r.subject_ref=? ORDER BY f.record_id,f.field_id",(revision,subject_ref)).fetchall()
def links(db,revision,record):
    return db.execute("SELECT kind,from_id,to_id FROM link_bidirectional WHERE revision_id=? AND (from_id=? OR to_id=?) ORDER BY kind,from_id,to_id",(revision,record,record)).fetchall()
def search(db,keyword):
    return db.execute("SELECT DISTINCT q.record_id,q.subject_ref FROM search_text q JOIN current_revision c USING(revision_id) WHERE instr(lower(q.text_value),lower(?))>0 ORDER BY q.record_id",(keyword,)).fetchall()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--db",required=True);p.add_argument("--keyword",required=True);x=p.parse_args();db=connect(x.db);print(json.dumps(search(db,x.keyword),ensure_ascii=False));db.close()
