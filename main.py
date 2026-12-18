import tactic
import technique

def main():
    # tactics = tactic.getTactics()
    techniques = technique.getTechnique()
    for tech in techniques:
        print(f"{tech.external_id}: {tech.tactics}")
if __name__ == "__main__":
    main()
