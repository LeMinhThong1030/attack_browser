from backend.header import isActive, ROOT_DIR, DATA_FILE
from dataclasses import dataclass, asdict, field
import os
import json

outPath = os.path.join(ROOT_DIR, "data")

with open(DATA_FILE, mode="r", encoding="utf-8") as f:
    objects = json.load(f).get("objects", [])

"""Tactics"""

@dataclass
class Tactic:
    id: str = "unknown"
    external_id: str = "unknown"
    name: str = "unknown"
    short_name: str = "unknown"

# Get tactics order by IDs
def getMatrix():
    tactic_refs = []
    for obj in objects:
        if obj.get("type") == "x-mitre-matrix" and isActive(obj):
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

def getDisplayName(short_name):
    tacPath = os.path.join(ROOT_DIR, "data", "tactics.json")
    with open(tacPath, "r", encoding="utf-8") as f:
        tactics = json.load(f).get("tactics", [])
    if '-' in short_name or short_name.islower():
        for tac in tactics:
            if tac["short_name"] == short_name:
                return tac["name"]
    else:
        return short_name

# Return a list of tuple by the format (parentId, externalId, name) of each tactic
def getTactics():
    tactics = []
    for obj in objects:
        tactic = Tactic()
        if obj.get("type") == "x-mitre-tactic" and isActive(obj):
            tactic.id = obj.get("id")
            tactic.external_id = obj.get("external_references")[0].get("external_id")
            tactic.name = obj.get("name")
            tactic.short_name = obj.get("x_mitre_shortname")
            tactics.append(tactic)

    #Sort tactics by matrix order
    tactics = sortByRefs(tactics)
    
    return tactics

def exportTacticsJson(outPath=outPath):
    os.makedirs(outPath, exist_ok=True)
    filePath = os.path.join(outPath, "tactics.json")
    tactics = getTactics()
    json_tac = {"tactics": []}
    json_tac["tactics"] = [asdict(tac) for tac in tactics]

    with open(filePath, "w", encoding="utf-8") as f:
        json.dump(json_tac, f, ensure_ascii=False, indent=2)

"""Techniques"""

@dataclass
class Technique():
    id: str = "unknown"
    external_id: str = "unknown"
    name: str = "unknown"
    summary: str = "unknown"
    tactics: list[str] = field(default_factory=list)
    platforms: list[str] = field(default_factory=list)
    relationship: str = "unknown"
    modified: str = "unknown"
    version: str = "unknown"

#Sub-function to getTechniques(), get relationship type by technique ID
def buildRelationshipIndex(objects: list[dict]) -> dict[str, set[str]]:
    index = {}
    rel_type = ""
    for obj in objects:
        if not obj.get("type") == "relationship" or not isActive(obj):
            continue
        rel_type = obj.get("relationship_type")
        if not rel_type:
            continue

        if obj.get("source_ref"):
            index.setdefault(obj["source_ref"], set()).add(rel_type)
        if obj.get("target_ref"):
            index.setdefault(obj["target_ref"], set()).add(rel_type)
    return index

# Remove citation from description
def make_summary(text: str) -> str:
    while "(Citation:" in text:
        start = text.index("(Citation:")
        end = text.index(")", start) + 1
        text = text[:start] + text[end:]

    return " ".join(text.split())

#Separate parent id from sub id (from external id)
def idSplit(id):
    prefix, postfix = id.split('.', 1)
    return zip(prefix, postfix)
    
# Return a list of dictionary of technique
def getTechniques():
    techniques = []
    rel_index = buildRelationshipIndex(objects)
    for obj in objects:
        # Create a technique of object for every iteration
        tech = Technique()
        if obj.get("type") == "attack-pattern" and isActive(obj):

            # Get technique information
            tech.id = obj.get("id")
            tech.external_id = obj.get("external_references")[0].get("external_id")
            tech.name = obj.get("name")
            tech.summary = make_summary(obj.get("description"))
            tech.tactics = [name["phase_name"] for name in obj.get("kill_chain_phases")]
            tech.platforms = obj.get("x_mitre_platforms", [])

            rel_type = sorted(rel_index.get(tech.id, ()))
            tech.relationship = rel_type

            # Get technique metadata
            tech.modified = obj.get("modified")
            tech.version = obj.get("x_mitre_version")

            # Assign the technique to a list
            techniques.append(tech)

    # Sort by external id so that parent id and sub id go together
    techniques.sort(key=lambda tech: tech.external_id)

    # Return list of sorted technique objects
    return techniques

def exportTechniquesJson(outPath=outPath):
    os.makedirs(outPath, exist_ok=True)
    filePath = os.path.join(outPath, "techniques.json")
    techniques = getTechniques()
    json_tech = {"techniques": []}
    json_tech["techniques"] = [asdict(tech) for tech in techniques]

    with open(filePath, "w", encoding="utf-8") as f:
        json.dump(json_tech, f, ensure_ascii=False, indent=2)