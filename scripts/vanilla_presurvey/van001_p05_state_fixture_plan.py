"""Synthetic declared options. Explicit tickets, not game registry or RNG."""
import argparse,itertools,json
from collections import Counter
from pathlib import Path
import van001_state_combinations as sc
from van001_state_domain import defs
from van001_state_combinations import weights
def req(v,m):
    if not v:raise ValueError(m)
VAR={"variants":{f"facing={name}":{"model":"base","y":angle} for name,angle in (("north",0),("east",90),("south",180),("west",270))}}
MULTI={"multipart":[{"when":{"AND":[{"a":"true"},{"OR":[{"b":"false"},{"b":"true"}]}]},"apply":{"model":"base"}},{"when":{"b":"true"},"apply":[{"model":"left","weight":2},{"model":"right","weight":1,"y":90}]}]}
def main(out):
    out.mkdir(parents=True,exist_ok=False);rows=[]
    for kind,doc in (("variant",VAR),("multipart",MULTI)):
        for _,hits,assignment in sc.cases(doc,Counter()):
            rules=defs(doc)
            opts=[rules[i][1] if isinstance(rules[i][1],list) else [rules[i][1]] for i in hits]
            total=[sum(v["weight"] for v in weights(os)) for os in opts]
            for tickets in itertools.product(*(range(n) for n in total)):
                selected=[]
                for ri,os,t in zip(hits,opts,tickets):
                    ws=weights(os);oi=next(i for i,w in enumerate(ws) if w["interval_start"]<=t<w["interval_end"])
                    selected.append(dict(rule=ri,option=oi,ticket=t,decl=os[oi],interval=ws[oi]))
                rows.append(dict(id=f"case_{len(rows):02}",kind=kind,assignment=assignment,hits=hits,selected=selected))
    req(len(rows)==12,"case count")
    (out/"plan.json").write_text(json.dumps(dict(variants=VAR,multipart=MULTI,rows=rows,selection="EXPLICIT_TICKET_NOT_RUNTIME_RNG"),sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);main(p.parse_args().out)
