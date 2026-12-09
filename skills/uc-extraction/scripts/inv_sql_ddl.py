"""Inventario dello schema dati da script SQL (DDL e DML), con attenzione al dialetto Oracle.

Uso: python -I inv_sql_ddl.py <radice-originale> <cartella-inventari>
Produce: schema.json, schema.md

Riconosce: CREATE TABLE (colonne, tipi, NOT NULL, DEFAULT, CHECK ... IN, PRIMARY KEY, UNIQUE),
ALTER TABLE ... ADD CONSTRAINT (FOREIGN KEY, UNIQUE, CHECK), CREATE SEQUENCE, CREATE VIEW,
CREATE TRIGGER / PROCEDURE / FUNCTION / PACKAGE (solo nome e posizione), COMMENT ON TABLE/COLUMN,
INSERT INTO (conteggio per tabella).
Ciò che non riconosce finisce in "non_riconosciuti": va esaminato a mano.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inv_common import argomenti, leggi, percorsi, scrivi_json, scrivi_testo  # noqa: E402


def istruzioni(testo):
    """Divide il testo SQL in istruzioni terminate da ';' (o da '/' su riga propria per PL/SQL).
    Restituisce (riga_iniziale, testo_istruzione) senza commenti."""
    pulito = []
    i, n = 0, len(testo)
    while i < n:
        c = testo[i]
        if c == "'":
            j = i + 1
            while j < n:
                if testo[j] == "'" and j + 1 < n and testo[j + 1] == "'":
                    j += 2
                    continue
                if testo[j] == "'":
                    break
                j += 1
            pulito.append(testo[i:j + 1])
            i = j + 1
        elif testo.startswith("--", i):
            j = testo.find("\n", i)
            j = n if j < 0 else j
            pulito.append(" " * (j - i))
            i = j
        elif testo.startswith("/*", i):
            j = testo.find("*/", i + 2)
            j = n if j < 0 else j + 2
            pulito.append(re.sub(r"[^\n]", " ", testo[i:j]))
            i = j
        else:
            pulito.append(c)
            i += 1
    pulito = "".join(pulito)

    risultato = []
    inizio = 0
    i = 0
    plsql = False
    while i < len(pulito):
        c = pulito[i]
        if c == "'":
            j = i + 1
            while j < len(pulito):
                if pulito[j] == "'" and j + 1 < len(pulito) and pulito[j + 1] == "'":
                    j += 2
                    continue
                if pulito[j] == "'":
                    break
                j += 1
            i = j + 1
            continue
        if not plsql and re.match(r"\s*CREATE\s+(OR\s+REPLACE\s+)?(TRIGGER|PROCEDURE|FUNCTION|PACKAGE)",
                                  pulito[inizio:i + 1], re.I) and pulito[inizio:i + 1].strip():
            plsql = True
        if plsql:
            m = re.compile(r"\n\s*/\s*(\n|$)").match(pulito, i)
            if m:
                risultato.append((inizio, pulito[inizio:i]))
                inizio = m.end()
                i = m.end()
                plsql = False
                continue
        elif c == ";":
            risultato.append((inizio, pulito[inizio:i]))
            inizio = i + 1
        i += 1
    if pulito[inizio:].strip():
        risultato.append((inizio, pulito[inizio:]))

    finali = []
    for pos, stmt in risultato:
        spazi = len(stmt) - len(stmt.lstrip())
        if stmt.strip():
            finali.append((pulito.count("\n", 0, pos + spazi) + 1, stmt.strip()))
    return finali


def dividi_virgole(testo):
    parti, livello, corrente, i = [], 0, [], 0
    while i < len(testo):
        c = testo[i]
        if c == "'":
            j = testo.find("'", i + 1)
            while j >= 0 and j + 1 < len(testo) and testo[j + 1] == "'":
                j = testo.find("'", j + 2)
            j = len(testo) - 1 if j < 0 else j
            corrente.append(testo[i:j + 1])
            i = j + 1
            continue
        if c == "(":
            livello += 1
        elif c == ")":
            livello -= 1
        if c == "," and livello == 0:
            parti.append("".join(corrente).strip())
            corrente = []
        else:
            corrente.append(c)
        i += 1
    if "".join(corrente).strip():
        parti.append("".join(corrente).strip())
    return parti


def nome(s):
    return s.strip().strip('"').upper()


def lista_nomi(s):
    return [nome(x) for x in s.split(",") if x.strip()]


def valori_in(s):
    return re.findall(r"'((?:[^']|'')*)'", s)


def analizza_colonna(definizione):
    m = re.match(r'("?[\w$#]+"?)\s+(.*)$', definizione, re.S)
    if not m:
        return None
    resto = m.group(2)
    tipo = re.match(r"[\w ]+?(\([^)]*\))?(?=\s|$)", resto)
    colonna = {
        "nome": nome(m.group(1)),
        "tipo": re.sub(r"\s+", " ", tipo.group(0)).strip().lower() if tipo else "",
        "obbligatoria": bool(re.search(r"\bNOT\s+NULL\b", resto, re.I)),
    }
    d = re.search(r"\bDEFAULT\s+('(?:[^']|'')*'|[\w.()]+)", resto, re.I)
    if d:
        colonna["default"] = d.group(1)
    c = re.search(r"\bCHECK\s*\(", resto, re.I)
    if c:
        testo_check = resto[c.end() - 1:]
        colonna["check"] = re.sub(r"\s+", " ", testo_check[:_chiusa(testo_check) + 1])
        if re.search(r"\bIN\s*\(", testo_check, re.I):
            colonna["valori_ammessi"] = valori_in(testo_check)
    if re.search(r"\bPRIMARY\s+KEY\b", resto, re.I):
        colonna["chiave_primaria"] = True
    if re.search(r"\bUNIQUE\b", resto, re.I):
        colonna["unica"] = True
    r = re.search(r"\bREFERENCES\s+([\w$#.\"]+)\s*\(([^)]*)\)", resto, re.I)
    if r:
        colonna["riferimento"] = {"tabella": nome(r.group(1)), "colonne": lista_nomi(r.group(2))}
    return colonna


def _chiusa(testo):
    livello = 0
    for i, c in enumerate(testo):
        if c == "(":
            livello += 1
        elif c == ")":
            livello -= 1
            if livello == 0:
                return i
    return len(testo) - 1


def main():
    a = argomenti(__doc__)
    tabelle, viste, sequenze, programmi, inserimenti, vincoli, non_riconosciuti = {}, {}, [], [], {}, [], []
    commenti_tab, commenti_col = {}, {}
    modifiche = []
    indici = []

    for rel in percorsi(a.radice, {".sql", ".ddl", ".pls", ".pkb", ".pks"}):
        for riga, s in istruzioni(leggi(a.radice, rel)):
            dove = "%s:%d" % (rel, riga)
            m = re.match(r"CREATE\s+(?:GLOBAL\s+TEMPORARY\s+)?TABLE\s+([\w$#.\"]+)\s*\(", s, re.I)
            if m:
                corpo = s[m.end() - 1:]
                corpo = corpo[1:_chiusa(corpo)]
                t = {"nome": nome(m.group(1)), "origine": dove, "colonne": [], "vincoli": []}
                for parte in dividi_virgole(corpo):
                    vc = re.match(r"(?:CONSTRAINT\s+([\w$#\"]+)\s+)?(PRIMARY\s+KEY|UNIQUE|FOREIGN\s+KEY|CHECK)\s*(.*)$",
                                  parte, re.I | re.S)
                    if vc:
                        tipo = re.sub(r"\s+", " ", vc.group(2).upper())
                        v = {"tipo": tipo, "testo": re.sub(r"\s+", " ", vc.group(3))}
                        if vc.group(1):
                            v["nome"] = nome(vc.group(1))
                        cols = re.match(r"\(([^)]*)\)", vc.group(3))
                        if cols and tipo != "CHECK":
                            v["colonne"] = lista_nomi(cols.group(1))
                        t["vincoli"].append(v)
                    else:
                        col = analizza_colonna(parte)
                        if col:
                            t["colonne"].append(col)
                tabelle[t["nome"]] = t
                continue
            m = re.match(r"ALTER\s+TABLE\s+([\w$#.\"]+)\s+ADD\s+(?:CONSTRAINT\s+([\w$#\"]+)\s+)?"
                         r"(FOREIGN\s+KEY|UNIQUE|CHECK|PRIMARY\s+KEY)\s*\(([^)]*)\)(.*)$", s, re.I | re.S)
            if m:
                v = {"tabella": nome(m.group(1)), "tipo": re.sub(r"\s+", " ", m.group(3).upper()),
                     "origine": dove}
                if m.group(2):
                    v["nome"] = nome(m.group(2))
                if v["tipo"] == "CHECK":
                    v["testo"] = re.sub(r"\s+", " ", m.group(4))
                else:
                    v["colonne"] = lista_nomi(m.group(4))
                r = re.search(r"REFERENCES\s+([\w$#.\"]+)\s*\(([^)]*)\)", m.group(5), re.I)
                if r:
                    v["riferimento"] = {"tabella": nome(r.group(1)), "colonne": lista_nomi(r.group(2))}
                vincoli.append(v)
                continue
            m = re.match(r"ALTER\s+TABLE\s+([\w$#.\"]+)\s+MODIFY\s*\(\s*([\w$#\"]+)\s+(NOT\s+NULL|NULL)", s, re.I)
            if m:
                modifiche.append((nome(m.group(1)), nome(m.group(2)), "NOT" in m.group(3).upper(), dove))
                continue
            m = re.match(r"CREATE\s+(UNIQUE\s+)?INDEX\s+([\w$#.\"]+)\s+ON\s+([\w$#.\"]+)\s*\(([^)]*)\)", s, re.I)
            if m:
                indici.append({"nome": nome(m.group(2)), "tabella": nome(m.group(3)),
                               "colonne": lista_nomi(m.group(4)), "unico": bool(m.group(1)), "origine": dove})
                continue
            m = re.match(r"CREATE\s+SEQUENCE\s+([\w$#.\"]+)", s, re.I)
            if m:
                sequenze.append({"nome": nome(m.group(1)), "origine": dove})
                continue
            m = re.match(r"CREATE\s+(?:OR\s+REPLACE\s+)?(?:FORCE\s+)?VIEW\s+([\w$#.\"]+)\s+AS\s+(.*)$", s, re.I | re.S)
            if m:
                sel = re.match(r"SELECT\s+(.*?)\s+FROM\s+(.*)$", m.group(2), re.I | re.S)
                v = {"nome": nome(m.group(1)), "origine": dove, "righe": s.count("\n") + 1}
                if sel:
                    v["colonne"] = [re.sub(r"\s+", " ", c) for c in dividi_virgole(sel.group(1))]
                    v["da"] = re.sub(r"\s+", " ", sel.group(2))[:2000]
                viste[v["nome"]] = v
                continue
            m = re.match(r"CREATE\s+(?:OR\s+REPLACE\s+)?(TRIGGER|PROCEDURE|FUNCTION|PACKAGE\s+BODY|PACKAGE)\s+([\w$#.\"]+)",
                         s, re.I)
            if m:
                programmi.append({"tipo": re.sub(r"\s+", " ", m.group(1).upper()), "nome": nome(m.group(2)),
                                  "origine": dove, "righe": s.count("\n") + 1})
                continue
            m = re.match(r"COMMENT\s+ON\s+(TABLE|COLUMN)\s+([\w$#.\"]+)\s+IS\s+'(.*)'\s*$", s, re.I | re.S)
            if m:
                testo = m.group(3).replace("''", "'").strip()
                if m.group(1).upper() == "TABLE":
                    commenti_tab[nome(m.group(2))] = testo
                else:
                    commenti_col[nome(m.group(2))] = testo
                continue
            m = re.match(r"INSERT\s+INTO\s+([\w$#.\"]+)", s, re.I)
            if m:
                t = nome(m.group(1))
                inserimenti.setdefault(t, {"tabella": t, "righe": 0, "origini": []})
                inserimenti[t]["righe"] += 1
                if rel not in inserimenti[t]["origini"]:
                    inserimenti[t]["origini"].append(rel)
                continue
            non_riconosciuti.append({"origine": dove, "inizio": re.sub(r"\s+", " ", s)[:160]})

    for tab, col, obbl, dove in modifiche:
        trovata = False
        for c in tabelle.get(tab, {}).get("colonne", []):
            if c["nome"] == col:
                c["obbligatoria"] = obbl
                trovata = True
        if not trovata:
            non_riconosciuti.append({"origine": dove, "inizio": "MODIFY su colonna sconosciuta %s.%s" % (tab, col)})

    for t in tabelle.values():
        if t["nome"] in commenti_tab:
            t["commento"] = commenti_tab[t["nome"]]
        for c in t["colonne"]:
            chiave = "%s.%s" % (t["nome"], c["nome"])
            if chiave in commenti_col:
                c["commento"] = commenti_col[chiave]

    schema = {
        "tabelle": [tabelle[k] for k in sorted(tabelle)],
        "viste": [viste[k] for k in sorted(viste)],
        "sequenze": sorted(sequenze, key=lambda x: x["nome"]),
        "programmi": sorted(programmi, key=lambda x: (x["tipo"], x["nome"])),
        "vincoli": sorted(vincoli, key=lambda x: (x["tabella"], x["tipo"], x.get("nome", ""), x["origine"])),
        "indici": sorted(indici, key=lambda x: (x["tabella"], x["nome"])),
        "inserimenti": [inserimenti[k] for k in sorted(inserimenti)],
        "non_riconosciuti": non_riconosciuti,
    }
    scrivi_json(os.path.join(a.uscita, "schema.json"), schema)

    md = ["# Inventario dello schema dati", ""]
    for t in schema["tabelle"]:
        md += ["## Tabella %s" % t["nome"], "", "Origine: `%s`" % t["origine"], ""]
        if t.get("commento"):
            md += ["> " + t["commento"].replace("\n", " "), ""]
        md += ["| Colonna | Tipo | Obbl. | Valori ammessi | Commento |", "|---|---|---|---|---|"]
        for c in t["colonne"]:
            md.append("| %s%s | %s | %s | %s | %s |" % (
                c["nome"], " (PK)" if c.get("chiave_primaria") else "", c["tipo"],
                "sì" if c["obbligatoria"] else "", ", ".join(c.get("valori_ammessi", [])),
                c.get("commento", "").replace("\n", " ").replace("|", "/")))
        for v in t["vincoli"]:
            md.append("")
            md.append("- vincolo %s %s" % (v["tipo"], v.get("colonne", v.get("testo", ""))))
        md.append("")
    if schema["vincoli"]:
        md += ["## Vincoli aggiunti", ""]
        for v in schema["vincoli"]:
            rif = v.get("riferimento")
            md.append("- %s %s %s%s (`%s`)" % (v["tabella"], v["tipo"], v.get("colonne", v.get("testo", "")),
                                                " -> %s %s" % (rif["tabella"], rif["colonne"]) if rif else "",
                                                v["origine"]))
        md.append("")
    if schema["indici"]:
        md += ["## Indici", ""] + ["- %s%s %s (`%s`)" % (x["tabella"], " UNICO" if x["unico"] else "", x["colonne"],
                                                        x["origine"]) for x in schema["indici"]] + [""]
    for titolo, chiave in (("Viste", "viste"), ("Sequenze", "sequenze"), ("Programmi", "programmi")):
        if schema[chiave]:
            md += ["## " + titolo, ""] + ["- %s (`%s`)" % (x["nome"], x["origine"]) for x in schema[chiave]] + [""]
    if schema["inserimenti"]:
        md += ["## Dati inseriti dagli script", ""] + [
            "- %s: %d righe" % (x["tabella"], x["righe"]) for x in schema["inserimenti"]] + [""]
    if non_riconosciuti:
        md += ["## Istruzioni non riconosciute (da esaminare)", ""] + [
            "- `%s` %s" % (x["origine"], x["inizio"]) for x in non_riconosciuti]
    scrivi_testo(os.path.join(a.uscita, "schema.md"), md)


if __name__ == "__main__":
    main()
