## MITRE ATT&CK Technique Browser
An offline on-terminal browser for the MITRE ATT&CK Enterprise dataset. It reads STIX 2.1 Json with Python's json module, also use NumPy and Mathplotlib for the plots.

This is a first year CSE project for Introduction to Programming class, lectured by Dr. Tam. 

### Members:
- Le Minh Thong
- Huynh Huu Triet 
- Phan Dao Quang Minh
## Full Prompt:
**18. MITRE ATT&CK Technique Browser from STIX JSON**

**Project description:** Build an offline browser for the MITRE ATT&CK Enterprise dataset. Students must understand a nested real-world JSON schema and convert it into simple searchable Python structures without implementing STIX libraries.

**Dataset / source:** Use one fixed Enterprise ATT&CK STIX 2.1 JSON release from the official MITRE attack-stix-data repository. Freeze the version rather than always downloading latest.

**Official source:** MITRE ATT&CK STIX Data | Release index

**Required setup:** Python 3.11+, standard json module, NumPy/Matplotlib for summaries. No `stix2` package is required unless the instructor explicitly allows it.

**Programming scope:** JSON I/O, nested dictionaries/lists, functions, indexing, OOP, sorting/filtering and summary visualization.

## **Minimum functional requirements**

- Load a fixed Enterprise ATT&CK JSON collection and ignore revoked/deprecated objects when clearly marked.
- Extract techniques with ATT&CK ID, name, description summary, platforms and tactic relationships.
- Build searchable indexes by technique ID, name keyword, platform and tactic.
- Resolve relationships using object IDs rather than relying on file order.
- Generate counts by tactic/platform and identify techniques associated with multiple tactics.
- Gracefully handle missing optional fields.
- Display dataset version/date information in every generated report.

## **Required outputs and validation**

- Offline command-line browser or report generator, normalized technique CSV and at least three plots.
- A data-model note explaining the object/relationship fields used.
- Manual cross-check of at least 20 techniques against the official ATT&CK website or JSON.

**Scope / safety boundary:** This is knowledge-base parsing only; no offensive implementation or exploit code is required.

**Suggested team split:** Dataset/version setup; JSON parser; relationship/index logic; validation/reporting.

## Team Split:
**Input requirements**: the frozen dataset, loading the JSON, ignoring revoked/deprecated objects, handling missing fields, and the version shown in every output.

**Processing requirements**: extracting the technique fields, the indexes (ID, keyword, platform, tactic), resolving relationships by object ID, and the counts and multi-tactic detection.

**Output requirements**: the CLI browser, the CSV, the three plots, the data-model note and the 20-technique cross-check, ending on a slide that ticks off each requirement.

## Technical Split:
- Data Ingestion and Preprocessing — Input
- Data Modelling and Search Engine — Processing
- User Interface, Reporting and Validation — Output 
