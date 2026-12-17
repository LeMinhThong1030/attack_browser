import attackData
import os
import json

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "enterprise-attack-20.1.json")
OUT_FILE = os.path.join(os.path.dirname(__file__), "out")

with open(file=DATA_FILE, mode="r", encoding="utf-8") as f:
    objects = json.load(f).get("objects", [])

# Check if the data is revoked or deprecated.
def is_active(obj: dict) -> bool:
    return not obj.get("revoked", False) and not obj.get("deprecated", False)

def make_summary(text: str) -> str:
    while "(Citation:" in text:
        start = text.index("(")
        end = text.index(")", start) + 1
        text = text[:start] + text[end:]

    return " ".join(text.split())


def getTechnique():
    techniques = []
    for obj in objects:
        if obj.get("type") == "attack-pattern" and is_active(obj):
            id = obj.get("id")
            externalId = obj.get("external_references")[0].get("external_id")
            name = obj.get("name")
            summary = make_summary(obj.get("description"))
            platforms = obj.get("x_mitre_platforms", [])
            techniques.append(dict(id=id, external_id=externalId, name=name, summary=summary, platforms=platforms, relationship=getRelationship(id)))

    return techniques

def getRelationship(id):
    for obj in objects:
        if obj.get("type") == "relationship" and is_active(obj):
            if id == obj.get("target_ref"):
                return obj.get("relationship_type")


class Technique():
    def __init__(self, id, name, summary, platforms, relationship):
        self.id = id
        self.name = name
        self.summary = summary
        self.platforms = platforms
        self.relationship = relationship


    