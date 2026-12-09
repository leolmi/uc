"""Funzioni comuni agli script di inventario della skill uc-extraction.

Regole di ripetibilità (valgono per tutti gli script):
- nessuna dipendenza esterna: solo libreria standard di Python 3.8+;
- i file si visitano in ordine alfabetico del percorso relativo, con separatore "/";
- gli output JSON conservano l'ordine delle chiavi come appare nel sorgente (l'ordine dei campi
  conta: colonne, moduli, layout), indentazione 1, UTF-8, fine riga LF;
- nessuna data, nessun percorso assoluto, nessun dato della macchina negli output:
  stesso codice sorgente, stesso output, byte per byte.
"""

import json
import os
import re

EXCLUDED_DIRS = {
    "node_modules", "target", "dist", "build", "out", ".git", ".svn", ".idea",
    ".vscode", ".angular", ".gradle", "bin", "obj", "node_installation", ".claude",
}

TEXT_EXTENSIONS = {
    ".java", ".ts", ".js", ".html", ".htm", ".scss", ".css", ".less", ".sql", ".xml",
    ".json", ".properties", ".yml", ".yaml", ".md", ".txt", ".jsp", ".cs", ".py",
    ".kt", ".groovy", ".sh", ".bat", ".cmd", ".cbl", ".cob", ".cpy", ".pls", ".pkb", ".pks",
}


def list_files(root, extensions=None):
    """Restituisce i percorsi relativi (con "/") dei file sotto radice, in ordine."""
    result = []
    for folder, subfolders, files in os.walk(root):
        subfolders[:] = sorted(d for d in subfolders if d not in EXCLUDED_DIRS)
        for name in files:
            if extensions is not None and os.path.splitext(name)[1].lower() not in extensions:
                continue
            full_path = os.path.join(folder, name)
            result.append(os.path.relpath(full_path, root).replace(os.sep, "/"))
    return sorted(result)


def is_test(relative):
    """Vero se il file è un test (va inventariato a parte: fornisce esempi, non comportamento)."""
    r = "/" + relative.lower()
    return ("/src/test/" in r or "/test/" in r or "/tests/" in r or "/e2e/" in r
            or r.endswith((".spec.ts", ".test.ts", ".spec.js", ".test.js", "test.java", "tests.java")))


def read_text(root, relative):
    """Legge un file di testo; prova UTF-8, poi Latin-1. Normalizza i fine riga a LF."""
    full_path = os.path.join(root, *relative.split("/"))
    with open(full_path, "rb") as f:
        data = f.read()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def line_of(text, position):
    """Numero di riga (da 1) del carattere in posizione."""
    return text.count("\n", 0, position) + 1


def strip_c_comments(text):
    """Sostituisce i commenti /* */ e // con spazi, conservando le righe e le stringhe."""
    result = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in "\"'`":
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            result.append(text[i:j + 1])
            i = j + 1
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            result.append(re.sub(r"[^\n]", " ", text[i:j]))
            i = j
        elif text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            result.append(" " * (j - i))
            i = j
        else:
            result.append(c)
            i += 1
    return "".join(result)


def matching_bracket(text, start, open_char="(", close_char=")"):
    """Dato l'indice di una parentesi aperta, restituisce l'indice della chiusa corrispondente."""
    depth = 0
    i = start
    while i < len(text):
        c = text[i]
        if c in "\"'`":
            j = i + 1
            while j < len(text) and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            i = j + 1
            continue
        if c == open_char:
            depth += 1
        elif c == close_char:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return len(text) - 1


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def write_text(path, lines):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines).rstrip() + "\n")


def parse_args(description):
    import argparse
    p = argparse.ArgumentParser(description=description)
    p.add_argument("root", help="cartella radice del software originale (sola lettura)")
    p.add_argument("output", help="cartella in cui scrivere l'inventario")
    return p.parse_args()
