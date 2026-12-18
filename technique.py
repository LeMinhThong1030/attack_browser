import tactic
from header import *

#Sub-function to getTechnique(), get relationship type by technique ID
def getRelationship(id):
    for obj in objects:
        if obj.get("type") == "relationship" and is_active(obj):
            if id == obj.get("target_ref"):
                return obj.get("relationship_type")

# Remove citation from description
def make_summary(text: str) -> str:
    while "(Citation:" in text:
        start = text.index("(")
        end = text.index(")", start) + 1
        text = text[:start] + text[end:]

    return " ".join(text.split())

#Separate parent id from sub id (from external id)
def idSplit(id):
    prefix, postfix = id.split('.', 1)
    return ((prefix, postfix))
    
# Search technique by their ID
def searchById(id):
    pass
# Check if the data is revoked or deprecated.
def is_active(obj):
    return not obj.get("revoked", False) and not obj.get("deprecated", False)

# Return a list of dictionary of technique
def getTechnique():
    techniques = []
    for obj in objects:
        # Create a technique of object for every iteration
        tech = Technique()
        if obj.get("type") == "attack-pattern" and is_active(obj):

            # Get technique information
            tech.id = obj.get("id")
            tech.external_id = obj.get("external_references")[0].get("external_id")
            tech.name = obj.get("name")
            tech.summary = make_summary(obj.get("description"))
            tech.tactics = [name["phase_name"] for name in obj.get("kill_chain_phases")]
            tech.platforms = obj.get("x_mitre_platforms", [])
            tech.relationship = getRelationship(tech.id)

            # Assign the technique to a list
            techniques.append(tech)
    # Return a list of all technique objects
    return techniques

class Technique():
    def __init__(self, id="unknown", name="unknown", summary="unknown", tactics=[], platforms=[], relationship="unknown"):
        self.id = id
        self.name = name
        self.summary = summary
        self.tactics = tactics
        self.platforms = platforms
        self.relationship = relationship


    