"""Confronto tra le API usate dal frontend e quelle esposte da backend e contratti.

Uso: python -I inv_api_comparison.py <cartella-inventari>
Legge: angular.json, java.json, contracts.json (quelli presenti). Produce: api-comparison.md

Percorsi usati: quelli di `api_paths` dell'inventario Angular (metadati e argomenti delle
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
from inv_common import write_text  # noqa: E402


def normalize(p):
    return re.sub(r"\{[^}]*\}", "{}", p.strip().strip("/"))


def load_json(folder, name):
    p = os.path.join(folder, name)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = sys.argv[1]
    used = {}
    ang = load_json(folder, "angular.json")
    if ang:
        for x in ang.get("api_paths", []):
            used.setdefault(normalize(x["path"]), set()).add(x["key"])
    exposed = {}
    java = load_json(folder, "java.json")
    if java:
        for e in java.get("endpoints", []):
            exposed.setdefault(normalize(e["path"]), {}).setdefault("sorgenti", set()).add(e.get("http_method", ""))
    contracts = load_json(folder, "contracts.json") or []
    for c in contracts:
        for o in c["operations"]:
            exposed.setdefault(normalize(o["path"]), {}).setdefault("contratto:" + c["title"], set()).add(o["verb"])
    sources = sorted({f for v in exposed.values() for f in v})

    lines = ["# Confronto delle API", "",
             "Usati dal frontend: %d. Esposti: %d. Fonti: %s." % (len(used), len(exposed), ", ".join(sources)), "",
             "| Percorso | Usato dal frontend | " + " | ".join(sources) + " |",
             "|---|---|" + "---|" * len(sources)]
    unexposed = 0
    for p in sorted(set(used) | set(exposed)):
        e = exposed.get(p, {})
        if p in used and not e:
            unexposed += 1
        lines.append("| `%s` | %s | %s |" % (
            p, ", ".join(sorted(used[p])) if p in used else "",
            " | ".join(" ".join(sorted(e[f])) if f in e else "" for f in sources)))
    lines += ["", "Usati dal frontend e non esposti da nessuna fonte: **%d**." % unexposed]
    write_text(os.path.join(folder, "api-comparison.md"), lines)


if __name__ == "__main__":
    main()
