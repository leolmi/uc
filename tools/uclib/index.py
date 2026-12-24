"""Indice di un progetto UC, ricavato dal modello di `model.parse_project`.

Serve a navigare: dove si dichiara ogni elemento (file, righe di inizio e fine), che cosa
contiene ogni modulo, dove si definisce e dove si usa ogni termine, quali elementi ne usano
altri. È la base della vista HTML, del server di linguaggio e del diff semantico: gli
identificatori degli elementi (`Classe:Nome`) sono stabili finché il nome non cambia.
"""
import os
import re

from .lexicon import read_text
from .model import PROPER_NAMES

SUMMARY = 120
PARTS = {'Attribute', 'NamedCondition', 'Input', 'LocalName', 'Capability'}  # termini definiti dentro un elemento
MODULE_CLAUSES = {'uses', 'modules'}  # Module.uses, Program.modules: → Module
ACTOR_CLAUSES = {'who', 'for'}  # Action.who, Screen.for, Path.for, ExposedService.for: → Actor


def _summary(text):
    text = ' '.join((text or '').split())
    m = re.match(r'(.+?[.!?])(?:\s|$)', text)
    first = m.group(1) if m else text
    return first if len(first) <= SUMMARY else first[:SUMMARY - 1].rstrip() + '…'


def _end_lines(root, elements):
    """Ultima riga non vuota di ogni dichiarazione: fino alla dichiarazione successiva del file."""
    by_file = {}
    for e in elements:
        by_file.setdefault(e['file'], []).append(e)
    ends = {}
    for f, lst in by_file.items():
        path = os.path.join(root, f)
        lines = read_text(path).split('\n') if os.path.isfile(path) else []
        lst = sorted(lst, key=lambda x: x['line'])
        for k, e in enumerate(lst):
            stop = (lst[k + 1]['line'] - 1) if k + 1 < len(lst) else len(lines)
            # senza il testo (versione letta da un modello salvato) le righe vuote non si possono togliere
            while stop > e['line'] and stop <= len(lines) and not lines[stop - 1].strip():
                stop -= 1
            ends[e['id']] = max(stop, e['line'])
    return ends


def build(m, root, lex):
    els = m['elements']
    ends = _end_lines(root, els)
    owners = {}  # termine -> elementi che lo definiscono
    parts = set()  # termini che sono solo parti (attributi, ingressi) di qualche elemento
    for t in m['terms']:
        # Un termine dichiarato (concetto, azione…) porta alla dichiarazione, non agli attributi omonimi.
        decl = {d['owner'] for d in t['definedBy'] if d['class'] not in PARTS}
        owners[t['text']] = sorted(decl or {d['owner'] for d in t['definedBy']})
        if not decl:
            parts.add(t['text'])

    elements = {}
    for e in els:
        elements[e['id']] = {
            'class': e['class'], 'name': e['name'], 'file': e['file'], 'line': e['line'],
            'endLine': ends.get(e['id'], e['line']), 'area': e['area'], 'module': e['module'],
            'summary': _summary(e.get('description')), 'defines': [], 'uses': [], 'usedBy': []}
        if e.get('layout'):
            elements[e['id']]['layout'] = e['layout']

    terms = {}
    for t in m['terms']:
        terms[t['text']] = {
            'definedBy': [{'class': d['class'], 'element': d['owner'], 'file': d['file'], 'line': d['line']}
                          for d in t['definedBy']],
            'usedAt': []}
        for d in t['definedBy']:
            if d['owner'] in elements and t['text'] not in elements[d['owner']]['defines']:
                elements[d['owner']]['defines'].append(t['text'])

    edges = {}
    for e in els:
        # Gli elementi che `e` nomina per dichiarazione: servono a capire di chi è una parte omonima.
        named = set()
        for ref in e.get('refs', []):
            if ref['term'] in terms and ref['term'] not in parts:
                named.update(_targets(_as_written(owners.get(ref['term'], []), ref, elements), ref['in'],
                                      elements, e['class']))
        for ref in e.get('refs', []):
            if ref['term'] not in terms:
                continue
            terms[ref['term']]['usedAt'].append({'element': e['id'], 'file': e['file'], 'line': ref['line'],
                                                 'in': ref['in']})
            cands = _as_written(owners.get(ref['term'], []), ref, elements)
            if ref['term'] in parts and len(cands) > 1:
                # `Nome` è di più concetti: è quello di `e`, se ne ha uno; altrimenti di quelli che `e` nomina.
                cands = [e['id']] if e['id'] in cands else ([c for c in cands if c in named] or cands)
            for target in _targets(cands, ref['in'], elements, e['class']):
                if target != e['id']:
                    edge = edges.setdefault((e['id'], target), {'in': set(), 'lines': set()})
                    edge['in'].add(ref['in'])
                    edge['lines'].add(ref['line'])
    for (src, dst), info in sorted(edges.items()):
        elements[src]['uses'].append({'element': dst, 'in': sorted(info['in']), 'lines': sorted(info['lines'])})
        elements[dst]['usedBy'].append({'element': src, 'in': sorted(info['in']), 'lines': sorted(info['lines'])})
    for t in terms.values():
        t['usedAt'].sort(key=lambda u: (u['file'], u['line'], u['element'], u['in']))
    for e in elements.values():
        e['defines'].sort()

    groups = _groups(m, els)
    return {
        'project': m['project'],
        'language': m['language'],
        'program': {k: m['program'][k] for k in ('name', 'version') if m['program'] and k in m['program']},
        'groups': groups,
        'elements': dict(sorted(elements.items())),
        'terms': dict(sorted(terms.items(), key=lambda kv: kv[0].lower())),
    }


def _as_written(candidates, ref, elements):
    """Un nome proprio (azione, modulo, schermata…) si cita solo nella forma dichiarata: `Saluti` non è
    l'Azione Saluta, anche se ne ha la chiave. Se il testo dice il tipo (`la Schermata Allenamenti`) vale quello."""
    if ref.get('class'):
        candidates = [c for c in candidates if c in elements and elements[c]['class'] == ref['class']] or candidates
    w = ref.get('as')
    if not w:
        return candidates
    kept = [c for c in candidates if c not in elements or elements[c]['class'] not in PROPER_NAMES
            or elements[c]['name'].lower() == w.lower()]
    return kept or candidates


SCREEN_SOURCES = {'Screen', 'Path', 'Window'}
SCREEN_CLAUSES = {'steps', 'appliesTo'}


def _targets(candidates, clause, elements, source=None):
    """Gli elementi a cui porta un termine definito più volte (ERR09 lo lascia al contesto): prima quelli
    del programma; nelle clausole degli attori gli attori, altrove gli altri."""
    cands = [c for c in candidates if c in elements]
    modules = [c for c in cands if elements[c]['class'] == 'Module']
    if clause in MODULE_CLAUSES:
        cands = modules or cands
    else:
        cands = [c for c in cands if c not in modules] or cands
    if len(cands) > 1:
        # Una schermata con il nome di un concetto: ci si arriva solo da schermate, percorsi e finestre.
        screens = [c for c in cands if elements[c]['class'] == 'Screen']
        if screens and len(screens) < len(cands):
            if source in SCREEN_SOURCES and clause in SCREEN_CLAUSES:
                cands = screens
            elif not (source in SCREEN_SOURCES and clause == 'allows'):
                # in `Permette:` restano entrambi: `andare a X` e `eseguire X` non si distinguono qui
                cands = [c for c in cands if c not in screens]
    if len(cands) > 1:
        prog = [c for c in cands if elements[c]['area'] == 'program']
        cands = prog or cands
    if len(cands) > 1:
        actors = [c for c in cands if elements[c]['class'] == 'Actor']
        others = [c for c in cands if elements[c]['class'] != 'Actor']
        cands = (actors or cands) if clause in ACTOR_CLAUSES else (others or cands)
    return cands


def _groups(m, els):
    """Il programma diviso come lo legge una persona: uc.md, i moduli nell'ordine di `Moduli:`,
    poi i file fuori dai moduli, i layout e i profili."""
    in_file = {}
    for e in sorted(els, key=lambda x: (x['file'], x['line'])):
        in_file.setdefault(e['file'], []).append(e['id'])
    out, seen = [], set()

    def add(kind, name, files, summary=''):
        ids = [i for f in files for i in in_file.get(f, [])]
        out.append({'kind': kind, 'name': name, 'files': files, 'summary': summary, 'elements': ids})
        seen.update(files)

    if 'uc.md' in in_file:
        add('program', m['program']['name'] if m['program'] else 'uc.md', ['uc.md'])
    for mod in (m['program'] or {}).get('modules', []):
        if mod.get('file') and mod['file'] in in_file and mod['file'] not in seen:
            add('module', mod['name'], [mod['file']], mod.get('summary', ''))
    rest = [f for f in sorted(in_file) if f not in seen]
    for f in [f for f in rest if not f.startswith(('layouts/', 'profiles/'))]:
        add('file', f, [f])
    layouts = {}
    for f in rest:
        if f.startswith('layouts/'):
            layouts.setdefault(f.split('/')[1], []).append(f)
    for name, files in sorted(layouts.items()):
        add('layout', name, files)
    profiles = [f for f in rest if f.startswith('profiles/')]
    if profiles:
        add('profiles', 'profiles', profiles)
    return out


# ---------------------------------------------------------------- vista Markdown

def _link(file, line, end=None):
    where = '%s:%d' % (file, line) + ('-%d' % end if end and end != line else '')
    return '[%s](%s#L%d)' % (where, file, line)


def as_markdown(ix, lex):
    """Indice da leggere: per gruppo gli elementi con il loro posto, poi i termini con definizioni e usi.
    I nomi delle classi sono quelli del lessico; i link sono relativi alla radice del progetto."""
    names = lex.get('names', {})
    decl = {v['class']: k for k, v in lex.get('declarations', {}).items()}
    cls_word = lambda c: decl.get(c) or names.get(c, c)  # noqa: E731
    els = ix['elements']
    title = ' '.join(x for x in (ix['program'].get('name'), ix['program'].get('version')) if x) or ix['project']
    out = ['# Indice: %s' % title, '']
    for g in ix['groups']:
        head = g['name'] if g['kind'] != 'module' else '%s: %s' % (cls_word('Module'), g['name'])
        files = ', '.join('[%s](%s)' % (f, f) for f in g['files']) if g['kind'] in ('program', 'module') else ''
        out.append('## %s' % head + (' — ' + files if files else ''))
        out.append('')
        if g['summary']:
            out += [g['summary'], '']
        for i in g['elements']:
            e = els[i]
            if e['class'] in ('Module', 'Program'):
                continue
            line = '- %s **%s** — %s' % (cls_word(e['class']), e['name'], _link(e['file'], e['line'], e['endLine']))
            if e['summary']:
                line += ' — ' + e['summary']
            n = len(e['usedBy'])
            if n:
                line += ' (usato da %d)' % n
            out.append(line)
        if out[-1]:
            out.append('')
    out += ['## Termini', '', '| Termine | Definito da | Usato in |', '|---|---|---|']
    for text, t in ix['terms'].items():
        defs = ', '.join('%s %s' % (names.get(d['class'], d['class']), _link(d['file'], d['line']))
                         for d in t['definedBy'])
        users = sorted({u['element'] for u in t['usedAt']} - {d['element'] for d in t['definedBy']})
        users = [u for u in users if u in els]
        same = [els[u]['name'] for u in users]
        used = ', '.join(els[u]['name'] + (' (%s)' % names.get(els[u]['class'], els[u]['class'])
                                           if same.count(els[u]['name']) > 1 else '') for u in users)
        out.append('| %s | %s | %s |' % (text, defs, used.replace('|', '\\|') or '—'))
    return '\n'.join(out) + '\n'
