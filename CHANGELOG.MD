26/12/17 
#1
    Add demo.py
        Add class Data
        Add class Technique
        Add is_active function to track revoked and deprecated objects
        Add getTactics to fetch tactics by id as key and name as value
#2
    Add attackData.py
        Add getTactics(), sortByRefs()
    Add technique.py
        Add getTechnique(), getRelationship()
    Change demo.py -> main.py
    Add screenshot of the topc as req.png

    *All attributes are accessible through their dictionary key.

23/12/18
#1
    Change attackData.py -> tactic.py
        add class Tactic to track each tactic objects instead of using a list of dictionary
        tactics list is now sorted by refs by default upon calling getTactics()
    Change getTechnique() so that it is now return a list of technique objects rather than a list of dictionary
    Add report.py for generating report
#2
    Add a header file named header.
    Add a matrix.py and move getMatrix() into.
