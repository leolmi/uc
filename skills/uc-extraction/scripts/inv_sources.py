"""Inventario delle fonti: ogni file del progetto con modulo, tipo e numero di righe.

Uso: python -I inv_sources.py <radice-originale> <cartella-inventari>
Produce: sources.json, sources.md
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inv_common import TEXT_EXTENSIONS, parse_args, read_text, list_files, write_json, write_text  # noqa: E402


def main():
    a = parse_args(__doc__)
    entries = []
    for rel in list_files(a.root):
        ext = os.path.splitext(rel)[1].lower() or "(none)"
        module = rel.split("/")[0] if "/" in rel else "."
        entry = {"file": rel, "module": module, "extension": ext}
        if ext in TEXT_EXTENSIONS:
            entry["lines"] = read_text(a.root, rel).count("\n") + 1
        else:
            entry["size"] = os.path.getsize(os.path.join(a.root, *rel.split("/")))
        entries.append(entry)
    write_json(os.path.join(a.output, "sources.json"), entries)

    per_module = {}
    for v in entries:
        key = (v["module"], v["extension"])
        file_count, lines = per_module.get(key, (0, 0))
        per_module[key] = (file_count + 1, lines + v.get("lines", 0))
    md_lines = ["# Inventario delle fonti", "",
                "| Modulo | Estensione | File | Righe |", "|---|---|--:|--:|"]
    for (module, ext), (n, r) in sorted(per_module.items()):
        md_lines.append("| %s | %s | %d | %s |" % (module, ext, n, r if r else "-"))
    md_lines += ["", "Totale file: %d; righe di testo: %d" % (
        len(entries), sum(v.get("lines", 0) for v in entries))]
    write_text(os.path.join(a.output, "sources.md"), md_lines)


if __name__ == "__main__":
    main()
