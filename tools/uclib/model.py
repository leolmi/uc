"""Livello semantico deterministico: dal risultato strutturale al modello dell'ontologia.

Ricava, senza interpretare le condizioni:
- i termini definiti (nomi delle dichiarazioni, attributi, capacità, condizioni nominate,
  alias e plurali dichiarati) e i riferimenti ai termini nel testo;
- gli attributi (tipo, cardinalità, facoltativo, unico, assegnato dal sistema, formato);
- il tipo di ogni regola e di ogni effetto dalla forma della frase, i messaggi di rifiuto;
- gli esempi (stato, azione eseguita, esito, tabella di casi, riuso dello stato);
- le voci di `Permette:` delle schermate, con le conferme;
- le informazioni del programma (`uc.md`).

Ciò che resta da interpretare (le condizioni, le espressioni) rimane testo: lo tradurrà in
forma canonica l'interpretazione assistita, in `uc.lock`.
"""
import os
import re

from . import lexicon as lexmod
from . import structure
from .lexicon import read_text

QUOTED = re.compile(r'"(?:[^"\\]|\\.)*"|«[^»]*»')
WORD = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+")
# Clausole che non si controllano per i termini non definiti: impostazioni, o definizioni di termini.
TERM_RANK = ['Concept', 'Value', 'Actor', 'Action', 'Query', 'Procedure', 'Reaction', 'Message', 'ExternalSystem',
             'Capability', 'ExposedService', 'Screen', 'Path', 'Attribute', 'NamedCondition', 'Input', 'LocalName',
             'Module', 'Program', 'Layout', 'Window', 'Style', 'Profile']
# Organizzano la lettura (03 §11.4): nessun valore sul comportamento, e il nome è un titolo, non un termine.
READING = {'Feature', 'Task'}
# Le loro clausole che citano dichiarazioni per nome, con la classe citata.
CITES = {'queries': 'Query', 'actions': 'Action', 'reactions': 'Reaction', 'services': 'ExposedService'}
# Nomi propri: si citano solo come sono dichiarati, mai al plurale (l'Azione Saluta non è "Saluti").
PROPER_NAMES = {'Program', 'Module', 'Action', 'Query', 'Procedure', 'Reaction', 'Message', 'ExternalSystem',
                'ExposedService', 'Screen', 'Path', 'Layout', 'Window', 'Style', 'Profile'}
NOT_NORMATIVE = {'version', 'ucVersion', 'language', 'conventions', 'knownLayouts', 'knownProfiles', 'modules',
                 'capabilities'}
_CTX = {'examples': set(), 'intent': set(), 'values': {}, 'kinds': {}}


# Le forme delle frasi si compilano dal lessico (tabelle Valore dell'ontologia): qui non c'è
# nessuna parola della lingua del programma, solo la struttura delle forme.
F = {}
NL = r"(?![\wÀ-ÿ])"   # fine di parola
BL = r"(?<![\wÀ-ÿ])"  # inizio di parola
STR = r'"(?:[^"\\]|\\.)*"'
PLACEHOLDER = re.compile(r'\{([^{}]+)\}')
CARDS = {'atMostOne': '0..1', 'oneOrMore': '1..*', 'zeroOrMore': '0..*', 'twoOrMore': '2..*'}
QUALIFIERS = ['optional', 'unique', 'assignedBySystem', 'format', 'partOf', 'aliases', 'plural']


def words(cls, ident):
    return _CTX['values'].get(cls, {}).get(ident, [])


def alt(ws):
    """Alternativa fra parole, senza distinguere maiuscole; dopo un apostrofo non serve lo spazio."""
    parts = [re.escape(w) + ('' if w.endswith("'") else NL) for w in sorted(set(ws), key=len, reverse=True)]
    return '(?i:%s)' % '|'.join(parts) if parts else '(?!)'


def _pattern(w):
    """`da <N> a <M>` -> regex con un gruppo numerico per ogni segnaposto."""
    out, i = '', 0
    for m in re.finditer(r'<[^>]+>', w):
        out += re.escape(w[i:m.start()]) + r'(\d+)'
        i = m.end()
    return '(?i:' + out + re.escape(w[i:]) + ')'


def _label(lex, cls, prop):
    for c in lex['classes'].get(cls, {}).get('clauses', []):
        if c['property'] == prop:
            return c['label']
    return None


def use_lexicon(lex):
    """Prepara il parser per la lingua del lessico."""
    _CTX['examples'] = structure.examples_titles(lex)
    _CTX['values'] = lex.get('values', {})
    # Le parole che dichiarano un tipo (`Schermata`, `Servizio esposto`): premesse a un nome dicono quale si intende.
    _CTX['kinds'] = {tuple(w.lower() for w in WORD.findall(k)): v['class']
                     for k, v in lex.get('declarations', {}).items() if v['named']}
    _CTX['intent'] = {s['label'][3:] for s in lex['classes'].get('Program', {}).get('subsections', [])
                      if s['property'] == 'intent'}
    g = lambda i: alt(words('Grammar', i))  # noqa: E731
    F.update({k: g(v) for k, v in (('indef', 'indefiniteArticle'), ('def', 'definiteArticle'), ('of', 'of'),
                                   ('ofArt', 'ofArticle'), ('to', 'toArticle'), ('and', 'and'), ('with', 'with'),
                                   ('every', 'every'), ('new', 'new'), ('as', 'as'), ('yes', 'yes'))})
    F['endings'] = ''.join(words('Grammar', 'inflectionEnding'))
    F['stemDrop'] = tuple(words('Grammar', 'stemDrop'))
    F['plurals'] = [tuple(p.split('>', 1)) for p in words('Grammar', 'pluralEnding')]
    F['card'] = {w.lower(): ident for ident in CARDS for w in words('Attribute', ident)}
    F['range'] = [_pattern(w) for w in words('Attribute', 'range')]
    F['article'] = re.compile(r'^(?:(?P<card>%s)\s*|(?P<range>%s)\s*|(?P<one>%s)\s*)' % (
        alt(F['card']), '|'.join(F['range']) or '(?!)', F['indef']))
    F['quals'] = [(q, re.compile(alt(words('Attribute', q)))) for q in QUALIFIERS]
    F['plural'] = re.compile(alt(words('Attribute', 'plural')) + r'\s*([^,)]+)')
    F['inputAlias'] = re.compile(BL + alt(words('Input', 'alias')) + r'\s+([A-ZÀ-Ý][^,.;]*)')
    F['rejection'] = re.compile(r',?\s*%s\s*(%s)\.?\s*$' % (alt(words('Precondition', 'otherwise')), STR), re.S)
    r = lambda i: alt(words('Rule', i))  # noqa: E731
    F['copula'] = r('copula')
    F['expectation'] = re.compile('^' + r('expectation'))
    F['constraint'] = re.compile(BL + r('constraint'))
    F['change'] = re.compile(BL + r('change'))
    F['named'] = re.compile(r'^%s\s*(?P<subject>.+?)\s+%s\s+(?P<term>.+?)\s+%s\s+(?P<cond>.+)$' % (
        F['indef'], F['copula'], r('when')), re.S)
    F['derived'] = re.compile(r'^%s\s*(.+?)\s+%s\s*(?:(?:%s|%s|%s)\s*)*[A-ZÀ-Ý]\S*\s+%s' % (
        F['def'], F['ofArt'], F['indef'], F['every'], F['new'], F['copula']))
    F['effects'] = [(ident[0].upper() + ident[1:], alt(ws)) for ident, ws in _CTX['values'].get('Effect', {}).items()]
    F['outcomes'] = re.escape(_label(lex, 'Capability', 'outcomes') or 'outcomes:')
    F['anyone'] = re.compile('^' + alt(words('Action', 'anyone')))
    F['let'] = re.compile(r'^%s\s+(?:%s\s*)?([A-ZÀ-Ý]\S*(?: [a-zà-ù]+ [A-ZÀ-Ý]\S*)*)' % (
        alt(words('Procedure', 'let')), F['def']))
    F['schedule'] = re.compile(r'^%s\s+(?:%s|\d+)' % (F['every'], alt(words('Reaction', 'scheduleUnit'))))
    F['navigate'] = re.compile(r'^%s\s+(.+?)(?:[,;.]|$)' % alt(words('Screen', 'navigate')))
    c = lambda i: alt(words('Confirmation', i))  # noqa: E731
    F['confirm'] = re.compile(r'%s\s*(%s)(?:,?\s*%s\s+([^;]+))?' % (c('withConfirmation'), STR, c('if')))
    F['warnings'] = re.compile(c('withWarnings'))
    F['warning'] = re.compile(r'^(%s),?\s*(?:%s\s+(.+))?$' % (STR, c('if')))
    F['choices'] = re.compile(r'%s\s*("[^"]*")\s+%s\s+("[^"]*")' % (c('withChoices'), F['and']))
    e = lambda i: alt(words('Example', i))  # noqa: E731
    F['givenFrom'] = re.compile(r'^%s\s*"((?:[^"\\]|\\.)*)"(,\s*%s)?\.?$' % (e('sameAs'), e('andAlso')))
    F['executes'] = re.compile(r'%s%s\s+(.+?)(?:\s+%s|\.$|$)' % (BL, e('executes'), F['with']))
    F['rejected'] = re.compile(r'^%s(?:\s+%s\s*(%s))?\.?$' % (e('rejected'), F['with'], STR))
    F['returned'] = re.compile(r'^%s\s+(.+?)\.?$' % e('returned'))


def value_of(cls, text):
    """Identificatore della tabella Valore di `cls` la cui parola apre `text` (la più lunga), o None."""
    low = (text or '').strip().lower()
    best, size = None, 0
    for ident, words in _CTX['values'].get(cls, {}).items():
        for w in words:
            stem = re.split(r'<|…', w)[0].strip().lower()
            if stem and len(stem) > size and re.match(re.escape(stem) + r'(?![a-zà-ÿ])', low):
                best, size = ident, len(stem)
    return best
DECL_ORDER = ['Program', 'Module', 'Concept', 'Value', 'Actor', 'Action', 'Reaction', 'Procedure', 'Query',
              'Message', 'ExternalSystem', 'ExposedService', 'Screen', 'Path', 'Feature', 'Task',
              'GuaranteeBlock', 'Layout', 'Window', 'Style', 'Profile']


# ---------------------------------------------------------------- termini


def word_key(w):
    """Chiave di confronto di una parola: minuscola, senza le desinenze del lessico (Socio/Soci, Copia/Copie)."""
    k = w.lower().rstrip(F['endings'])
    if k.endswith(F['stemDrop']):
        k = k[:-1]
    return k or w.lower()


def term_key(text):
    return tuple(word_key(w) for w in WORD.findall(text))


def _same_word(a, b):
    """Stessa parola, o l'una plurale regolare dell'altra (desinenze `pluralEnding` del lessico)."""
    a, b = a.lower(), b.lower()
    if a == b:
        return True
    for sing, plur in F['plurals']:
        for x, y in ((a, b), (b, a)):
            if x.endswith(sing) and x[:len(x) - len(sing)] + plur == y:
                return True
    return False


def same_name(a, b):
    """Due nomi sono lo stesso termine se ogni parola è uguale o è il plurale regolare dell'altra."""
    wa, wb = WORD.findall(a), WORD.findall(b)
    return len(wa) == len(wb) and all(_same_word(x, y) for x, y in zip(wa, wb))


def strip_literals(text):
    """Toglie testi tra virgolette, codice e segnaposto, che non contengono riferimenti."""
    text = QUOTED.sub(lambda m: ' ' * len(m.group(0)), text)
    text = re.sub(r'`[^`]*`', lambda m: ' ' * len(m.group(0)), text)
    return re.sub(r'<[^>]*>', lambda m: ' ' * len(m.group(0)), text)


class Terms:
    def __init__(self):
        self.defs = {}  # chiave -> {'text', 'definedBy': [...]}
        self.maxlen = 1

    def define(self, text, cls, owner, file, line, **extra):
        text = text.strip().rstrip('.').strip()
        key = term_key(text)
        if not key:
            return
        entry = self.defs.setdefault(key, {'text': text, 'definedBy': [], 'rank': 99})
        # Più definizioni con la stessa chiave (Sala, Sale): il testo è quello della più importante.
        rank = TERM_RANK.index(cls) if cls in TERM_RANK else len(TERM_RANK)
        if rank < entry['rank']:
            entry['text'], entry['rank'] = text, rank
        d = {'class': cls, 'owner': owner, 'file': file, 'line': line}
        d.update(extra)
        if d not in entry['definedBy']:
            entry['definedBy'].append(d)
            entry.setdefault('names', []).append((text, d))
        self.maxlen = max(self.maxlen, len(key))

    def clashes(self):
        """Nomi diversi con la stessa chiave che non sono l'uno il plurale dell'altro (Saluta, Saluto)."""
        for entry in self.defs.values():
            names, out = entry.get('names', []), []
            plurals = entry.get('plurals', set())
            for i, (a, da) in enumerate(names):
                for b, db in names[i + 1:]:
                    if same_name(a, b) or a in plurals or b in plurals:
                        continue
                    out.append({'names': [a, b], 'at': [{k: d[k] for k in ('class', 'file', 'line')} for d in (da, db)]})
            if out:
                entry['clashes'] = out

    def declared(self, name, cls):
        """(termine, nome dichiarato) della dichiarazione di classe `cls` con quel nome, o None."""
        entry = self.defs.get(term_key(name), {})
        written = ' '.join(name.split()).lower()
        return next(((entry['text'], own) for own, d in entry.get('names', [])
                     if d['class'] == cls and own.lower() == written), None)

    def alias(self, alias, of_text):
        key = term_key(of_text)
        if key == term_key(alias) and key in self.defs:
            # Plurale irregolare con la stessa chiave (Uovo, Uova): non è un nome in conflitto.
            self.defs[key].setdefault('plurals', set()).add(alias.strip())
        if key in self.defs:
            self.defs.setdefault(term_key(alias), {'text': alias, 'definedBy': [], 'rank': 99, 'aliasOf': self.defs[key]['text']})
            self.maxlen = max(self.maxlen, len(term_key(alias)))

    def visible(self, key, scope):
        """Un termine locale (ingresso, nome di un procedimento) vale solo nel suo elemento."""
        entry = self.defs.get(key)
        if not entry:
            return False
        if not entry['definedBy']:
            return True
        return any(d.get('scope') in (None, scope) for d in entry['definedBy'])

    @staticmethod
    def _written(entry, text):
        """La forma scritta, se esclude qualche definizione: un nome proprio dichiarato in un'altra forma."""
        text = ' '.join(text.split())
        for name, d in entry.get('names', []):
            if d['class'] in PROPER_NAMES and name.lower() != text.lower():
                return text
        return None

    def _qualified(self, text, toks, i):
        """`Schermata Allenamenti`: un tipo premesso al nome di una sua dichiarazione -> (chiave, classe, parole
        del tipo, parole del nome), o None. I nomi propri valgono solo nella forma dichiarata."""
        for n in range(min(max(map(len, _CTX['kinds']), default=0), len(toks) - i - 1), 0, -1):
            cls = _CTX['kinds'].get(tuple(t[0].lower() for t in toks[i:i + n]))
            if not cls or not toks[i + n][0][0].isupper():
                continue
            for size in range(min(self.maxlen, len(toks) - i - n), 0, -1):
                last = toks[i + n + size - 1]
                if not re.fullmatch(r'[^.,;:()"]*', text[toks[i][1]:last[1]]):
                    continue
                key = tuple(word_key(t[0]) for t in toks[i + n:i + n + size])
                name = ' '.join(t[0] for t in toks[i + n:i + n + size]).lower()
                for own, d in self.defs.get(key, {}).get('names', []):
                    if d['class'] == cls and (cls not in PROPER_NAMES or
                                              ' '.join(WORD.findall(own)).lower() == name):
                        return key, cls, n, size
        return None

    def find(self, text, scope=None, written=False):
        """-> (riferimenti, non risolti): [(termine, posizione)], [(parola, posizione)]. Con `written` ogni
        riferimento ha anche la forma scritta, quando conta per scegliere fra le definizioni (`_written`), e la
        classe, se il testo la dice (`la Schermata Allenamenti`)."""
        clean = strip_literals(text)
        toks = [(m.group(0), m.start()) for m in WORD.finditer(clean)]
        refs, unresolved = [], []
        i = 0
        while i < len(toks):
            w, pos = toks[i]
            if not w[0].isupper():
                i += 1
                continue
            hit, cls = None, None
            qualified = self._qualified(text, toks, i)
            if qualified:
                key, cls, skip, size = qualified
                hit = (key, size)
                i += skip
            for size in range(0 if hit else min(self.maxlen, len(toks) - i), 0, -1):
                key = tuple(word_key(t[0]) for t in toks[i:i + size])
                if self.visible(key, scope):
                    hit = (key, size)
                    break
            if hit:
                entry = self.defs[hit[0]]
                if written:
                    end = toks[i + hit[1] - 1][1] + len(toks[i + hit[1] - 1][0])
                    refs.append((entry.get('aliasOf') or entry['text'], pos, self._written(entry, clean[toks[i][1]:end]), cls))
                else:
                    refs.append((entry.get('aliasOf') or entry['text'], pos))
                i += hit[1]
                continue
            before = clean[:pos].rstrip()
            initial = not before or before[-1] in '.:;!?(' or before.endswith('- ')
            if not initial and not w.isdigit() and not (len(w) > 1 and w.isupper()):
                unresolved.append((w, pos))
            i += 1
        return refs, unresolved


# ---------------------------------------------------------------- testo delle clausole


def item_texts(items, depth=0):
    for it in items:
        yield it, depth
        yield from item_texts(it['children'], depth + 1)


def clause_value(block):
    """Valore di una clausola: testo in linea e voci, con le righe."""
    v = {'line': block['line']}
    if block['inline']:
        v['text'] = block['inline']
    if block['items']:
        v['items'] = [_item(it) for it in block['items']]
    if 'variable' in block:
        v['variable'] = block['variable']
    return v


def _item(it):
    d = {'line': it['line'], 'text': it['text']}
    if it['children']:
        d['items'] = [_item(c) for c in it['children']]
    return d


def entries(value):
    """Voci di una clausola: le voci dell'elenco, oppure il testo in linea come voce unica."""
    if not value:
        return []
    if 'items' in value:
        return value['items']
    if 'text' in value:
        return [{'line': value['line'], 'text': value['text']}]
    return []


def split_names(text):
    """`Nome e Cognome.` / `Informazione, Soggetto.` -> ['Nome', 'Cognome']."""
    text = text.strip().rstrip('.')
    parts = re.split(r',\s*|\s+%s\s+(?=[A-ZÀ-Ý])' % F['and'], text)
    return [p.strip() for p in parts if p.strip()]


# ---------------------------------------------------------------- forme delle frasi


def rejection(text):
    m = F['rejection'].search(text)
    if not m:
        return text.strip(), None
    msg = m.group(1)[1:-1].replace('\\"', '"')
    return text[:m.start()].strip(), msg


def parse_attribute(text):
    a = {'text': text}
    body, msg = rejection(text)
    if msg is not None:
        a['rejectionMessage'] = msg
    rest = body.strip().rstrip('.')
    m = F['article'].match(rest)
    card = '1'
    if m:
        if m.group('card'):
            card = CARDS[F['card'][m.group('card').lower()]]
        elif m.group('range'):
            card = '%s..%s' % tuple(x for x in m.groups()[2:] if x)[:2]
        rest = rest[m.end():]
    # Nome: fino alla prima parentesi o virgola fuori parentesi.
    depth, cut = 0, len(rest)
    for k, ch in enumerate(rest):
        if ch == '(':
            if depth == 0 and k < cut:
                cut = k
                break
            depth += 1
        elif ch == ',' and depth == 0:
            cut = k
            break
    a['name'] = rest[:cut].strip()
    tail = rest[cut:].strip()
    tm = re.match(r'^\(((?:[^()]|\([^()]*\))*)\)', tail)
    if tm:
        a['type'] = tm.group(1).strip()
        vt = value_of('ValueType', a['type'])
        if vt:
            a['valueType'] = vt
        tail = tail[tm.end():]
    quals = [q.strip() for q in re.split(r',\s*(?![^()]*\))', tail) if q.strip()]
    for q in quals:
        kind, qm = next(((k, rx.match(q)) for k, rx in F['quals'] if rx.match(q)), (None, None))
        val = q[qm.end():].strip() if qm else ''
        if kind == 'optional':
            card = {'1': '0..1', '1..*': '0..*'}.get(card, card)
            a['optional'] = True
        elif kind == 'unique':
            a['unique'] = val or True
        elif kind in ('assignedBySystem', 'partOf'):
            a[kind] = True
        elif kind == 'format':
            a['format'] = val
        elif kind == 'aliases':
            a['aliases'] = [x.strip() for x in val.split(',')]
        elif kind == 'plural':
            a['plural'] = val
        else:
            a.setdefault('qualifiers', []).append(q)
    if 'type' in a:
        pm = F['plural'].search(a['type'])
        if pm:
            a['plural'] = pm.group(1).strip()
    a['cardinality'] = card
    return a


def classify_rule(text):
    body, msg = rejection(text)
    r = {'text': text}
    if msg is not None:
        r['rejectionMessage'] = msg
    low = body.lower()
    m = F['named'].match(body)
    if F['expectation'].match(body):
        r['kind'] = 'Expectation'
    elif m:
        r['kind'] = 'NamedCondition'
        r['subject'] = m.group('subject').strip()
        r['term'] = m.group('term').strip()
        r['condition'] = m.group('cond').strip()
    elif F['constraint'].search(low):
        r['kind'] = 'Constraint'
        r['constraintKind'] = 'change' if F['change'].search(low) else 'invariant'
    elif body.endswith(':'):
        r['kind'] = 'Constraint'
        r['constraintKind'] = 'conditional'
    elif re.search(r'\s%s\s' % F['copula'], body):
        r['kind'] = 'Derivation'
    else:
        r['kind'] = None
    return r


def _effect_marker(text):
    """La sottoclasse dell'effetto: prima le parole che aprono la frase, poi quelle al suo interno."""
    for anchored in (True, False):
        for kind, rx in F['effects']:
            m = re.match(rx, text) if anchored else re.search(BL + rx, text)
            if m:
                return kind, m
    return None, None


def classify_effect(text, terms):
    e = {'text': text, 'kind': None}
    kind, m = _effect_marker(text)
    if kind:
        if True:
            e['kind'] = kind
            rest = text[m.end():]
            if kind == 'Create':
                cm = re.match(r'\s*%s\s*(.+)$' % F['indef'], rest)
                if cm:
                    e['subject'] = cm.group(1).strip().rstrip('.')
            elif kind == 'Set':
                e['value'] = rest.strip().rstrip('.')
            elif kind == 'Request':
                rest = re.sub(r'^\s*%s\s*' % F['to'], '', rest)
                refs, _ = terms.find(rest)
                if refs:
                    e['system'] = refs[0][0]
                cm = re.search(r'%s%s\s+([A-ZÀ-Ý].*?)(?:\s+%s|$)' % (BL, F['of'], F['with']), rest)
                if cm:
                    e['capability'] = cm.group(1).strip().rstrip('.')
    return e


def parse_capabilities(item):
    """`Inserire, Modificare, Eliminare l'informazione.  Esiti: eseguito, rifiutato.`"""
    text = item['text']
    outcomes = []
    om = re.search(BL + F['outcomes'] + r'\s*(.+)$', text)
    if om:
        outcomes = [o.strip() for o in re.split(r',\s*(?![^()]*\))', om.group(1).rstrip('.')) if o.strip()]
        text = text[:om.start()].strip()
    first = re.split(r'\.(?:\s|$)', text, maxsplit=1)[0]
    inputs = None
    cm = re.search(r'\s+%s\s+' % F['with'], first)
    if cm:
        inputs = first[cm.end():]
        first = first[:cm.start()]
    first = re.split(r',\s+(?![A-ZÀ-Ý]\w+[,\s])', first, maxsplit=1)[0].rstrip(' ,')
    vm = re.match(r'^((?:[A-ZÀ-Ý]\w+,\s*)+[A-ZÀ-Ý]\w+)\s+(.+)$', first)
    if vm:
        names = [v.strip() + ' ' + vm.group(2).strip() for v in vm.group(1).split(',')]
    else:
        names = [first.strip()]
    out = []
    for n in names:
        c = {'name': n, 'line': item['line'], 'text': item['text']}
        if inputs:
            c['inputs'] = inputs.strip()
        if outcomes:
            c['outcomes'] = outcomes
        out.append(c)
    return out


def parse_allows(item, terms):
    text = item['text']
    a = {'line': item['line'], 'text': text}
    nm = F['navigate'].match(text)
    if nm:
        a['kind'] = 'Navigation'
        a['target'] = nm.group(1).strip()
        kind = next((k for k, c in _CTX['kinds'].items() if c == 'Screen'), None)
        if kind:
            # `andare alla Schermata Allenamenti`: la destinazione è Allenamenti.
            a['target'] = re.sub(r'^%s\s+(?=[A-ZÀ-Ý])' % r'\s+'.join('(?i:%s)' % re.escape(w) for w in kind), '', a['target'])
    refs, _ = terms.find(text)
    if refs and 'kind' not in a:
        a['targets'] = [r[0] for r in refs]
    conf = {}
    cm = F['confirm'].search(text)
    if cm:
        conf['text'] = cm.group(1)[1:-1]
        if cm.group(2):
            conf['condition'] = cm.group(2).strip().rstrip('.')
    if F['warnings'].search(text):
        conf['warnings'] = []
        for ch in item.get('items', []):
            wm = F['warning'].match(ch['text'])
            if wm:
                w = {'text': wm.group(1)[1:-1], 'line': ch['line']}
                if wm.group(2):
                    w['condition'] = wm.group(2).strip().rstrip('.')
                conf['warnings'].append(w)
    sm = F['choices'].search(text)
    if sm:
        conf['choices'] = [sm.group(1)[1:-1], sm.group(2)[1:-1]]
    if conf:
        a['confirmation'] = conf
    return a


def rejected_message(text):
    """Il messaggio di `rifiutata con "…"`, True senza messaggio, None se il testo non è un rifiuto."""
    rm = F['rejected'].match(text.strip())
    if not rm:
        return None
    return rm.group(1)[1:-1].replace('\\"', '"') if rm.group(1) else True


def parse_example(sub, terms):
    ex = {'name': sub['title'], 'line': sub['line']}
    for b in sub['blocks']:
        if b['kind'] == 'clause':
            v = clause_value(b)
            prop = b['property'] or ('?' + b['label'])
            if prop == 'given':
                txt = v.get('text', '')
                gm = F['givenFrom'].match(txt)
                if gm:
                    ex['givenFrom'] = gm.group(1)
                    v.pop('text', None)
                ex['given'] = entries(v)
            elif prop == 'when':
                ex['when'] = v.get('text', '')
                em = F['executes'].search(ex['when'])
                if em:
                    refs, _ = terms.find(em.group(1))
                    if refs:
                        ex['executes'] = refs[0][0]
            elif prop == 'then':
                ex['then'] = entries(v)
                for t in ex['then']:
                    rej = rejected_message(t['text'])
                    if rej is not None:
                        ex['rejected'] = rej
                    tm = F['returned'].match(t['text'].strip())
                    if tm:
                        ex['returned'] = tm.group(1)
            else:
                ex.setdefault('unknownClauses', []).append({'label': b['label'], 'line': b['line']})
        elif b['kind'] == 'table':
            ex['table'] = {'line': b['line'], 'header': b['header'], 'rows': [r['cells'] for r in b['rows']]}
        elif b['kind'] == 'prose':
            ex.setdefault('description', []).append(b['text'])
    if 'table' in ex:
        ex['tableKind'] = 'result' if 'then' in ex else ('cases' if 'when' in ex else 'calculation')
        ex['placeholders'] = sorted(set(re.findall(r'<([^>]+)>', ' '.join(
            [g['text'] for g in ex.get('given', [])] + [ex.get('when', '')]))))
    return ex


# ---------------------------------------------------------------- progetto


def find_files(root):
    """File del progetto: `uc.md`, i `.uc.md` della radice, dei layout e dei profili."""
    out = []
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name)
        if os.path.isfile(p) and (name == 'uc.md' or name.endswith('.uc.md')):
            out.append((name, 'program'))
    for area, kind in (('layouts', 'layout'), ('profiles', 'profile')):
        base = os.path.join(root, area)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith('.') and d != 'materials')
            for f in sorted(filenames):
                if f.endswith('.uc.md'):
                    rel = os.path.relpath(os.path.join(dirpath, f), root).replace(os.sep, '/')
                    out.append((rel, kind))
    return out


def read_language(root):
    """La lingua del programma: l'etichetta di `Program.language` in uno dei lessici disponibili."""
    p = os.path.join(root, 'uc.md')
    if os.path.isfile(p):
        text = read_text(p)
        for language in lexmod.LANGUAGES:
            label = _label(lexmod.load(language), 'Program', 'language')
            m = label and re.search(r'(?m)^%s\s*(\S+)' % re.escape(label), text)
            if m:
                return m.group(1).rstrip('.')
    return 'italiano'


def decl_id(cls, name):
    return '%s:%s' % (cls or '?', name or '')


def parse_project(root, lex=None):
    root = os.path.abspath(root)
    language = read_language(root)
    lex = lex or lexmod.load(language)
    use_lexicon(lex)
    files = []
    decls = []
    for rel, area in find_files(root):
        parsed = structure.parse_file(os.path.join(root, rel), rel, lex)
        files.append({'file': rel, 'area': area, 'preamble': len(parsed['preamble'])})
        module = None
        layout = rel.split('/')[1] if area == 'layout' else None
        for d in parsed['declarations']:
            if d['class'] == 'Module':
                module = d['name']
            d['area'] = area
            d['module'] = module if area == 'program' else None
            if layout:
                d['layout'] = layout
            decls.append(d)
    terms = Terms()
    elements = [_element(d) for d in decls]
    _define_terms(elements, terms)
    terms.clashes()
    for el, d in zip(elements, decls):
        _semantics(el, d, terms)
    _collect_refs(elements, terms)
    program = next((e for e in elements if e['class'] == 'Program'), None)
    return {
        'project': os.path.basename(root),
        'language': language,
        'lexicon': lexmod.LANGUAGES.get(language, '?'),
        'files': files,
        'program': _program(program) if program else None,
        'elements': elements,
        'terms': [{'text': v['text'], **({'aliasOf': v['aliasOf']} if 'aliasOf' in v else {}),
                   'definedBy': v['definedBy'], **({'clashes': v['clashes']} if 'clashes' in v else {})}
                  for k, v in sorted(terms.defs.items(), key=lambda kv: kv[1]['text'].lower())],
    }


def _element(d):
    """Dichiarazione -> elemento del modello, con le clausole per proprietà."""
    plural = None
    if d['name']:
        pm = re.search(r'\s*\(%s\s*([^)]+)\)\s*$' % alt(words('Attribute', 'plural')), d['name'])
        if pm:
            plural = pm.group(1).strip()
            d['name'] = d['name'][:pm.start()].strip()
    el = {'id': decl_id(d['class'], d['name']), 'class': d['class'], 'name': d['name'],
          'file': d['file'], 'line': d['line'], 'area': d['area'], 'module': d['module']}
    if plural:
        el['plural'] = plural
    if d.get('layout'):
        el['layout'] = d['layout']
    if d['class'] is None:
        el['unknownHeading'] = d.get('unknownHeading')
    desc, notes, props, unknown, extra = [], [], {}, [], []
    seen_clause = False

    def take(blocks, section=None):
        nonlocal seen_clause
        for b in blocks:
            if b['kind'] == 'clause':
                seen_clause = True
                if b['property']:
                    v = clause_value(b)
                    if b.get('label'):
                        v['label'] = b['label']
                    if section:
                        v['section'] = section
                    props.setdefault(b['property'], []).append(v)
                else:
                    unknown.append({'label': b['label'], 'line': b['line']})
            elif b['kind'] == 'note':
                notes.append({'line': b['line'], 'text': b['text']})
            elif b['kind'] == 'prose':
                if section:
                    extra.append({'section': section, 'line': b['line'], 'text': b['text']})
                elif not seen_clause:
                    desc.append(b['text'])
                else:
                    extra.append({'line': b['line'], 'text': b['text']})
            elif b['kind'] == 'list':
                extra.append({'line': b['line'], 'items': [_item(i) for i in b['items']]})
            elif b['kind'] == 'table':
                extra.append({'line': b['line'], 'table': {'header': b['header'], 'rows': [r['cells'] for r in b['rows']]}})
    take(d['blocks'])
    el['_sections'] = d['sections']
    for s in d['sections']:
        take(s['blocks'], s['title'])
    if desc:
        el['description'] = '\n\n'.join(desc)
    if notes:
        el['notes'] = notes
    if unknown:
        el['unknownClauses'] = unknown
    if extra:
        el['other'] = extra
    el['clauses'] = props
    return el


def _one(el, prop):
    v = el['clauses'].get(prop)
    return v[0] if v else None


def _all_entries(el, prop):
    out = []
    for v in el['clauses'].get(prop, []):
        out.extend(entries(v))
    return out


def _define_terms(elements, terms):
    for el in elements:
        if el['name'] and el['class'] not in READING | {None, 'GuaranteeBlock'}:
            terms.define(el['name'], el['class'], el['id'], el['file'], el['line'])
            if el.get('plural'):
                terms.alias(el['plural'], el['name'])
        for prop in ('attributes',):
            for it in _all_entries(el, prop):
                a = parse_attribute(it['text'])
                if a['name']:
                    terms.define(a['name'], 'Attribute', el['id'], el['file'], it['line'])
                    if a.get('plural'):
                        terms.alias(a['plural'], a['name'])
                    for al in a.get('aliases', []):
                        terms.alias(al, a['name'])
        if el['class'] == 'ExternalSystem':
            for it in _all_entries(el, 'capabilities'):
                for c in parse_capabilities(it):
                    terms.define(c['name'], 'Capability', el['id'], el['file'], c['line'])
        if el['class'] in ('Concept', 'Module'):
            for it in _all_entries(el, 'rules'):
                m = F['named'].match(rejection(it['text'])[0])
                term = re.sub(r'^(?:%s|%s)\s*' % (F['def'], F['indef']), '', m.group('term')) if m else ''
                if term[:1].isupper():
                    terms.define(term, 'NamedCondition', el['id'], el['file'], it['line'])
                dm = F['derived'].match(rejection(it['text'])[0])
                if dm and classify_rule(it['text'])['kind'] == 'Derivation':
                    terms.define(dm.group(1), 'Attribute', el['id'], el['file'], it['line'], derived=True)
        if el['class'] == 'Procedure':
            for it in _all_entries(el, 'steps'):
                lm = F['let'].match(it['text'])
                if lm:
                    terms.define(lm.group(1), 'LocalName', el['id'], el['file'], it['line'], scope=el['id'])
        for it in _all_entries(el, 'requires') + _all_entries(el, 'receives'):
            a = parse_attribute(it['text'])
            if a['name'][:1].isupper() and a.get('type'):
                # `una Password (testo)`: un ingresso con un tipo introduce un nome nell'azione.
                terms.define(a['name'], 'Input', el['id'], el['file'], it['line'], scope=el['id'])
            am = F['inputAlias'].search(it['text'])
            if am and not dict(F['quals'])['aliases'].match(it['text'], am.start()):
                terms.define(am.group(1), 'Input', el['id'], el['file'], it['line'], scope=el['id'])


def _cited(el, prop, terms):
    """I nomi elencati in una clausola di READING, nella forma dichiarata se la dichiarazione c'è."""
    out = []
    for it in _all_entries(el, prop):
        for part in re.split(r',\s*', it['text'].strip().rstrip('.')):
            # `A e B` sono due nomi, salvo che esista una dichiarazione che si chiama così.
            for name in [part] if terms.declared(part, CITES[prop]) else split_names(part):
                hit = terms.declared(name, CITES[prop])
                out.append({'name': hit[1] if hit else name, 'line': it['line']})
    return out


def _semantics(el, d, terms):
    c = el['clauses']
    cls = el['class']
    if cls in ('Concept', 'Value'):
        el['attributes'] = [dict(parse_attribute(it['text']), line=it['line']) for it in _all_entries(el, 'attributes')]
        for a in el['attributes']:
            a.pop('text', None)
        if 'identifiedBy' in c:
            el['identifiedBy'] = split_names(_one(el, 'identifiedBy').get('text', ''))
        if 'states' in c:
            el['states'] = [s.strip() for s in _one(el, 'states').get('text', '').rstrip('.').split(',') if s.strip()]
        for prop in ('initialState',):
            if prop in c:
                el[prop] = _one(el, prop).get('text', '').rstrip('.').strip()
        if 'finalStates' in c:
            el['finalStates'] = [s.strip() for s in _one(el, 'finalStates').get('text', '').rstrip('.').split(',')]
        if 'custodian' in c:
            refs, _ = terms.find(_one(el, 'custodian').get('text', ''))
            el['custodian'] = refs[0][0] if refs else _one(el, 'custodian').get('text')
        if 'specializes' in c:
            refs, _ = terms.find(_one(el, 'specializes').get('text', ''))
            el['specializes'] = refs[0][0] if refs else None
    if cls in ('Concept', 'Value', 'Module'):
        rules = []
        for it in _all_entries(el, 'rules'):
            r = classify_rule(it['text'])
            r['line'] = it['line']
            if it.get('items'):
                r['items'] = []
                for ch in it['items']:
                    rc = classify_rule(ch['text'])
                    rc['line'] = ch['line']
                    r['items'].append(rc)
            rules.append(r)
        if rules:
            el['rules'] = rules
    if cls in READING:
        for prop in CITES:
            if prop in c:
                el[prop] = _cited(el, prop, terms)
        if 'result' in c:
            el['result'] = ' '.join(it['text'] for it in _all_entries(el, 'result'))
    if cls in ('Action', 'Query', 'Screen', 'Path', 'ExposedService', 'Task'):
        prop = 'who' if cls in ('Action', 'Query') else 'for'
        who = []
        for it in _all_entries(el, prop):
            # `un Bibliotecario, un Socio`: una voce per attore.
            for text in re.split(r',\s+(?=%s)' % F['indef'], it['text']):
                refs, _ = terms.find(text)
                w = {'text': text, 'line': it['line']}
                if refs:
                    w['actor'] = refs[0][0]
                elif F['anyone'].match(text.strip()):
                    w['actor'] = '*'
                cm = re.search(r'%s%s\s+%s\s*(.+)$' % (BL, F['with'], F['def']), text.rstrip('.'))
                if cm:
                    w['condition'] = cm.group(0)
                who.append(w)
        el['who'] = who
    if cls == 'Action':
        el['preconditions'] = []
        for it in _all_entries(el, 'when'):
            cond, msg = rejection(it['text'])
            p = {'condition': cond, 'line': it['line']}
            if msg is not None:
                p['rejectionMessage'] = msg
            el['preconditions'].append(p)
    if cls in ('Action', 'Reaction'):
        effects = []
        src = _all_entries(el, 'effects') or _all_entries(el, 'forEach')
        for it in src:
            e = classify_effect(it['text'], terms)
            e['line'] = it['line']
            effects.append(e)
        el['effects'] = effects
    if cls == 'Reaction':
        for o in el.get('other', []) + [{'text': el.get('description', '')}]:
            t = o.get('text', '')
            if F['schedule'].match(t):
                el['schedule'] = t.rstrip('.')
        fe = _one(el, 'forEach')
        if fe and fe.get('variable'):
            el['forEachOf'] = fe['variable']
        if 'when' in c:
            el['trigger'] = _one(el, 'when').get('text')
    if cls == 'Query':
        ob = _one(el, 'orderedBy')
        if ob:
            el['orderedBy'] = ob.get('text') or [i['text'] for i in ob.get('items', [])]
        fe = _one(el, 'forEach')
        if fe:
            fm = re.match(r'^%s\s+(.+?)\.?$' % F['as'], fe.get('text', ''))
            el['forEach'] = {'as': fm.group(1)} if fm else [i['text'] for i in entries(fe)]
    if cls == 'Screen':
        el['allows'] = [parse_allows(it, terms) for it in _all_entries(el, 'allows')]
        ini = _one(el, 'initial')
        el['initial'] = bool(ini and re.match(F['yes'], ini.get('text', '')))
        ab = _one(el, 'about')
        if ab:
            refs, _ = terms.find(ab.get('text', ''))
            el['about'] = refs[0][0] if refs else None
    if cls == 'ExternalSystem':
        caps = []
        for it in _all_entries(el, 'capabilities'):
            caps.extend(parse_capabilities(it))
        el['capabilities'] = [{k: v for k, v in cap.items() if k != 'text'} for cap in caps]
        el['outcomes'] = [{'outcome': v.get('variable'), 'line': v['line'], 'text': v.get('text', '')}
                          for v in c.get('onOutcome', [])]
    if cls == 'Module':
        u = _one(el, 'uses')
        if u:
            el['uses'] = split_names(u.get('text', ''))
    if cls == 'Actor':
        if 'is' in c:
            refs, _ = terms.find(_one(el, 'is').get('text', ''))
            el['is'] = refs[0][0] if refs else None
        if 'specializes' in c:
            refs, _ = terms.find(_one(el, 'specializes').get('text', ''))
            el['specializes'] = refs[0][0] if refs else None
    if cls == 'GuaranteeBlock':
        el['guarantees'] = [it for o in el.get('other', []) for it in o.get('items', [])]
    # Esempi
    examples = []
    for s in el.pop('_sections'):
        for sub in s['subsections']:
            if sub.get('level') == 3 and s['title'] in _CTX['examples']:
                examples.append(parse_example(sub, terms))
    if examples:
        el['examples'] = examples


def texts_of(el):
    """Testi normativi di un elemento, con la riga: per i riferimenti ai termini."""
    out = []
    for prop, vals in el['clauses'].items():
        for v in vals:
            if 'text' in v:
                out.append((v['text'], v['line'], prop))
            for it, _ in item_texts([{'text': i['text'], 'line': i['line'], 'children': _kids(i)} for i in v.get('items', [])]):
                out.append((it['text'], it['line'], prop))
    for ex in el.get('examples', []):
        for g in ex.get('given', []):
            out.append((g['text'], g['line'], 'example'))
        if ex.get('when'):
            out.append((ex['when'], ex['line'], 'example'))
        for t in ex.get('then', []):
            out.append((t['text'], t['line'], 'example'))
    return out


def _kids(i):
    return [{'text': c['text'], 'line': c['line'], 'children': _kids(c)} for c in i.get('items', [])]


def _ref(term, line, prop, written, cls=None):
    r = {'term': term, 'line': line, 'in': prop}
    if written:
        r['as'] = written
    if cls:
        r['class'] = cls
    return r


def _collect_refs(elements, terms):
    for el in elements:
        refs, unresolved = [], []
        cited = CITES if el['class'] in READING else {}
        for prop in cited:
            for x in el.get(prop, []):
                hit = terms.declared(x['name'], CITES[prop])
                if hit:
                    refs.append(_ref(hit[0], x['line'], prop, None, CITES[prop]))
        for text, line, prop in texts_of(el):
            if prop in cited:
                continue  # nomi di dichiarazioni, non frasi: quelli che non esistono li segnala il controllo
            r, u = terms.find(text, el['id'], written=True)
            refs.extend(_ref(t, line, prop, w, c) for t, _, w, c in r)
            if el['area'] == 'program' and prop not in NOT_NORMATIVE:
                unresolved.extend({'word': w, 'line': line, 'in': prop} for w, _ in u)
            # Segnaposto nei testi ("Ciao, {Nome}!"): ognuno nomina termini visibili lì.
            for pm in PLACEHOLDER.finditer(text):
                pr, pu = terms.find(pm.group(1), el['id'], written=True)
                refs.extend(_ref(t, line, prop, w, c) for t, _, w, c in pr)
                if el['area'] == 'program' and (pu or not pr):
                    unresolved.append({'word': pm.group(0), 'line': line, 'in': prop})
        for text, line, prop in [(el.get('description', ''), el['line'], 'description')] + \
                [(n['text'], n['line'], 'note') for n in el.get('notes', [])]:
            r, _ = terms.find(text, el['id'], written=True)
            refs.extend(dict(_ref(t, line, prop, w, c), normative=False) for t, _, w, c in r)
        el['refs'] = refs
        if unresolved:
            el['unresolved'] = unresolved


def _program(el):
    p = {'name': el['name'], 'file': el['file'], 'line': el['line']}
    for prop in ('version', 'ucVersion', 'language'):
        v = _one(el, prop)
        if v:
            p[prop] = v.get('text', '').rstrip('.')
    intent = [o['text'] for o in el.get('other', []) if o.get('section') and o.get('text')
              and _is_intent(o['section'])]
    p['intent'] = '\n\n'.join(intent)
    p['outOfScope'] = [i['text'] for i in _all_entries(el, 'outOfScope')]
    mods = []
    for it in _all_entries(el, 'modules'):
        mm = re.match(r'^(.+?)\s*\(`?([^)`]+?)`?\)\s*[:—–-]?\s*(.*)$', it['text'])
        if mm:
            mods.append({'name': mm.group(1).strip(), 'file': mm.group(2).strip(), 'summary': mm.group(3).strip(),
                         'line': it['line']})
        else:
            mods.append({'name': it['text'], 'file': None, 'line': it['line']})
    p['modules'] = mods
    p['knownLayouts'] = [i['text'] for i in _all_entries(el, 'knownLayouts')]
    p['knownProfiles'] = [i['text'] for i in _all_entries(el, 'knownProfiles')]
    conv = []
    for it in _all_entries(el, 'conventions'):
        k, _, v = it['text'].partition(':')
        conv.append({'kind': value_of('Convention', k), 'label': k.strip(), 'value': v.strip(), 'line': it['line']})
    p['conventions'] = conv
    p['guarantees'] = [i['text'] for i in _all_entries(el, 'guarantees')]
    return p


def _is_intent(section):
    return section in _CTX['intent']


use_lexicon(lexmod.load('italiano'))
