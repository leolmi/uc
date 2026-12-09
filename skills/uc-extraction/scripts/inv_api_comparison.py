"""Confronto tra le API usate dal frontend e quelle esposte da backend e contratti.

Uso: python -I inv_api_comparison.py <cartella-inventari>
Legge: angular.json, java.json, contracts.json (quelli presenti). Produce: api-comparison.md

Percorsi usati: quelli di `percorsi_api` dell'inventario Angular (metadati e argomenti delle
funzioni che costruiscono indirizzi).
I percorsi si confrontano normalizzati: senza "/" iniziale e finale, con ogni parametro
`{nome}` ridotto a `{}`. Una riga senza nessuna fonte che esponga il percorso indica sorgenti
mancanti (vedi SKILL.md, passo 3).
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inv_common import scrivi_testo  # noqa: E402


def norma(p):
    return re.sub(r"\{[^}]*\}", "{}", p.strip().strip("/"))


def carica(cartella, nome):
    p = os.path.join(cartella, nome)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cartella = sys.argv[1]
    usati = {}
    ang = carica(cartella, "angular.json")
    if ang:
        for x in ang.get("percorsi_api", []):
            usati.setdefault(norma(x["percorso"]), set()).add(x["chiave"])
    esposti = {}
    java = carica(cartella, "java.json")
    if java:
        for e in java.get("endpoint", []):
            esposti.setdefault(norma(e["percorso"]), {}).setdefault("sorgenti", set()).add(e.get("metodo_http", ""))
    contratti = carica(cartella, "contracts.json") or []
    for c in contratti:
        for o in c["operazioni"]:
            esposti.setdefault(norma(o["percorso"]), {}).setdefault("contratto:" + c["titolo"], set()).add(o["verbo"])
    fonti = sorted({f for v in esposti.values() for f in v})

    righe = ["# Confronto delle API", "",
             "Usati dal frontend: %d. Esposti: %d. Fonti: %s." % (len(usati), len(esposti), ", ".join(fonti)), "",
             "| Percorso | Usato dal frontend | " + " | ".join(fonti) + " |",
             "|---|---|" + "---|" * len(fonti)]
    senza = 0
    for p in sorted(set(usati) | set(esposti)):
        e = esposti.get(p, {})
        if p in usati and not e:
            senza += 1
        righe.append("| `%s` | %s | %s |" % (
            p, ", ".join(sorted(usati[p])) if p in usati else "",
            " | ".join(" ".join(sorted(e[f])) if f in e else "" for f in fonti)))
    righe += ["", "Usati dal frontend e non esposti da nessuna fonte: **%d**." % senza]
    scrivi_testo(os.path.join(cartella, "api-comparison.md"), righe)


if __name__ == "__main__":
    main()
