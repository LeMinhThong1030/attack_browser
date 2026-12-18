import tactic
from header import objects, isActive

#Sub-function to getTechniques(), get relationship type by technique ID
def getRelationship(id):
    for obj in objects:
        if obj.get("type") == "relationship" and isActive(obj):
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
    
# Return a list of dictionary of technique
def getTechniques():
    techniques = []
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
            tech.relationship = getRelationship(tech.id)

            # Get technique metadata
            tech.modified = obj.get("modified")
            tech.version = obj.get("x_mitre_version")

            # Assign the technique to a list
            techniques.append(tech)

    # Sort by external id so that parent id and sub id go together
    techniques.sort(key=lambda tech: tech.external_id)

    # Return list of sorted technique objects
    return techniques

class Technique():
    def __init__(
            self, 
            id="unknown", 
            name="unknown", 
            summary="unknown", 
            tactics=[], 
            platforms=[], 
            relationship="unknown",
            modified = "unknown",
            version = "unknown"):
        self.id = id
        self.name = name
        self.summary = summary
        self.tactics = tactics
        self.platforms = platforms
        self.relationship = relationship
        self.modified = modified
        self.version = version


    