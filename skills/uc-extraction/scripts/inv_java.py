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
from inv_common import (argomenti, e_test, leggi, parentesi_bilanciate, percorsi, riga_di,  # noqa: E402
                        scrivi_json, scrivi_testo, senza_commenti_c)

RE_ANNOT = re.compile(r"@([A-Za-z_][\w.]*)")
METODI_HTTP = {"GetMapping": "GET", "PostMapping": "POST", "PutMapping": "PUT",
               "DeleteMapping": "DELETE", "PatchMapping": "PATCH",
               "GET": "GET", "POST": "POST", "PUT": "PUT", "DELETE": "DELETE", "PATCH": "PATCH"}
STEREOTIPI = {"Service", "Component", "Repository", "Configuration", "RestController", "Controller",
              "Stateless", "Stateful", "Singleton", "ApplicationScoped", "RequestScoped"}
SICUREZZA = {"PreAuthorize", "PostAuthorize", "Secured", "RolesAllowed", "PermitAll", "DenyAll"}


def annotazioni_prima(testo, pos):
    """Annotazioni (nome -> argomenti) immediatamente prima della posizione pos."""
    risultato = {}
    i = pos
    while True:
        j = i
        while j > 0 and testo[j - 1] in " \t\n":
            j -= 1
        if j == 0:
            break
        if testo[j - 1] == ")":
            livello, k = 0, j - 1
            while k >= 0:
                if testo[k] == ")":
                    livello += 1
                elif testo[k] == "(":
                    livello -= 1
                    if livello == 0:
                        break
                k -= 1
            m = re.search(r"@([A-Za-z_][\w.]*)\s*$", testo[:k])
            if not m:
                break
            risultato[m.group(1).split(".")[-1]] = re.sub(r"\s+", " ", testo[k + 1:j - 1]).strip()
            i = m.start()
        else:
            m = re.search(r"@([A-Za-z_][\w.]*)\s*$", testo[:j])
            if not m:
                break
            risultato[m.group(1).split(".")[-1]] = ""
            i = m.start()
    return risultato


def annotazioni_testa(testo):
    """Annotazioni all'inizio di un membro. Restituisce (dizionario, testo restante, scarto)."""
    risultato = {}
    i = 0
    while True:
        while i < len(testo) and testo[i] in " \t\n":
            i += 1
        m = re.compile(r"@([A-Za-z_][\w.]*)").match(testo, i)
        if not m or m.group(1) == "interface":
            break
        nome = m.group(1).split(".")[-1]
        j = m.end()
        k = j
        while k < len(testo) and testo[k] in " \t\n":
            k += 1
        if k < len(testo) and testo[k] == "(":
            fine = parentesi_bilanciate(testo, k)
            risultato[nome] = re.sub(r"\s+", " ", testo[k + 1:fine]).strip()
            i = fine + 1
        else:
            risultato[nome] = ""
            i = j
    return risultato, testo[i:], i


def valore(args, chiave=None):
    """Estrae un valore da argomenti di annotazione: path="x", value={"a","b"}, "x"."""
    if not args:
        return None
    if chiave:
        m = re.search(r"\b%s\s*=\s*(\{[^}]*\}|\"(?:[^\"\\]|\\.)*\"|[\w.]+)" % chiave, args)
        if not m:
            return None
        args = m.group(1)
    elif "=" in args.split('"')[0]:
        return None
    stringhe = re.findall(r'"((?:[^"\\]|\\.)*)"', args)
    if stringhe:
        return stringhe if len(stringhe) > 1 else stringhe[0]
    return args.strip()


def percorso_mapping(args):
    for k in ("path", "value"):
        v = valore(args, k)
        if v is not None:
            return v
    return valore(args) or ""


def main():
    a = argomenti(__doc__)
    entita, endpoint, componenti, speciali, eccezioni = [], [], [], [], []

    test = []
    for rel in percorsi(a.radice, {".java"}):
        if e_test(rel):
            test.append(rel)
            continue
        testo = senza_commenti_c(leggi(a.radice, rel))
        pacchetto = re.search(r"^\s*package\s+([\w.]+)\s*;", testo, re.M)
        pacchetto = pacchetto.group(1) if pacchetto else ""
        for mc in re.finditer(r"\b(?:public\s+|abstract\s+|final\s+)*(class|interface|enum)\s+(\w+)", testo):
            classe = mc.group(2)
            ann_classe = annotazioni_prima(testo, mc.start())
            apre = testo.find("{", mc.end())
            if apre < 0:
                continue
            chiude = parentesi_bilanciate(testo, apre, "{", "}")
            corpo = testo[apre + 1:chiude]
            base = apre + 1
            qualificato = "%s.%s" % (pacchetto, classe) if pacchetto else classe
            dove = "%s:%d" % (rel, riga_di(testo, mc.start()))

            # metodi e campi di primo livello (profondità 0 nel corpo della classe)
            membri = []
            livello, inizio = 0, 0
            for i, c in enumerate(corpo):
                if c == "{":
                    if livello == 0:
                        membri.append((inizio, i, True))
                    livello += 1
                elif c == "}":
                    livello -= 1
                    if livello == 0:
                        inizio = i + 1
                elif c == ";" and livello == 0:
                    membri.append((inizio, i, False))
                    inizio = i + 1

            if {"Entity", "Embeddable", "MappedSuperclass"} & set(ann_classe):
                e = {"classe": qualificato, "origine": dove,
                     "tipo": sorted({"Entity", "Embeddable", "MappedSuperclass"} & set(ann_classe))[0],
                     "tabella": valore(ann_classe.get("Table", ""), "name") or "",
                     "campi": [], "query": []}
                for q in re.finditer(r"@NamedQuery\s*\(\s*name\s*=\s*\"([^\"]+)\"\s*,\s*query\s*=\s*\"([^\"]+)\"",
                                     testo):
                    e["query"].append({"nome": q.group(1), "jpql": q.group(2)})
                for ini, fin, blocco in membri:
                    if blocco:
                        continue
                    ann, decl, scarto = annotazioni_testa(corpo[ini:fin])
                    m = re.match(r"\s*(?:(?:private|protected|public|transient|volatile|final)\s+)*"
                                 r"([\w.<>,\[\] ?]+?)\s+(\w+)\s*(?:=.*)?$", decl, re.S)
                    if not m or re.search(r"\bstatic\b", decl.split("=")[0]):
                        continue
                    campo = {"nome": m.group(2), "tipo": re.sub(r"\s+", "", m.group(1)),
                             "riga": riga_di(testo, base + ini + scarto + len(decl) - len(decl.lstrip()))}
                    col = ann.get("Column") or ann.get("JoinColumn")
                    if col is not None:
                        campo["colonna"] = valore(col, "name") or ""
                        if re.search(r"nullable\s*=\s*false", col):
                            campo["obbligatorio"] = True
                        lun = re.search(r"length\s*=\s*(\d+)", col)
                        if lun:
                            campo["lunghezza"] = int(lun.group(1))
                    if "Basic" in ann and re.search(r"optional\s*=\s*false", ann["Basic"]):
                        campo["obbligatorio"] = True
                    for rel_ann in ("Id", "EmbeddedId", "Version", "Lob", "Temporal", "Enumerated", "Transient",
                                    "ManyToOne", "OneToMany", "OneToOne", "ManyToMany", "GeneratedValue",
                                    "NotNull", "Size", "Pattern", "Min", "Max"):
                        if rel_ann in ann:
                            campo.setdefault("annotazioni", {})[rel_ann] = ann[rel_ann]
                    e["campi"].append(campo)
                entita.append(e)

            stereotipi = sorted(STEREOTIPI & set(ann_classe))
            base_path = ""
            if "RequestMapping" in ann_classe:
                base_path = percorso_mapping(ann_classe["RequestMapping"])
            elif "Path" in ann_classe:
                base_path = valore(ann_classe["Path"]) or ""
            if isinstance(base_path, list):
                base_path = base_path[0]

            for ini, fin, blocco in membri:
                if not blocco:
                    continue
                ann, firma, scarto = annotazioni_testa(corpo[ini:fin])
                m = re.match(r"\s*((?:(?:public|protected|private|static|final|synchronized|abstract|default|@[\w.]+)\s+)*"
                             r"(?:<[^>]*>\s*)?[\w.<>,\[\] ?]+?\s+)?(\w+)\s*\(", firma, re.S)
                if not m or m.group(2) in ("if", "for", "while", "switch", "catch", "synchronized", "new",
                                           "return", "class", "interface", "enum", "static"):
                    continue
                metodo = m.group(2)
                riga = riga_di(testo, base + ini + scarto + len(firma) - len(firma.lstrip()))
                pubblico = bool(re.match(r"\s*(?:\w+\s+)*?public\b", firma))
                par_ini = firma.find("(", m.end(2))
                parametri = firma[par_ini + 1:parentesi_bilanciate(firma, par_ini)]
                parametri = re.sub(r"\s+", " ", parametri).strip()

                http, path_m = None, None
                for nome_ann, verbo in METODI_HTTP.items():
                    if nome_ann in ann:
                        http = verbo
                        path_m = percorso_mapping(ann[nome_ann]) if nome_ann.endswith("Mapping") else ""
                if "RequestMapping" in ann:
                    path_m = percorso_mapping(ann["RequestMapping"])
                    mm = re.search(r"RequestMethod\.(\w+)", ann["RequestMapping"])
                    http = mm.group(1) if mm else "QUALSIASI"
                if "Path" in ann and http:
                    path_m = valore(ann["Path"]) or ""
                if http and ({"RestController", "Controller"} & set(ann_classe) or "Path" in ann_classe):
                    if isinstance(path_m, list):
                        path_m = ",".join(path_m)
                    endpoint.append({
                        "metodo_http": http,
                        "percorso": "/" + "/".join(x.strip("/") for x in (base_path, path_m or "") if x and x.strip("/")),
                        "classe": qualificato, "funzione": metodo, "parametri": parametri,
                        "sicurezza": {k: ann[k] for k in sorted(SICUREZZA & set(ann))},
                        "origine": "%s:%d" % (rel, riga)})
                for k in sorted({"Scheduled", "Transactional", "EventListener", "Async", "JmsListener",
                                 "KafkaListener", "RabbitListener"} & set(ann)):
                    speciali.append({"annotazione": k, "argomenti": ann[k], "classe": qualificato,
                                     "funzione": metodo, "origine": "%s:%d" % (rel, riga)})
                if stereotipi and pubblico and not http:
                    componenti.append({"classe": qualificato, "stereotipi": stereotipi, "funzione": metodo,
                                       "parametri": parametri, "origine": "%s:%d" % (rel, riga)})
            if stereotipi and not any(c["classe"] == qualificato for c in componenti):
                componenti.append({"classe": qualificato, "stereotipi": stereotipi, "funzione": "",
                                   "parametri": "", "origine": dove})

        for m in re.finditer(r"throw\s+new\s+(\w+)\s*\(\s*\"((?:[^\"\\]|\\.)*)\"", testo):
            eccezioni.append({"eccezione": m.group(1), "messaggio": m.group(2),
                              "origine": "%s:%d" % (rel, riga_di(testo, m.start()))})

    dati = {"entita": entita, "endpoint": sorted(endpoint, key=lambda x: (x["percorso"], x["metodo_http"], x["origine"])),
            "componenti": componenti, "speciali": speciali, "eccezioni": eccezioni, "test": test}
    scrivi_json(os.path.join(a.uscita, "java.json"), dati)

    md = ["# Inventario Java", "", "## Entità", ""]
    for e in entita:
        md += ["### %s → %s" % (e["classe"].split(".")[-1], e["tabella"] or "(nessuna tabella)"),
               "", "Origine: `%s`; %d query nominate" % (e["origine"], len(e["query"])), "",
               "| Campo | Tipo | Colonna | Obbl. | Annotazioni |", "|---|---|---|---|---|"]
        for c in e["campi"]:
            md.append("| %s | %s | %s | %s | %s |" % (c["nome"], c["tipo"].replace("|", "/"), c.get("colonna", ""),
                                                   "sì" if c.get("obbligatorio") else "",
                                                   ", ".join(sorted(c.get("annotazioni", {})))))
        md.append("")
    md += ["## Endpoint", "", "| Metodo | Percorso | Classe.funzione | Sicurezza | Origine |", "|---|---|---|---|---|"]
    for x in dati["endpoint"]:
        md.append("| %s | `%s` | %s.%s | %s | `%s` |" % (x["metodo_http"], x["percorso"], x["classe"].split(".")[-1],
                                                     x["funzione"], ", ".join(x["sicurezza"]), x["origine"]))
    md += ["", "## Componenti e metodi pubblici", ""]
    for c in componenti:
        md.append("- %s (%s).%s(%s) `%s`" % (c["classe"].split(".")[-1], ", ".join(c["stereotipi"]),
                                            c["funzione"], c["parametri"][:120], c["origine"]))
    md += ["", "## Annotazioni di comportamento", ""] + [
        "- @%s(%s) %s.%s `%s`" % (s["annotazione"], s["argomenti"], s["classe"].split(".")[-1], s["funzione"],
                                  s["origine"]) for s in speciali]
    md += ["", "## Eccezioni con messaggio", ""] + [
        "- %s: \"%s\" `%s`" % (x["eccezione"], x["messaggio"], x["origine"]) for x in eccezioni]
    md += ["", "## File di test (fonte di esempi)", ""] + ["- `%s`" % t for t in test]
    scrivi_testo(os.path.join(a.uscita, "java.md"), md)


if __name__ == "__main__":
    main()
