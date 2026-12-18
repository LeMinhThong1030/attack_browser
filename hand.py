import json
import os
import sys
import time
from codecs import utf_8_decode
from collections import Counter
from dataclasses import dataclass, field
from json.decoder import JSONDecodeError
from operator import is_
from plistlib import InvalidFileException
from re import L
from unittest import result
from unittest.loader import defaultTestLoader

import matplotlib.pyplot as plt

t0 = time.perf_counter()

# file(dict)->objects(list)->obj(dict)->type="attack-pattern"-> external_references(list of dict), here lies attack_id
# REQUIREMENTS:
# 1. Load the json data , freezed, ignore deprecated / recoked objects
# 2. Extract techniques with: attack id, name, description summary, platforms, and tactics relationship
# 3. Build searchable indexes by technique id, name keyword, platform and tactic
# 4. resolve relationships using objects ids
# 5. Generate counts by tactc/platform and identify techniques with multiple tactics
# 6. Gracefully handle missing optional fields
# 7. Display dataset **version/date information** in every generated report
#
# The top-level id aka stix id (attack-pattern--...), users never see it.
# but its the one to connect techniques to its subtechniques (source_ref)
# in relationship, also used to see which technique is revoked by which
DEPRECATED = "x_mitre_deprecated"
PLATFORM = "x_mitre_platforms"
DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "data.json"
)
# Make the directory out
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT_DIR, exist_ok=True)

with open(DATA_FILE, encoding="utf-8") as file:
    # handle error
    try:
        data = json.load(file)
    except FileNotFoundError as e:
        sys.exit(f"error: data file not found: {DATA_FILE}")
    except json.JSONDecodeError as e:
        sys.exit(f"error: {DATA_FILE} is not valid")

objs = data["objects"]

# print(type(data))
# print(data.keys())


class Technique:
    def __init__(
        self, stix_id, attack_id, name, platforms, tactics, summary, parent_id=None
    ):
        self.stix_id = stix_id
        self.attack_id = attack_id
        self.name = name
        self.platforms: list[str] = platforms
        self.tactics: list[str] = tactics
        self.summary = summary
        self.parent_id = parent_id

    def has_multiple_tactics(self):
        return len(self.tactics) > 1

    def is_subtechnique(self):

        return self.parent_id is not None


@dataclass
class AttackData:
    techniques: dict[str, Technique] = field(default_factory=dict)
    by_stix_id: dict[str, Technique] = field(default_factory=dict)

    def look_up(self, stix_id: str):
        return self.by_stix_id.get(stix_id, None)


def listof(objs):
    history = []
    for obj in objs:
        if obj.get("name"):
            print(obj.get("name"))


def get_des(intothis: str):
    for obj in objs:
        if obj.get("name") and obj["name"] == intothis:
            return obj.get("description", "no description found")


def is_active(in_obj):
    return (
        in_obj.get("x_mitre_deprecated") == False
        and in_obj.get("revoked", False) == False
    )


# test the two classes
kb = AttackData()
# t = Technique(
#     "attack-pattern--c0a6e9ec-9ef1-46b6-8a71-cc73863e8985",
#     "T1700",
#     "AI-Enabled Exfiltration",
#     ["Windows", "SaaS"],
#     ["exfiltration"],
#     "Adversaries may utilize [Direct Prompt Injection](https://attack.mitre.org/techniques/T1699), [Indirect Prompt Injection](https://attack.mitre.org/techniques/T1698) or other methods to instruct enterprise AI agents to exfiltrate data.(Citation: Prompt-Injection Exfil)(Citation: Anthropic Report Sep 2026) When enterprise systems incorporate the use of AI assistants or other AI agents, adversaries may abuse these systems to weaponize sanctioned tools available to the agent.(Citation: Google Security State of Prompt Injections) \n\nAs an AI agent processes queries or ingests data, an injected prompt can cause the agent to use its tool connections in unauthorized or unintended ways. When AI agents are induced to exfiltrate data, other exfiltration techniques likely apply as well to transfer the information out of the network, such as [Exfiltration to Code Repository](https://attack.mitre.org/techniques/T1567/001) or [Exfiltration Over Web Service](https://attack.mitre.org/techniques/T1567).(Citation: Google Cloud AI Risk Sep 2026)(Citation: Barracuda Prompt Injection Phishing Emails)",
#     "attack-pattern--y",
# )
# print(kb.look_up("attack-pattern-doesnotexist"))
# print(t.is_subtechnique())
#
attackls: list[dict[str, str | bool | list[dict[str, str]]]] = []


def get_parent_id(stixid: str):
    for obj in objs:
        if (
            obj.get("type") == "relationship"
            and obj.get("source_ref") == stixid
            and obj.get("relationship_type") == "subtechnique-of"
        ):
            return obj.get("target_ref", "")


# stix_id, attack_id, name, platforms, tactics, summary, parent_id=None
for item in [obj for obj in objs if obj.get("type") == "attack-pattern"]:
    if item["x_mitre_deprecated"] == False and item.get("revoked", False) == False:
        stix_id = item.get("id", "")
        attack_id = None
        for source in item.get("external_references", []):
            if source["source_name"] == "mitre-attack":
                attack_id = source["external_id"]
        thename = item["name"]
        platforms = item["x_mitre_platforms"]
        tactics = [o["phase_name"] for o in item["kill_chain_phases"]]
        description = item["description"]
        parent_id = get_parent_id(stix_id)
        attack_single = Technique(
            stix_id, attack_id, thename, platforms, tactics, description, parent_id
        )
# Time performance
# print(time.perf_counter() - t0, "seconds")


# type list/objs keys
typesl = [obj.get("type") for obj in objs]
# print(list(set(typesl)))

# ['marking-definition', 'intrusion-set', 'attack-pattern',
# 'relationship', 'identity', 'course-of-action', 'tool',
# 'x-mitre-tactic', 'x-mitre-detection-strategy',
# 'x-mitre-data-component', 'malware', 'campaign',
# 'x-mitre-analytic', 'x-mitre-data-source', 'x-mitre-matrix',
# 'x-mitre-collection']

# attack-pattern keys AKA techniques
for obj in objs:
    if obj.get("type") == "attack-pattern":
        # print(obj.keys())
        # sys.exit()
        pass
# relationship keys
for obj in objs:
    if obj.get("type") == "relationship":
        # print(obj.keys())
        # sys.exit()
        pass
# x-mitre-tactic keys
for obj in objs:
    if obj.get("type") == "x-mitre-tactic":
        # print(obj.keys())
        # sys.exit()
        pass
# all tactics
tacticls: list = []
for obj in objs:
    if obj.get("type") == "x-mitre-tactic" and is_active(obj):
        tacticls.append(obj["name"])
# print(sorted(list(set((tacticls)))))
tacticsused = []
for obj in objs:
    if obj.get("type") == "attack-pattern" and is_active(obj):
        for o in obj.get("kill_chain_phases"):
            tacticsused.append(o["phase_name"])
# print(sorted(list(set(tacticsused))))
shortnametoname = {}
for i in range(len(sorted(list(set(tacticsused))))):
    shortnametoname[sorted(list(set(tacticsused)))[i]] = sorted(list(set(tacticls)))[i]
# print(shortnametoname)

# TECHNIQUES BY TACTICS CHART
tactic_counts = Counter(tacticsused)
# Change labels from shortname to Name
tactic_counts = {shortnametoname[key]: value for key, value in tactic_counts.items()}

fig, ax = plt.subplots(
    figsize=(max(8, len(tactic_counts.keys()) * 0.6), 5),
    layout="constrained",
)
ax.bar(list(tactic_counts.keys()), list(tactic_counts.values()))
ax.tick_params(axis="x", labelrotation=45)
ax.set_ylabel("Techniques")

pngpath = os.path.join(OUT_DIR, "techniques_per_tactic.png")
fig.savefig(pngpath, dpi=150)

# TACTICS BY TECHNIQUE CHART
techniquecounts = []
for obj in objs:
    if obj.get("type") == "attack-pattern" and is_active(obj):
        techniquecounts.append(len(obj["kill_chain_phases"]))
techniquecountsdict = Counter(techniquecounts)
print(sorted(techniquecountsdict.keys()))

fig2, ax2 = plt.subplots(
    figsize=(max(8, len(techniquecountsdict.keys())* 0.6), 5),
    layout="constrained",
)

labels= [f"{number} tactic(s)" for number in sorted(techniquecountsdict.keys())]
ax2.bar(labels, list(techniquecountsdict.values()))
ax2.tick_params(axis="x", labelrotation=45)
ax2.set_ylabel("Tactic Counts")

png2path = os.path.join(OUT_DIR, "tactics_per_technique.png")
fig2.savefig(png2path, dpi=150)

# Counting the keys, which are alwasy present which are not
# techs = [o for o in objs if o.get("type") == "attack-pattern"] <- filter two layers
# keys = Counter(k for o in techs for k in o.keys())
# for k, n in keys.most_common():
#     print(f"{k:40} {n}/{len(techs)}")


# while True:
#     print("Choose options: \n")
#     print("1. Search \n2. Exit")
#     usr_ans = int(input())
#     match usr_ans:
#         case 1:
#             user_input = input("Enter attack name: ")
#             print(is_deprecated(user_input))
#         case 2:
#             sys.exit()
#         case _:
#             print("please choose 1 or 2")
