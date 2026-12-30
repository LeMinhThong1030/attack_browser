**Documentation for the MITRE ATT&CK Browser**
A joint effort by Le Minh Thong, Huynh Huu Triet and Phan Dao Quang Minh

# 1.1 Abstract

The MITRE ATT&CK Browser is an offline on-terminal browser for the MITRE Att&CK Enterprise dataset. It reads STIX 2.1 JSON with Python's JSON module, using NumPy and MathPlotLib for the plots.

It is capable of:
[x]  Loading a fixed Enterprise MITRE ATT&CK JSON collection and ignore revoked/deprecated objects when clearly marked
[x] Etract techniques with an ATT&CK ID, name, description summary, platforms and tactic relationships
[x] Build searchable indexes by technique ID, name, keyword, platform and tactic
[x] Resolve relationships using object IDs rather than relying on file order
[x] Generate counts by tactic/platform and identify techniques associated with multiple tactics
[x] Gracefully handle missing optional fields
[x] Display dataset version/date information in every generated report

# 1.2 Setup

The dataset used in [mitre-attack/attack-stix-data](https://github.com/mitre-attack/attack-stix-data/blob/master/enterprise-attack/enterprise-attack-20.1.json) is imported 