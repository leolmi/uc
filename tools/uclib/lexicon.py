"""Lessico: il ponte tra le parole chiave di una lingua e gli identificatori dell'ontologia.

Il lessico non si scrive a mano: si ricava dalle tabelle di `docs/07-ontology.md`, che sono la
fonte (colonna "Parola chiave (it)" e, per regole ed effetti, colonna "Forma (it)").
`build()` produce il dizionario salvato in `tools/lexicon/<codice>.json`; il test
`test_lexicon_in_sync` controlla che il file salvato coincida con l'ontologia.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
REPO = os.path.dirname(TOOLS)
ONTOLOGY = os.path.join(REPO, 'docs', '07-ontology.md')
LEXICON_DIR = os.path.join(TOOLS, 'lexicon')

# Nome della lingua come si scrive in `Lingua:` -> codice del file di lessico.
LANGUAGES = {'italiano': 'it'}


def read_text(path):
    # `utf-8-sig`: i file salvati con BOM (editor e PowerShell su Windows) si leggono uguali.
    with open(path, encoding='utf-8-sig') as f:
        return f.read()


def write_text(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)

TICK = re.compile(r'`([^`]+)`')
CLASS_HEAD = re.compile(r'^### (\w+)(?: — (.*))?$')


def _cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def _classify(span):
    """Tipo di una parola chiave scritta tra apici inversi nella tabella."""
    if span.startswith('### ') or span == ':':
        return None  # il nome di un esempio, gestito dal parser; `:` è solo un separatore
    if span.startswith('…'):
        return 'phrase'
    if span.startswith('## '):
        return 'subsection'
    if span.startswith('# '):
        return 'declaration'
    if span.endswith(':') and ('<' in span or '…' in span):
        return 'pattern'
    if span.endswith(':') and not span.startswith('…'):
        return 'clause'
    return 'phrase'


def pattern_regex(label):
    """`Se <esito>:` -> regex che riconosce l'etichetta e cattura la parte variabile."""
    out, i = '^', 0
    for m in re.finditer(r'<[^>]+>|…', label):
        out += re.escape(label[i:m.start()]) + '(.+?)'
        i = m.end()
    return out + re.escape(label[i:]) + '$'


def build(path=ONTOLOGY):
    lines = read_text(path).split('\n')
    declarations = {}
    classes = {}
    forms = {}
    values = {}
    names = {}
    current = None
    header = None
    for raw in lines:
        line = raw.rstrip()
        m = CLASS_HEAD.match(line)
        if m:
            current, header = m.group(1), None
            if m.group(2):
                # `### Attribute — attributo o relazione`: il nome della classe nella lingua del lessico.
                names[current] = re.sub(r'\s*\(.*?\)|,.*$', '', m.group(2)).strip()
            continue
        if line.startswith('## '):
            current, header = None, None
            continue
        if not line.startswith('|'):
            header = None if not line.strip() else header
            continue
        cells = _cells(line)
        if header is None:
            header = cells
            continue
        if set(''.join(cells)) <= set('-: '):
            continue
        # Tabella delle dichiarazioni (§2): coppie classe | parola chiave.
        if header[:2] == ['Classe', 'Dichiarazione (it)']:
            for k in range(0, len(cells) - 1, 2):
                cls, kw = TICK.findall(cells[k]), TICK.findall(cells[k + 1])
                if cls and kw:
                    word = kw[0][2:].rstrip(':').strip()
                    declarations[word] = {'class': cls[0], 'named': kw[0].endswith(':')}
            continue
        if current is None:
            continue
        if header[0] == 'Sottoclasse':
            sub, spans = TICK.findall(cells[0]), TICK.findall(cells[1])
            for k, name in enumerate(sub):
                # `Increase` / `Decrease` | `aumenta di`, `diminuisce di`: si accoppiano per posizione.
                own = [spans[k]] if len(sub) > 1 and len(sub) == len(spans) else spans
                forms.setdefault(current, {})[name] = own
            continue
        if header[0] == 'Valore':
            # Insieme chiuso: identificatore | parole della lingua.
            ident = TICK.findall(cells[0])
            if ident:
                values.setdefault(current, {})[ident[0]] = TICK.findall(cells[1])
            continue
        if header[0] != 'Proprietà':
            continue
        prop = TICK.findall(cells[0])
        if not prop:
            continue
        entry = classes.setdefault(current, {'clauses': [], 'subsections': [], 'patterns': [], 'phrases': []})
        card = cells[2] if len(cells) > 2 else ''
        typ = cells[3] if len(cells) > 3 else ''
        for span in TICK.findall(cells[1]):
            kind = _classify(span)
            if kind is None or kind == 'declaration':
                continue
            label = span
            if kind == 'phrase' and re.match(r'^[A-ZÈ][^:]*: ', span):
                # `Dato: come in "<nome>"`: un'etichetta seguita da una forma fissa.
                label, rest = span.split(': ', 1)
                entry['phrases'].append({'text': rest, 'property': prop[0], 'after': label + ':'})
                if not any(c['label'] == label + ':' for c in entry['clauses']):
                    entry['clauses'].append({'label': label + ':', 'property': prop[0], 'card': card, 'type': typ})
                continue
            item = {'label': label, 'property': prop[0], 'card': card, 'type': typ}
            if kind == 'clause':
                entry['clauses'].append(item)
            elif kind == 'subsection':
                entry['subsections'].append(item)
            elif kind == 'pattern':
                item['regex'] = pattern_regex(label)
                entry['patterns'].append(item)
            else:
                entry['phrases'].append({'text': span, 'property': prop[0]})
    return {
        'language': 'italiano',
        'source': 'docs/07-ontology.md',
        'declarations': dict(sorted(declarations.items())),
        'classes': dict(sorted(classes.items())),
        'forms': dict(sorted(forms.items())),
        'values': dict(sorted(values.items())),
        'names': dict(sorted(names.items())),
    }


def dumps(lex):
    return json.dumps(lex, ensure_ascii=False, indent=1, sort_keys=False) + '\n'


def path_for(code):
    return os.path.join(LEXICON_DIR, code + '.json')


def load(language='italiano'):
    code = LANGUAGES.get(language.strip().lower())
    if not code:
        raise ValueError('lingua senza lessico: %s' % language)
    return json.loads(read_text(path_for(code)))


def write(code='it'):
    os.makedirs(LEXICON_DIR, exist_ok=True)
    write_text(path_for(code), dumps(build()))
