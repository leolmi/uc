"""Inventario di un frontend Angular (dalla versione 2 in poi).

Uso: python -I inv_angular.py <radice-originale> <cartella-inventari>
Produce: angular.json, angular.md, messages.json, messages.md, configurations.json

Riconosce:
- costanti oggetto con valori stringa (export const X = { a: 'b' }), usate per risolvere
  percorsi e chiavi scritti come X.a;
- route (oggetti con path: …) con componente, guardie, dati, redirect;
- componenti (@Component) con selettore e template;
- per ogni template: campi di inserimento, pulsanti, componenti usati, chiavi di traduzione,
  condizioni *ngIf;
- chiamate HTTP (this.http.get/post/…), letterali che sembrano percorsi di API
  (path/create/insert/update/delete/detail/list/url: '…') e primi argomenti letterali di
  funzioni che costruiscono indirizzi (`getUrl('x/y')`, `buildUrl(`x/${id}`)`);
- guardie (classi che implementano CanActivate, CanDeactivate…);
- file di traduzione JSON (lingua → chiave → testo, anche annidati);
- configurazioni: ogni costante esportata con valore oggetto o array, letta come dato
  (fondamentale per le interfacce generate da metadati: campi, tipi, liste, permessi).
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inv_common import (argomenti, e_test, leggi, parentesi_bilanciate, percorsi, riga_di,  # noqa: E402
                        scrivi_json, scrivi_testo, senza_commenti_c)

CHIAVI_API = ("path", "create", "insert", "update", "delete", "detail", "list", "url", "history", "remove")
RE_STRINGA = r"(?:'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"|`((?:[^`\\]|\\.)*)`)"


def stringa(m, base=1):
    for g in range(base, base + 3):
        if m.group(g) is not None:
            return m.group(g)
    return None


def costanti(radice, files):
    """Costanti oggetto con valori stringa, anche annidate: NOME.a.b -> 'valore'."""
    risultato = {}
    for rel in files:
        testo = senza_commenti_c(leggi(radice, rel))
        for m in re.finditer(r"\bexport\s+const\s+(\w+)\s*(?::\s*[\w<>\[\]]+\s*)?=\s*\{", testo):
            fine = parentesi_bilanciate(testo, m.end() - 1, "{", "}")
            _appiattisci(testo[m.end():fine], m.group(1), risultato)
    return risultato


def _appiattisci(corpo, prefisso, risultato):
    i = 0
    while i < len(corpo):
        m = re.compile(r"\s*,?\s*['\"]?(\w+)['\"]?\s*:\s*").match(corpo, i)
        if not m:
            i += 1
            continue
        chiave, j = m.group(1), m.end()
        if j < len(corpo) and corpo[j] == "{":
            fine = parentesi_bilanciate(corpo, j, "{", "}")
            _appiattisci(corpo[j + 1:fine], prefisso + "." + chiave, risultato)
            i = fine + 1
            continue
        ms = re.compile(RE_STRINGA).match(corpo, j)
        if ms:
            risultato[prefisso + "." + chiave] = stringa(ms)
            i = ms.end()
            continue
        i = j + 1


class LetteraleJS:
    """Lettore tollerante di letterali oggetto/array JavaScript/TypeScript.
    Le espressioni non letterali (riferimenti, funzioni) diventano stringhe "=espressione"."""

    def __init__(self, testo):
        self.t = testo
        self.i = 0

    def spazi(self):
        while self.i < len(self.t) and self.t[self.i] in " \t\n\r":
            self.i += 1

    def valore(self):
        self.spazi()
        c = self.t[self.i] if self.i < len(self.t) else ""
        if c == "{":
            return self.oggetto()
        if c == "[":
            return self.array()
        m = re.compile(RE_STRINGA).match(self.t, self.i)
        if m:
            fine = self.fine_espressione()
            if fine == m.end() or not self.t[m.end():fine].strip():
                self.i = m.end()
                return stringa(m)
        inizio = self.i
        self.i = self.fine_espressione()
        grezzo = re.sub(r"\s+", " ", self.t[inizio:self.i]).strip()
        if re.fullmatch(r"-?\d+(\.\d+)?", grezzo):
            return float(grezzo) if "." in grezzo else int(grezzo)
        if grezzo in ("true", "false"):
            return grezzo == "true"
        if grezzo in ("null", "undefined", ""):
            return None
        return "=" + grezzo[:300]

    def fine_espressione(self):
        livello, j = 0, self.i
        while j < len(self.t):
            c = self.t[j]
            if c in "\"'`":
                k = j + 1
                while k < len(self.t) and self.t[k] != c:
                    k += 2 if self.t[k] == "\\" else 1
                j = k + 1
                continue
            if c in "([{":
                livello += 1
            elif c in ")]}":
                if livello == 0:
                    return j
                livello -= 1
            elif c == "," and livello == 0:
                return j
            j += 1
        return j

    def oggetto(self):
        risultato = {}
        self.i += 1
        while True:
            self.spazi()
            if self.i >= len(self.t):
                return risultato
            if self.t[self.i] == "}":
                self.i += 1
                return risultato
            if self.t[self.i] == ",":
                self.i += 1
                continue
            m = re.compile(r"(\.\.\.[\w.$]+|%s|\[[^\]]*\]|[\w$]+)\s*" % RE_STRINGA).match(self.t, self.i)
            if not m:
                self.i = self.fine_espressione()
                continue
            chiave = stringa(m, 2) if m.group(0).strip()[0] in "\"'`" else m.group(1)
            self.i = m.end()
            self.spazi()
            if self.i < len(self.t) and self.t[self.i] == ":":
                self.i += 1
                risultato[chiave] = self.valore()
            elif self.i < len(self.t) and self.t[self.i] == "(":
                fine = parentesi_bilanciate(self.t, self.i)
                self.i = fine + 1
                self.spazi()
                if self.i < len(self.t) and self.t[self.i] == "{":
                    self.i = parentesi_bilanciate(self.t, self.i, "{", "}") + 1
                risultato[chiave] = "=funzione"
            else:
                risultato[chiave] = "=" + chiave
            self.spazi()
            if self.i < len(self.t) and self.t[self.i] == ",":
                self.i += 1

    def array(self):
        risultato = []
        self.i += 1
        while True:
            self.spazi()
            if self.i >= len(self.t):
                return risultato
            if self.t[self.i] == "]":
                self.i += 1
                return risultato
            if self.t[self.i] == ",":
                self.i += 1
                continue
            risultato.append(self.valore())


def configurazioni(radice, files):
    """Costanti esportate il cui valore è un letterale oggetto o array: nome -> {origine, valore}."""
    risultato = {}
    for rel in files:
        testo = senza_commenti_c(leggi(radice, rel))
        for m in re.finditer(r"\bexport\s+const\s+(\w+)\s*(?::\s*[\w<>\[\]. ]+\s*)?=\s*([\[{])", testo):
            lettore = LetteraleJS(testo)
            lettore.i = m.end() - 1
            risultato[m.group(1)] = {"origine": "%s:%d" % (rel, riga_di(testo, m.start())),
                                     "valore": lettore.valore()}
    return risultato


def risolvi(espressione, cost):
    espressione = espressione.strip()
    ms = re.fullmatch(RE_STRINGA, espressione)
    if ms:
        return stringa(ms)
    return cost.get(espressione, espressione)


def proprieta(oggetto, chiave):
    m = re.search(r"\b%s\s*:\s*" % chiave, oggetto)
    if not m:
        return None
    j = m.end()
    if j < len(oggetto) and oggetto[j] in "[{(":
        chiusa = {"[": "]", "{": "}", "(": ")"}[oggetto[j]]
        fine = parentesi_bilanciate(oggetto, j, oggetto[j], chiusa)
        return re.sub(r"\s+", " ", oggetto[j:fine + 1])
    m2 = re.compile(r"(%s|[\w.$]+)" % RE_STRINGA).match(oggetto, j)
    return m2.group(0) if m2 else None


def template_info(testo):
    info = {"campi": [], "pulsanti": [], "componenti_usati": [], "chiavi_traduzione": [], "condizioni": []}
    for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", testo, re.I):
        attr = m.group(2)
        campo = {"tag": m.group(1).lower(), "riga": riga_di(testo, m.start())}
        for a in ("name", "formControlName", "id", "type", "placeholder", "i18n", "required", "readonly",
                  "maxlength", "pattern", r"\[\(ngModel\)\]", r"\[disabled\]", r"\[readonly\]"):
            ma = re.search(r"(?:^|\s)%s\s*(?:=\s*(\"[^\"]*\"|'[^']*'))?" % a, attr)
            if ma:
                campo[a.replace("\\", "")] = (ma.group(1) or "").strip("\"'") or True
        info["campi"].append(campo)
    for m in re.finditer(r"<(button|a)\b([^>]*)>(.*?)</\1>", testo, re.I | re.S):
        attr, contenuto = m.group(2), m.group(3)
        if m.group(1).lower() == "a" and "(click)" not in attr and "routerLink" not in attr:
            continue
        p = {"tag": m.group(1).lower(), "riga": riga_di(testo, m.start()),
             "testo": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", contenuto)).strip()}
        for a in (r"\(click\)", "routerLink", r"\[routerLink\]", "i18n", r"\[disabled\]", r"\*ngIf", "title"):
            ma = re.search(r"(?:^|\s)%s\s*=\s*(\"[^\"]*\"|'[^']*')" % a, attr)
            if ma:
                p[a.replace("\\", "")] = ma.group(1).strip("\"'")
        mi = re.search(r"i18n\s*=\s*\"([^\"]+)\"", contenuto)
        if mi and "i18n" not in p:
            p["i18n"] = mi.group(1)
        info["pulsanti"].append(p)
    info["componenti_usati"] = sorted(set(t.lower() for t in re.findall(r"<([a-zA-Z]+-[\w-]+)", testo)))
    chiavi = set(re.findall(r"\bi18n\s*=\s*\"([^\"{}]+)\"", testo))
    chiavi |= set(re.findall(r"'([\w.]+)'\s*\|\s*(?:translate|i18n)", testo))
    info["chiavi_traduzione"] = sorted(chiavi)
    info["condizioni"] = [{"riga": riga_di(testo, m.start()), "espressione": m.group(1)}
                          for m in re.finditer(r"\*ngIf\s*=\s*\"([^\"]+)\"", testo)]
    return info


def messaggi_da(dati, prefisso=""):
    risultato = {}
    for k in sorted(dati):
        v = dati[k]
        chiave = prefisso + "." + k if prefisso else k
        if isinstance(v, dict):
            risultato.update(messaggi_da(v, chiave))
        elif isinstance(v, str):
            risultato[chiave] = v
    return risultato


def main():
    a = argomenti(__doc__)
    ts_files = [r for r in percorsi(a.radice, {".ts"}) if not r.endswith(".d.ts")]
    test = [r for r in ts_files if e_test(r)]
    ts_files = [r for r in ts_files if not e_test(r)]
    cost = costanti(a.radice, ts_files)
    conf = configurazioni(a.radice, ts_files)

    route, componenti, http, api, guardie = [], [], [], [], []
    for rel in ts_files:
        testo = senza_commenti_c(leggi(a.radice, rel))
        if re.search(r"\bRoutes\b|RouterModule\.for(Root|Child)", testo):
            for m in re.finditer(r"\{\s*path\s*:", testo):
                fine = parentesi_bilanciate(testo, m.start(), "{", "}")
                ogg = testo[m.start():fine + 1]
                r = {"origine": "%s:%d" % (rel, riga_di(testo, m.start())),
                     "percorso": risolvi(proprieta(ogg, "path") or "", cost)}
                for k in ("component", "redirectTo", "canActivate", "canDeactivate", "canLoad", "data",
                          "loadChildren", "children", "pathMatch"):
                    v = proprieta(ogg, k)
                    if v is not None:
                        if k == "data":
                            v = re.sub(r"\b[A-Z][A-Z_]+(?:\.\w+)+\b", lambda x: cost.get(x.group(0), x.group(0)), v)
                        r[k] = risolvi(v, cost) if k in ("redirectTo",) else v
                route.append(r)
        for m in re.finditer(r"@Component\s*\(\s*\{", testo):
            fine = parentesi_bilanciate(testo, m.end() - 1, "{", "}")
            ogg = testo[m.end() - 1:fine + 1]
            classe = re.search(r"export\s+class\s+(\w+)", testo[fine:])
            c = {"classe": classe.group(1) if classe else "", "origine": "%s:%d" % (rel, riga_di(testo, m.start())),
                 "selettore": risolvi(proprieta(ogg, "selector") or "", cost)}
            tu = proprieta(ogg, "templateUrl")
            if tu:
                percorso_t = os.path.normpath(os.path.join(os.path.dirname(rel), risolvi(tu, cost))).replace(os.sep, "/")
                c["template"] = percorso_t
                try:
                    c.update(template_info(leggi(a.radice, percorso_t)))
                except OSError:
                    c["template_mancante"] = True
            elif proprieta(ogg, "template"):
                c["template"] = "(in linea)"
                c.update(template_info(proprieta(ogg, "template")))
            componenti.append(c)
        for m in re.finditer(r"this\.(\w+)\.(get|post|put|delete|patch|request|head)\s*(?:<[^>]*>)?\s*\(", testo):
            if not re.search(r"http", m.group(1), re.I):
                continue
            fine = parentesi_bilanciate(testo, m.end() - 1)
            http.append({"verbo": m.group(2).upper(), "argomenti": re.sub(r"\s+", " ", testo[m.end():fine])[:200],
                         "origine": "%s:%d" % (rel, riga_di(testo, m.start()))})
        for m in re.finditer(r"\b(%s)\s*:\s*%s" % ("|".join(CHIAVI_API), RE_STRINGA), testo):
            valore = stringa(m, 2)
            if valore and re.match(r"^[\w{}\-./]+$", valore) and "/" in valore:
                api.append({"chiave": m.group(1), "percorso": valore,
                            "origine": "%s:%d" % (rel, riga_di(testo, m.start()))})
        for m in re.finditer(r"\b(\w*(?:url|Url|URL))\s*\(\s*(['\"`])([^'\"`\s]+)\2\s*(\+)?", testo):
            valore = re.sub(r"\$\{[^}]*\}", "{}", m.group(3).split("?")[0])
            if m.group(4) and valore.endswith("/"):
                valore += "{}"
            if valore and not valore.startswith((".", "http")) and not re.search(r"\.\w+$", valore):
                api.append({"chiave": m.group(1) + "()", "percorso": valore,
                            "origine": "%s:%d" % (rel, riga_di(testo, m.start()))})
        for m in re.finditer(r"export\s+class\s+(\w+)\s+implements\s+([\w\s,<>]+)\{", testo):
            tipi = [t.strip() for t in m.group(2).split(",")]
            if any(t.split("<")[0] in ("CanActivate", "CanDeactivate", "CanLoad", "CanActivateChild", "Resolve")
                   for t in tipi):
                guardie.append({"classe": m.group(1), "implementa": tipi,
                                "origine": "%s:%d" % (rel, riga_di(testo, m.start()))})

    messaggi = {}
    for rel in percorsi(a.radice, {".json"}):
        if "/assets/" not in "/" + rel and "/i18n/" not in "/" + rel and "/locale" not in "/" + rel:
            continue
        try:
            dati = json.loads(leggi(a.radice, rel))
        except ValueError:
            continue
        if not isinstance(dati, dict):
            continue
        lingue = [k for k in dati if re.fullmatch(r"[a-z]{2}(?:[-_][A-Z]{2})?", k) and isinstance(dati[k], dict)]
        if lingue:
            for l in lingue:
                messaggi.setdefault(rel, {})[l] = messaggi_da(dati[l])
        elif re.search(r"(^|/)([a-z]{2}(?:[-_][A-Z]{2})?)\.json$", rel):
            l = re.search(r"([a-z]{2}(?:[-_][A-Z]{2})?)\.json$", rel).group(1)
            messaggi.setdefault(rel, {})[l] = messaggi_da(dati)

    dati = {"costanti": cost, "route": route, "componenti": componenti, "http": http,
            "percorsi_api": api, "guardie": guardie, "test": test}
    scrivi_json(os.path.join(a.uscita, "angular.json"), dati)
    scrivi_json(os.path.join(a.uscita, "messages.json"), messaggi)
    scrivi_json(os.path.join(a.uscita, "configurations.json"), conf)

    md = ["# Inventario Angular", "", "## Route", "", "| Percorso | Componente | Guardie | Dati | Origine |",
          "|---|---|---|---|---|"]
    for r in route:
        md.append("| `%s` | %s | %s | %s | `%s` |" % (r["percorso"], r.get("component", r.get("redirectTo", "")),
                                                    " ".join(x for x in (r.get("canActivate", ""),
                                                                         r.get("canDeactivate", "")) if x),
                                                    r.get("data", ""), r["origine"]))
    md += ["", "## Componenti", ""]
    for c in componenti:
        md += ["### %s `<%s>`" % (c["classe"], c["selettore"]), "",
               "Origine: `%s`; template: `%s`" % (c["origine"], c.get("template", "-")), ""]
        if c.get("campi"):
            md.append("Campi: " + ", ".join(str(x.get("name") or x.get("formControlName") or x.get("[(ngModel)]")
                                                or x.get("i18n") or x.get("id") or x["tag"]) for x in c["campi"]))
        if c.get("pulsanti"):
            md.append("Pulsanti: " + ", ".join("%s%s" % (x.get("i18n") or x["testo"] or "?",
                                                          " → " + x["(click)"] if x.get("(click)") else "")
                                                for x in c["pulsanti"]))
        if c.get("componenti_usati"):
            md.append("Usa: " + ", ".join(c["componenti_usati"]))
        if c.get("condizioni"):
            md.append("Condizioni: %d" % len(c["condizioni"]))
        md.append("")
    md += ["## Configurazioni esportate", ""] + ["- %s `%s`" % (k, conf[k]["origine"]) for k in sorted(conf)]
    md += ["", "## Guardie", ""] + ["- %s (%s) `%s`" % (g["classe"], ", ".join(g["implementa"]), g["origine"])
                                for g in guardie]
    md += ["", "## Chiamate HTTP", ""] + ["- %s %s `%s`" % (h["verbo"], h["argomenti"], h["origine"]) for h in http]
    md += ["", "## Percorsi di API nei sorgenti", "", "| Chiave | Percorso | Origine |", "|---|---|---|"] + [
        "| %s | `%s` | `%s` |" % (x["chiave"], x["percorso"], x["origine"]) for x in api]
    md += ["", "## File di test (fonte di esempi)", ""] + ["- `%s`" % t for t in test]
    scrivi_testo(os.path.join(a.uscita, "angular.md"), md)

    mm = ["# Messaggi e traduzioni", ""]
    for rel in sorted(messaggi):
        lingue = sorted(messaggi[rel])
        chiavi = sorted(set(k for l in lingue for k in messaggi[rel][l]))
        mm += ["## `%s`" % rel, "", "| Chiave | " + " | ".join(lingue) + " |",
               "|---|" + "---|" * len(lingue)]
        for k in chiavi:
            mm.append("| %s | %s |" % (k, " | ".join(messaggi[rel][l].get(k, "**manca**").replace("|", "/")
                                                     .replace("\n", " ") for l in lingue)))
        mm.append("")
    scrivi_testo(os.path.join(a.uscita, "messages.md"), mm)


if __name__ == "__main__":
    main()
