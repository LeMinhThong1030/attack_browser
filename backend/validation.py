import os
import csv
import json
import random
from backend.header import ROOT_DIR, DATA_FILE, OUT_FILE, isActive

with open(DATA_FILE, mode="r", encoding="utf-8") as f:
    src_objects = json.load(f).get("objects", [])

filePath = os.path.join(ROOT_DIR, "data")
with open(os.path.join(filePath, "techniques.json"), mode="r", encoding="utf-8") as f:
    techniques = json.load(f).get("techniques", [])

src_by_id = {}
for obj in src_objects:
    if obj.get("type") == "attack-pattern" and isActive(obj):
        external_id = obj["external_references"][0]["external_id"]
        src_by_id[external_id] = obj

random.seed(1)
tech_sample = random.sample(techniques, 20)
              
passed = 0
rows = []

for tech in tech_sample:
    external_id = tech["external_id"]
    src_tech = src_by_id.get(external_id)

    check_name = src_tech is not None and tech["name"] == src_tech.get("name")
    check_tactics = src_tech is not None and sorted(tech["tactics"]) == sorted(p["phase_name"] for p in src_tech.get("kill_chain_phases", []))
    check_platforms = src_tech is not None and sorted(tech["platforms"]) == sorted(src_tech.get("x_mitre_platforms", []))
    check_summary = "(Citation:" not in tech["summary"]
    check_version = src_tech is not None and tech["version"] == src_tech.get("x_mitre_version")

    tick = True if all([check_name, check_tactics, check_platforms, check_summary, check_version]) else False
    if tick:
        passed += 1

    rows.append({
        "external_id": external_id,
        "name": tech["name"],
        "check_name": check_name,
        "check_tactics": check_tactics,
        "check_platforms": check_platforms,
        "check_summary": check_summary,
        "check_version": check_version,
        "status": "PASS" if tick else "FAIL",
    })

    rows.sort(key=lambda r: r["external_id"])
with open(os.path.join(OUT_FILE, "validation_20.csv"), "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Cross-check complete: {passed}/20 PASS")
print("Saved to out/validation_20.csv")