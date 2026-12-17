import attackData
import technique

def searchByID(id: str) -> dict:
    pass
def main():
    tech = technique.getTechnique()
    # for t in tech:
    #     print(t)

    for t in attackData.tactics:
        print(t)
if __name__ == "__main__":
    main()
