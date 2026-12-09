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

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = ["inv_sources.py", "inv_sql_ddl.py", "inv_java.py", "inv_angular.py"]


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    radice, uscita = sys.argv[1], sys.argv[2]
    aggiuntive = sys.argv[3] if len(sys.argv) == 4 else radice
    for s in SCRIPT:
        subprocess.check_call([sys.executable, "-I", os.path.join(QUI, s), radice, uscita])
    subprocess.check_call([sys.executable, "-I", os.path.join(QUI, "inv_openapi.py"), aggiuntive, uscita])
    subprocess.check_call([sys.executable, "-I", os.path.join(QUI, "inv_api_comparison.py"), uscita])
    righe = ["# Inventari", "", "Prodotti da `run_inventories.py` della skill uc-extraction.", "",
             "| File | SHA-256 |", "|---|---|"]
    for nome in sorted(os.listdir(uscita)):
        if nome == "index.md":
            continue
        with open(os.path.join(uscita, nome), "rb") as f:
            righe.append("| %s | `%s` |" % (nome, hashlib.sha256(f.read()).hexdigest()[:16]))
    with open(os.path.join(uscita, "index.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(righe) + "\n")


if __name__ == "__main__":
    main()
