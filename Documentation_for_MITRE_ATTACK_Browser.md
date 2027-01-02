`For best viewing experience, please open this in https://dillinger.io!`

# <center>**Documentation for the MITRE ATT&CK Browser Project**</center>

Course: Intro To Programming (Class D14, 2026 Intake, LCFY)
Instructor: Dr. Tam
Group members: Le Minh Thong, Huynh Huu Triet, Phan Dao Quang Minh

# Table of contents
```
    1. Introduction
    2. Objective and scope
        2.1 Objective
        2.2 Scope
        2.3 Expected products
    3. Requirements
    4. Project structure
    5. Browser architecture
        5.1 Processing workflow
        5.2 Module relationships
    6. Data processing
        6.1 Source
        6.2 Active Object Filtering
        6.3 Tactics dataclass
        6.4 Techniques dataclass
        6.5 Relationship & resolution
    7. Functional features
        7.1 Command line menu
        7.2 Options & functions
    8. Installation & execution
        8.1 Prerequisites
        8.2 Dependency installation & how to run
        8.3 Output location
    9. Generated outputs
        9.1 CSV report structure
        9.2 Chart interpretation
    10. Test cases and validation
```

# 1 Introduction

The MITRE ATT&CK Browser is an offline on-terminal browser for the MITRE Att&CK Enterprise dataset. It reads STIX 2.1 JSON with Python's JSON module, using NumPy and MathPlotLib for the plots.

It is capable of:
[x]  Loading a fixed Enterprise MITRE ATT&CK JSON collection and ignore revoked/deprecated objects when clearly marked
[x] Etract techniques with an ATT&CK ID, name, description summary, platforms and tactic relationships
[x] Build searchable indexes by technique ID, name, keyword, platform and tactic
[x] Resolve relationships using object IDs rather than relying on file order
[x] Generate counts by tactic/platform and identify techniques associated with multiple tactics
[x] Gracefully handle missing optional fields
[x] Display dataset version/date information in every generated report

# 2 Objective and scope

## 2.1 Objectives

- Load a fixed local copy of the MITRE ATT&CK Enterprise dataset without requiring a network cnnection.
- Exclude STIX objects marked as revoked or deprecated.
- Extract technique identifiers, names, descriptions, tactics, platforms, relationship types, ad metadata.
- Provide command-line lookup and filtering by tchnique ID, keyword, platform, and tactic.
- Summarize active techniques by tactic and patform, and by the number of associated tactics.
- Export normalized technique data to CSV and save plots as PNG images.
- Include the dataset name, version, and modification date in the interactive header and chart subtitles.

## 2.2 Scope

The application is designed for the Enterprise ATT&CK dataset bundled in the project. It operates on the frozen local JSON file rather than downloading updates automatically. The current interface is terminal-based. The project does not include a graphical interface, database, web service, automated udate mechanism, or a complete STIX library iplementation.

## 2.3 Expected products

- An offline command-line technique browser.
- A normalized CSV file containing extracted technique information.
- Three visual reports: techniques by tactic, techniques by platform, and techniques by number of tactics.
- A data-model explanation and validation evidence for the selected dataset release.

# 3 Requirements

|Component|Purpose|
|-|-|
|Python 3.12 or later|Runs the application|
|json (built-in library)|Required for reading and writing the MITRE ATT&CK dataset|
|dataclass|Defines structured Tactic and Technique records.|
|csv (built-library)| Required for reading and writing Comma-Seperated Values (CSV) files, used in generating reports|
|os (built-in library)| Creates paths and outputs directories|
|Matplotlib (third-part library)| Creates graphical visualizations (charts) for data|
|NumPy|Stores numeric counts and chart positions|
|math (built-in library)| Required for execution of mathematical operations and retrieval of constants|

The supplied requirements.txt pins the external dependencies:
```
matplotlib == 3.11.2
numpy == 2.5.5
```
**The project uses Python's built-in JSON handling and does not require the third-party stix2 package!**

# 4. Project structure

```python
attack_browser-main/
├── README.md
├── CHANGELOG.MD
├── requirements.txt
├── backend/
│   ├── __init__.py
│   ├── attackData.py
│   ├── main.py
│   └── report.py
└── data/
    ├── enterprise-attack-20.1.json
    └── techniques.json   (generated)
    └── tactics.json      (generated)
```

|File & Directory|Role|
|-|-|
|backend/__init__.py|Defines project paths, loads the source STIX JSON into objects, and provides the active-object filter|
|backend/attackData.py|Defines Tactic and Technique dataclasses; extracts and sorts records; exports normalized JSON.|
|backend/main.py|Entry point; refreshes normalized JSON files and runs the interactive terminal menu and searches.|
|backend/report.py|Loads normalized data and creates the CSV export and three PNG charts.|data/enterprise-attack-20.1.json	Bundled source dataset for Enterprise ATT&CK release 20.1|
|data/techniques.json|Generated normalized technique data used by the browser and reporting module|
|data/tactics.json|Generated normalized tactic data used for tactic names and ordering|
|requirements.txt|Lists the external Python package versions|
|README.md & changelog.md|Describe the original project brief and development history|

# 5 Browser architecture

The program is separated into data loading, extraction, user interaction, and reporting responsibilities. The source dataset is loaded when the backend package is imported. The main program then exports fresh normalized technique and tactic JSON files before opening the menu. The reporting module reads those normalized files and uses them to create output files when requested.

## 5.1 Processing workflow

|Step|Description|
|-|-|
|1|Load data/enterprise-attack-20.1.json and retrieve its objects array|
|2|Check each candidate object with isActive(), which excludes objects whose revoked or deprecated field is true.|
|3|Extract tactic objects and order them according to tactic references in the active ATT&CK matrix|
|4|Extract active attack-pattern objects as Technique dataclass instances|
|5|Build a relationship index from active STIX relationship objects, keyed by source and target object IDs|
|6|Sort extracted techniques by their external ATT&CK identifier and export normalized JSON|
|7|Display the command-line menu and accept lookup, search, or report-generation requests|
|8|Write requested CSV and PNG outputs into the out directory|

## 5.2 Module relationships

```python
backend/__init__.py
    └── loads STIX objects and provides isActive()

backend/attackData.py
    ├── imports objects and isActive()
    ├── extracts Tactic and Technique records
    └── exports tactics.json and techniques.json

backend/main.py
    ├── refreshes normalized JSON exports
    ├── reads techniques.json
    └── provides the interactive command-line menu

backend/report.py
    ├── reads normalized JSON files
    ├── exports techniquesReport.csv
    └── creates three chart images
```
# 6 Data processing

## 6.1 Source

The bundled file enterprise-attack-20.1.json contains a STIX 2.1 collection. The top-level JSON object includes an objects array containing different STIX object types. The project primarily uses x-mitre-collection, x-mitre-matrix, x-mitre-tactic, attack-pattern, and relationship objects

## 6.2 Active Object Filtering

The `isActive(obj)` function returns true when an object is not marked revoked and not marked deprecated. Missing flags are treated as false by the implementation. This filter is applied when extracting tactics, matrix references, techniques, relationships, and collection metadata.

```python
def isActive(obj):
    return not obj.get('revoked', False) and not obj.get('deprecated', False)
```

## 6.3 Tactics dataclass

|Field|Description|
|-|-|
|id|STIX object ID for the tactic.|
|external-id|ATT&CK external identifier taken from external_references.|
|name|Human-readable tactic name.|
|shortname|ATT&CK tactic short name, used in kill-chain phase references.|

### Related functions

|Name|Description|
|-|-|
|`getTactics()`|Extracts active x-mitre-tactic objects|
|`sortByRefs()`|Uses the active matrix's tactic_refs sequence to arrange tactics in matrix order|
|`exportTacticsJson()`|serializes the dataclass records to data/tactics.json.|

## 6.4 Techniques dataclass

|Field|Description|
|-|-|
|id|STIX object ID for the technique|
|external_id|ATT&CK identifier, such as a technique or sub-technique ID|
|name|Technique name|
|summary|Description text after citation markers are removed and whitespace is normalized|
|tactics|List of kill-chain phase names associated with the technique|
|platforms|Platforms listed in x_mitre_platforms; defaults to an empty list if absent|
|relationship|Sorted list of relationship_type values found for the technique's STIX object ID|
|modified|Last-modified timestamp stored on the source object|
|version|ATT&CK object version stored on the source object|

### Related functions

|Name|Description|
|-|-|
|`getTechniques()`|Selects active attack-pattern objects, extracts the fields above, and sorts the result by external_id|
|`make_summary()`|Removes text segments beginning with '(Citation:' through the next closing parenthesis, then collapses repeated whitespace|
|`exportTechniquesJson()`|Writes the records to data/techniques.json|

## 6.5 Relationship & resolution

`buildRelationshipIndex()` scans active STIX relationship objects. For each relationship, it reads `relationship_type` and associates that type with both `source_ref` and target_ref when those fields are present. This creates a dictionary keyed by STIX object ID, so technique records can retrieve relationship types without assuming that related objects appear next to each other in the JSON file.
Tactic association in this implementation is extracted separately from each attack-pattern object's `kill_chain_phases` list. The relationship field is therefore a list of STIX relationship type labels; it is not the same thing as the technique's tactic list

# 7. Functional features

## 7.1 Command line menu

```python
<collection name> v<version> (modified: <timestamp>)
1) Show technique by ID
2) Search (keyword / platform / tactic)
3) Generate report (CSV, counts, plots)
0) Quit
```
Example of what the command prompt looks like. The menu repeats until the user selects option 0.

## 7.2 Options & functions 
|Options|Name|Description|
|-|-|-|
|Option 1|Look up technique by ID|Prompts for an identifier and checks whether the entered text occurs in a technique's external_id. Matching records display the ATT&CK ID, name, and extracted description summary. If no record matches, the program displays 'Not found.' Because the check is substring-based, the user can enter either a complete ID or a partial identifier|
|Option 2|Search by Keyword, Platform, and Tactic|Prompts for three optional filters. Leaving a field blank disables that filter. A keyword is matched case-insensitively against the technique name. Platform and tactic values are checked against their respective lists. When multiple filters are supplied, a record must satisfy all entered filters (AND logic). Matching records show the name, ID, platforms, and tactics. The implementation performs a sequential scan of the normalized technique list for each search. It does not currently build separate precomputed dictionaries or indexes for each search field|
|Option 3|Report Generation|Presents four report choices: a CSV export and three chart types. The chart functions use Matplotlib with the non-interactive Agg backend, so chart images can be generated without opening a graphical window.|

### Report generation outputs

|Menu choice|Output & Path|Description|
|-|-|-|
|CSV|out/techniquesReport.csv|A normalized row for each extracted technique|
|Technique by Tactics|out/techniqueByTactics.png|Horizontal bar chart counting technique associations per tactic|
|Technique by Platforms|out/techniqueByPlatforms.png|Horizontal bar chart counting technique associations per platform|
|Multi-tactics Techniques|out/multitacticsTechniques.png|Bar chart grouping techniques by the number of tactics associated with each technique, including percentages.|

# 8. Installation and execution

## 8.1 Prerequisites

- Install Python 3.12 or a compatible later version.
- Extract the project archive to a local directory.
- Open a terminal in the project root directory (the directory containing the backend and data folders).
- Ensure the bundled data/enterprise-attack-20.1.json file is present.

## 8.2 Dependency installation & how to run

```python
python -m pip install -r requirements.txt
python -m backend.main
```
Run the command from the project root so that the backend package and relative project paths resolve correctly. On startup, the program regenerates data/techniques.json and data/tactics.json from the bundled source dataset before displaying the menu.

## 8.3 Output Location

Generated reports are written to the `out` directory in the project root. The directory is created automatically when a report is exported. Running a report again writes to the same output filename.

## 9. Generated outputs

## 9.1 CSV report structure

|Column|Description|
|-|-|
|external_id|ATT&CK identifier|
|name|Technique name|
|summary|Cleaned description summary.
|tactics|Tactic names joined by comma and space|
|platforms|Platform names joined by semicolons|
|dataset_version|Technique object's x_mitre_version value|
|dataset_modified|Technique object's modified timestamp.|

Note: The reports sorts rows by `external_id` and writes to them to the header row

## 9.2 Chart interpretation

- Techniques by Tactic: each bar represents the number of technique records associated with a tactic. A technique associated with multiple tactics contributes to each relevant tactic count.

- Techniques by Platform: each bar represents the number of technique records listing that platform. A technique listing multiple platforms contributes to multiple platform counts.

-	Techniques by Number of Tactics: each bar represents the number of techniques associated with a given number of tactics. The chart also labels each group with its percentage of the extracted technique total.
The chart titles include collection metadata (name, dataset version, and collection modified date) so the release context is visible when the images are shared separately.

# 10. Test cases and validation

|Number|Test|Procedure|Expected result|
|-|-|-|-|
|1|Startup|Run python -m backend.main from the project root|Normalized JSON files are generated and the menu appears|
|2|Known ID lookup|Enter a verified ATT&CK ID from release 20.1|The matching technique's ID, name, and summary are displayed|
|3|Unknown ID lookup|Enter an identifier not present in the dataset|The program displays 'Not found.'|
|4|Keyword search|Search using a distinctive part of a known technique name|Matching technique names are displayed|
|5|Platform filter|Enter a platform used by a known technique|Only records containing that platform are displayed|
|6|Tactic filter|Enter a tactic phase name used by a known technique|Only records containing that tactic are displayed|
|7|Combined filters|Supply keyword, platform, and tactic together|Only records matching all supplied filters are displayed|
|8|CSV export|Choose report option 1|out/techniquesReport.csv is created with the documented columns|
|9|Chart generation|Choose each of report options 2-4|The three PNG files are created and contain chart titles and counts|
|10|Inactive records|Inspect extraction against revoked/deprecated source objects|Objects marked revoked or deprecated are excluded|
|11|Manual cross-check|Compare at least 20 extracted techniques against the official ATT&CK website or source release|IDs, names, tactics, platforms, and descriptions are checked and discrepancies are recorded|






