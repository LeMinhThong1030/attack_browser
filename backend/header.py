import os
import json

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))

os.makedirs(os.path.join(ROOT_DIR, "data"), exist_ok=True)
DATA_FILE = os.path.join(ROOT_DIR, "data", "enterprise-attack-20.1.json")

os.makedirs(os.path.join(ROOT_DIR, "out"), exist_ok=True)
OUT_FILE = os.path.join(ROOT_DIR, "out")

with open(DATA_FILE, mode="r", encoding="utf-8") as f:
    objects = json.load(f).get("objects", [])
    
# Check if the data is revoked or deprecated.
def isActive(obj: dict) -> bool:
    return not obj.get("revoked", False) and not obj.get("deprecated", False) and not obj.get("x_mitre_deprecated", False)