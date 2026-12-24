"""Controlla che ogni voce degli inventari abbia una riga in coverage.md.

Uso: python -I coverage_check.py <cartella-extraction> [--all] [--md]

Legge `<cartella-extraction>/inventories/*.json` e `<cartella-extraction>/coverage.md`.
Una voce è coperta quando una riga `| Inventario | Voce | Esito | ... |` la nomina:
- Inventario è `<file>` (per esempio `angular`) oppure `<file>.<gruppo>` (`angular.api_paths`);
- Voce è il nome della voce, fra apici inversi o no, oppure un modello con `*`
  (`TT27_*`, oppure `*` per tutto il gruppo: serve a classificare in blocco, con il motivo);
- una voce con il punto è coperta anche da una riga più specifica (`DATASOURCE` da
  `DATASOURCE.info.kind`).
Esiti ammessi: ricondotta, accidentale, rinviata, da esaminare.

Stampa, per inventario e gruppo, quante voci sono ricondotte, accidentali, rinviate, da
esaminare e senza riga, poi le voci senza riga (le prime 20 per gruppo; tutte con --all).
Esce con 1 se resta una voce senza riga o da esaminare, altrimenti con 0.

Non sono inventari di voci, e non si controllano: `sources` (l'elenco dei file) e i file
derivati senza `.json` (`index.md`, `api-comparison.md`).
"""

import fnmatch
import json
import os
import sys

SKIPPED = {"sources"}
OUTCOMES = ("ricondotta", "accidentale", "rinviata", "da esaminare")
SHOWN = 20


def name_of(item):
    """The stable name of one inventory item."""
    if not isinstance(item, dict):
        return str(item)
    verb = item.get("verb") or item.get("http_method")
    if "path" in item:
        return ("%s %s" % (verb, item["path"])) if verb else (item["path"] or "/")
    for field in ("name", "class", "table", "file", "origin"):
        if item.get(field):
            return str(item[field])
    return json.dumps(item, sort_keys=True, ensure_ascii=False)


def is_leaf_map(value):
    return isinstance(value, dict) and all(not isinstance(v, (dict, list)) for v in value.values())


def groups_of(data):
    """Yields (group, names) for one inventory, whatever its shape."""
    if isinstance(data, list):
        # A list of documents, each with lists inside (contracts: file -> operations).
        if data and all(isinstance(d, dict) for d in data) and any(
                isinstance(v, list) for d in data for v in d.values()):
            merged = {}
            for d in data:
                for k, v in d.items():
                    if isinstance(v, list) and v and isinstance(v[0], dict):
                        merged.setdefault(k, []).extend(v)
            for k, v in merged.items():
                yield k, [name_of(i) for i in v]
        else:
            yield "", [name_of(i) for i in data]
        return
    values = list(data.values())
    # Named declarations: name -> {origin, value} (configurations).
    if values and all(isinstance(v, dict) and "origin" in v for v in values):
        yield "", list(data.keys())
        return
    # Texts: file -> language -> key -> text (messages): the keys, over all languages.
    if values and all(isinstance(v, dict) and v and all(is_leaf_map(x) for x in v.values()) for v in values):
        keys = []
        for v in values:
            for language in v.values():
                keys.extend(language.keys())
        yield "", keys
        return
    for group, value in data.items():
        if isinstance(value, list):
            yield group, [name_of(i) for i in value]
        elif isinstance(value, dict):
            yield group, list(value.keys())


def read_rows(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as f:
        for line in f:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 3 or cells[0].lower() in ("inventario", "") or set(cells[0]) <= set("-: "):
                continue
            rows.append((cells[0].strip("`").lower(), cells[1].strip("`"), cells[2].lower()))
    return rows


def outcome_of(inventory, group, name, rows):
    """The outcome of the most specific row that names this item, or None."""
    labels = {inventory, "%s.%s" % (inventory, group)} if group else {inventory}
    best = None
    for label, pattern, outcome in rows:
        if label not in labels:
            continue
        if pattern == name or pattern.startswith(name + "."):
            return outcome
        if fnmatch.fnmatchcase(name, pattern) and (best is None or len(pattern) > len(best[0])):
            best = (pattern, outcome)
    return best[1] if best else None


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    folder = args[0]
    inventories = os.path.join(folder, "inventories")
    rows = read_rows(os.path.join(folder, "coverage.md"))
    table, missing, unknown = [], [], sorted({o for _, _, o in rows if o not in OUTCOMES})
    for file in sorted(os.listdir(inventories)):
        stem, ext = os.path.splitext(file)
        if ext != ".json" or stem in SKIPPED:
            continue
        with open(os.path.join(inventories, file), encoding="utf-8") as f:
            data = json.load(f)
        for group, names in groups_of(data):
            names = sorted(set(names))
            counts = dict.fromkeys(OUTCOMES + ("senza riga",), 0)
            for name in names:
                outcome = outcome_of(stem, group, name, rows)
                if outcome not in OUTCOMES:
                    outcome = "senza riga"
                    missing.append(("%s.%s" % (stem, group) if group else stem, name))
                counts[outcome] += 1
            table.append(("%s.%s" % (stem, group) if group else stem, len(names), counts))
    head = ("Inventario", "Voci") + tuple(o.capitalize() for o in OUTCOMES) + ("Senza riga",)
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for label, total, counts in table:
        print("| %s | %d | %s |" % (label, total, " | ".join(str(counts[o]) for o in OUTCOMES + ("senza riga",))))
    pending = sum(c["da esaminare"] for _, _, c in table)
    print("\nVoci: %d; senza riga: %d; da esaminare: %d" % (sum(t for _, t, _ in table), len(missing), pending))
    if unknown:
        print("Esiti non ammessi in coverage.md: " + ", ".join(unknown))
    shown = {}
    for label, name in missing:
        shown.setdefault(label, []).append(name)
    for label, names in shown.items():
        print("\nSenza riga in %s:" % label)
        limit = len(names) if "--all" in argv else SHOWN
        for name in names[:limit]:
            print("- `%s`" % name)
        if len(names) > limit:
            print("- … altre %d (--all per vederle)" % (len(names) - limit))
    sys.exit(1 if missing or pending or unknown else 0)


if __name__ == "__main__":
    main(sys.argv)
