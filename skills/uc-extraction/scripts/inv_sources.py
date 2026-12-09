"""Inventario delle fonti: ogni file del progetto con modulo, tipo e numero di righe.

Uso: python -I inv_sources.py <radice-originale> <cartella-inventari>
Produce: sources.json, sources.md
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inv_common import ESTENSIONI_TESTO, argomenti, leggi, percorsi, scrivi_json, scrivi_testo  # noqa: E402


def main():
    a = argomenti(__doc__)
    voci = []
    for rel in percorsi(a.radice):
        est = os.path.splitext(rel)[1].lower() or "(nessuna)"
        modulo = rel.split("/")[0] if "/" in rel else "."
        voce = {"file": rel, "modulo": modulo, "estensione": est}
        if est in ESTENSIONI_TESTO:
            voce["righe"] = leggi(a.radice, rel).count("\n") + 1
        else:
            voce["dimensione"] = os.path.getsize(os.path.join(a.radice, *rel.split("/")))
        voci.append(voce)
    scrivi_json(os.path.join(a.uscita, "sources.json"), voci)

    per_modulo = {}
    for v in voci:
        chiave = (v["modulo"], v["estensione"])
        file_, righe = per_modulo.get(chiave, (0, 0))
        per_modulo[chiave] = (file_ + 1, righe + v.get("righe", 0))
    righe_md = ["# Inventario delle fonti", "",
                "| Modulo | Estensione | File | Righe |", "|---|---|--:|--:|"]
    for (modulo, est), (n, r) in sorted(per_modulo.items()):
        righe_md.append("| %s | %s | %d | %s |" % (modulo, est, n, r if r else "-"))
    righe_md += ["", "Totale file: %d; righe di testo: %d" % (
        len(voci), sum(v.get("righe", 0) for v in voci))]
    scrivi_testo(os.path.join(a.uscita, "sources.md"), righe_md)


if __name__ == "__main__":
    main()
