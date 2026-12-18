import csv
import os
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from header import DATA_FILE, OUT_FILE, is_active, objects
import tactic
import technique


DEFAULT_CSV_NAME = "techniques_report.csv"


def get_dataset_metadata() -> dict:
    """Extract dataset name, version, and modified date from STIX objects."""
    for obj in objects:
        if obj.get("type") == "x-mitre-collection" and is_active(obj):
            return {
                "name": obj.get("name", "Enterprise ATT&CK"),
                "version": obj.get("x_mitre_version", "unknown"),
                "modified": obj.get("modified", "unknown"),
            }

    return {
        "name": os.path.basename(DATA_FILE),
        "version": "unknown",
        "modified": "unknown",
    }


def format_metadata_subtitle(metadata: dict) -> str:
    """Format dataset version and modified date for plot subtitles."""
    return f"{metadata['name']} | v{metadata['version']} | Modified: {metadata['modified']}"


def build_tactic_lookup(tactics: list) -> dict:
    """Map tactic short_name values to their display names."""
    return {
        tac.short_name: tac.name
        for tac in tactics
        if getattr(tac, "short_name", None)
    }


def safe_list(value) -> list:
    """Ensure optional list fields are always returned as clean string lists."""
    if not value:
        return []
    return [str(item).strip() for item in value if item is not None and str(item).strip()]


def build_technique_rows(techniques: list, tactic_lookup: dict, metadata: dict) -> list[dict]:
    """Normalize Technique objects into flat dictionaries ready for CSV export."""
    rows = []
    for tech in techniques:
        tactic_short_names = safe_list(getattr(tech, "tactics", []))
        tactic_display_names = [
            tactic_lookup.get(short_name, short_name)
            for short_name in tactic_short_names
        ]
        platforms = safe_list(getattr(tech, "platforms", []))
        relationship = getattr(tech, "relationship", None)

        rows.append(
            {
                "external_id": getattr(tech, "external_id", "unknown") or "unknown",
                "stix_id": getattr(tech, "id", "unknown") or "unknown",
                "name": getattr(tech, "name", "unknown") or "unknown",
                "summary": (getattr(tech, "summary", "") or "").strip(),
                "tactics": "; ".join(tactic_short_names),
                "tactic_names": "; ".join(tactic_display_names),
                "tactic_count": len(tactic_short_names),
                "is_multi_tactic": len(tactic_short_names) > 1,
                "platforms": "; ".join(platforms),
                "platform_count": len(platforms),
                "relationship": relationship if relationship is not None else "none",
                "dataset_version": metadata["version"],
                "dataset_modified": metadata["modified"],
            }
        )

    rows.sort(key=lambda r: r["external_id"])
    return rows


def export_techniques_csv(output_path: str | None = None) -> tuple[str, dict]:
    """Write the normalized ATT&CK technique CSV report and return summary counts."""
    os.makedirs(OUT_FILE, exist_ok=True)
    if output_path is None:
        output_path = os.path.join(OUT_FILE, DEFAULT_CSV_NAME)

    metadata = get_dataset_metadata()
    tactics = tactic.getTactics()
    techniques = technique.getTechnique()
    tactic_lookup = build_tactic_lookup(tactics)
    rows = build_technique_rows(techniques, tactic_lookup, metadata)

    fieldnames = [
        "external_id",
        "stix_id",
        "name",
        "summary",
        "tactics",
        "tactic_names",
        "tactic_count",
        "is_multi_tactic",
        "platforms",
        "platform_count",
        "relationship",
        "dataset_version",
        "dataset_modified",
    ]

    with open(output_path, mode="w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    tactic_counts = Counter()
    platform_counts = Counter()
    tactic_cardinality = Counter()
    multi_tactic_count = 0

    for row in rows:
        tactic_cardinality[row["tactic_count"]] += 1
        if row["is_multi_tactic"]:
            multi_tactic_count += 1
        for tac_name in row["tactic_names"].split("; ") if row["tactic_names"] else []:
            tactic_counts[tac_name] += 1
        for platform in row["platforms"].split("; ") if row["platforms"] else []:
            platform_counts[platform] += 1

    stats = {
        "dataset": metadata,
        "total_tactics": len(tactics),
        "tactic_order": [tac.name for tac in tactics],
        "total_techniques": len(rows),
        "multi_tactic_techniques": multi_tactic_count,
        "tactic_counts": dict(tactic_counts),
        "platform_counts": dict(platform_counts),
        "tactic_cardinality": dict(sorted(tactic_cardinality.items())),
    }
    return output_path, stats


def plot_techniques_by_tactic(stats: dict, output_dir: str = OUT_FILE) -> str:
    """Plot active technique counts per tactic in ATT&CK matrix order."""
    ordered_tactics = stats["tactic_order"]
    counts_map = stats["tactic_counts"]
    labels = [name for name in ordered_tactics if name in counts_map]
    # Include any tactic names present in techniques but absent from matrix order.
    labels.extend(sorted(name for name in counts_map if name not in labels))
    values = np.array([counts_map[name] for name in labels], dtype=int)

    y_pos = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(10, max(5.5, len(labels) * 0.45)))
    bars = ax.barh(y_pos, values, color="#2b6cb0", edgecolor="#1a365d", height=0.68)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("Number of Active Techniques")
    ax.set_title(
        "Active ATT&CK Techniques by Tactic\n" + format_metadata_subtitle(stats["dataset"]),
        fontsize=12,
        fontweight="bold",
        pad=12,
    )
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    max_val = values.max() if len(values) else 0
    for bar, val in zip(bars, values):
        ax.text(
            val + max(1, max_val * 0.012),
            bar.get_y() + bar.get_height() / 2,
            str(val),
            va="center",
            ha="left",
            fontsize=9,
        )

    ax.set_xlim(0, max_val * 1.12 if max_val else 1)
    fig.tight_layout()

    output_path = os.path.join(output_dir, "techniques_by_tactic.png")
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def plot_techniques_by_platform(stats: dict, output_dir: str = OUT_FILE) -> str:
    """Plot active technique counts per platform sorted descending."""
    sorted_items = sorted(
        stats["platform_counts"].items(),
        key=lambda item: (-item[1], item[0]),
    )
    labels = [item[0] for item in sorted_items]
    values = np.array([item[1] for item in sorted_items], dtype=int)

    y_pos = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(10, max(5.0, len(labels) * 0.45)))
    bars = ax.barh(y_pos, values, color="#2f855a", edgecolor="#22543d", height=0.68)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("Number of Active Techniques")
    ax.set_title(
        "Active ATT&CK Techniques by Platform\n" + format_metadata_subtitle(stats["dataset"]),
        fontsize=12,
        fontweight="bold",
        pad=12,
    )
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    max_val = values.max() if len(values) else 0
    for bar, val in zip(bars, values):
        ax.text(
            val + max(1, max_val * 0.012),
            bar.get_y() + bar.get_height() / 2,
            str(val),
            va="center",
            ha="left",
            fontsize=9,
        )

    ax.set_xlim(0, max_val * 1.12 if max_val else 1)
    fig.tight_layout()

    output_path = os.path.join(output_dir, "techniques_by_platform.png")
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def plot_tactic_cardinality(stats: dict, output_dir: str = OUT_FILE) -> str:
    """Plot distribution of tactics per technique (highlighting multi-tactic techniques)."""
    cardinality = stats["tactic_cardinality"]
    counts_keys = sorted(cardinality.keys())
    labels = [
        f"{k} tactic" if k == 1 else f"{k} tactics"
        for k in counts_keys
    ]
    values = np.array([cardinality[k] for k in counts_keys], dtype=int)
    colors = ["#4a5568" if k <= 1 else "#dd6b20" for k in counts_keys]

    x_pos = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    bars = ax.bar(x_pos, values, color=colors, edgecolor="#1a202c", width=0.6)

    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Number of Active Techniques")
    ax.set_title(
        "Techniques by Number of Associated Tactics\n"
        + format_metadata_subtitle(stats["dataset"]),
        fontsize=12,
        fontweight="bold",
        pad=12,
    )
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    total = max(1, stats["total_techniques"])
    max_val = values.max() if len(values) else 0
    for bar, val in zip(bars, values):
        pct = (val / total) * 100
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + max(1, max_val * 0.015),
            f"{val}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax.set_ylim(0, max_val * 1.18 if max_val else 1)

    legend_handles = [
        plt.Rectangle((0, 0), 1, 1, color="#4a5568", label="Single tactic (<= 1)"),
        plt.Rectangle((0, 0), 1, 1, color="#dd6b20", label="Multi-tactic (> 1)"),
    ]
    ax.legend(handles=legend_handles, loc="upper right")
    fig.tight_layout()

    output_path = os.path.join(output_dir, "techniques_tactic_cardinality.png")
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def generate_plots(stats: dict, output_dir: str = OUT_FILE) -> list[str]:
    """Generate all three ATT&CK summary plots using NumPy and Matplotlib."""
    os.makedirs(output_dir, exist_ok=True)
    return [
        plot_techniques_by_tactic(stats, output_dir),
        plot_techniques_by_platform(stats, output_dir),
        plot_tactic_cardinality(stats, output_dir),
    ]


def main() -> None:
    csv_path, stats = export_techniques_csv()
    plot_paths = generate_plots(stats)
    meta = stats["dataset"]
    print(f"Dataset: {meta['name']} (v{meta['version']}, modified: {meta['modified']})")
    print(f"Tactics: {stats['total_tactics']}")
    print(f"Active techniques exported: {stats['total_techniques']}")
    print(f"Multi-tactic techniques: {stats['multi_tactic_techniques']}")
    print(f"CSV report saved to: {csv_path}")
    for path in plot_paths:
        print(f"Plot saved to: {path}")


if __name__ == "__main__":
    main()