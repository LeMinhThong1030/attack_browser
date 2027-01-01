from backend.attackData import exportTechniquesJson, exportTacticsJson
from backend.header import ROOT_DIR, objects
import os
import json

exportTechniquesJson()
exportTacticsJson()

with open(os.path.join(ROOT_DIR, "data", "techniques.json"), mode="r", encoding="utf-8") as f:
    techniques = json.load(f).get("techniques", [])

with open(os.path.join(ROOT_DIR, "data", "tactics.json"), mode="r", encoding="utf-8") as f:
    tactics = json.load(f).get("tactics", [])

def searchTechniques(keyword, platform, tactic):
    found_keyword, found_platform, found_tactic = False, False, False
    found_any = False
    for tech in techniques:
        found_keyword = (not keyword) or ((keyword.lower() in tech["name"].lower()) and (len(keyword.lower()) > 3))
        found_platform = (not platform) or (platform.lower() in [p.lower() for p in tech["platforms"]]) and len(platform) > 3
        found_tactic = (not tactic) or (tactic.lower() in [t.lower() for t in tech["tactics"]]) and len(tactic) > 3
        if found_keyword and found_platform and found_tactic:
            found_any = True
            print(f"\nName: {tech["name"]}\n"
                    f"ID: {tech["external_id"]}\n"
                    f"Platforms: {tech["platforms"]}\n"
                    f"Tactics: {tech["tactics"]}\n")    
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
                if id in tech["external_id"].lower() and len(id) > 3:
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
                report.exportTechniquesCSV()
            elif graph == "2":
                report.plotTechniquesByTactic()
            elif graph == "3":
                report.plotTechniquesByPlatform()
            elif graph == "4":
                report.plotMultitacticsTechniques()
            else:
                print("Please enter 1, 2, 3, or 4")

        elif choice == "0":
            break
        else:
            print("Please type 1, 2, 3 or 0.")
    
    
if __name__ == "__main__":
    main()
