"""Inventario dello schema dati da script SQL (DDL e DML), con attenzione al dialetto Oracle.

Uso: python -I inv_sql_ddl.py <radice-originale> <cartella-inventari>
Produce: schema.json, schema.md

Riconosce: CREATE TABLE (colonne, tipi, NOT NULL, DEFAULT, CHECK ... IN, PRIMARY KEY, UNIQUE),
ALTER TABLE ... ADD CONSTRAINT (FOREIGN KEY, UNIQUE, CHECK), CREATE SEQUENCE, CREATE VIEW,
CREATE TRIGGER / PROCEDURE / FUNCTION / PACKAGE (solo nome e posizione), COMMENT ON TABLE/COLUMN,
INSERT INTO (conteggio per tabella).
Ciò che non riconosce finisce in "unrecognized": va esaminato a mano.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inv_common import parse_args, read_text, list_files, write_json, write_text  # noqa: E402


def split_statements(text):
    """Divide il testo SQL in istruzioni terminate da ';' (o da '/' su riga propria per PL/SQL).
    Restituisce (riga_iniziale, testo_istruzione) senza commenti."""
    cleaned = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "'":
            j = i + 1
            while j < n:
                if text[j] == "'" and j + 1 < n and text[j + 1] == "'":
                    j += 2
                    continue
                if text[j] == "'":
                    break
                j += 1
            cleaned.append(text[i:j + 1])
            i = j + 1
        elif text.startswith("--", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            cleaned.append(" " * (j - i))
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            cleaned.append(re.sub(r"[^\n]", " ", text[i:j]))
            i = j
        else:
            cleaned.append(c)
            i += 1
    cleaned = "".join(cleaned)

    result = []
    start = 0
    i = 0
    plsql = False
    while i < len(cleaned):
        c = cleaned[i]
        if c == "'":
            j = i + 1
            while j < len(cleaned):
                if cleaned[j] == "'" and j + 1 < len(cleaned) and cleaned[j + 1] == "'":
                    j += 2
                    continue
                if cleaned[j] == "'":
                    break
                j += 1
            i = j + 1
            continue
        if not plsql and re.match(r"\s*CREATE\s+(OR\s+REPLACE\s+)?(TRIGGER|PROCEDURE|FUNCTION|PACKAGE)",
                                  cleaned[start:i + 1], re.I) and cleaned[start:i + 1].strip():
            plsql = True
        if plsql:
            m = re.compile(r"\n\s*/\s*(\n|$)").match(cleaned, i)
            if m:
                result.append((start, cleaned[start:i]))
                start = m.end()
                i = m.end()
                plsql = False
                continue
        elif c == ";":
            result.append((start, cleaned[start:i]))
            start = i + 1
        i += 1
    if cleaned[start:].strip():
        result.append((start, cleaned[start:]))

    final = []
    for pos, stmt in result:
        spaces = len(stmt) - len(stmt.lstrip())
        if stmt.strip():
            final.append((cleaned.count("\n", 0, pos + spaces) + 1, stmt.strip()))
    return final


def split_commas(text):
    parts, depth, current, i = [], 0, [], 0
    while i < len(text):
        c = text[i]
        if c == "'":
            j = text.find("'", i + 1)
            while j >= 0 and j + 1 < len(text) and text[j + 1] == "'":
                j = text.find("'", j + 2)
            j = len(text) - 1 if j < 0 else j
            current.append(text[i:j + 1])
            i = j + 1
            continue
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        if c == "," and depth == 0:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(c)
        i += 1
    if "".join(current).strip():
        parts.append("".join(current).strip())
    return parts


def norm_name(s):
    return s.strip().strip('"').upper()


def name_list(s):
    return [norm_name(x) for x in s.split(",") if x.strip()]


def in_values(s):
    return re.findall(r"'((?:[^']|'')*)'", s)


def parse_column(definition):
    m = re.match(r'("?[\w$#]+"?)\s+(.*)$', definition, re.S)
    if not m:
        return None
    rest = m.group(2)
    kind = re.match(r"[\w ]+?(\([^)]*\))?(?=\s|$)", rest)
    column = {
        "name": norm_name(m.group(1)),
        "type": re.sub(r"\s+", " ", kind.group(0)).strip().lower() if kind else "",
        "required": bool(re.search(r"\bNOT\s+NULL\b", rest, re.I)),
    }
    d = re.search(r"\bDEFAULT\s+('(?:[^']|'')*'|[\w.()]+)", rest, re.I)
    if d:
        column["default"] = d.group(1)
    c = re.search(r"\bCHECK\s*\(", rest, re.I)
    if c:
        check_text = rest[c.end() - 1:]
        column["check"] = re.sub(r"\s+", " ", check_text[:_closing_index(check_text) + 1])
        if re.search(r"\bIN\s*\(", check_text, re.I):
            column["allowed_values"] = in_values(check_text)
    if re.search(r"\bPRIMARY\s+KEY\b", rest, re.I):
        column["primary_key"] = True
    if re.search(r"\bUNIQUE\b", rest, re.I):
        column["unique"] = True
    r = re.search(r"\bREFERENCES\s+([\w$#.\"]+)\s*\(([^)]*)\)", rest, re.I)
    if r:
        column["reference"] = {"table": norm_name(r.group(1)), "columns": name_list(r.group(2))}
    return column


def _closing_index(text):
    depth = 0
    for i, c in enumerate(text):
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
    return len(text) - 1


def main():
    a = parse_args(__doc__)
    tables, views, sequences, programs, inserts, constraints, unrecognized = {}, {}, [], [], {}, [], []
    table_comments, column_comments = {}, {}
    modifications = []
    indexes = []

    for rel in list_files(a.root, {".sql", ".ddl", ".pls", ".pkb", ".pks"}):
        for line, s in split_statements(read_text(a.root, rel)):
            where = "%s:%d" % (rel, line)
            m = re.match(r"CREATE\s+(?:GLOBAL\s+TEMPORARY\s+)?TABLE\s+([\w$#.\"]+)\s*\(", s, re.I)
            if m:
                body = s[m.end() - 1:]
                body = body[1:_closing_index(body)]
                t = {"name": norm_name(m.group(1)), "origin": where, "columns": [], "constraints": []}
                for part in split_commas(body):
                    vc = re.match(r"(?:CONSTRAINT\s+([\w$#\"]+)\s+)?(PRIMARY\s+KEY|UNIQUE|FOREIGN\s+KEY|CHECK)\s*(.*)$",
                                  part, re.I | re.S)
                    if vc:
                        kind = re.sub(r"\s+", " ", vc.group(2).upper())
                        v = {"type": kind, "text": re.sub(r"\s+", " ", vc.group(3))}
                        if vc.group(1):
                            v["name"] = norm_name(vc.group(1))
                        cols = re.match(r"\(([^)]*)\)", vc.group(3))
                        if cols and kind != "CHECK":
                            v["columns"] = name_list(cols.group(1))
                        t["constraints"].append(v)
                    else:
                        col = parse_column(part)
                        if col:
                            t["columns"].append(col)
                tables[t["name"]] = t
                continue
            m = re.match(r"ALTER\s+TABLE\s+([\w$#.\"]+)\s+ADD\s+(?:CONSTRAINT\s+([\w$#\"]+)\s+)?"
                         r"(FOREIGN\s+KEY|UNIQUE|CHECK|PRIMARY\s+KEY)\s*\(([^)]*)\)(.*)$", s, re.I | re.S)
            if m:
                v = {"table": norm_name(m.group(1)), "type": re.sub(r"\s+", " ", m.group(3).upper()),
                     "origin": where}
                if m.group(2):
                    v["name"] = norm_name(m.group(2))
                if v["type"] == "CHECK":
                    v["text"] = re.sub(r"\s+", " ", m.group(4))
                else:
                    v["columns"] = name_list(m.group(4))
                r = re.search(r"REFERENCES\s+([\w$#.\"]+)\s*\(([^)]*)\)", m.group(5), re.I)
                if r:
                    v["reference"] = {"table": norm_name(r.group(1)), "columns": name_list(r.group(2))}
                constraints.append(v)
                continue
            m = re.match(r"ALTER\s+TABLE\s+([\w$#.\"]+)\s+MODIFY\s*\(\s*([\w$#\"]+)\s+(NOT\s+NULL|NULL)", s, re.I)
            if m:
                modifications.append((norm_name(m.group(1)), norm_name(m.group(2)), "NOT" in m.group(3).upper(), where))
                continue
            m = re.match(r"CREATE\s+(UNIQUE\s+)?INDEX\s+([\w$#.\"]+)\s+ON\s+([\w$#.\"]+)\s*\(([^)]*)\)", s, re.I)
            if m:
                indexes.append({"name": norm_name(m.group(2)), "table": norm_name(m.group(3)),
                                "columns": name_list(m.group(4)), "unique": bool(m.group(1)), "origin": where})
                continue
            m = re.match(r"CREATE\s+SEQUENCE\s+([\w$#.\"]+)", s, re.I)
            if m:
                sequences.append({"name": norm_name(m.group(1)), "origin": where})
                continue
            m = re.match(r"CREATE\s+(?:OR\s+REPLACE\s+)?(?:FORCE\s+)?VIEW\s+([\w$#.\"]+)\s+AS\s+(.*)$", s, re.I | re.S)
            if m:
                sel = re.match(r"SELECT\s+(.*?)\s+FROM\s+(.*)$", m.group(2), re.I | re.S)
                v = {"name": norm_name(m.group(1)), "origin": where, "lines": s.count("\n") + 1}
                if sel:
                    v["columns"] = [re.sub(r"\s+", " ", c) for c in split_commas(sel.group(1))]
                    v["from"] = re.sub(r"\s+", " ", sel.group(2))[:2000]
                views[v["name"]] = v
                continue
            m = re.match(r"CREATE\s+(?:OR\s+REPLACE\s+)?(TRIGGER|PROCEDURE|FUNCTION|PACKAGE\s+BODY|PACKAGE)\s+([\w$#.\"]+)",
                         s, re.I)
            if m:
                programs.append({"type": re.sub(r"\s+", " ", m.group(1).upper()), "name": norm_name(m.group(2)),
                                 "origin": where, "lines": s.count("\n") + 1})
                continue
            m = re.match(r"COMMENT\s+ON\s+(TABLE|COLUMN)\s+([\w$#.\"]+)\s+IS\s+'(.*)'\s*$", s, re.I | re.S)
            if m:
                text = m.group(3).replace("''", "'").strip()
                if m.group(1).upper() == "TABLE":
                    table_comments[norm_name(m.group(2))] = text
                else:
                    column_comments[norm_name(m.group(2))] = text
                continue
            m = re.match(r"INSERT\s+INTO\s+([\w$#.\"]+)", s, re.I)
            if m:
                t = norm_name(m.group(1))
                inserts.setdefault(t, {"table": t, "rows": 0, "origins": []})
                inserts[t]["rows"] += 1
                if rel not in inserts[t]["origins"]:
                    inserts[t]["origins"].append(rel)
                continue
            unrecognized.append({"origin": where, "start": re.sub(r"\s+", " ", s)[:160]})

    for tab, col, required, where in modifications:
        found = False
        for c in tables.get(tab, {}).get("columns", []):
            if c["name"] == col:
                c["required"] = required
                found = True
        if not found:
            unrecognized.append({"origin": where, "start": "MODIFY su colonna sconosciuta %s.%s" % (tab, col)})

    for t in tables.values():
        if t["name"] in table_comments:
            t["comment"] = table_comments[t["name"]]
        for c in t["columns"]:
            key = "%s.%s" % (t["name"], c["name"])
            if key in column_comments:
                c["comment"] = column_comments[key]

    schema = {
        "tables": [tables[k] for k in sorted(tables)],
        "views": [views[k] for k in sorted(views)],
        "sequences": sorted(sequences, key=lambda x: x["name"]),
        "programs": sorted(programs, key=lambda x: (x["type"], x["name"])),
        "constraints": sorted(constraints, key=lambda x: (x["table"], x["type"], x.get("name", ""), x["origin"])),
        "indexes": sorted(indexes, key=lambda x: (x["table"], x["name"])),
        "inserts": [inserts[k] for k in sorted(inserts)],
        "unrecognized": unrecognized,
    }
    write_json(os.path.join(a.output, "schema.json"), schema)

    md = ["# Inventario dello schema dati", ""]
    for t in schema["tables"]:
        md += ["## Tabella %s" % t["name"], "", "Origine: `%s`" % t["origin"], ""]
        if t.get("comment"):
            md += ["> " + t["comment"].replace("\n", " "), ""]
        md += ["| Colonna | Tipo | Obbl. | Valori ammessi | Commento |", "|---|---|---|---|---|"]
        for c in t["columns"]:
            md.append("| %s%s | %s | %s | %s | %s |" % (
                c["name"], " (PK)" if c.get("primary_key") else "", c["type"],
                "sì" if c["required"] else "", ", ".join(c.get("allowed_values", [])),
                c.get("comment", "").replace("\n", " ").replace("|", "/")))
        for v in t["constraints"]:
            md.append("")
            md.append("- vincolo %s %s" % (v["type"], v.get("columns", v.get("text", ""))))
        md.append("")
    if schema["constraints"]:
        md += ["## Vincoli aggiunti", ""]
        for v in schema["constraints"]:
            ref = v.get("reference")
            md.append("- %s %s %s%s (`%s`)" % (v["table"], v["type"], v.get("columns", v.get("text", "")),
                                                " -> %s %s" % (ref["table"], ref["columns"]) if ref else "",
                                                v["origin"]))
        md.append("")
    if schema["indexes"]:
        md += ["## Indici", ""] + ["- %s%s %s (`%s`)" % (x["table"], " UNICO" if x["unique"] else "", x["columns"],
                                                        x["origin"]) for x in schema["indexes"]] + [""]
    for title, key in (("Viste", "views"), ("Sequenze", "sequences"), ("Programmi", "programs")):
        if schema[key]:
            md += ["## " + title, ""] + ["- %s (`%s`)" % (x["name"], x["origin"]) for x in schema[key]] + [""]
    if schema["inserts"]:
        md += ["## Dati inseriti dagli script", ""] + [
            "- %s: %d righe" % (x["table"], x["rows"]) for x in schema["inserts"]] + [""]
    if unrecognized:
        md += ["## Istruzioni non riconosciute (da esaminare)", ""] + [
            "- `%s` %s" % (x["origin"], x["start"]) for x in unrecognized]
    write_text(os.path.join(a.output, "schema.md"), md)


if __name__ == "__main__":
    main()
