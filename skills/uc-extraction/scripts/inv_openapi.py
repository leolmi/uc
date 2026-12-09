"""Inventario di contratti OpenAPI/Swagger in JSON e delle risposte di esempio.

Uso: python -I inv_openapi.py <radice> <cartella-inventari>
Produce: contracts.json, contracts.md

Cerca sotto <radice> i file JSON con chiave "openapi" o "swagger" alla radice.
Se accanto a un contratto c'è una cartella `responses/`, ogni file `<percorso>.json` (con "_" al
posto di "/", es. `person_list.json` per `/person/list`) è una risposta di esempio della GET
corrispondente: se ne inventaria la forma (campi e tipi), non i valori.
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inv_common import argomenti, leggi, percorsi, scrivi_json, scrivi_testo  # noqa: E402

VERBI = ("get", "post", "put", "delete", "patch", "head", "options")


def forma(x):
    """Forma di un valore JSON: tipi al posto dei valori, unione dei campi degli elementi di una lista."""
    if isinstance(x, dict):
        return {k: forma(v) for k, v in x.items()}
    if isinstance(x, list):
        unione = {}
        tipi = []
        for e in x:
            f = forma(e)
            if isinstance(f, dict):
                for k, v in f.items():
                    if k not in unione or unione[k] == "null":
                        unione[k] = v
            elif f not in tipi:
                tipi.append(f)
        return {"elenco di": unione if unione else (tipi[0] if len(tipi) == 1 else tipi), "elementi": len(x)}
    if x is None:
        return "null"
    if isinstance(x, bool):
        return "booleano"
    if isinstance(x, (int, float)):
        return "numero"
    if isinstance(x, str):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x):
            return "testo-data"
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T[\d:.]+(Z|[+-]\d{2}:?\d{2})?", x):
            return "testo-momento"
        return "testo"
    return type(x).__name__


def main():
    a = argomenti(__doc__)
    contratti = []
    for rel in percorsi(a.radice, {".json"}):
        if "/responses/" in "/" + rel:
            continue
        try:
            dati = json.loads(leggi(a.radice, rel))
        except ValueError:
            continue
        if not isinstance(dati, dict) or not ("openapi" in dati or "swagger" in dati):
            continue
        cartella = os.path.dirname(rel)
        operazioni = []
        for percorso, metodi in (dati.get("paths") or {}).items():
            for verbo in VERBI:
                op = (metodi or {}).get(verbo)
                if op is None:
                    continue
                o = {"verbo": verbo.upper(), "percorso": percorso,
                     "sintesi": (op.get("summary") or "").strip("# ").strip(),
                     "parametri": [p.get("name") + " (" + p.get("in", "") + ")"
                                   for p in op.get("parameters", []) if isinstance(p, dict) and p.get("name")],
                     "responses": {c: (r or {}).get("description", "") for c, r in (op.get("responses") or {}).items()}}
                if verbo == "get":
                    esempio = os.path.join(cartella, "responses", percorso.strip("/").replace("/", "_") + ".json")
                    if os.path.isfile(os.path.join(a.radice, esempio)):
                        o["esempio"] = esempio.replace(os.sep, "/")
                        o["forma"] = forma(json.loads(leggi(a.radice, esempio)))
                operazioni.append(o)
        contratti.append({"file": rel, "titolo": (dati.get("info") or {}).get("title", ""),
                          "server": [s.get("url", "") for s in dati.get("servers", []) if isinstance(s, dict)],
                          "operazioni": operazioni})
    scrivi_json(os.path.join(a.uscita, "contracts.json"), contratti)

    md = ["# Contratti di servizio (OpenAPI)", ""]
    for c in contratti:
        md += ["## %s — `%s`" % (c["titolo"], c["file"]), "", "Server: " + ", ".join(c["server"]), "",
               "| Verbo | Percorso | Parametri | Risposte | Esempio |", "|---|---|---|---|---|"]
        for o in c["operazioni"]:
            md.append("| %s | `%s` | %s | %s | %s |" % (
                o["verbo"], o["percorso"], ", ".join(o["parametri"]),
                "; ".join("%s %s" % (k, v) for k, v in o["responses"].items()),
                "sì" if "esempio" in o else ""))
        md.append("")
        for o in c["operazioni"]:
            if "forma" in o:
                md += ["### %s %s" % (o["verbo"], o["percorso"]), "", "```json",
                       json.dumps(o["forma"], ensure_ascii=False, indent=1), "```", ""]
    scrivi_testo(os.path.join(a.uscita, "contracts.md"), md)


if __name__ == "__main__":
    main()
