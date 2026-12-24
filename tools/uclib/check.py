"""Controllo deterministico di un progetto UC sul modello prodotto da `model.parse_project`.

Codici del linguaggio (docs/03-language.md §12) controllati qui:
- errori: ERR01 (pronomi non ambigui), ERR03 (intervalli numerici), ERR07, ERR08, ERR10,
  ERR11, ERR12, ERR13, ERR14, ERR15, ERR16, ERR17, ERR18, ERR19, ERR20, ERR21;
- avvisi: WRN01, WRN02, WRN03 (stati irraggiungibili), WRN04, WRN06, WRN07, WRN08, WRN09, WRN10,
  WRN11, WRN12.

Restano all'interpretazione assistita: ERR02, ERR04, ERR05, ERR09, WRN05 e la parte di WRN03
sugli stati da cui non si esce.

Il controllo confronta identificatori e prende dal lessico (tabelle Valore dell'ontologia) le parole
che cerca nel testo: qui non c'è nessuna parola della lingua del programma.

Codice dello strumento, come avviso:
- INT01: regola o effetto che non ha nessuna delle forme dell'ontologia (§4 Rule, §5 Effect):
  l'interpretazione non saprebbe tradurlo.

Codici dello strumento, per la formattazione (regole di ordinamento della skill di estrazione):
- FMT01: dichiarazioni fuori dall'ordine dei tipi (O-10);
- FMT02: clausole fuori ordine (O-20, O-20b, O-21, O-21b).
"""
import re

from . import facts
from .model import CITES, READING, parse_attribute, rejected_message, term_key, texts_of

SEVERITY = {'ERR': 'error', 'WRN': 'warning', 'INT': 'warning', 'FMT': 'format'}

# Convenzioni obbligatorie sempre (03 §11.1); le altre dipendono dal programma (`_conventions`).
ALWAYS = ['timeZone', 'defaultTextLength', 'textComparison']

TYPE_ORDER = ['Module', 'Concept', 'Value', 'Actor', 'Action', 'Reaction', 'Procedure', 'Query', 'Message',
              'ExternalSystem', 'ExposedService', 'GuaranteeBlock', 'Screen', 'Path', 'Feature', 'Task']
CLAUSE_ORDER = {
    'Module': ['uses', 'rules'],
    'Concept': ['specializes', 'custodian', 'attributes', 'identifiedBy', 'states', 'initialState', 'finalStates',
                'history', 'rules', 'properties'],
    'Action': ['who', 'requires', 'when', 'effects', 'returns'],
    'Query': ['who', 'receives', 'lists', 'orderedBy', 'forEach'],
    'Feature': ['queries', 'actions', 'reactions', 'services'],
    'Task': ['for', 'result', 'queries', 'actions', 'reactions'],
}


class Words:
    """Le parole della lingua del programma che il controllo cerca: dal lessico, mai scritte qui."""

    def __init__(self, lex):
        self.lex = lex
        diag = lex.get('values', {}).get('Diagnostic', {})
        self.pronoun = _any_word(diag.get('pronoun', []))
        self.vague = _any_word(diag.get('vagueWord', []))
        self.rule_verb = _any_word(diag.get('ruleVerb', []))
        self.day_unit = _any_word(diag.get('dayUnit', []))
        self.amount_word = _any_word(diag.get('amountWord', []))
        start = '|'.join(re.escape(w) for w in diag.get('rangeStart', [])) or '(?!)'
        join = '|'.join(re.escape(w) for w in diag.get('rangeJoin', [])) or '(?!)'
        bound = '|'.join(re.escape(w) for w in diag.get('rangeBound', [])) or '(?!)'
        self.range = re.compile(r'\b(?:%s)\s+(\S*\d\S*)\s+(?:%s)\s+(\S*\d\S*)(?!\s*(?:%s))' % (start, join, bound),
                                re.I)
        self.bounds = ' o '.join(diag.get('rangeBound', []))
        window = lex.get('values', {}).get('Window', {})
        self.all_screens = window.get('allScreens', [])
        self.screens_with_about = window.get('screensWithAbout', [])
        self.then = _label(lex, 'Example', 'then') or 'then'
        self.about = _label(lex, 'Screen', 'about')
        self.ordered_by = _label(lex, 'Query', 'orderedBy')
        self.names = lex.get('names', {})
        self.modules = _label(lex, 'Program', 'modules')
        self.uses = _label(lex, 'Module', 'uses')
        self.program = next((k for k, v in lex['declarations'].items() if v['class'] == 'Program'), 'Program')
        self.ordered_phrases = [x['text'] for x in lex['classes'].get('Query', {}).get('phrases', [])
                                if x['property'] == 'orderedBy']


def _class_name(self, cls):
    return self.names.get(cls, cls)


Words.name = _class_name


def _any_word(words):
    if not words:
        return None
    return re.compile(r'(?<![\wÀ-ÿ])(%s)(?![\wÀ-ÿ])' % '|'.join(re.escape(w) for w in sorted(words, key=len, reverse=True)),
                      re.I)


def _label(lex, cls, prop):
    for c in lex['classes'].get(cls, {}).get('clauses', []):
        if c['property'] == prop:
            return c['label'].rstrip(':')
    return None


def _convention_word(lex, ident):
    words = lex.get('values', {}).get('Convention', {}).get(ident, [])
    return words[0] if words else ident


class Report:
    def __init__(self):
        self.items = []

    def add(self, code, file, line, message, element=None):
        self.items.append({'code': code, 'severity': SEVERITY[code[:3]], 'file': file, 'line': line,
                           'message': message, 'element': element})

    def sorted(self):
        seen, out = set(), []
        for f in sorted(self.items, key=lambda x: (x['file'] or '', x['line'] or 0, x['code'], x['message'])):
            k = (f['code'], f['file'], f['line'], f['message'])
            if k not in seen:
                seen.add(k)
                out.append(f)
        return out


def check(m, lex):
    r = Report()
    els = m['elements']
    prog = [e for e in els if e['area'] == 'program']
    defined = {}
    for t in m['terms']:
        for d in t['definedBy']:
            defined.setdefault(d['class'], set()).add(t['text'])
    w = Words(lex)
    # Funzionalità e Compiti non dicono niente sul comportamento: il testo di `Risultato:` è discorsivo (03 §11.4).
    behaviour = [e for e in prog if e['class'] not in READING]

    _text_rules(r, behaviour, w)
    _unresolved(r, prog)
    _clashes(r, m)
    _unknown(r, els)
    _queries(r, prog, w)
    _conventions(r, m, behaviour, w)
    _files(r, m, w)
    _modules(r, prog, defined, w)
    _examples(r, prog, w.then)
    _actions(r, prog)
    _actors_as_data(r, m, prog)
    _forms(r, prog)
    _states(r, prog)
    _creation(r, prog)
    _descriptions(r, prog, w)
    _assigned(r, prog)
    _screens(r, m, prog)
    _layouts(r, m, els, prog, w)
    _reading(r, m, prog, w)
    _ordering(r, prog, w)
    return r.sorted()


def _text_rules(r, prog, w):
    for e in prog:
        if e['class'] == 'Program':
            continue
        for text, line, prop in texts_of(e):
            clean = re.sub(r'"(?:[^"\\]|\\.)*"', '""', text)
            for m in w.pronoun.finditer(clean) if w.pronoun else ():
                r.add('ERR01', e['file'], line, 'pronome "%s": ripeti il termine' % m.group(1), e['id'])
            for m in w.vague.finditer(clean) if w.vague else ():
                r.add('ERR07', e['file'], line, 'parola vaga "%s"' % m.group(1), e['id'])
            for m in w.range.finditer(clean):
                r.add('ERR03', e['file'], line, 'intervallo "%s": indica %s' % (m.group(0).rstrip('.,;'), w.bounds),
                      e['id'])


def _unresolved(r, prog):
    for e in prog:
        for u in e.get('unresolved', []):
            r.add('ERR10', e['file'], u['line'], 'termine non definito: "%s"' % u['word'], e['id'])


def _unknown(r, els):
    for e in els:
        if e['class'] is None:
            r.add('ERR11', e['file'], e['line'], 'dichiarazione sconosciuta: "# %s"' % e.get('unknownHeading'), e['id'])
        for u in e.get('unknownClauses', []):
            r.add('ERR11', e['file'], u['line'], 'clausola senza etichetta nota per %s: "%s"' % (e['class'], u['label']),
                  e['id'])
        for ex in e.get('examples', []):
            for u in ex.get('unknownClauses', []):
                r.add('ERR11', e['file'], u['line'], 'clausola sconosciuta in un esempio: "%s"' % u['label'], e['id'])


def _queries(r, prog, w):
    for e in prog:
        if e['class'] != 'Query' or 'orderedBy' in e:
            continue
        lists = ' '.join(v.get('text', '') for v in e['clauses'].get('lists', []))
        if any(p in lists for p in w.ordered_phrases):
            continue
        r.add('ERR08', e['file'], e['line'], 'interrogazione senza ordinamento (`%s:`)' % w.ordered_by, e['id'])


def _uses(prog, value_type, word):
    for e in prog:
        for a in e.get('attributes', []):
            if a.get('valueType') == value_type:
                return True
        if word:
            for text, _, _ in texts_of(e):
                if word.search(text):
                    return True
    return False


def _conventions(r, m, prog, w):
    p = m['program']
    if not p:
        return
    have = {c['kind'] for c in p['conventions'] if c['kind']}
    for c in p['conventions']:
        if not c['kind']:
            r.add('ERR11', p['file'], c['line'], 'convenzione sconosciuta: "%s"' % c['label'], 'Program:' + p['name'])
    need = list(ALWAYS)
    if _uses(prog, 'duration', w.day_unit):
        need.append('calendar')
    if _uses(prog, 'amount', w.amount_word) or any('€' in t for e in prog for t, _, _ in texts_of(e)):
        need += ['currency', 'amountRounding']
    screens = [e for e in prog if e['class'] == 'Screen']
    if screens:
        need.append('unavailableActions')
        actions = {e['name']: e for e in prog if e['class'] == 'Action'}
        modifies = any(any(actions[t].get('effects') and any(x['kind'] in ('Create', 'Set', 'Request') for x in actions[t]['effects'])
                           for t in a.get('targets', []) if t in actions)
                       for s in screens for a in s.get('allows', []))
        if modifies:
            need.append('unsavedChanges')
    for n in need:
        if n not in have:
            r.add('ERR12', p['file'], p['line'], 'manca la convenzione "%s" (%s)' % (_convention_word(w.lex, n), n),
                  'Program:' + p['name'])


def _files(r, m, w):
    p = m['program']
    if not p:
        r.add('ERR13', 'uc.md', None, 'manca `uc.md` o la dichiarazione `# %s:`' % w.program)
        return
    cited = {x['file'] for x in p['modules'] if x.get('file')}
    files = {f['file'] for f in m['files'] if f['area'] == 'program' and f['file'] != 'uc.md'}
    for f in sorted(files - cited):
        r.add('ERR13', f, 1, 'file non citato in `%s:` di uc.md' % w.modules)
    for x in p['modules']:
        if not x.get('file'):
            r.add('ERR13', p['file'], x['line'], 'modulo senza file: "%s"' % x['name'])
        elif x['file'] not in files:
            r.add('ERR13', p['file'], x['line'], 'il file "%s" del modulo "%s" non esiste' % (x['file'], x['name']))


def _modules(r, prog, defined, w):
    mods = {e['name']: e for e in prog if e['class'] == 'Module'}
    keys = {term_key(n): n for n in mods}
    graph = {}
    for name, e in mods.items():
        graph[name] = []
        for u in e.get('uses', []):
            target = keys.get(term_key(u))
            if target is None:
                r.add('ERR10', e['file'], e['clauses']['uses'][0]['line'], 'modulo non definito in `%s:`: "%s"' % (w.uses, u), e['id'])
            else:
                graph[name].append(target)
    # Cicli: visita in profondità, ogni ciclo una volta (dal nome minore).
    reported = set()

    def visit(n, path):
        for nx in graph.get(n, []):
            if nx in path:
                cyc = path[path.index(nx):] + [nx]
                key = frozenset(cyc)
                if key not in reported:
                    reported.add(key)
                    e = mods[cyc[0]]
                    r.add('ERR14', e['file'], e['line'], 'dipendenza circolare: %s' % ' → '.join(cyc), e['id'])
            else:
                visit(nx, path + [nx])
    for n in sorted(graph):
        visit(n, [n])


def _examples(r, prog, then_label):
    by_module = {}
    for e in prog:
        for ex in e.get('examples', []):
            by_module.setdefault(e['module'], []).append((e, ex))
    for mod, exs in by_module.items():
        names = {}
        for e, ex in exs:
            names.setdefault(ex['name'], []).append((e, ex))
        for n, lst in names.items():
            for e, ex in lst[1:]:
                r.add('ERR16', e['file'], ex['line'], 'nome di esempio ripetuto nel modulo: "%s"' % n, e['id'])
        for e, ex in exs:
            if 'givenFrom' in ex:
                seen, cur = [ex['name']], ex
                while cur and 'givenFrom' in cur:
                    target = names.get(cur['givenFrom'])
                    if not target:
                        r.add('ERR16', e['file'], ex['line'], 'esempio citato non trovato nel modulo: "%s"' % cur['givenFrom'],
                              e['id'])
                        break
                    if cur['givenFrom'] in seen:
                        r.add('ERR16', e['file'], ex['line'], 'riuso dello stato in un ciclo: %s' % ' → '.join(seen + [cur['givenFrom']]),
                              e['id'])
                        break
                    seen.append(cur['givenFrom'])
                    cur = target[0][1]
            if ex.get('tableKind') == 'cases':
                header = ex['table']['header']
                cols = set(header) - {then_label}
                used = set(ex['placeholders'])
                for row in ex['table']['rows']:
                    if then_label in header and len(row) > header.index(then_label):
                        used |= set(re.findall(r'<([^>]+)>', row[header.index(then_label)]))
                if then_label not in header:
                    r.add('ERR15', e['file'], ex['table']['line'], 'tabella di casi senza la colonna "%s"' % then_label, e['id'])
                for p in sorted(set(ex['placeholders']) - cols):
                    r.add('ERR15', e['file'], ex['line'], 'segnaposto <%s> senza colonna' % p, e['id'])
                for c in sorted(cols - used):
                    r.add('ERR15', e['file'], ex['table']['line'], 'colonna "%s" non usata da nessun segnaposto' % c, e['id'])
                for row in ex['table']['rows']:
                    if len(row) != len(header):
                        r.add('ERR15', e['file'], ex['table']['line'], 'riga con %d celle invece di %d' % (len(row), len(header)), e['id'])


def _actions(r, prog):
    for e in prog:
        if e['class'] != 'Action':
            continue
        returns = bool(e['clauses'].get('returns'))
        if not e['clauses'].get('effects') and not returns:
            r.add('ERR19', e['file'], e['line'], 'azione senza effetti né risultato', e['id'])
        for ex in e.get('examples', []):
            if 'returned' in ex and not returns:
                r.add('ERR19', e['file'], ex['line'], 'l\'esempio verifica un risultato, ma l\'azione non restituisce niente',
                      e['id'])
        if not e.get('examples'):
            r.add('WRN01', e['file'], e['line'], 'azione senza esempi', e['id'])
        shown = {ex.get('rejected') for ex in e.get('examples', [])}
        for ex in e.get('examples', []):
            if ex.get('tableKind') == 'cases':
                shown |= {rejected_message(cell) for row in ex['table']['rows'] for cell in row}
        for t, ln, prop in texts_of(e):
            msg = parse_attribute(t).get('rejectionMessage') if prop == 'requires' else None
            if msg and e.get('examples') and msg not in shown:
                r.add('WRN10', e['file'], ln, 'nessun esempio mostra il rifiuto "%s"' % _short(msg), e['id'])
        for p in e.get('preconditions', []):
            if 'rejectionMessage' not in p:
                r.add('WRN02', e['file'], p['line'], 'precondizione senza messaggio di rifiuto', e['id'])
            elif e.get('examples') and p['rejectionMessage'] not in shown:
                r.add('WRN10', e['file'], p['line'], 'nessun esempio mostra il rifiuto "%s"' % _short(p['rejectionMessage']),
                      e['id'])
    for e in prog:
        for rule in e.get('rules', []):
            if rule.get('kind') != 'Constraint' or rule.get('constraintKind') == 'conditional':
                continue
            if 'rejectionMessage' not in rule:
                r.add('WRN02', e['file'], rule['line'], 'vincolo senza messaggio di rifiuto', e['id'])


def _ancestors(name, actors):
    out, seen = [], set()
    while name in actors and name not in seen:
        seen.add(name)
        out.append(actors[name])
        name = actors[name].get('specializes')
    return out


def _clashes(r, m):
    """ERR18: due nomi diversi che il confronto dei termini non distingue (Saluta, Saluto)."""
    for t in m['terms']:
        for c in t.get('clashes', []):
            a, b = c['names']
            for at, other in zip(c['at'], (b, a)):
                r.add('ERR18', at['file'], at['line'],
                      'nome troppo simile a "%s": differiscono solo per la desinenza' % other)


def _actors_as_data(r, m, prog):
    """ERR17: un attributo o un ingresso nomina un attore che non corrisponde a nessun concetto."""
    actors = {e['name']: e for e in prog if e['class'] == 'Actor'}
    classes = {}
    for t in m['terms']:
        classes[t['text']] = {d['class'] for d in t['definedBy'] if d['class'] not in ('Attribute', 'Input')}
    for e in prog:
        entries = [(a['name'], a['line']) for a in e.get('attributes', [])]
        entries += [(parse_attribute(t)['name'], ln) for t, ln, prop in texts_of(e) if prop in ('requires', 'receives')]
        for name, line in entries:
            if name not in actors or classes.get(name, set()) & {'Concept', 'Value'}:
                continue
            if not any(a.get('is') for a in _ancestors(name, actors)):
                r.add('ERR17', e['file'], line, "l'attore %s è usato come dato ma non ha un concetto" % name, e['id'])


def _forms(r, prog):
    for e in prog:
        for x in e.get('effects', []):
            if x['kind'] is None:
                r.add('INT01', e['file'], x['line'], 'effetto senza una forma nota: "%s"' % _short(x['text']), e['id'])
        for rule in e.get('rules', []):
            for x in [rule] + rule.get('items', []):
                if x['kind'] is None:
                    r.add('INT01', e['file'], x['line'], 'regola senza una forma nota: "%s"' % _short(x['text']), e['id'])


def _short(text, n=60):
    return text if len(text) <= n else text[:n - 1].rstrip() + '…'


def _effect_texts(prog):
    for e in prog:
        for x in e.get('effects', []):
            yield e, x


def _states(r, prog):
    reached = {x['value'].lower() for _, x in _effect_texts(prog) if x['kind'] == 'Set' and x.get('value')}
    for e in prog:
        if e['class'] != 'Concept' or not e.get('states') or e.get('custodian'):
            continue
        for s in e['states']:
            if s == e.get('initialState'):
                continue
            if s.lower() not in reached:
                r.add('WRN03', e['file'], e['clauses']['states'][0]['line'],
                      'stato irraggiungibile: "%s" (nessun effetto lo assegna)' % s, e['id'])


def _creation(r, prog):
    created = set()
    for _, x in _effect_texts(prog):
        if x['kind'] == 'Create' and x.get('subject'):
            created.add(term_key(x['subject']))
    for e in prog:
        if e['class'] != 'Concept' or e.get('custodian'):
            continue
        k = term_key(e['name'])
        if not any(c[:len(k)] == k for c in created):
            r.add('WRN04', e['file'], e['line'], 'nessuna azione crea un %s' % e['name'], e['id'])


def _descriptions(r, prog, w):
    for e in prog:
        d = e.get('description') or ''
        m = w.rule_verb.search(d) if w.rule_verb else None
        if m and e['class'] not in ('Program', 'Module'):
            r.add('WRN06', e['file'], e['line'], 'la descrizione sembra contenere una regola ("%s")' % m.group(1), e['id'])


def _assigned(r, prog):
    effect_refs = {ref['term'] for e in prog for ref in e.get('refs', []) if ref['in'] in ('effects', 'forEach')}
    module_refs = {ref['term'] for e in prog if e['class'] == 'Module' for ref in e.get('refs', []) if ref['in'] == 'rules'}
    for e in prog:
        if e['class'] not in ('Concept', 'Value'):
            continue
        rule_refs = module_refs | {ref['term'] for ref in e.get('refs', []) if ref['in'] == 'rules'}
        for a in e.get('attributes', []):
            if a.get('assignedBySystem') and a['name'] not in rule_refs | effect_refs:
                what = 'attesa' if e.get('custodian') else 'regola di assegnazione'
                r.add('WRN07', e['file'], a['line'], '"%s" assegnato dal sistema senza %s' % (a['name'], what), e['id'])


def _declared(m, cls):
    """Termine -> nomi delle dichiarazioni di classe `cls`. Il termine può avere un'altra forma: con il Concetto
    Allenamento e la Schermata Allenamenti il termine è `Allenamento`."""
    out = {}
    for t in m['terms']:
        for d in t['definedBy']:
            if d['class'] == cls:
                out.setdefault(t['text'], set()).add(d['owner'].split(':', 1)[1])
    return out


def _cited(refs, declared, cls):
    """I nomi delle dichiarazioni di classe `cls` (nomi propri) che i riferimenti citano nella forma dichiarata."""
    out = set()
    for ref in refs:
        if ref.get('class', cls) != cls:
            continue
        written = ref.get('as')
        out |= {n for n in declared.get(ref['term'], ()) if not written or n.lower() == written.lower()}
    return out


def _screens(r, m, prog):
    screens = {e['name']: e for e in prog if e['class'] == 'Screen'}
    if not screens:
        return
    screen_terms, action_terms = _declared(m, 'Screen'), _declared(m, 'Action')
    for n, s in screens.items():
        allowed = _cited([ref for ref in s.get('refs', []) if ref['in'] == 'allows'], action_terms, 'Action')
        for ref in s.get('refs', []):
            if ref['in'] != 'shows':
                continue
            for name in sorted(_cited([ref], action_terms, 'Action') - allowed):
                r.add('WRN11', s['file'], ref['line'], 'mostra il risultato di %s, che la schermata non permette' % name,
                      s['id'])
    always = set()
    prog_el = next((e for e in prog if e['class'] == 'Program'), None)
    if prog_el and m['program']:
        lines = {c['line'] for c in m['program']['conventions'] if c['kind'] == 'alwaysAvailableCommands'}
        always = _cited([ref for ref in prog_el.get('refs', []) if ref['line'] in lines], screen_terms, 'Screen')
    edges = {}
    for n, s in screens.items():
        targets = _cited([ref for ref in s.get('refs', []) if ref['in'] == 'allows'], screen_terms, 'Screen')
        edges[n] = targets | always
    actors = [e for e in prog if e['class'] == 'Actor']
    for a in actors:
        names = {x['name'] for x in _ancestors(a['name'], {y['name']: y for y in actors})} | {'*'}
        mine = [n for n, s in screens.items() if any(w.get('actor') in names for w in s.get('who', []))]
        if not mine:
            continue
        starts = [n for n in mine if screens[n].get('initial')]
        if not starts:
            r.add('WRN08', a['file'], a['line'], 'l\'attore %s non ha una schermata iniziale' % a['name'], a['id'])
            continue
        seen, todo = set(starts), list(starts)
        while todo:
            for nx in edges.get(todo.pop(), ()):
                if nx not in seen:
                    seen.add(nx)
                    todo.append(nx)
        for n in mine:
            if n not in seen:
                s = screens[n]
                r.add('WRN08', s['file'], s['line'], 'schermata non raggiungibile per %s' % a['name'], s['id'])


def _layouts(r, m, els, prog, w):
    screen_terms = _declared(m, 'Screen')
    screens = {e['name']: e for e in prog if e['class'] == 'Screen'}
    layouts = sorted({e['layout'] for e in els if e.get('layout')})
    for lay in layouts:
        windows = [e for e in els if e.get('layout') == lay and e['class'] == 'Window']
        covered = set()
        for win in windows:
            text = ' '.join(v.get('text', '') for v in win['clauses'].get('appliesTo', []))
            low = text.lower()
            if any(x.lower() in low for x in w.all_screens):
                covered |= set(screens)
            if w.about and w.about in text and any(x.lower() in low for x in w.screens_with_about):
                covered |= {n for n, s in screens.items() if s.get('about')}
            covered |= _cited([ref for ref in win.get('refs', []) if ref['in'] == 'appliesTo'], screen_terms, 'Screen')
        for n, s in sorted(screens.items()):
            if n not in covered:
                r.add('WRN09', s['file'], s['line'], 'schermata in nessuna Finestra del layout %s' % lay, s['id'])


def _reading(r, m, prog, w):
    """Funzionalità e Compiti: nomi che non esistono (ERR10), dichiarazioni incomplete (ERR20), elementi in più
    Funzionalità (ERR21) o in nessuna (WRN12)."""
    known = {cls: {e['name']: e for e in prog if e['class'] == cls} for cls in CITES.values()}
    actors = _declared(m, 'Actor')
    homes = {}
    for e in prog:
        if e['class'] not in READING:
            continue
        label = lambda prop: _label(w.lex, e['class'], prop) or prop  # noqa: E731
        for prop, cls in CITES.items():
            for x in e.get(prop, []):
                if x['name'] not in known[cls]:
                    r.add('ERR10', e['file'], x['line'], '%s non definita in `%s:`: "%s"'
                          % (w.name(cls), label(prop), x['name']) if cls != 'ExposedService' else
                          '%s non definito in `%s:`: "%s"' % (w.name(cls), label(prop), x['name']), e['id'])
                elif e['class'] == 'Feature':
                    homes.setdefault((cls, x['name']), []).append((e, x['line']))
        if not any(e.get(prop) for prop in CITES):
            r.add('ERR20', e['file'], e['line'], '%s che non cita niente' % w.name(e['class']), e['id'])
        if e['class'] != 'Task':
            continue
        for prop in ('for', 'result'):
            if not e['clauses'].get(prop):
                r.add('ERR20', e['file'], e['line'], 'compito senza `%s:`' % label(prop), e['id'])
        for x in e.get('who', []):
            if x.get('actor') not in actors:
                r.add('ERR10', e['file'], x['line'], 'attore non definito in `%s:`: "%s"'
                      % (label('for'), x['text'].rstrip('.')), e['id'])
        if len(e.get('who', [])) > 1:
            r.add('ERR20', e['file'], e['who'][1]['line'], 'compito per più di un attore', e['id'])
    for (cls, name), at in homes.items():
        for e, line in at[1:] if cls != 'Query' else ():
            if e is not at[0][0]:
                r.add('ERR21', e['file'], line, '"%s" è già nella funzionalità "%s"' % (name, at[0][0]['name']), e['id'])
    if not any(e['class'] == 'Feature' for e in prog):
        return
    reactions = list(known['Reaction'].values())
    sources = list(known['Action'].values()) + [x for x in reactions if ('Reaction', x['name']) in homes]
    provoked = facts.provoked(reactions, set().union(*[facts.facts_of(x) for x in sources]))
    for cls, els in known.items():
        for name, e in els.items():
            if (cls, name) in homes or e['id'] in provoked:
                continue
            if cls == 'Reaction' and not e.get('schedule') and not facts.trigger_of(e):
                continue  # la forma non dice che cosa la provoca: potrebbe essere un'azione
            r.add('WRN12', e['file'], e['line'], '%s in nessuna funzionalità' % w.name(cls), e['id'])


def _ordering(r, prog, w):
    by_file = {}
    for e in prog:
        by_file.setdefault(e['file'], []).append(e)
    for f, lst in by_file.items():
        top, last = -1, None
        for e in lst:
            if e['class'] not in TYPE_ORDER:
                continue
            k = TYPE_ORDER.index(e['class'])
            if k < top:
                r.add('FMT01', f, e['line'], '"%s" (%s) va prima di "%s" (%s): ordine dei tipi, O-10'
                      % (e['name'], w.name(e['class']), last['name'], w.name(last['class'])), e['id'])
            else:
                top, last = k, e
    for e in prog:
        order = CLAUSE_ORDER.get(e['class'])
        if not order:
            continue
        seq = sorted((v['line'], p) for p, vals in e['clauses'].items() if p in order for v in vals)
        idx = [order.index(p) for _, p in seq]
        if idx != sorted(idx):
            r.add('FMT02', e['file'], e['line'], 'clausole fuori ordine: %s' % ', '.join(p for _, p in seq), e['id'])


def as_text(findings):
    lines = []
    for f in findings:
        where = '%s:%s' % (f['file'], f['line']) if f['line'] else f['file']
        lines.append('%s %s %s' % (where, f['code'], f['message']))
    counts = {}
    for f in findings:
        counts[f['severity']] = counts.get(f['severity'], 0) + 1
    lines.append('%d errori, %d avvisi, %d di formato' % (counts.get('error', 0), counts.get('warning', 0),
                                                         counts.get('format', 0)))
    return '\n'.join(lines) + '\n'
