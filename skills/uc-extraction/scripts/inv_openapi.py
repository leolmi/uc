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
from inv_common import parse_args, read_text, list_files, write_json, write_text  # noqa: E402

VERBS = ("get", "post", "put", "delete", "patch", "head", "options")


def shape_of(x):
    """Forma di un valore JSON: tipi al posto dei valori, unione dei campi degli elementi di una lista."""
    if isinstance(x, dict):
        return {k: shape_of(v) for k, v in x.items()}
    if isinstance(x, list):
        union = {}
        types = []
        for e in x:
            f = shape_of(e)
            if isinstance(f, dict):
                for k, v in f.items():
                    if k not in union or union[k] == "null":
                        union[k] = v
            elif f not in types:
                types.append(f)
        return {"list_of": union if union else (types[0] if len(types) == 1 else types), "count": len(x)}
    if x is None:
        return "null"
    if isinstance(x, bool):
        return "boolean"
    if isinstance(x, (int, float)):
        return "number"
    if isinstance(x, str):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x):
            return "date"
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T[\d:.]+(Z|[+-]\d{2}:?\d{2})?", x):
            return "datetime"
        return "string"
    return type(x).__name__


def main():
    a = parse_args(__doc__)
    contracts = []
    for rel in list_files(a.root, {".json"}):
        if "/responses/" in "/" + rel:
            continue
        try:
            data = json.loads(read_text(a.root, rel))
        except ValueError:
            continue
        if not isinstance(data, dict) or not ("openapi" in data or "swagger" in data):
            continue
        folder = os.path.dirname(rel)
        operations = []
        for path, methods in (data.get("paths") or {}).items():
            for verb in VERBS:
                op = (methods or {}).get(verb)
                if op is None:
                    continue
                o = {"verb": verb.upper(), "path": path,
                     "summary": (op.get("summary") or "").strip("# ").strip(),
                     "parameters": [p.get("name") + " (" + p.get("in", "") + ")"
                                    for p in op.get("parameters", []) if isinstance(p, dict) and p.get("name")],
                     "responses": {c: (r or {}).get("description", "") for c, r in (op.get("responses") or {}).items()}}
                if verb == "get":
                    example = os.path.join(folder, "responses", path.strip("/").replace("/", "_") + ".json")
                    if os.path.isfile(os.path.join(a.root, example)):
                        o["example"] = example.replace(os.sep, "/")
                        o["shape"] = shape_of(json.loads(read_text(a.root, example)))
                operations.append(o)
        contracts.append({"file": rel, "title": (data.get("info") or {}).get("title", ""),
                          "servers": [s.get("url", "") for s in data.get("servers", []) if isinstance(s, dict)],
                          "operations": operations})
    write_json(os.path.join(a.output, "contracts.json"), contracts)

    md = ["# Contratti di servizio (OpenAPI)", ""]
    for c in contracts:
        md += ["## %s — `%s`" % (c["title"], c["file"]), "", "Server: " + ", ".join(c["servers"]), "",
               "| Verbo | Percorso | Parametri | Risposte | Esempio |", "|---|---|---|---|---|"]
        for o in c["operations"]:
            md.append("| %s | `%s` | %s | %s | %s |" % (
                o["verb"], o["path"], ", ".join(o["parameters"]),
                "; ".join("%s %s" % (k, v) for k, v in o["responses"].items()),
                "sì" if "example" in o else ""))
        md.append("")
        for o in c["operations"]:
            if "shape" in o:
                md += ["### %s %s" % (o["verb"], o["path"]), "", "```json",
                       json.dumps(o["shape"], ensure_ascii=False, indent=1), "```", ""]
    write_text(os.path.join(a.output, "contracts.md"), md)


if __name__ == "__main__":
    main()
