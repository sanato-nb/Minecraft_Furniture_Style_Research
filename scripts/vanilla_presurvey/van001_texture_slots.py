"""VAN001 corrected texture slot semantics, extracted from D2 official-verified candidate.
Historical C1/C2 resolvers remain unchanged for replay. This module is the current
slot lookup candidate, not a runtime atlas or material bake implementation.
"""
def resolve_slot(nodes,raw):
    """nodes: leaf-first (source_path, JSON object) pairs; raw: face texture string."""
    if not isinstance(raw,str) or not raw:return None
    key=raw[1:] if raw.startswith("#") else raw
    seen=set()
    while key not in seen:
        seen.add(key)
        val=next((j["textures"][key] for _,j in nodes if key in j.get("textures",{})),None)
        if not isinstance(val,str) or not val:return None
        if not val.startswith("#"):return val if ":" in val else "minecraft:"+val
        key=val[1:]
    return None
