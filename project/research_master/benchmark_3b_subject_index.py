"""Measure an identical retained-ledger workload with independent and shared caches."""
import argparse
import hashlib
import json
import resource
import time
from collections import Counter
from pathlib import Path

from organize_3b_bulk12 import Evidence
from organize_3b_final import Ledgers
from subject_3b_index import SharedEvidence, verify_base

GROUPS=((782,793,1003,1193,1246,1673,1845,1998,2641),)*4


class LegacyMeasured(SharedEvidence):
    def table(self,sid):
        self.metrics["table_requests"]+=1
        prior=Evidence.table.cache_info().misses
        out=Evidence.table(self,sid)
        self.metrics["tables_verified"]+=Evidence.table.cache_info().misses-prior
        return out

    def obj(self,sid):
        self.metrics["json_requests"]+=1
        prior=Evidence.obj.cache_info().misses
        out=Evidence.obj(self,sid)
        self.metrics["json_verified"]+=Evidence.obj.cache_info().misses-prior
        return out

    def jsonl(self,sid):
        self.metrics["jsonl_requests"]+=1
        return Evidence.jsonl(self,sid)


def run(base,folder,mode):
    verify_base(base)
    start=time.perf_counter()
    before=time.process_time()
    metrics=Counter()
    digest=hashlib.sha256()
    if mode=="shared":
        e=SharedEvidence(base)
        chain=Ledgers(e,folder)
    for group in GROUPS:
        if mode=="independent":
            e=LegacyMeasured(base)
            chain=Ledgers(e,folder)
        for sid in group:
            if e.info[sid][3]=="TABLE":
                fields,rows=e.table(sid)
                obs=(sid,fields,len(rows),next(iter(rows.values())))
            else:
                rows=e.obj(sid)
                obs=(sid,sorted(rows),next(iter(rows.values())))
            digest.update(json.dumps(obs,sort_keys=True,ensure_ascii=False).encode())
        if mode=="independent":
            metrics.update(e.metrics)
            e.conn.close()
            # Historically an independent pass exits, clearing its ledger cache.
            for f in (Evidence.raw,Evidence.obj,Evidence.table,Evidence.jsonl):
                f.cache_clear()
    if mode=="shared":
        metrics.update(e.metrics)
        e.conn.close()
    return {"mode":mode,"batches":len(GROUPS),"ledger_probes":sum(map(len,GROUPS)),
        "equivalent_probe_digest":digest.hexdigest(),"wall_seconds":round(time.perf_counter()-start,3),
        "cpu_seconds":round(time.process_time()-before,3),"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "counters":dict(metrics)}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("independent","shared"))
    p.add_argument("base",type=Path)
    p.add_argument("folder",type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.base,a.folder,a.mode),indent=2))
