import sys
import json

G   = "\033[0;32m"
RED = "\033[0;31m"
DIM = "\033[2m"
R   = "\033[0m"
SEP = DIM + "─" * 60 + R

data = json.load(sys.stdin)
err  = str(data.get("detail", ""))

print(SEP)

if err == "BASE_VIDE":
    print(RED + "Aucun document ingéré. Lance d'abord : make ingest" + R)
elif err:
    print(RED + "Erreur : " + err + R)
else:
    print(G + data["answer"] + R)
    print(SEP)
    print(DIM + f"  {data['chunks_used']} extraits analysés" + R)

print(SEP)
print()
