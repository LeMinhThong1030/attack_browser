import tactic
import technique
import report

def main():
    # Enter command-line browser here
    # tech = technique.getTechnique()
    # for t in tech:
    #     print(f"{t.external_id}: {t.name}")
    report.exportTechniquesCSV()

if __name__ == "__main__":
    main()
