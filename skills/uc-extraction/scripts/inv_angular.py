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
from inv_common import (parse_args, is_test, read_text, matching_bracket, list_files, line_of,  # noqa: E402
                        write_json, write_text, strip_c_comments)

API_KEYS = ("path", "create", "insert", "update", "delete", "detail", "list", "url", "history", "remove")
RE_STRING = r"(?:'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"|`((?:[^`\\]|\\.)*)`)"


def string_value(m, base=1):
    for g in range(base, base + 3):
        if m.group(g) is not None:
            return m.group(g)
    return None


def object_constants(root, files):
    """Costanti oggetto con valori stringa, anche annidate: NOME.a.b -> 'valore'."""
    result = {}
    for rel in files:
        text = strip_c_comments(read_text(root, rel))
        for m in re.finditer(r"\bexport\s+const\s+(\w+)\s*(?::\s*[\w<>\[\]]+\s*)?=\s*\{", text):
            end = matching_bracket(text, m.end() - 1, "{", "}")
            _flatten(text[m.end():end], m.group(1), result)
    return result


def _flatten(body, prefix, result):
    i = 0
    while i < len(body):
        m = re.compile(r"\s*,?\s*['\"]?(\w+)['\"]?\s*:\s*").match(body, i)
        if not m:
            i += 1
            continue
        key, j = m.group(1), m.end()
        if j < len(body) and body[j] == "{":
            end = matching_bracket(body, j, "{", "}")
            _flatten(body[j + 1:end], prefix + "." + key, result)
            i = end + 1
            continue
        ms = re.compile(RE_STRING).match(body, j)
        if ms:
            result[prefix + "." + key] = string_value(ms)
            i = ms.end()
            continue
        i = j + 1


class JSLiteralReader:
    """Lettore tollerante di letterali oggetto/array JavaScript/TypeScript.
    Le espressioni non letterali (riferimenti, funzioni) diventano stringhe "=espressione"."""

    def __init__(self, text):
        self.t = text
        self.i = 0

    def skip_spaces(self):
        while self.i < len(self.t) and self.t[self.i] in " \t\n\r":
            self.i += 1

    def parse_value(self):
        self.skip_spaces()
        c = self.t[self.i] if self.i < len(self.t) else ""
        if c == "{":
            return self.parse_object()
        if c == "[":
            return self.parse_array()
        m = re.compile(RE_STRING).match(self.t, self.i)
        if m:
            end = self.expression_end()
            if end == m.end() or not self.t[m.end():end].strip():
                self.i = m.end()
                return string_value(m)
        start = self.i
        self.i = self.expression_end()
        raw = re.sub(r"\s+", " ", self.t[start:self.i]).strip()
        if re.fullmatch(r"-?\d+(\.\d+)?", raw):
            return float(raw) if "." in raw else int(raw)
        if raw in ("true", "false"):
            return raw == "true"
        if raw in ("null", "undefined", ""):
            return None
        return "=" + raw[:300]

    def expression_end(self):
        depth, j = 0, self.i
        while j < len(self.t):
            c = self.t[j]
            if c in "\"'`":
                k = j + 1
                while k < len(self.t) and self.t[k] != c:
                    k += 2 if self.t[k] == "\\" else 1
                j = k + 1
                continue
            if c in "([{":
                depth += 1
            elif c in ")]}":
                if depth == 0:
                    return j
                depth -= 1
            elif c == "," and depth == 0:
                return j
            j += 1
        return j

    def parse_object(self):
        result = {}
        self.i += 1
        while True:
            self.skip_spaces()
            if self.i >= len(self.t):
                return result
            if self.t[self.i] == "}":
                self.i += 1
                return result
            if self.t[self.i] == ",":
                self.i += 1
                continue
            m = re.compile(r"(\.\.\.[\w.$]+|%s|\[[^\]]*\]|[\w$]+)\s*" % RE_STRING).match(self.t, self.i)
            if not m:
                self.i = self.expression_end()
                continue
            key = string_value(m, 2) if m.group(0).strip()[0] in "\"'`" else m.group(1)
            self.i = m.end()
            self.skip_spaces()
            if self.i < len(self.t) and self.t[self.i] == ":":
                self.i += 1
                result[key] = self.parse_value()
            elif self.i < len(self.t) and self.t[self.i] == "(":
                end = matching_bracket(self.t, self.i)
                self.i = end + 1
                self.skip_spaces()
                if self.i < len(self.t) and self.t[self.i] == "{":
                    self.i = matching_bracket(self.t, self.i, "{", "}") + 1
                result[key] = "=funzione"
            else:
                result[key] = "=" + key
            self.skip_spaces()
            if self.i < len(self.t) and self.t[self.i] == ",":
                self.i += 1

    def parse_array(self):
        result = []
        self.i += 1
        while True:
            self.skip_spaces()
            if self.i >= len(self.t):
                return result
            if self.t[self.i] == "]":
                self.i += 1
                return result
            if self.t[self.i] == ",":
                self.i += 1
                continue
            result.append(self.parse_value())


def exported_configs(root, files):
    """Costanti esportate il cui valore è un letterale oggetto o array: nome -> {origin, value}."""
    result = {}
    for rel in files:
        text = strip_c_comments(read_text(root, rel))
        for m in re.finditer(r"\bexport\s+const\s+(\w+)\s*(?::\s*[\w<>\[\]. ]+\s*)?=\s*([\[{])", text):
            reader = JSLiteralReader(text)
            reader.i = m.end() - 1
            result[m.group(1)] = {"origin": "%s:%d" % (rel, line_of(text, m.start())),
                                  "value": reader.parse_value()}
    return result


def resolve(expression, consts):
    expression = expression.strip()
    ms = re.fullmatch(RE_STRING, expression)
    if ms:
        return string_value(ms)
    return consts.get(expression, expression)


def prop_value(obj, key):
    m = re.search(r"\b%s\s*:\s*" % key, obj)
    if not m:
        return None
    j = m.end()
    if j < len(obj) and obj[j] in "[{(":
        closer = {"[": "]", "{": "}", "(": ")"}[obj[j]]
        end = matching_bracket(obj, j, obj[j], closer)
        return re.sub(r"\s+", " ", obj[j:end + 1])
    m2 = re.compile(r"(%s|[\w.$]+)" % RE_STRING).match(obj, j)
    return m2.group(0) if m2 else None


def template_info(text):
    info = {"fields": [], "buttons": [], "used_components": [], "translation_keys": [], "conditions": []}
    for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", text, re.I):
        attr = m.group(2)
        field = {"tag": m.group(1).lower(), "line": line_of(text, m.start())}
        for a in ("name", "formControlName", "id", "type", "placeholder", "i18n", "required", "readonly",
                  "maxlength", "pattern", r"\[\(ngModel\)\]", r"\[disabled\]", r"\[readonly\]"):
            ma = re.search(r"(?:^|\s)%s\s*(?:=\s*(\"[^\"]*\"|'[^']*'))?" % a, attr)
            if ma:
                field[a.replace("\\", "")] = (ma.group(1) or "").strip("\"'") or True
        info["fields"].append(field)
    for m in re.finditer(r"<(button|a)\b([^>]*)>(.*?)</\1>", text, re.I | re.S):
        attr, content = m.group(2), m.group(3)
        if m.group(1).lower() == "a" and "(click)" not in attr and "routerLink" not in attr:
            continue
        p = {"tag": m.group(1).lower(), "line": line_of(text, m.start()),
             "text": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", content)).strip()}
        for a in (r"\(click\)", "routerLink", r"\[routerLink\]", "i18n", r"\[disabled\]", r"\*ngIf", "title"):
            ma = re.search(r"(?:^|\s)%s\s*=\s*(\"[^\"]*\"|'[^']*')" % a, attr)
            if ma:
                p[a.replace("\\", "")] = ma.group(1).strip("\"'")
        mi = re.search(r"i18n\s*=\s*\"([^\"]+)\"", content)
        if mi and "i18n" not in p:
            p["i18n"] = mi.group(1)
        info["buttons"].append(p)
    info["used_components"] = sorted(set(t.lower() for t in re.findall(r"<([a-zA-Z]+-[\w-]+)", text)))
    keys = set(re.findall(r"\bi18n\s*=\s*\"([^\"{}]+)\"", text))
    keys |= set(re.findall(r"'([\w.]+)'\s*\|\s*(?:translate|i18n)", text))
    info["translation_keys"] = sorted(keys)
    info["conditions"] = [{"line": line_of(text, m.start()), "expression": m.group(1)}
                          for m in re.finditer(r"\*ngIf\s*=\s*\"([^\"]+)\"", text)]
    return info


def flatten_messages(data, prefix=""):
    result = {}
    for k in sorted(data):
        v = data[k]
        key = prefix + "." + k if prefix else k
        if isinstance(v, dict):
            result.update(flatten_messages(v, key))
        elif isinstance(v, str):
            result[key] = v
    return result


def main():
    a = parse_args(__doc__)
    ts_files = [r for r in list_files(a.root, {".ts"}) if not r.endswith(".d.ts")]
    tests = [r for r in ts_files if is_test(r)]
    ts_files = [r for r in ts_files if not is_test(r)]
    consts = object_constants(a.root, ts_files)
    configs = exported_configs(a.root, ts_files)

    routes, components, http, api, guards = [], [], [], [], []
    for rel in ts_files:
        text = strip_c_comments(read_text(a.root, rel))
        if re.search(r"\bRoutes\b|RouterModule\.for(Root|Child)", text):
            for m in re.finditer(r"\{\s*path\s*:", text):
                end = matching_bracket(text, m.start(), "{", "}")
                obj = text[m.start():end + 1]
                r = {"origin": "%s:%d" % (rel, line_of(text, m.start())),
                     "path": resolve(prop_value(obj, "path") or "", consts)}
                for k in ("component", "redirectTo", "canActivate", "canDeactivate", "canLoad", "data",
                          "loadChildren", "children", "pathMatch"):
                    v = prop_value(obj, k)
                    if v is not None:
                        if k == "data":
                            v = re.sub(r"\b[A-Z][A-Z_]+(?:\.\w+)+\b", lambda x: consts.get(x.group(0), x.group(0)), v)
                        r[k] = resolve(v, consts) if k in ("redirectTo",) else v
                routes.append(r)
        for m in re.finditer(r"@Component\s*\(\s*\{", text):
            end = matching_bracket(text, m.end() - 1, "{", "}")
            obj = text[m.end() - 1:end + 1]
            class_match = re.search(r"export\s+class\s+(\w+)", text[end:])
            c = {"class": class_match.group(1) if class_match else "", "origin": "%s:%d" % (rel, line_of(text, m.start())),
                 "selector": resolve(prop_value(obj, "selector") or "", consts)}
            tu = prop_value(obj, "templateUrl")
            if tu:
                template_path = os.path.normpath(os.path.join(os.path.dirname(rel), resolve(tu, consts))).replace(os.sep, "/")
                c["template"] = template_path
                try:
                    c.update(template_info(read_text(a.root, template_path)))
                except OSError:
                    c["template_missing"] = True
            elif prop_value(obj, "template"):
                c["template"] = "(inline)"
                c.update(template_info(prop_value(obj, "template")))
            components.append(c)
        for m in re.finditer(r"this\.(\w+)\.(get|post|put|delete|patch|request|head)\s*(?:<[^>]*>)?\s*\(", text):
            if not re.search(r"http", m.group(1), re.I):
                continue
            end = matching_bracket(text, m.end() - 1)
            http.append({"verb": m.group(2).upper(), "arguments": re.sub(r"\s+", " ", text[m.end():end])[:200],
                         "origin": "%s:%d" % (rel, line_of(text, m.start()))})
        for m in re.finditer(r"\b(%s)\s*:\s*%s" % ("|".join(API_KEYS), RE_STRING), text):
            value = string_value(m, 2)
            if value and re.match(r"^[\w{}\-./]+$", value) and "/" in value:
                api.append({"key": m.group(1), "path": value,
                            "origin": "%s:%d" % (rel, line_of(text, m.start()))})
        for m in re.finditer(r"\b(\w*(?:url|Url|URL))\s*\(\s*(['\"`])((?:\$\{[^}]*\}|[^'\"`\s$])+)\2\s*(\+)?", text):
            value = re.sub(r"\$\{[^}]*\}", "{}", m.group(3).split("?")[0])
            if m.group(4) and value.endswith("/"):
                value += "{}"
            if value and not value.startswith((".", "http")) and not re.search(r"\.\w+$", value):
                api.append({"key": m.group(1) + "()", "path": value,
                            "origin": "%s:%d" % (rel, line_of(text, m.start()))})
        for m in re.finditer(r"export\s+class\s+(\w+)\s+implements\s+([\w\s,<>]+)\{", text):
            types = [t.strip() for t in m.group(2).split(",")]
            if any(t.split("<")[0] in ("CanActivate", "CanDeactivate", "CanLoad", "CanActivateChild", "Resolve")
                   for t in types):
                guards.append({"class": m.group(1), "implements": types,
                               "origin": "%s:%d" % (rel, line_of(text, m.start()))})

    messages = {}
    for rel in list_files(a.root, {".json"}):
        if "/assets/" not in "/" + rel and "/i18n/" not in "/" + rel and "/locale" not in "/" + rel:
            continue
        try:
            data = json.loads(read_text(a.root, rel))
        except ValueError:
            continue
        if not isinstance(data, dict):
            continue
        languages = [k for k in data if re.fullmatch(r"[a-z]{2}(?:[-_][A-Z]{2})?", k) and isinstance(data[k], dict)]
        if languages:
            for l in languages:
                messages.setdefault(rel, {})[l] = flatten_messages(data[l])
        elif re.search(r"(^|/)([a-z]{2}(?:[-_][A-Z]{2})?)\.json$", rel):
            l = re.search(r"([a-z]{2}(?:[-_][A-Z]{2})?)\.json$", rel).group(1)
            messages.setdefault(rel, {})[l] = flatten_messages(data)

    data = {"constants": consts, "routes": routes, "components": components, "http": http,
            "api_paths": api, "guards": guards, "tests": tests}
    write_json(os.path.join(a.output, "angular.json"), data)
    write_json(os.path.join(a.output, "messages.json"), messages)
    write_json(os.path.join(a.output, "configurations.json"), configs)

    md = ["# Inventario Angular", "", "## Route", "", "| Percorso | Componente | Guardie | Dati | Origine |",
          "|---|---|---|---|---|"]
    for r in routes:
        md.append("| `%s` | %s | %s | %s | `%s` |" % (r["path"], r.get("component", r.get("redirectTo", "")),
                                                    " ".join(x for x in (r.get("canActivate", ""),
                                                                         r.get("canDeactivate", "")) if x),
                                                    r.get("data", ""), r["origin"]))
    md += ["", "## Componenti", ""]
    for c in components:
        md += ["### %s `<%s>`" % (c["class"], c["selector"]), "",
               "Origine: `%s`; template: `%s`" % (c["origin"], c.get("template", "-")), ""]
        if c.get("fields"):
            md.append("Campi: " + ", ".join(str(x.get("name") or x.get("formControlName") or x.get("[(ngModel)]")
                                                or x.get("i18n") or x.get("id") or x["tag"]) for x in c["fields"]))
        if c.get("buttons"):
            md.append("Pulsanti: " + ", ".join("%s%s" % (x.get("i18n") or x["text"] or "?",
                                                          " → " + x["(click)"] if x.get("(click)") else "")
                                                for x in c["buttons"]))
        if c.get("used_components"):
            md.append("Usa: " + ", ".join(c["used_components"]))
        if c.get("conditions"):
            md.append("Condizioni: %d" % len(c["conditions"]))
        md.append("")
    md += ["## Configurazioni esportate", ""] + ["- %s `%s`" % (k, configs[k]["origin"]) for k in sorted(configs)]
    md += ["", "## Guardie", ""] + ["- %s (%s) `%s`" % (g["class"], ", ".join(g["implements"]), g["origin"])
                                for g in guards]
    md += ["", "## Chiamate HTTP", ""] + ["- %s %s `%s`" % (h["verb"], h["arguments"], h["origin"]) for h in http]
    md += ["", "## Percorsi di API nei sorgenti", "", "| Chiave | Percorso | Origine |", "|---|---|---|"] + [
        "| %s | `%s` | `%s` |" % (x["key"], x["path"], x["origin"]) for x in api]
    md += ["", "## File di test (fonte di esempi)", ""] + ["- `%s`" % t for t in tests]
    write_text(os.path.join(a.output, "angular.md"), md)

    mm = ["# Messaggi e traduzioni", ""]
    for rel in sorted(messages):
        languages = sorted(messages[rel])
        keys = sorted(set(k for l in languages for k in messages[rel][l]))
        mm += ["## `%s`" % rel, "", "| Chiave | " + " | ".join(languages) + " |",
               "|---|" + "---|" * len(languages)]
        for k in keys:
            mm.append("| %s | %s |" % (k, " | ".join(messages[rel][l].get(k, "**manca**").replace("|", "/")
                                                     .replace("\n", " ") for l in languages)))
        mm.append("")
    write_text(os.path.join(a.output, "messages.md"), mm)


if __name__ == "__main__":
    main()
