from __init__ import objects, isActive

# Get tactics order by IDs
def getMatrix():
    tactic_refs = []
    for obj in objects:
        if obj.get("type") == "x-mitre-matrix" and isActive(obj):
            for ele in obj.get("tactic_refs"):
                tactic_refs.append(ele)
    return tactic_refs