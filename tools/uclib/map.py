"""Mappa di un programma UC: una pagina HTML da esplorare.

Tre livelli: la carta d'identità con le Funzionalità del sistema, i Compiti di ogni attore, il percorso
di ogni funzionalità o compito (schermate, azioni, controlli, effetti, reazioni, esempi). Tutto viene dal
modello e dall'indice. La pagina è un derivato: stesso programma, stessa pagina.
"""
import json
import os
import re

from . import check, index
from .facts import facts_of, object_of, trigger_of
from .lexicon import read_text
from .model import F, READING, classify_rule, parse_attribute, rejection

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map.html')
READING_CODES = {'ERR20', 'ERR21', 'WRN12'}  # segnalazioni del controllo su Funzionalità e Compiti


def _items(e, prop):
    for c in e.get('clauses', {}).get(prop, []):
        if c.get('text'):
            yield {'text': c['text'], 'line': c['line']}
        for it in c.get('items', []):
            yield {'text': it['text'], 'line': it['line']}


def _rejections(ex):
    """I messaggi di rifiuto che un esempio mostra."""
    out = [ex['rejected']] if ex.get('rejected') else []
    if ex.get('tableKind') == 'cases':
        for row in ex['table']['rows']:
            out += [m for m in map(check.rejected_message, row) if m]
    return [x for x in dict.fromkeys(out) if x is not True]


def _works(ex):
    """L'esempio mostra almeno un caso riuscito."""
    if ex.get('tableKind') == 'cases':
        return any(not any(map(check.rejected_message, row)) for row in ex['table']['rows'])
    return not ex.get('rejected')


def _loose(term):
    """Le parole di un termine, qualunque sia la vocale finale: `aperta`, `aperte`; `Figlio`, `Figli`."""
    return re.compile(r'\b' + r'\s+'.join(re.escape(re.sub(r'[aeio]$', '', w)) + '[aeio]?' for w in term.split()) + r'\b')


def _screens(prog, queries):
    out = {}
    for e in prog:
        if e['class'] != 'Screen':
            continue
        # Solo `il risultato dell'interrogazione X`: X da solo può essere una condizione con lo stesso nome.
        said = ' '.join(it['text'] for it in _items(e, 'shows'))
        shown = {q for q in queries if re.search(r"\b(interrogazione|risultato di)\s+%s\b" % re.escape(q), said)}
        out[e['name']] = {
            'id': e['id'], 'initial': bool(e.get('initial')),
            'who': [w['actor'] for w in e.get('who', []) if w.get('actor')],
            'goes': list(dict.fromkeys(a['target'] for a in e.get('allows', []) if a.get('kind') == 'Navigation')),
            'allows': [{'text': a['text'], 'line': a['line'], 'targets': a.get('targets', [])}
                       for a in e.get('allows', []) if a.get('kind') != 'Navigation'],
            'shows': sorted(shown)}
    return out


def _way(screens, actor, goal):
    """Il cammino più corto da una schermata iniziale dell'attore."""
    mine = {n for n, s in screens.items() if not actor or not s['who'] or actor in s['who']}
    queue = [[n] for n in screens if n in mine and screens[n]['initial']]
    seen = {p[0] for p in queue}
    while queue:
        path = queue.pop(0)
        if path[-1] == goal:
            return path
        for n in screens[path[-1]]['goes']:
            if n in mine and n not in seen:
                seen.add(n)
                queue.append(path + [n])
    return None


def _ways(screens, actor, name, query=False):
    out = []
    for n, s in screens.items():
        entry = next((a for a in s['allows'] if name in a['targets']), None)
        if entry or (query and name in s['shows']):
            way = _way(screens, actor, n)
            if way:
                out.append({'way': way, 'text': entry['text'] if entry else '',
                            'line': entry['line'] if entry else None})
    return sorted(out, key=lambda w: (len(w['way']), w['way']))


def build(m, root, lex):
    root = os.path.abspath(root)
    ix = index.build(m, root, lex)
    prog = [e for e in m['elements'] if e['area'] == 'program']
    by_id = {e['id']: e for e in m['elements']}
    of = lambda cls: [e for e in prog if e['class'] == cls]  # noqa: E731
    actions = {e['name']: e for e in of('Action')}
    queries = {e['name']: e for e in of('Query')}
    actors = [e['name'] for e in of('Actor')]
    screens = _screens(prog, set(queries))
    gaps = []

    def gap(kind, text, file, line, element=None):
        gaps.append({'kind': kind, 'text': text, 'file': file, 'line': line, 'element': element})

    # Esempi: quali azioni eseguono e quali rifiuti mostrano, in qualunque elemento stiano.
    examples, shown = {}, {}
    for e in prog:
        for ex in e.get('examples', []):
            if not ex.get('executes'):
                continue
            msgs = _rejections(ex)
            item = {'name': ex['name'], 'element': e['id'], 'file': e['file'], 'line': ex['line'], 'rejects': msgs,
                    'works': _works(ex)}
            examples.setdefault(ex['executes'], []).append(item)
            for msg in msgs:
                shown.setdefault((ex['executes'], msg), []).append(item)

    # Regole che rifiutano, dichiarate fuori dalle azioni (concetti e moduli).
    rules = {}
    for e in prog:
        if e['class'] in ('Action', 'Screen'):
            continue
        for prop in ('attributes', 'rules'):
            for it in _items(e, prop):
                body, msg = rejection(it['text'])
                if msg is not None:
                    rules.setdefault(msg, []).append({'text': body, 'message': msg, 'line': it['line'],
                                                      'change': classify_rule(it['text']).get('constraintKind') == 'change',
                                                      'file': e['file'], 'element': e['id']})

    reactions = []
    for e in of('Reaction'):
        trig = next(_items(e, 'trigger'), None)
        reactions.append({'id': e['id'], 'name': e['name'], 'trigger': trig['text'] if trig else '', 'fact': trigger_of(e),
                          'schedule': e.get('schedule', ''),
                          'effects': [{'text': x['text'], 'line': x['line']} for x in e.get('effects', [])],
                          'facts': facts_of(e)})

    def consequences(facts):
        out, todo, seen = [], set(facts), set()
        while True:
            new = [r for r in reactions if r['fact'] in todo and r['id'] not in seen]
            if not new:
                return out
            for r in new:
                seen.add(r['id'])
                out.append(r['id'])
                todo |= r['facts']

    # Condizioni con un nome (`aperta`) e valori derivati (`Disponibilità`), definiti dalle regole.
    conditions = []
    for e in prog:
        for x in e.get('rules', []):
            if x.get('kind') == 'NamedCondition':
                # `senza passaggio in una Corsa`: il nome della condizione è `senza passaggio`.
                term = re.split(r'\s+\w+\s+%s' % F['indef'], x['term'])[0]
                words = (x['subject'], term)
                conditions.append({'term': term, 'text': x['text'], 'file': e['file'], 'line': x['line'],
                                   'element': e['id'], 'words': [_loose(w) for w in words]})
    for t in m['terms']:
        for d in t['definedBy']:
            src = next((it for it in _items(by_id.get(d['owner'], {}), 'rules') if it['line'] == d['line']), None)
            if d.get('derived') and src:
                conditions.append({'term': t['text'], 'text': src['text'], 'file': d['file'], 'line': d['line'],
                                   'element': d['owner'], 'words': [_loose(t['text'])]})

    def meanings(texts):
        """Le definizioni che servono a capire quei testi, comprese quelle citate dalle definizioni."""
        out, todo = [], list(texts)
        while todo:
            text = todo.pop(0)
            for c in conditions:
                if c not in out and all(w.search(text) for w in c['words']):
                    out.append(c)
                    todo.append(c['text'])
        return [{k: v for k, v in c.items() if k != 'words'} for c in out]

    acts = {}
    for name, e in actions.items():
        inputs = []
        for it in _items(e, 'requires'):
            a = parse_attribute(it['text'])
            inputs.append({'text': rejection(it['text'])[0], 'line': it['line'], 'message': a.get('rejectionMessage')})
        checks = [{'text': p['condition'], 'line': p['line'], 'message': p.get('rejectionMessage')}
                  for p in e.get('preconditions', []) if 'condition' in p]
        # Un ingresso con messaggio compare una volta sola, fra gli ingressi.
        lines = {i['line'] for i in inputs}
        checks = [c for c in checks if c['line'] not in lines]
        own = {c['message'] for c in inputs + checks}
        for c in inputs + checks:
            c['file'], c['element'] = e['file'], e['id']
            c['examples'] = shown.get((name, c['message']), []) if c['message'] else []
        inherited = []
        for (who, msg), exs in shown.items():
            if who == name and msg not in own:
                found = rules.get(msg, [])
                if len(found) > 1:
                    # Lo stesso messaggio per chi modifica e per chi elimina: conta che cosa fa l'azione.
                    sets = any(x.get('kind') == 'Set' for x in e.get('effects', []))
                    found = [r for r in found if r['change'] == sets] or found
                inherited += [dict(r, examples=exs) for r in found]
        said = [c['text'] for c in checks + inherited] + [x['text'] for x in e.get('effects', [])]
        acts[name] = {
            'id': e['id'], 'inputs': inputs, 'checks': checks, 'inherited': inherited,
            'effects': [{'text': x['text'], 'line': x['line']} for x in e.get('effects', [])],
            'returns': [x['text'] for x in _items(e, 'returns')],
            'reactions': consequences(facts_of(e)), 'examples': examples.get(name, []),
            'conditions': meanings(said),
            'who': [w['actor'] for w in e.get('who', []) if w.get('actor')]}

    # Il grafo: che cosa entra in ogni azione e interrogazione (le informazioni che servono) e che cosa ne esce.
    nouns = [(_loose(e['name']), [e['id']]) for e in of('Concept')]
    for e in of('Value'):
        # Un valore non si conserva da sé: chi usa una Corsa usa l'Allenamento di cui è fatta.
        made = [u['element'] for u in ix['elements'][e['id']]['uses']
                if 'attributes' in u['in'] and u['element'].startswith('Concept:')]
        nouns.append((_loose(e['name']), made))
    outside = [(_loose(e['name']), [e['id']]) for e in of('ExternalSystem')]

    def mentions(text, among=nouns):
        text = re.sub(r'"[^"]*"', '""', text)
        hits = [(h.start(), i) for rx, ids in among for h in [rx.search(text)] if h for i in ids]
        return list(dict.fromkeys(i for _, i in sorted(hits)))

    messages = of('Message')

    def message_data(e):
        """I dati che i messaggi inviati mostrano: `{Titolo del Libro della Copia}`."""
        for x in e.get('effects', []):
            for msg in messages if x.get('kind') == 'Send' else []:
                if re.search(r'\b%s\b' % re.escape(msg['name']), x['text']):
                    for p in ('subject', 'text'):
                        for it in _items(msg, p):
                            for part in re.findall(r'\{([^}]*)\}', it['text']):
                                yield {'text': part, 'line': it['line'], 'element': msg['id']}

    def reads(needed, effects, written, own):
        out = {}

        def add(ids, src, via=None):
            for i in ids:
                why = {'text': src['text'], 'line': src['line'], 'element': src['element'], 'via': via}
                if why not in out.setdefault(i, []):
                    out[i].append(why)
        for src in needed + effects:
            direct = mentions(src['text'])
            if src in effects:
                direct = [i for i in direct if i not in written]
            if not src.get('input'):
                direct = [i for i in direct if i not in own]
            add(direct, src)
            for c in meanings([src['text']]):
                add([i for i in mentions(c['text']) if i not in own], src, c['term'])
        return [{'id': i, 'why': out[i]} for i in ix['elements'] if i in out]

    HOW = {'Create': 'crea', 'Delete': 'elimina', 'Set': 'cambia'}

    def writes(e, auto=None):
        out = []
        for x in e.get('effects', []):
            ids = []
            if x.get('kind') in ('Create', 'Delete'):
                ids = ['Concept:%s' % object_of(e, x, 'effects')]
            elif x.get('kind') == 'Set':
                ids = mentions(x['text'][:len(x['text']) - len(x.get('value', ''))])[:1]
            out += [{'id': i, 'how': HOW[x['kind']], 'auto': auto, 'line': x['line'], 'element': e['id']}
                    for i in ids if i in by_id]
            out += [{'id': i, 'how': 'usa', 'auto': auto, 'line': x['line'], 'element': e['id']}
                    for i in mentions(x['text'], outside)]
            if x.get('kind') == 'Send':
                # `si invia al Socio del Prestito`: il destinatario è il primo concetto, se è un attore.
                to = mentions(x['text'])[:1]
                out += [{'id': 'Actor:' + a, 'how': 'avvisa', 'auto': auto, 'line': x['line'], 'element': e['id']}
                        for a, same in identity.items() if same & set(to)]
        return out

    identity = {e['name']: {i for it in _items(e, 'is') for i in mentions(it['text'])} for e in of('Actor')}
    flows = {}
    for name, e in actions.items():
        a = acts[name]
        out = writes(e) + [w for i in a['reactions'] for w in writes(by_id[i], i)]
        own = set().union(*[identity.get(w, set()) for w in a['who']]) if a['who'] else set()
        needed = [dict(c, input=True) for c in a['inputs']] + a['checks'] + a['inherited'] + list(message_data(e))
        effects = [dict(x, element=e['id']) for x in a['effects']]
        flows['a:' + name] = {'reads': reads(needed, effects, {w['id'] for w in out}, own), 'writes': out, 'who': a['who']}
    for name, e in queries.items():
        who = [w['actor'] for w in e.get('who', []) if w.get('actor')]
        own = set().union(*[identity.get(w, set()) for w in who]) if who else set()
        said = [dict(it, element=e['id']) for p in ('receives', 'lists', 'orderedBy', 'forEach') for it in _items(e, p)]
        flows['q:' + name] = {'reads': reads(said, [], set(), own), 'writes': [], 'who': who}

    for r in reactions:
        e = by_id[r['id']]
        out = writes(e, r['id'])
        needed = [dict(it, element=e['id']) for it in _items(e, 'trigger')] + list(message_data(e))
        if e.get('forEachOf'):
            needed.append({'text': e['forEachOf'], 'line': e['clauses']['forEach'][0]['line'], 'element': e['id']})
        effects = [dict(x, element=e['id']) for x in r['effects']]
        # Che cosa la fa scattare: le azioni e le reazioni che producono quel fatto, oppure il tempo.
        cause = ['a:' + n for n, x in actions.items() if r['fact'] and r['fact'] in facts_of(x)]
        cause += ['r:' + x['name'] for x in reactions if r['fact'] and r['fact'] in x['facts'] and x is not r]
        if r['schedule']:
            cause.append('t:')
        flows['r:' + r['name']] = {'reads': reads(needed, effects, {w['id'] for w in out}, set()), 'writes': out,
                                   'who': [], 'cause': cause}

    services = {e['name']: e for e in of('ExposedService')}
    for name, e in services.items():
        said = [dict(it, element=e['id']) for p in ('receives', 'responds') for it in _items(e, p)]
        flows['s:' + name] = {'reads': reads(said, [], set(), set()), 'writes': [],
                              'who': [w['actor'] for w in e.get('who', []) if w.get('actor') in actors]}

    known = {'queries': queries, 'actions': actions, 'reactions': {e['name']: e for e in of('Reaction')}, 'services': services}

    def reading(e, result):
        """Una Funzionalità o un Compito, con i soli nomi che esistono: gli altri li segnala il controllo."""
        return dict({k: [x['name'] for x in e.get(k, []) if x['name'] in known[k]] for k in known},
                    id=e['id'], name=e['name'], file=e['file'], line=e['line'], result=' '.join((result or '').split()),
                    actor=next((w['actor'] for w in e.get('who', []) if w.get('actor')), ''))

    def group(name, result, **cited):
        """Un gruppo che il programma non dichiara."""
        return dict({k: cited.get(k, []) for k in known}, id=None, name=name, file=None, line=None, result=result, actor='')

    features = [reading(e, e.get('description')) for e in of('Feature')]
    tasks = [reading(e, e.get('result')) for e in of('Task')]
    declared = bool(features)
    lost = {k: [n for n in known[k] if not any(n in t[k] for t in tasks)] for k in ('actions', 'queries')}
    for a in actors:
        mine = [n for n in lost['actions'] if a in acts[n]['who']]
        mine_q = [n for n in lost['queries'] if a in flows['q:' + n]['who']]
        if mine or mine_q:
            tasks.append(dict(group('Altre azioni' if of('Task') else 'Tutte le azioni', 'Azioni e interrogazioni che nessun compito cita.',
                                    actions=mine, queries=mine_q), actor=a, loose=True))
    concepts = [e['id'] for e in of('Concept')]

    def host(t):
        """Una funzionalità contiene le reazioni che cita e quelle che ne conseguono."""
        cited = t['reactions']
        made = [facts_of(actions[n]) for n in t['actions']] + [facts_of(known['reactions'][n]) for n in cited]
        ids = consequences(set().union(*made))
        t['reactions'] = [n for n, e in known['reactions'].items() if e['id'] in ids or n in cited]

    if declared:
        for t in features:
            host(t)
        rest = {k: [n for n in known[k] if not any(n in t[k] for t in features)] for k in known}
        if any(rest.values()):
            features.append(dict(group('Senza funzionalità', 'Ciò che nessuna funzionalità cita.', **rest), loose=True))
    else:
        # Un programma che non ne dichiara: al loro posto i moduli.
        for mod in (m['program'] or {}).get('modules', []):
            t = group(mod['name'], mod.get('summary', ''), **{k: [n for n, e in known[k].items() if e['module'] == mod['name']]
                                                              for k in known if k != 'reactions'})
            host(t)
            features.append(t)
        for t in features:
            # Una reazione che nessuna azione fa scattare sta nel modulo che la dichiara.
            t['reactions'] += [n for n, e in known['reactions'].items() if e['module'] == t['name']
                               and not any(n in x['reactions'] for x in features)]
        features[:] = [t for t in features if any(t[k] for k in known)]
    touched = {n: {u['element'] for u in ix['elements'][e['id']]['uses'] if 'effects' in u['in']} for n, e in actions.items()}
    for t in features + tasks:
        t['steps'] = [{'action': n, 'ways': _ways(screens, t['actor'], n)} for n in t['actions']]
        t['reads'] = [{'query': n, 'id': queries[n]['id'], 'ways': _ways(screens, t['actor'], n, True),
                       'text': ix['elements'][queries[n]['id']]['summary']
                       or ' '.join(x['text'] for x in _items(queries[n], 'lists'))} for n in t['queries']]
        t['concepts'] = [c for c in concepts if any(c in touched[n] for n in t['actions'])]
        t['actors'] = [a for a in actors if any(a in acts[n]['who'] for n in t['actions'])
                       or any(a == w.get('actor') for n in t['queries'] for w in queries[n].get('who', []))]
        for s in t['steps'] if t in tasks else []:
            if not s['ways']:
                e = actions[s['action']]
                gap('schermata', '«%s» non si raggiunge da nessuna schermata di «%s».' % (s['action'], t['actor']),
                    e['file'], e['line'], e['id'])
    for name, a in acts.items():
        for c in a['inputs'] + a['checks']:
            if c['message'] and not c['examples']:
                gap('esempio', '«%s»: nessun esempio mostra il rifiuto «%s»' % (name, c['message']), c['file'], c['line'], a['id'])
    for f in check.check(m, lex):
        if f['code'] != 'WRN10':  # già fra i rifiuti senza esempio
            about = (f.get('element') or '').split(':', 1)[0] in READING or f['code'] in READING_CODES
            gap('compito' if about else 'controllo', '%s: %s' % (f['code'], f['message']), f['file'], f['line'], f.get('element'))

    # Chi dipende da una condizione o da una regola: l'indice segue i termini con la maiuscola, non `aperta`.
    leans = {}
    for e in prog:
        if e['class'] in READING:
            continue
        texts = [it['text'] for p in e.get('clauses', {}) for it in _items(e, p)]
        for c in meanings(texts):
            if c['element'] != e['id']:
                leans.setdefault(c['element'], {}).setdefault((c['line'], c['term']), []).append(e['id'])
    for a in acts.values():
        for r in a['inherited']:
            leans.setdefault(r['element'], {}).setdefault((r['line'], '«%s»' % r['message']), []).append(a['id'])

    words = {v['class']: k for k, v in lex.get('declarations', {}).items()}
    texts = {f: read_text(os.path.join(root, f)).split('\n') for f in sorted({e['file'] for e in ix['elements'].values()})}
    elements = {}
    for i, e in ix['elements'].items():
        elements[i] = {
            'kind': words.get(e['class'], e['class']), 'class': e['class'], 'name': e['name'], 'file': e['file'],
            'line': e['line'], 'module': e['module'], 'summary': ' '.join((by_id[i].get('description') or '').split()),
            'source': texts[e['file']][e['line'] - 1:e['endLine']],
            'uses': [u['element'] for u in e['uses'] if u['in'] != ['example']],
            'usedBy': [{'id': u['element'], 'lines': u['lines']} for u in e['usedBy'] if u['in'] != ['example']
                       and ix['elements'][u['element']]['class'] not in READING],
            'rules': [{'line': k[0], 'term': k[1], 'users': v} for k, v in sorted(leans.get(i, {}).items())],
            'tried': [u['element'] for u in e['usedBy'] if u['in'] == ['example']]}
    p = m['program'] or {}
    return {
        'program': {k: p.get(k) for k in ('name', 'version', 'intent', 'outOfScope', 'modules', 'knownProfiles', 'line')},
        'actors': [{'name': e['name'], 'id': e['id'], 'text': elements[e['id']]['summary']} for e in of('Actor')],
        'brief': ' '.join(next((e.get('description') or '' for e in of('Program')), '').split()), 'features': features, 'tasks': tasks, 'declared': declared, 'actions': acts, 'flows': flows, 'screens': screens,
        'reactions': [{k: v for k, v in r.items() if k not in ('fact', 'facts')} for r in reactions],
        'services': [{'id': e['id'], 'name': n, 'for': ' '.join(x['text'] for x in _items(e, 'for')).rstrip('.')}
                     for n, e in services.items()],
        'concepts': concepts, 'external': [e['id'] for e in of('ExternalSystem')],
        'elements': elements, 'gaps': gaps}


def as_html(data, root, out):
    """`root`: dove sta il progetto rispetto alla pagina, per i collegamenti all'editor."""
    try:
        rel = os.path.relpath(os.path.abspath(root), os.path.dirname(os.path.abspath(out))).replace(os.sep, '/')
    except ValueError:  # un altro disco: senza collegamenti
        rel = None
    blob = json.dumps(dict(data, root=rel), ensure_ascii=False, separators=(',', ':'))
    blob = blob.replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    title = str(data['program'].get('name') or 'Programma UC')
    title = title.replace('&', '&amp;').replace('<', '&lt;')
    return read_text(TEMPLATE).replace('%TITLE%', title).replace('%DATA%', blob)
