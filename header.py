import os
import json

global DATA_FILE 
DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "enterprise-attack-20.1.json")

global OUT_FILE 
OUT_FILE = os.path.join(os.path.dirname(__file__), "out")

with open(file=DATA_FILE, mode="r", encoding="utf-8") as f:
    objects = json.load(f).get("objects", [])

    # Check if the data is revoked or deprecated.
global is_active
def is_active(obj: dict) -> bool:
    return not obj.get("revoked", False) and not obj.get("deprecated", False)