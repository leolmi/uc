"""Livello strutturale: file -> dichiarazioni -> clausole -> voci, con file e riga d'origine.

Non interpreta le frasi. Riconosce:
- le intestazioni: `# Tipo: Nome` (dichiarazione), `## Sezione`, `### Sottosezione` (in
  `## Esempi`, un esempio);
- i blocchi del corpo: clausola (`Etichetta: valore`, con le voci dell'elenco che segue),
  elenco senza etichetta, tabella, nota (`> …`), prosa, blocco di codice.

Le etichette si riconoscono con il lessico della classe della dichiarazione (o dell'esempio);
una riga che ha la forma di un'etichetta ma non è nel lessico diventa una clausola con
`property` vuota, che il controllo segnala (ERR11).
"""
import difflib
import re

from .lexicon import read_text

HEADING = re.compile(r'^(#{1,6}) +(.*?)\s*$')
ITEM = re.compile(r'^(-|\d+\.) +(.*)$')
LABEL = re.compile(r'^([A-ZÀ-ÖÙ-Ý][^:"`|]{0,60}?):(?:[ \t]+(.*))?$')


def _indent(t):
    return len(t) - len(t.lstrip(' '))


class Lines:
    """Righe del corpo di una sezione: (numero di riga, testo) senza fine riga."""

    def __init__(self, rows):
        self.rows = rows

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        return self.rows[i]


def _is_blank(t):
    return not t.strip()


def _is_item(t):
    return bool(ITEM.match(t.strip())) and not t.strip().startswith('---')


class LabelMatcher:
    """Riconosce le etichette di una classe con il lessico."""

    def __init__(self, lex, cls):
        entry = lex['classes'].get(cls, {})
        self.cls = cls
        self.labels = {c['label']: c['property'] for c in entry.get('clauses', [])}
        if cls not in ('Example',):
            # Le note valgono per ogni dichiarazione (Declaration.notes), ma sono blocchi `>`.
            pass
        self.patterns = [(re.compile(p['regex']), p['property'], p['label']) for p in entry.get('patterns', [])]
        # Tutte le etichette della lingua: un'etichetta di un'altra classe, o quasi uguale a una
        # nota, è una clausola sconosciuta (ERR11); il resto con i due punti è prosa.
        self.known = sorted({c['label'] for e in lex['classes'].values() for c in e.get('clauses', [])})

    def match(self, text):
        """-> (etichetta, proprietà o None, resto in linea, variabile del modello) o None."""
        m = LABEL.match(text)
        if not m:
            return None
        label = m.group(1).strip() + ':'
        rest = (m.group(2) or '').strip()
        if label in self.labels:
            return label, self.labels[label], rest, None
        for rx, prop, _ in self.patterns:
            pm = rx.match(label)
            if pm:
                return label, prop, rest, pm.group(1)
        if label in self.known or difflib.get_close_matches(label, self.known, n=1, cutoff=0.8):
            return label, None, rest, None
        return None


def parse_list(lines, i, indent):
    items = []
    n = len(lines)
    while i < n:
        ln, t = lines[i]
        if _is_blank(t):
            j = i
            while j < n and _is_blank(lines[j][1]):
                j += 1
            if j < n and _is_item(lines[j][1]) and _indent(lines[j][1]) >= indent and items:
                i = j
                continue
            break
        ind = _indent(t)
        m = ITEM.match(t.strip())
        if m and ind == indent:
            items.append({'line': ln, 'marker': m.group(1), 'text': m.group(2).strip(), 'children': []})
            i += 1
            continue
        if m and ind > indent and items:
            children, i = parse_list(lines, i, ind)
            items[-1]['children'].extend(children)
            continue
        if not m and ind > indent and items:
            items[-1]['text'] += ' ' + t.strip()
            i += 1
            continue
        break
    return items, i


def parse_blocks(lines, matcher):
    """Blocchi del corpo di una sezione."""
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        ln, t = lines[i]
        s = t.strip()
        if not s:
            i += 1
            continue
        if s.startswith('```'):
            j = i + 1
            while j < n and not lines[j][1].strip().startswith('```'):
                j += 1
            blocks.append({'kind': 'code', 'line': ln, 'text': '\n'.join(r[1] for r in lines.rows[i + 1:j])})
            i = j + 1
            continue
        if s.startswith('>'):
            parts = []
            while i < n and lines[i][1].strip().startswith('>'):
                parts.append(lines[i][1].strip()[1:].strip())
                i += 1
            blocks.append({'kind': 'note', 'line': ln, 'text': ' '.join(p for p in parts if p)})
            continue
        if s.startswith('|'):
            rows = []
            while i < n and lines[i][1].strip().startswith('|'):
                cells = [c.strip() for c in _split_row(lines[i][1].strip())]
                if not all(re.fullmatch(r':?-+:?', c) for c in cells if c) or not any(cells):
                    rows.append({'line': lines[i][0], 'cells': cells})
                i += 1
            blocks.append({'kind': 'table', 'line': ln, 'header': rows[0]['cells'] if rows else [],
                           'rows': rows[1:]})
            continue
        if _is_item(t):
            items, i = parse_list(lines, i, _indent(t))
            blocks.append({'kind': 'list', 'line': ln, 'items': items})
            continue
        lab = matcher.match(s) if _indent(t) == 0 else None
        if lab:
            label, prop, rest, var = lab
            i += 1
            # Continuazione del valore in linea.
            while rest and i < n:
                nt = lines[i][1]
                ns = nt.strip()
                if not ns or _is_item(nt) or ns.startswith(('>', '|', '```')) or matcher.match(ns):
                    break
                rest += ' ' + ns
                i += 1
            # Elenco che segue l'etichetta (anche dopo righe vuote, se l'etichetta non ha valore).
            j = i
            if not rest:
                while j < n and _is_blank(lines[j][1]):
                    j += 1
            items = []
            if j < n and _is_item(lines[j][1]):
                items, i = parse_list(lines, j, _indent(lines[j][1]))
            elif not rest:
                # `Testo:` seguito, senza righe vuote, da un paragrafo: il paragrafo è il valore.
                while i < n:
                    nt = lines[i][1]
                    ns = nt.strip()
                    if not ns or ns.startswith(('>', '|', '```')) or (_indent(nt) == 0 and matcher.match(ns)):
                        break
                    rest = (rest + ' ' + ns).strip()
                    i += 1
            block = {'kind': 'clause', 'line': ln, 'label': label, 'property': prop, 'inline': rest,
                     'items': items}
            if var is not None:
                block['variable'] = var
            blocks.append(block)
            continue
        parts = []
        while i < n:
            nt = lines[i][1]
            ns = nt.strip()
            if not ns or (parts and (_is_item(nt) or ns.startswith(('>', '|', '```')))):
                break
            if parts and _indent(nt) == 0 and matcher.match(ns):
                break
            parts.append(ns)
            i += 1
        blocks.append({'kind': 'prose', 'line': ln, 'text': ' '.join(parts)})
    return blocks


def _split_row(row):
    """Celle di una riga di tabella; `\\|` non separa."""
    row = row.strip()
    if row.startswith('|'):
        row = row[1:]
    if row.endswith('|') and not row.endswith('\\|'):
        row = row[:-1]
    return [c.replace('\\|', '|') for c in re.split(r'(?<!\\)\|', row)]


def split_headings(text):
    """-> preambolo e intestazioni: [(livello, titolo, riga, righe del corpo)]."""
    rows = text.split('\n')
    out = []
    pre = []
    cur = None
    fence = False
    for k, r in enumerate(rows, 1):
        r = r.rstrip('\r')
        if r.strip().startswith('```'):
            fence = not fence
        m = HEADING.match(r) if not fence else None
        if m:
            cur = [len(m.group(1)), m.group(2), k, []]
            out.append(cur)
            continue
        (cur[3] if cur else pre).append((k, r))
    return pre, out


def examples_titles(lex):
    """Titoli delle sezioni di esempi nella lingua del lessico (`## Esempi`)."""
    return {s['label'][3:] for c in lex['classes'].values() for s in c.get('subsections', [])
            if s['property'] == 'examples'}


def parse_file(path, rel, lex):
    """-> {'file', 'declarations': [...]}: dichiarazioni con sezioni ed esempi."""
    text = read_text(path)
    pre, heads = split_headings(text)
    decls = []
    current = None
    section = None
    for level, title, line, body in heads:
        if level == 1:
            kw, _, name = title.partition(':')
            info = lex['declarations'].get(kw.strip())
            cls = info['class'] if info else None
            current = {'class': cls, 'keyword': kw.strip(), 'name': name.strip() or None, 'file': rel,
                       'line': line, 'blocks': [], 'sections': []}
            if cls is None:
                current['unknownHeading'] = title
            matcher = LabelMatcher(lex, cls or '')
            current['blocks'] = parse_blocks(Lines(body), matcher)
            decls.append(current)
            section = None
            continue
        if current is None:
            continue
        if level == 2:
            matcher = LabelMatcher(lex, current['class'] or '')
            section = {'title': title, 'line': line, 'blocks': parse_blocks(Lines(body), matcher),
                       'subsections': []}
            current['sections'].append(section)
            continue
        if section is None:
            section = {'title': '', 'line': line, 'blocks': [], 'subsections': []}
            current['sections'].append(section)
        cls = 'Example' if section['title'] in examples_titles(lex) else (current['class'] or '')
        section['subsections'].append({'title': title, 'line': line, 'level': level,
                                       'blocks': parse_blocks(Lines(body), LabelMatcher(lex, cls))})
    return {'file': rel, 'preamble': [r for r in pre if r[1].strip()], 'declarations': decls}
