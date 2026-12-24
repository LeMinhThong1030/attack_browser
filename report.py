from tactic import getDisplayName, getTactics
import technique
from header import objects, isActive, OUT_FILE
import os
import csv

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

# Use raster (pixel) image (.png) by Anti-Grain Geometry
matplotlib.use("Agg")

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
    filePath = os.path.join(OUT_FILE, "techniquesReport.csv")

    techniques = technique.getTechniques()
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

def plotTechniquesByTactic(outPath=OUT_FILE):
    techniques = technique.getTechniques()
    tactics = getTactics()

    # Order key by matrix ref
    tacticCounts = {}
    for tac in tactics:
        if not tacticCounts.get(getDisplayName(tac.short_name)):
            tacticCounts[getDisplayName(tac.short_name)] = 0

    # Track count of the times a tactic appears
    for tech in techniques:
        for tac in tech.tactics:
            tacticCounts[getDisplayName(tac)] += 1

    names = [key for key in tacticCounts]
    values = np.array([tacticCounts[name] for name in names])

    # Evenly spacing names on y axis
    y_pos = np.arange(len(names))

    WIDTH_INCHES = 10
    MIN_HEIGHT_INCHES = 5.5
    NAME_GAP_INCHES = 0.45

    heightInches = max(MIN_HEIGHT_INCHES, len(names) * NAME_GAP_INCHES)
    fig = plt.figure(figsize=(WIDTH_INCHES, heightInches))
    ax = fig.add_subplot(111) #nrows=1, ncols=1, index=1
    graphBars = ax.barh(y=y_pos, width=values, color="#2b6cb0", edgecolor="#1a365d", height=0.45)

    # Set up the graph
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.invert_yaxis() # Invert the labels

    ax.set_xlabel("Number of Active Techniques")
    ax.set_title(
        "Active ATT&CK Techniques by Tactic\n" + 
        formatSubtitle(getCollectionMetadata()),
        fontsize=12,
        fontweight="bold",
        pad=10
    )

    # Draw verticle x-axis line, set them in background
    ax.grid(axis="x", linestyle="-", alpha=0.5) # Draw faint (a=0.5) x-axis line
    ax.set_axisbelow(True) #Draw order (hidden behind graph_bars)

    # Align counts to their respective bar
    highest_val = values.max()
    offset = 0.012
    for bar, val in zip(graphBars, values):
        ax.text(
            x=val + max(1, highest_val * offset), # Align to the right of the bar by some ammount,
            y=bar.get_y() + bar.get_height() * 0.5, # Align to center of bar
            s=str(val), # the count
            verticalalignment="center",
            fontsize=9
            )

    # padding = 1.12
    # ax.set_xlim(0, highest_val * padding)
    

    fig.tight_layout() # Set bounding box so the letters not go out of image edge

    # Output the graph png
    out = os.path.join(outPath, "techniqueByTactics.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out

def plotTechniquesByPlatform(outPath=OUT_FILE):
    techniques = technique.getTechniques()

    # Order key by matrix ref
    platformCounts = {}

    # Track the number of times a platform appears
    for tech in techniques:
        for plat in tech.platforms:
            if not platformCounts.get(plat):
                platformCounts[plat] = 0
            platformCounts[plat] += 1

    names = [key for key in platformCounts]
    values = np.array([platformCounts[name] for name in names])

    # Evenly spacing names on y axis
    y_pos = np.arange(len(names))

    WIDTH_INCHES = 10
    MIN_HEIGHT_INCHES = 5.5
    NAME_GAP_INCHES = 0.45

    heightInches = max(MIN_HEIGHT_INCHES, len(names) * NAME_GAP_INCHES)
    fig = plt.figure(figsize=(WIDTH_INCHES, heightInches))
    ax = fig.add_subplot(111) #nrows=1, ncols=1, index=1
    graphBars = ax.barh(y=y_pos, width=values, color="#2f855a", edgecolor="#1a365d", height=0.45)

    # Set up the graph
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.invert_yaxis() # Invert the labels

    ax.set_xlabel("Number of Active Techniques")
    ax.set_title(
        "Active ATT&CK Techniques by Tactic\n" + 
        formatSubtitle(getCollectionMetadata()),
        fontsize=12,
        fontweight="bold",
        pad=10
    )

    # Draw verticle x-axis line, set them in background
    ax.grid(axis="x", linestyle="-", alpha=0.5) # Draw faint (a=0.5) x-axis line
    ax.set_axisbelow(True) #Draw order (hidden behind graph_bars)

    # Align counts to their respective bar
    highest_val = values.max()
    for bar, val in zip(graphBars, values):
        ax.text(
            x=val + max(1, highest_val * 0.012), # Align to the right of the bar by some ammount,
            y=bar.get_y() + bar.get_height() * 0.5, # Align to center of bar
            s=str(val), # the count
            verticalalignment="center",
            fontsize=9
            )

    # padding = 1.12
    # ax.set_xlim(0, highest_val * padding)
    
    fig.tight_layout() # Set bounding box so the letters not go out of image edge

    # Output the graph png
    out = os.path.join(outPath, "techniqueByPlatforms.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out

def plotMultitacticsTechniques(outPath=OUT_FILE):
    techniques = technique.getTechniques()

    # Order key by matrix ref
    multitactics = {}

    # Track the number of times a platform appears
    for tech in techniques:
        if not multitactics.get(len(tech.tactics)):
            multitactics[len(tech.tactics)] = 0
        multitactics[len(tech.tactics)] += 1


    names = [f"{key} tactic" if key == 1 else f"{key} tactics" for key in multitactics]
    values = np.array([multitactics[key] for key in multitactics])

    WIDTH_INCHES = 10
    MIN_HEIGHT_INCHES = 5.5
    NAME_GAP_INCHES = 0.45

    x_pos = np.arange(len(names))

    heightInches = max(MIN_HEIGHT_INCHES, len(names) * NAME_GAP_INCHES)
    fig = plt.figure(figsize=(WIDTH_INCHES, heightInches))
    ax = fig.add_subplot(111) #nrows=1, ncols=1, index=1

    colors = ["#4a5568" if key <= 1 else "#dd6b20" for key in multitactics]
    bars = ax.bar(x_pos, values, color=colors, edgecolor="#1a202c", width=0.6)

    ax.set_xticks(x_pos)
    ax.set_xticklabels(names)
    ax.set_ylabel("Number of Active Techniques")
    ax.set_title(
        "Techniques by Number of Associated Tactics\n"
        + formatSubtitle(getCollectionMetadata()),
        fontsize=12,
        fontweight="bold",
        pad=10,
    )

    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    total = max(1, len(techniques))
    highest_val = values.max()
    w_offset = 0.015
    for bar, val in zip(bars, values):
        percentage = (val / total) * 100
        ax.text(
            x=bar.get_x() + bar.get_width() * 0.5,
            y=val + max(1, highest_val * w_offset),
            s=f"{val}\n({percentage:.1f}%)", # round to 1 decimal values
            horizontalalignment="center",
            fontsize=10,
        )
    h_offset = 1.15
    ax.set_ylim(0, (highest_val*h_offset) if highest_val else 1)

    legend_handles = [
        plt.Rectangle((0, 0), 1, 1, color="#4a5568", label="Single tactic (<= 1)"),
        plt.Rectangle((0, 0), 1, 1, color="#dd6b20", label="Multi-tactic (> 1)"),
    ]
    ax.legend(handles=legend_handles, loc="upper right")
    fig.tight_layout()

    out = os.path.join(outPath, "multitacticsTechniques.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out

    # # Evenly spacing names on y axis
    # y_pos = np.arange(len(names))

    # WIDTH_INCHES = 10
    # MIN_HEIGHT_INCHES = 5.5
    # NAME_GAP_INCHES = 0.45

    # heightInches = max(MIN_HEIGHT_INCHES, len(names) * NAME_GAP_INCHES)
    # fig = plt.figure(figsize=(WIDTH_INCHES, heightInches))
    # ax = fig.add_subplot(111) #nrows=1, ncols=1, index=1
    # graphBars = ax.barh(y=y_pos, width=values, color="#2f855a", edgecolor="#1a365d", height=0.45)

    # # Set up the graph
    # ax.set_yticks(y_pos)
    # ax.set_yticklabels(names)
    # ax.invert_yaxis() # Invert the labels

    # ax.set_xlabel("Number of Active Techniques")
    # ax.set_title(
    #     "Active ATT&CK Techniques by Tactic\n" + 
    #     formatSubtitle(getCollectionMetadata()),
    #     fontsize=12,
    #     fontweight="bold",
    #     pad=10
    # )

    # # Draw verticle x-axis line, set them in background
    # ax.grid(axis="x", linestyle="-", alpha=0.5) # Draw faint (a=0.5) x-axis line
    # ax.set_axisbelow(True) #Draw order (hidden behind graph_bars)

    # # Align counts to their respective bar
    # highest_val = values.max()
    # for bar, val in zip(graphBars, values):
    #     ax.text(
    #         x=val + max(1, highest_val * 0.012), # Align to the right of the bar by some ammount,
    #         y=bar.get_y() + bar.get_height() * 0.5, # Align to center of bar
    #         s=str(val), # the count
    #         verticalalignment="center",
    #         fontsize=9
    #         )

    # # padding = 1.12
    # # ax.set_xlim(0, highest_val * padding)
    
    # fig.tight_layout() # Set bounding box so the letters not go out of image edge

    # # Output the graph png
    # out = os.path.join(outPath, "techniques_by_tactic.png")
    # fig.savefig(out, dpi=150)
    # plt.close(fig)
    # return out
