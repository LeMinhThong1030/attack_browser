import os
import json
import technique

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "enterprise-attack-20.1.json")
OUT_FILE = os.path.join(os.path.dirname(__file__), "out")

with open(file=DATA_FILE, mode="r", encoding="utf-8") as f:
    objects = json.load(f).get("objects", [])

# Check if the data is revoked or deprecated.
def is_active(obj: dict) -> bool:
    return not obj.get("revoked", False) and not obj.get("deprecated", False)

# Return a list of tuple by the format (parentId, externalId, name) of each tactic
def getTactics():
    tactics = []
    for obj in objects:
        if obj.get("type") == "x-mitre-tactic" and is_active(obj):
            id = obj.get("id", "unknown")
            externalId = obj.get("external_references")[0].get("external_id")
            name = obj.get("name", "unknown")
            shortName = obj.get("x_mitre_shortname")
            tactics.append(dict(id=id, external_id=externalId, name=name, short_name=shortName))
    return tactics

# Get tactics order by IDs
def getMatrix():
    tactic_refs = []
    for obj in objects:
        if obj.get("type") == "x-mitre-matrix" and is_active(obj):
            for ele in obj.get("tactic_refs"):
                tactic_refs.append(ele)
    return tactic_refs

def sortByRefs(tactics):
    sortedTactics = []
    refs = getMatrix()
    for ref in refs:
        for tactic in tactics:
            if tactic["id"] == ref:
                sortedTactics.append(tactic)
    return sortedTactics


"""Link techniques with tactics by comparing techinques' kill-chain-phase and tactics' short-name"""
tactics = sortByRefs(getTactics())
class AttackData:
    pass