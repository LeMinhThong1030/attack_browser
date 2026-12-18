import tactic
import technique
import report

def main():
    # Enter command-line browser here
    report.exportTechniquesCSV()
    report.plotTechniquesByTactic()
    report.plotTechniquesByPlatform()
    report.plotMultitacticsTechniques()

if __name__ == "__main__":
    main()
