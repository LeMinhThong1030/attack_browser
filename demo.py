import os
import csv
import json


DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "enterprise-attack-20.1.json")
OUT_FILE = os.path.join(os.path.dirname(__file__), "out")

def is_active(obj):
    # If being revoked/deprecated = True -> not active; ;
    # If not being listed, or being revoked = False -> active
    return not obj.get("revoked", False) and not obj.get("deprecated", False)


def getTactics(objects):
    tacticsByID = {}
    for obj in objects:
        if obj.get("type") == "x-mitre-tactic" and is_active(obj):
            name = obj.get("name", "unknown")
            for key in obj.get("external_references", []):
                if key:
                    id = key.get("external_id", "unknown")
                    tacticsByID[id] = name
    return tacticsByID

class Technique:
    def __init__(self, attack_id, name, summary, platforms, tactics):
        self.attack_id = attack_id
        self.name = name
        self.summary = summary
        self.platforms = platforms
        self.tactics = tactics
    
class Data:
    def __init__(self, path=DATA_FILE):
        with open(file=DATA_FILE, mode="r", encoding="utf-8") as f:
            objects = json.load(f).get("objects", [])

        self.tacticsByID = getTactics(objects)
    
    



def main():
    data = Data()
    for id, name in data.tacticsByID.items():
        print(f"{id}: {name}")

if __name__ == "__main__":
    main()
