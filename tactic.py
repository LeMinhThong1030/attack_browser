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
        tactic = Tactic()
        if obj.get("type") == "x-mitre-tactic" and is_active(obj):
            tactic.id = obj.get("id")
            tactic.external_id = obj.get("external_references")[0].get("external_id")
            tactic.name = obj.get("name")
            tactic.short_name = obj.get("x_mitre_shortname")
            tactics.append(tactic)
    tactics = sortByRefs(tactics)
    return tactics

# Get tactics order by IDs
def getMatrix():
    tactic_refs = []
    for obj in objects:
        if obj.get("type") == "x-mitre-matrix" and is_active(obj):
            for ele in obj.get("tactic_refs"):
                tactic_refs.append(ele)
    return tactic_refs

def sortByRefs(tactics: list) -> list:
    sortedTactics = []
    refs = getMatrix()
    for ref in refs:
        for tactic in tactics:
            if tactic.id == ref:
                sortedTactics.append(tactic)
    return sortedTactics


"""Link techniques with tactics by comparing techinques' kill-chain-phase and tactics' short-name"""


class Tactic:
    def __init__(self, id="unknown", externalId="unknown", name="unknown", shortName="unknown"):
        self.id = id
        self.external_id = externalId
        self.name = name
        self.short_name = shortName