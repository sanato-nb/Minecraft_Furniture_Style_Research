"""Diagnostic trace, keeping official-verified resolver unchanged."""
from van001_texture_slots import resolve_slot
def trace(nodes,raw,resource,exists):
    hops=[];seen=set();target=None;terminal=None
    if not isinstance(raw,str) or not raw:
        reason,status="INVALID_REFERENCE","UNSUPPORTED"
    else:
        key=raw[1:] if raw.startswith("#") else raw
        while True:
            if key in seen:
                reason,status,terminal="ALIAS_CYCLE","CYCLE",key;break
            seen.add(key)
            found=next(((p,j["textures"][key]) for p,j in nodes if key in j.get("textures",{})),None)
            if found is None:
                reason,status,terminal="SLOT_UNDECLARED","UNKNOWN",key;break
            p,value=found;hops.append(dict(slot=key,source_path=p,value=value))
            if not isinstance(value,str) or not value:
                reason,status,terminal="INVALID_SLOT_VALUE","UNSUPPORTED",key;break
            if value.startswith("#"):
                key=value[1:];continue
            terminal=value if ":" in value else "minecraft:"+value
            target=resource(terminal,"textures",".png")
            reason,status=("PNG_PRESENT","RESOLVED") if exists(target) else ("PNG_PATH_ABSENT","MISSING")
            break
    resolved=resolve_slot(nodes,raw)
    if reason in ("PNG_PRESENT","PNG_PATH_ABSENT"):
        if resolved!=terminal:raise ValueError("trace disagrees with original resolver")
    elif resolved is not None:raise ValueError("trace disagrees with unresolved resolver")
    return dict(reason=reason,resolution=status,terminal=terminal,target_path=target,hops=hops)
def self_test(resource):
    p="parent";q="child";exists=lambda v:v=="assets/minecraft/textures/block/stone.png"
    cases=[
        ([(q,{"textures":{"all":"block/stone"}}),(p,{"textures":{"side":"#all"}})],"#side","PNG_PRESENT","RESOLVED"),
        ([(p,{"textures":{"side":"#all"}})],"#side","SLOT_UNDECLARED","UNKNOWN"),
        ([(p,{"textures":{"a":"#b","b":"#a"}})],"#a","ALIAS_CYCLE","CYCLE"),
        ([(p,{"textures":{"a":"block/absent"}})],"#a","PNG_PATH_ABSENT","MISSING"),
        ([(p,{"textures":{"a":""}})],"#a","INVALID_SLOT_VALUE","UNSUPPORTED"),
        ([(p,{"textures":{"a":"block/stone"}})],"a","PNG_PRESENT","RESOLVED"),
        ([(q,{"textures":{"a":"block/absent"}}),(p,{"textures":{"a":"block/stone"}})],"#a","PNG_PATH_ABSENT","MISSING"),
        ([],None,"INVALID_REFERENCE","UNSUPPORTED")]
    for nodes,raw,reason,status in cases:
        t=trace(nodes,raw,resource,exists)
        if (t["reason"],t["resolution"])!=(reason,status):raise ValueError("trace fixture")
    return len(cases)
