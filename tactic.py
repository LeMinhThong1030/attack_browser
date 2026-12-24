from header import objects, isActive
import matrix

def getDisplayName(short_name):
    tactics = getTactics()
    if '-' in short_name or short_name.islower():
        for tac in tactics:
            if tac.short_name == short_name:
                return tac.name
    else:
        return short_name
    return ""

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

def sortByRefs(tactics: list) -> list:
    sortedTactics = []
    refs = matrix.getMatrix()
    for ref in refs:
        for tactic in tactics:
            if tactic.id == ref:
                sortedTactics.append(tactic)
    return sortedTactics

class Tactic:
    def __init__(self, id="unknown", externalId="unknown", name="unknown", shortName="unknown"):
        self.id = id
        self.external_id = externalId
        self.name = name
        self.short_name = shortName