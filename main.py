import tactic
import technique
from settings import *

def main():
    tactics = tactic.getTactics()
    for tac in tactics:
        print(f"{tac.external_id}: {tac.name}")

    techniques = technique.getTechnique()
    for tech in techniques:
        print(f"{tech.external_id}: {tech.tactics}")
if __name__ == "__main__":
    main()
