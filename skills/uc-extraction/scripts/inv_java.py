"""Inventario del codice Java: entità JPA, endpoint Spring/JAX-RS, componenti, job, eccezioni.

Uso: python -I inv_java.py <radice-originale> <cartella-inventari>
Produce: java.json, java.md

Riconosce:
- entità (@Entity, @Embeddable, @MappedSuperclass): tabella, campi, colonne, chiavi,
  relazioni, @Version, @NamedQuery;
- endpoint: @RestController/@Controller con @RequestMapping/@GetMapping…, e risorse JAX-RS
  (@Path con @GET/@POST…), con parametri e annotazioni di sicurezza;
- componenti: @Service, @Component, @Repository, @Configuration con i metodi pubblici;
- metodi @Scheduled, @Transactional, @EventListener, @PreAuthorize/@Secured/@RolesAllowed;
- eccezioni lanciate con un messaggio letterale (throw new X("…")).
L'analisi è per espressioni regolari sul testo senza commenti: è un inventario, non un compilatore.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inv_common import (parse_args, is_test, read_text, matching_bracket, list_files, line_of,  # noqa: E402
                        write_json, write_text, strip_c_comments)

RE_ANNOTATION = re.compile(r"@([A-Za-z_][\w.]*)")
HTTP_METHODS = {"GetMapping": "GET", "PostMapping": "POST", "PutMapping": "PUT",
                "DeleteMapping": "DELETE", "PatchMapping": "PATCH",
                "GET": "GET", "POST": "POST", "PUT": "PUT", "DELETE": "DELETE", "PATCH": "PATCH"}
STEREOTYPES = {"Service", "Component", "Repository", "Configuration", "RestController", "Controller",
               "Stateless", "Stateful", "Singleton", "ApplicationScoped", "RequestScoped"}
SECURITY = {"PreAuthorize", "PostAuthorize", "Secured", "RolesAllowed", "PermitAll", "DenyAll"}


def annotations_before(text, pos):
    """Annotazioni (nome -> argomenti) immediatamente prima della posizione pos."""
    result = {}
    i = pos
    while True:
        j = i
        while j > 0 and text[j - 1] in " \t\n":
            j -= 1
        if j == 0:
            break
        if text[j - 1] == ")":
            depth, k = 0, j - 1
            while k >= 0:
                if text[k] == ")":
                    depth += 1
                elif text[k] == "(":
                    depth -= 1
                    if depth == 0:
                        break
                k -= 1
            m = re.search(r"@([A-Za-z_][\w.]*)\s*$", text[:k])
            if not m:
                break
            result[m.group(1).split(".")[-1]] = re.sub(r"\s+", " ", text[k + 1:j - 1]).strip()
            i = m.start()
        else:
            m = re.search(r"@([A-Za-z_][\w.]*)\s*$", text[:j])
            if not m:
                break
            result[m.group(1).split(".")[-1]] = ""
            i = m.start()
    return result


def leading_annotations(text):
    """Annotazioni all'inizio di un membro. Restituisce (dizionario, testo restante, scarto)."""
    result = {}
    i = 0
    while True:
        while i < len(text) and text[i] in " \t\n":
            i += 1
        m = re.compile(r"@([A-Za-z_][\w.]*)").match(text, i)
        if not m or m.group(1) == "interface":
            break
        name = m.group(1).split(".")[-1]
        j = m.end()
        k = j
        while k < len(text) and text[k] in " \t\n":
            k += 1
        if k < len(text) and text[k] == "(":
            end = matching_bracket(text, k)
            result[name] = re.sub(r"\s+", " ", text[k + 1:end]).strip()
            i = end + 1
        else:
            result[name] = ""
            i = j
    return result, text[i:], i


def annotation_value(args, key=None):
    """Estrae un valore da argomenti di annotazione: path="x", value={"a","b"}, "x"."""
    if not args:
        return None
    if key:
        m = re.search(r"\b%s\s*=\s*(\{[^}]*\}|\"(?:[^\"\\]|\\.)*\"|[\w.]+)" % key, args)
        if not m:
            return None
        args = m.group(1)
    elif "=" in args.split('"')[0]:
        return None
    strings = re.findall(r'"((?:[^"\\]|\\.)*)"', args)
    if strings:
        return strings if len(strings) > 1 else strings[0]
    return args.strip()


def mapping_path(args):
    for k in ("path", "value"):
        v = annotation_value(args, k)
        if v is not None:
            return v
    return annotation_value(args) or ""


def main():
    a = parse_args(__doc__)
    entities, endpoints, components, special, exceptions = [], [], [], [], []

    tests = []
    for rel in list_files(a.root, {".java"}):
        if is_test(rel):
            tests.append(rel)
            continue
        text = strip_c_comments(read_text(a.root, rel))
        package = re.search(r"^\s*package\s+([\w.]+)\s*;", text, re.M)
        package = package.group(1) if package else ""
        for mc in re.finditer(r"\b(?:public\s+|abstract\s+|final\s+)*(class|interface|enum)\s+(\w+)", text):
            class_name = mc.group(2)
            class_annotations = annotations_before(text, mc.start())
            open_char = text.find("{", mc.end())
            if open_char < 0:
                continue
            close_char = matching_bracket(text, open_char, "{", "}")
            body = text[open_char + 1:close_char]
            base = open_char + 1
            qualified = "%s.%s" % (package, class_name) if package else class_name
            where = "%s:%d" % (rel, line_of(text, mc.start()))

            # metodi e campi di primo livello (profondità 0 nel corpo della classe)
            members = []
            depth, start = 0, 0
            for i, c in enumerate(body):
                if c == "{":
                    if depth == 0:
                        members.append((start, i, True))
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        start = i + 1
                elif c == ";" and depth == 0:
                    members.append((start, i, False))
                    start = i + 1

            if {"Entity", "Embeddable", "MappedSuperclass"} & set(class_annotations):
                e = {"class": qualified, "origin": where,
                     "type": sorted({"Entity", "Embeddable", "MappedSuperclass"} & set(class_annotations))[0],
                     "table": annotation_value(class_annotations.get("Table", ""), "name") or "",
                     "fields": [], "queries": []}
                for q in re.finditer(r"@NamedQuery\s*\(\s*name\s*=\s*\"([^\"]+)\"\s*,\s*query\s*=\s*\"([^\"]+)\"",
                                     text):
                    e["queries"].append({"name": q.group(1), "jpql": q.group(2)})
                for mem_start, mem_end, is_block in members:
                    if is_block:
                        continue
                    ann, decl, offset = leading_annotations(body[mem_start:mem_end])
                    m = re.match(r"\s*(?:(?:private|protected|public|transient|volatile|final)\s+)*"
                                 r"([\w.<>,\[\] ?]+?)\s+(\w+)\s*(?:=.*)?$", decl, re.S)
                    if not m or re.search(r"\bstatic\b", decl.split("=")[0]):
                        continue
                    field = {"name": m.group(2), "type": re.sub(r"\s+", "", m.group(1)),
                             "line": line_of(text, base + mem_start + offset + len(decl) - len(decl.lstrip()))}
                    col = ann.get("Column") or ann.get("JoinColumn")
                    if col is not None:
                        field["column"] = annotation_value(col, "name") or ""
                        if re.search(r"nullable\s*=\s*false", col):
                            field["required"] = True
                        length_match = re.search(r"length\s*=\s*(\d+)", col)
                        if length_match:
                            field["length"] = int(length_match.group(1))
                    if "Basic" in ann and re.search(r"optional\s*=\s*false", ann["Basic"]):
                        field["required"] = True
                    for ann_name in ("Id", "EmbeddedId", "Version", "Lob", "Temporal", "Enumerated", "Transient",
                                     "ManyToOne", "OneToMany", "OneToOne", "ManyToMany", "GeneratedValue",
                                     "NotNull", "Size", "Pattern", "Min", "Max"):
                        if ann_name in ann:
                            field.setdefault("annotations", {})[ann_name] = ann[ann_name]
                    e["fields"].append(field)
                entities.append(e)

            stereotypes = sorted(STEREOTYPES & set(class_annotations))
            base_path = ""
            if "RequestMapping" in class_annotations:
                base_path = mapping_path(class_annotations["RequestMapping"])
            elif "Path" in class_annotations:
                base_path = annotation_value(class_annotations["Path"]) or ""
            if isinstance(base_path, list):
                base_path = base_path[0]

            for mem_start, mem_end, is_block in members:
                if not is_block:
                    continue
                ann, signature, offset = leading_annotations(body[mem_start:mem_end])
                m = re.match(r"\s*((?:(?:public|protected|private|static|final|synchronized|abstract|default|@[\w.]+)\s+)*"
                             r"(?:<[^>]*>\s*)?[\w.<>,\[\] ?]+?\s+)?(\w+)\s*\(", signature, re.S)
                if not m or m.group(2) in ("if", "for", "while", "switch", "catch", "synchronized", "new",
                                           "return", "class", "interface", "enum", "static"):
                    continue
                method_name = m.group(2)
                line = line_of(text, base + mem_start + offset + len(signature) - len(signature.lstrip()))
                is_public = bool(re.match(r"\s*(?:\w+\s+)*?public\b", signature))
                paren_start = signature.find("(", m.end(2))
                params = signature[paren_start + 1:matching_bracket(signature, paren_start)]
                params = re.sub(r"\s+", " ", params).strip()

                http, path_m = None, None
                for ann_key, verb in HTTP_METHODS.items():
                    if ann_key in ann:
                        http = verb
                        path_m = mapping_path(ann[ann_key]) if ann_key.endswith("Mapping") else ""
                if "RequestMapping" in ann:
                    path_m = mapping_path(ann["RequestMapping"])
                    mm = re.search(r"RequestMethod\.(\w+)", ann["RequestMapping"])
                    http = mm.group(1) if mm else "ANY"
                if "Path" in ann and http:
                    path_m = annotation_value(ann["Path"]) or ""
                if http and ({"RestController", "Controller"} & set(class_annotations) or "Path" in class_annotations):
                    if isinstance(path_m, list):
                        path_m = ",".join(path_m)
                    endpoints.append({
                        "http_method": http,
                        "path": "/" + "/".join(x.strip("/") for x in (base_path, path_m or "") if x and x.strip("/")),
                        "class": qualified, "function": method_name, "parameters": params,
                        "security": {k: ann[k] for k in sorted(SECURITY & set(ann))},
                        "origin": "%s:%d" % (rel, line)})
                for k in sorted({"Scheduled", "Transactional", "EventListener", "Async", "JmsListener",
                                 "KafkaListener", "RabbitListener"} & set(ann)):
                    special.append({"annotation": k, "arguments": ann[k], "class": qualified,
                                    "function": method_name, "origin": "%s:%d" % (rel, line)})
                if stereotypes and is_public and not http:
                    components.append({"class": qualified, "stereotypes": stereotypes, "function": method_name,
                                       "parameters": params, "origin": "%s:%d" % (rel, line)})
            if stereotypes and not any(c["class"] == qualified for c in components):
                components.append({"class": qualified, "stereotypes": stereotypes, "function": "",
                                   "parameters": "", "origin": where})

        for m in re.finditer(r"throw\s+new\s+(\w+)\s*\(\s*\"((?:[^\"\\]|\\.)*)\"", text):
            exceptions.append({"exception": m.group(1), "message": m.group(2),
                               "origin": "%s:%d" % (rel, line_of(text, m.start()))})

    data = {"entities": entities, "endpoints": sorted(endpoints, key=lambda x: (x["path"], x["http_method"], x["origin"])),
            "components": components, "special": special, "exceptions": exceptions, "tests": tests}
    write_json(os.path.join(a.output, "java.json"), data)

    md = ["# Inventario Java", "", "## Entità", ""]
    for e in entities:
        md += ["### %s → %s" % (e["class"].split(".")[-1], e["table"] or "(nessuna tabella)"),
               "", "Origine: `%s`; %d query nominate" % (e["origin"], len(e["queries"])), "",
               "| Campo | Tipo | Colonna | Obbl. | Annotazioni |", "|---|---|---|---|---|"]
        for c in e["fields"]:
            md.append("| %s | %s | %s | %s | %s |" % (c["name"], c["type"].replace("|", "/"), c.get("column", ""),
                                                   "sì" if c.get("required") else "",
                                                   ", ".join(sorted(c.get("annotations", {})))))
        md.append("")
    md += ["## Endpoint", "", "| Metodo | Percorso | Classe.funzione | Sicurezza | Origine |", "|---|---|---|---|---|"]
    for x in data["endpoints"]:
        md.append("| %s | `%s` | %s.%s | %s | `%s` |" % (x["http_method"], x["path"], x["class"].split(".")[-1],
                                                     x["function"], ", ".join(x["security"]), x["origin"]))
    md += ["", "## Componenti e metodi pubblici", ""]
    for c in components:
        md.append("- %s (%s).%s(%s) `%s`" % (c["class"].split(".")[-1], ", ".join(c["stereotypes"]),
                                            c["function"], c["parameters"][:120], c["origin"]))
    md += ["", "## Annotazioni di comportamento", ""] + [
        "- @%s(%s) %s.%s `%s`" % (s["annotation"], s["arguments"], s["class"].split(".")[-1], s["function"],
                                  s["origin"]) for s in special]
    md += ["", "## Eccezioni con messaggio", ""] + [
        "- %s: \"%s\" `%s`" % (x["exception"], x["message"], x["origin"]) for x in exceptions]
    md += ["", "## File di test (fonte di esempi)", ""] + ["- `%s`" % t for t in tests]
    write_text(os.path.join(a.output, "java.md"), md)


if __name__ == "__main__":
    main()
