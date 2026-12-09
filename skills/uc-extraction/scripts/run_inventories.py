"""Esegue tutti gli inventari applicabili e scrive l'indice con l'impronta di ogni file prodotto.

Uso: python -I run_inventories.py <radice-originale> <cartella-inventari> [<additional-sources>]

<additional-sources>: cartella con fonti che non stanno nei sorgenti (contratti OpenAPI di un
servizio simulato, documentazione esportata…). Se manca, i contratti si cercano nella radice.

L'impronta (SHA-256) serve a verificare la ripetibilità: due esecuzioni sullo stesso codice
devono produrre impronte identiche.
"""

import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ["inv_sources.py", "inv_sql_ddl.py", "inv_java.py", "inv_angular.py"]


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    root, output = sys.argv[1], sys.argv[2]
    additional = sys.argv[3] if len(sys.argv) == 4 else root
    for s in SCRIPTS:
        subprocess.check_call([sys.executable, "-I", os.path.join(HERE, s), root, output])
    subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "inv_openapi.py"), additional, output])
    subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "inv_api_comparison.py"), output])
    lines = ["# Inventari", "", "Prodotti da `run_inventories.py` della skill uc-extraction.", "",
             "| File | SHA-256 |", "|---|---|"]
    for name in sorted(os.listdir(output)):
        if name == "index.md":
            continue
        with open(os.path.join(output, name), "rb") as f:
            lines.append("| %s | `%s` |" % (name, hashlib.sha256(f.read()).hexdigest()[:16]))
    with open(os.path.join(output, "index.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
