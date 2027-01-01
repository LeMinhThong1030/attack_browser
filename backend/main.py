from backend.attackData import exportTechniquesJson, exportTacticsJson, getDisplayName
from backend.header import ROOT_DIR, objects
import math
import os
import json

exportTechniquesJson()
exportTacticsJson()

with open(os.path.join(ROOT_DIR, "data", "techniques.json"), mode="r", encoding="utf-8") as f:
    techniques = json.load(f).get("techniques", [])

with open(os.path.join(ROOT_DIR, "data", "tactics.json"), mode="r", encoding="utf-8") as f:
    tactics = json.load(f).get("tactics", [])

def minQueryLength():
    # Set the minimum length of each field to infinity.
    minIdLength = math.inf
    minKeywordLength = math.inf
    minPlatformLength = math.inf
    minTacticLength = math.inf

    for technique in techniques:
        # If min larger than the length of the field, update min to the length of the field.
        if minIdLength > len(technique["external_id"]):
            minIdLength = len(technique["external_id"])
        if minKeywordLength > len(technique["name"]):
            minKeywordLength = len(technique["name"])
        for platform in technique["platforms"]:
            if minPlatformLength > len(platform):
                minPlatformLength = len(platform)
        for tactic in technique["tactics"]:
            if minTacticLength > len(tactic):
                minTacticLength = len(tactic)

    return (minIdLength, minKeywordLength, minPlatformLength, minTacticLength)

minIdLength, minKeywordLength, minPlatformLength, minTacticLength = minQueryLength()
def searchTechniques(keyword, platform, tactic):
    found_keyword, found_platform, found_tactic = False, False, False
    found_any = False
    for tech in techniques:
        found_keyword = (not keyword) or ((keyword.lower() in tech["name"].lower()) and (len(keyword.lower()) >= minKeywordLength))
        found_platform = (not platform) or (platform.lower() in [p.lower() for p in tech["platforms"]]) and len(platform) >= minPlatformLength
        found_tactic = (not tactic) or (tactic.lower() in [getDisplayName(t).lower() for t in tech["tactics"]]) and len(tactic) >= minTacticLength
        if found_keyword and found_platform and found_tactic:
            found_any = True
            print(f"\nName: {tech["name"]}\n"
                    f"ID: {tech["external_id"]}\n"
                    f"Platforms: {tech["platforms"]}\n"
                    f"Tactics: {[getDisplayName(t) for t in tech["tactics"]]}\n")    
        found_keyword = False
        found_platform = False
        found_tactic = False

    if not found_any:
        print("\nNot found.")
        return False
            
def main():
    import backend.report as report
    metadata = report.getCollectionMetadata(objects)
    while True:
        print(f"\n{metadata["name"]} v{metadata["version"]} (modified: {metadata["modified"]})")
        print("1) Show technique by ID")
        print("2) Search (keyword / platform / tactic)")
        print("3) Generate report (CSV, counts, plots)")
        print("0) Quit")
        choice = input("> ").strip()

        if choice == "1":
            id = input("Enter the ID: ").strip().lower()

            found = False
            for tech in techniques:
                if id in tech["external_id"].lower() and len(id) >= minIdLength:
                    found = True
                    print(f"ID: {tech["external_id"]}\nName: {tech["name"]}\nDescription: {tech["summary"]}\n")
            if not found:
                print("\nNot found.")

        elif choice == "2":
            #Prompt for search keys
            print("Press enter to leave a blank.")
            keyword = input("Keyword: ").lower().strip() or ""
            platform = input("Platform: ").strip() or ""
            tactic = input("Tactic: ").strip() or ""
        
            # If no fields are entered, exit.
            if not searchTechniques(keyword, platform, tactic):
                continue
                    
        elif choice == "3":
            print(
                "1. CSV\n"
                "2. Technique by Tactics\n"
                "3. Technique by Platforms\n" 
                "4. Multi-tactics Techniques\n")
            graph = (input("> ").strip())

            if graph == "1":
                print(f"File saved to {report.exportTechniquesCSV()}")
            elif graph == "2":
                print(f"Plot saved to {report.plotTechniquesByTactic()}")
            elif graph == "3":
                print(f"Plot saved to {report.plotTechniquesByPlatform()}")
            elif graph == "4":
                print(f"Plot saved to {report.plotMultitacticsTechniques()}")
            else:
                print("Please enter 1, 2, 3, or 4")

        elif choice == "0":
            break
        else:
            print("Please type 1, 2, 3 or 0.")
    
    
if __name__ == "__main__":
    main()
