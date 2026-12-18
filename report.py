import matplotlib as plt
import numpy as np
import tactic
import technique
from header import objects, isActive, OUT_FILE
import os
import csv

CSV_NAME = "techniques_report.csv"

# Get name, version and modified date of the collection
def getCollectionMetadata() -> dict:
    """Extract dataset name, version, and modified date from STIX objects."""
    for obj in objects:
        if obj.get("type") == "x-mitre-collection" and isActive(obj):
            return {
                "name": obj.get("name", "Enterprise ATT&CK"),
                "version": obj.get("x_mitre_version"),
                "modified": obj.get("modified"),
            }

# Format subtitle by name | version | modified date
def formatSubtitle(metadata: dict) -> str:
    return f"{metadata['name']} | v{metadata['version']} | Modified: {metadata['modified']}"

def buildTechniquesRows(techniques: list) -> list[dict]:
    # Normalize technique objects
    rows = []

    # Extract field value for rows
    for tech in techniques:
        rows.append(
            {
                "external_id": tech.external_id,
                "name":  tech.name,
                "summary": tech.summary,
                "tactics": ", ".join(tech.tactics),
                "platforms": "; ".join(tech.platforms),
                "dataset_version": tech.modified,
                "dataset_modified": tech.version,
            }
        )

    # Sort rows by ID in ascending order
    rows.sort(key=lambda r: r["external_id"])
    return rows

def exportTechniquesCSV(outPath=OUT_FILE) -> tuple[str, dict]:

    # Make new directory, if existed, override
    os.makedirs(outPath, exist_ok=True)
    filePath = os.path.join(OUT_FILE, CSV_NAME)

    techniques = technique.getTechnique()
    rows = buildTechniquesRows(techniques)

    fieldnames = [
        "external_id",
        "name",
        "summary",
        "tactics",
        "platforms",
        "dataset_version",
        "dataset_modified",
    ]

    with open(filePath, mode="w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return filePath

def plotTechniquesByPlatform():
    import matplotlib
    import matplotlib.pyplot as plt
    import numpy as np

    # Use raster (pixel) image (.png) using Anti-Grain Geometry
    matplotlib.use("Agg")

    tech = technique.getTechnique()
    for t in tech:
        platformCount = len(tech.platform)

    pass


