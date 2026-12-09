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

ESCLUSE = {
    "node_modules", "target", "dist", "build", "out", ".git", ".svn", ".idea",
    ".vscode", ".angular", ".gradle", "bin", "obj", "node_installation", ".claude",
}

ESTENSIONI_TESTO = {
    ".java", ".ts", ".js", ".html", ".htm", ".scss", ".css", ".less", ".sql", ".xml",
    ".json", ".properties", ".yml", ".yaml", ".md", ".txt", ".jsp", ".cs", ".py",
    ".kt", ".groovy", ".sh", ".bat", ".cmd", ".cbl", ".cob", ".cpy", ".pls", ".pkb", ".pks",
}


def percorsi(radice, estensioni=None):
    """Restituisce i percorsi relativi (con "/") dei file sotto radice, in ordine."""
    risultato = []
    for cartella, sottocartelle, files in os.walk(radice):
        sottocartelle[:] = sorted(d for d in sottocartelle if d not in ESCLUSE)
        for nome in files:
            if estensioni is not None and os.path.splitext(nome)[1].lower() not in estensioni:
                continue
            completo = os.path.join(cartella, nome)
            risultato.append(os.path.relpath(completo, radice).replace(os.sep, "/"))
    return sorted(risultato)


def e_test(relativo):
    """Vero se il file è un test (va inventariato a parte: fornisce esempi, non comportamento)."""
    r = "/" + relativo.lower()
    return ("/src/test/" in r or "/test/" in r or "/tests/" in r or "/e2e/" in r
            or r.endswith((".spec.ts", ".test.ts", ".spec.js", ".test.js", "test.java", "tests.java")))


def leggi(radice, relativo):
    """Legge un file di testo; prova UTF-8, poi Latin-1. Normalizza i fine riga a LF."""
    completo = os.path.join(radice, *relativo.split("/"))
    with open(completo, "rb") as f:
        dati = f.read()
    try:
        testo = dati.decode("utf-8-sig")
    except UnicodeDecodeError:
        testo = dati.decode("latin-1")
    return testo.replace("\r\n", "\n").replace("\r", "\n")


def riga_di(testo, posizione):
    """Numero di riga (da 1) del carattere in posizione."""
    return testo.count("\n", 0, posizione) + 1


def senza_commenti_c(testo):
    """Sostituisce i commenti /* */ e // con spazi, conservando le righe e le stringhe."""
    risultato = []
    i, n = 0, len(testo)
    while i < n:
        c = testo[i]
        if c in "\"'`":
            j = i + 1
            while j < n and testo[j] != c:
                j += 2 if testo[j] == "\\" else 1
            risultato.append(testo[i:j + 1])
            i = j + 1
        elif testo.startswith("/*", i):
            j = testo.find("*/", i + 2)
            j = n if j < 0 else j + 2
            risultato.append(re.sub(r"[^\n]", " ", testo[i:j]))
            i = j
        elif testo.startswith("//", i):
            j = testo.find("\n", i)
            j = n if j < 0 else j
            risultato.append(" " * (j - i))
            i = j
        else:
            risultato.append(c)
            i += 1
    return "".join(risultato)


def parentesi_bilanciate(testo, inizio, apre="(", chiude=")"):
    """Dato l'indice di una parentesi aperta, restituisce l'indice della chiusa corrispondente."""
    livello = 0
    i = inizio
    while i < len(testo):
        c = testo[i]
        if c in "\"'`":
            j = i + 1
            while j < len(testo) and testo[j] != c:
                j += 2 if testo[j] == "\\" else 1
            i = j + 1
            continue
        if c == apre:
            livello += 1
        elif c == chiude:
            livello -= 1
            if livello == 0:
                return i
        i += 1
    return len(testo) - 1


def scrivi_json(percorso, dati):
    os.makedirs(os.path.dirname(os.path.abspath(percorso)), exist_ok=True)
    with open(percorso, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dati, f, ensure_ascii=False, indent=1)
        f.write("\n")


def scrivi_testo(percorso, righe):
    os.makedirs(os.path.dirname(os.path.abspath(percorso)), exist_ok=True)
    with open(percorso, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(righe).rstrip() + "\n")


def argomenti(descrizione):
    import argparse
    p = argparse.ArgumentParser(description=descrizione)
    p.add_argument("radice", help="cartella radice del software originale (sola lettura)")
    p.add_argument("uscita", help="cartella in cui scrivere l'inventario")
    return p.parse_args()
