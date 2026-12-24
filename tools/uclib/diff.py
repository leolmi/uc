"""Diff semantico fra due versioni di un progetto UC.

Confronta gli elementi per identificatore (`Classe:Nome`), non le righe: un elemento spostato
o riformattato senza cambiare contenuto non è una modifica. Per ogni elemento cambiato dice
quali clausole cambiano e come (voci aggiunte, tolte, modificate, riordinate), e quali
elementi lo usano: sono quelli da rivedere nella release. È il punto di partenza di una
modifica puntuale (`uc-evolve`): la differenza fra la versione che una release realizza e
quella attuale.
"""
import difflib
import json
import os
import re
import subprocess
import tempfile

from . import index as indexmod
from . import model

KINDS = ['added', 'removed', 'renamed', 'changed']
SIMILAR = 0.6   # due voci con questa somiglianza sono la stessa voce modificata
RENAMED = 0.8   # un elemento tolto e uno aggiunto della stessa classe con questa somiglianza: rinominato
# Clausole del programma che non toccano chi lo cita: versione e indicazioni di lettura (layout, profili).
NO_IMPACT = {'version', 'ucVersion', 'knownLayouts', 'knownProfiles'}
# Del programma, ciò che orienta solo chi legge: l'intento, l'elenco dei moduli, i rimandi.
PROGRAM_READING = {'description', 'notes', 'other', 'modules', 'knownLayouts', 'knownProfiles'}
ORDERED = {'when', 'modules', 'steps', 'orderedBy'}  # clausole in cui l'ordine conta


def _norm(text):
    return ' '.join((text or '').split()).rstrip('.').strip()


def _flatten(item):
    text = _norm(item.get('text', ''))
    kids = [_flatten(c) for c in item.get('items', [])]
    return text + (' [' + '; '.join(kids) + ']' if kids else '')


def _entries(value):
    out = []
    if value.get('text'):
        out.append(_norm(value['text']))
    out += [_flatten(it) for it in value.get('items', [])]
    return [x for x in out if x]


def _strip_lines(x):
    if isinstance(x, dict):
        return {k: _strip_lines(v) for k, v in x.items() if k != 'line'}
    if isinstance(x, list):
        return [_strip_lines(v) for v in x]
    return x


def _key_of(el, prop):
    """Chiave che riconosce la stessa voce fra due versioni, quando la clausola ne ha una."""
    if prop == 'attributes':
        return lambda t: model.parse_attribute(t)['name']
    if prop == 'conventions':
        return lambda t: t.split(':', 1)[0].strip().lower()
    return None


def content(el):
    """Il contenuto di un elemento che conta per il diff: clausole, descrizione, note, prosa, esempi."""
    props = {}
    names = model.CITES if el['class'] in model.READING else {}
    for prop, values in el.get('clauses', {}).items():
        if prop in names and prop in el:
            props[prop] = [x['name'] for x in el[prop]]  # un nome per voce: si vede quale si è spostato
            continue
        for v in values:
            key = prop + (':' + v['variable'] if v.get('variable') else '')
            props.setdefault(key, []).extend(_entries(v))
    if el.get('description'):
        props['description'] = [_norm(el['description'])]
    for n in el.get('notes', []):
        props.setdefault('notes', []).append(_norm(n.get('text') if isinstance(n, dict) else n))
    for o in el.get('other', []):
        sec = o.get('section')
        props.setdefault('other' + (':' + sec if sec else ''), []).extend(_entries(o))
    for ex in el.get('examples', []):
        body = _strip_lines({k: v for k, v in ex.items() if k not in ('name',)})
        props.setdefault('examples', []).append(ex['name'] + ' = ' + json.dumps(body, ensure_ascii=False,
                                                                                 sort_keys=True))
    return props


def _pairs(removed, added, key):
    """Accoppia voci tolte e aggiunte che sono la stessa voce modificata."""
    changed = []
    if key:
        rk = {key(r): r for r in removed}
        for a in list(added):
            k = key(a)
            if k in rk and rk[k] in removed:
                changed.append({'from': rk[k], 'to': a})
                removed.remove(rk[k])
                added.remove(a)
    for a in list(added):
        best, score = None, SIMILAR
        for r in removed:
            s = difflib.SequenceMatcher(None, r, a).ratio()
            if s >= score:
                best, score = r, s
        if best is not None:
            changed.append({'from': best, 'to': a})
            removed.remove(best)
            added.remove(a)
    return changed


def _examples(old, new):
    o = dict(x.split(' = ', 1) for x in old)
    n = dict(x.split(' = ', 1) for x in new)
    out = {'property': 'examples'}
    out['removed'] = sorted(set(o) - set(n))
    out['added'] = sorted(set(n) - set(o))
    out['changed'] = [{'from': k, 'to': k} for k in sorted(set(o) & set(n)) if o[k] != n[k]]
    return out


def compare_props(old_el, new_el):
    old, new = content(old_el), content(new_el)
    out = []
    for prop in sorted(set(old) | set(new)):
        a, b = old.get(prop, []), new.get(prop, [])
        if a == b:
            continue
        if prop == 'examples':
            d = _examples(a, b)
        else:
            removed = [x for x in a if x not in b]
            added = [x for x in b if x not in a]
            d = {'property': prop, 'changed': _pairs(removed, added, _key_of(new_el, prop.split(':')[0])),
                 'removed': removed, 'added': added}
            if not removed and not added and not d['changed'] and sorted(a) == sorted(b):
                if prop.split(':')[0] not in ORDERED:
                    continue
                d['reordered'] = True
        d = {k: v for k, v in d.items() if v not in ([], None)}
        if len(d) > 1:
            out.append(d)
    return out


def _signature(el):
    return json.dumps(content(el), ensure_ascii=False, sort_keys=True)


def compare(old_m, new_m, old_root, new_root, lex):
    old_els = {e['id']: e for e in old_m['elements']}
    new_els = {e['id']: e for e in new_m['elements']}
    old_ix = indexmod.build(old_m, old_root, lex)
    new_ix = indexmod.build(new_m, new_root, lex)
    changes = []
    removed = sorted(set(old_els) - set(new_els))
    added = sorted(set(new_els) - set(old_els))

    # Rinomine: stessa classe, contenuto molto simile.
    for r in list(removed):
        best, score = None, RENAMED
        for a in added:
            if old_els[r]['class'] != new_els[a]['class']:
                continue
            s = difflib.SequenceMatcher(None, _signature(old_els[r]), _signature(new_els[a])).ratio()
            if s >= score:
                best, score = a, s
        if best:
            removed.remove(r)
            added.remove(best)
            changes.append(_change('renamed', new_els[best], new_ix, old_el=old_els[r], old_ix=old_ix))

    for i in added:
        changes.append(_change('added', new_els[i], new_ix))
    for i in removed:
        changes.append(_change('removed', old_els[i], old_ix))
    for i in sorted(set(old_els) & set(new_els)):
        props = compare_props(old_els[i], new_els[i])
        moved = old_els[i]['file'] != new_els[i]['file']
        if props or moved:
            changes.append(_change('changed', new_els[i], new_ix, old_el=old_els[i], props=props, old_ix=old_ix))
    # Ciò che organizza solo la lettura (03 §11.4) si elenca, ma non chiede di aggiornare le release.
    reading = _reading_modules(old_m) | _reading_modules(new_m)
    for c in changes:
        props = {p['property'].split(':')[0] for p in c.get('properties', [])}
        program = c['class'] == 'Program' and c['kind'] == 'changed'
        if c['class'] in model.READING or c['class'] == 'Module' and c['name'] in reading or \
                program and props <= PROGRAM_READING:
            c['normative'] = False
            c.pop('impact', None)
        elif program and props <= PROGRAM_READING | NO_IMPACT:
            c.pop('impact', None)
    changes.sort(key=lambda c: (c['file'], c['line'] or 0, KINDS.index(c['kind']), c['element']))
    summary = {k: sum(1 for c in changes if c['kind'] == k) for k in KINDS}
    return {
        'from': _about(old_m),
        'to': _about(new_m),
        'summary': summary,
        'changes': changes,
    }


def _reading_modules(m):
    """I moduli che contengono solo Funzionalità e Compiti."""
    inside = {}
    for e in m['elements']:
        if e.get('module') and e['class'] != 'Module':
            inside.setdefault(e['module'], set()).add(e['class'])
    ruled = {e['name'] for e in m['elements'] if e['class'] == 'Module' and e.get('rules')}
    return {n for n, classes in inside.items() if classes <= model.READING} - ruled


def _about(m):
    p = m['program'] or {}
    return {'project': m['project'], 'name': p.get('name'), 'version': p.get('version')}


def _change(kind, el, ix, old_el=None, props=None, old_ix=None):
    c = {'kind': kind, 'element': el['id'], 'class': el['class'], 'name': el['name'], 'file': el['file'],
         'line': el['line']}
    if kind == 'renamed':
        c['from'] = old_el['id']
        props = compare_props(old_el, el)
    if old_el is not None and old_el['file'] != el['file']:
        c['movedFrom'] = old_el['file']
    if props:
        c['properties'] = props
    # Chi lo usa ora, e chi lo usava con il vecchio nome: i riferimenti rimasti indietro vanno rivisti.
    used = {u['element'] for u in ix['elements'].get(el['id'], {}).get('usedBy', [])}
    if old_ix and old_el is not None:
        used |= {u['element'] for u in old_ix['elements'].get(old_el['id'], {}).get('usedBy', [])}
    # Funzionalità e Compiti che lo citano non cambiano con lui; un nome rimasto indietro lo segnala ERR10.
    used = sorted(u for u in used if u.split(':', 1)[0] not in model.READING)
    # Profili e layout citano il programma per nome: la versione e il loro elenco non li toccano.
    no_impact = kind == 'changed' and props and all(p.get('property') in NO_IMPACT for p in props)
    if used and kind != 'added' and not no_impact:
        c['impact'] = used
    return c


# ---------------------------------------------------------------- versioni da git

def _git(cwd, *args):
    r = subprocess.run(['git', '-C', cwd] + list(args), capture_output=True)
    if r.returncode != 0:
        raise RuntimeError('git %s: %s' % (' '.join(args), r.stderr.decode('utf-8', 'replace').strip()))
    return r.stdout


def checkout(project, ref, dest):
    """Scrive in `dest` i file `.uc.md` del progetto com'erano nella revisione `ref` (senza toccare il repo)."""
    project = os.path.abspath(project)
    prefix = _git(project, 'rev-parse', '--show-prefix').decode('utf-8').strip()
    names = _git(project, 'ls-tree', '-r', '--name-only', '--full-name', ref, '--', '.').decode('utf-8').splitlines()
    top = _git(project, 'rev-parse', '--show-toplevel').decode('utf-8').strip()
    for name in names:
        if not name.endswith('.uc.md') and os.path.basename(name) != 'uc.md':
            continue
        rel = name[len(prefix):] if prefix and name.startswith(prefix) else name
        data = _git(top, 'show', '%s:%s' % (ref, name))
        path = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)
    return dest


def at(project, ref):
    """Cartella temporanea con il progetto alla revisione `ref`; `None` = la copia di lavoro."""
    if ref is None:
        return None, os.path.abspath(project)
    tmp = tempfile.TemporaryDirectory(prefix='uc-diff-')
    return tmp, checkout(project, ref, tmp.name)


# ---------------------------------------------------------------- vista testuale

def as_markdown(d, lex):
    names = lex.get('names', {})
    decl = {v['class']: k for k, v in lex.get('declarations', {}).items()}
    labels = {}
    for cls, entry in lex.get('classes', {}).items():
        for c in entry.get('clauses', []) + entry.get('subsections', []):
            labels.setdefault((cls, c['property']), c['label'])
    word = {'added': 'aggiunto', 'removed': 'tolto', 'renamed': 'rinominato', 'changed': 'cambiato'}
    f, t = d['from'], d['to']
    out = ['# Differenze: %s %s → %s %s' % (f['name'] or f['project'], f['version'] or '',
                                            t['name'] or t['project'], t['version'] or ''), '']
    s = d['summary']
    out += ['%d aggiunti, %d tolti, %d rinominati, %d cambiati.' % (s['added'], s['removed'], s['renamed'],
                                                                    s['changed']), '']
    if d['changes'] and all(c.get('normative') is False for c in d['changes']):
        out += ['Nessuna modifica riguarda le release: cambia solo come si legge il programma.', '']
    for c in d['changes']:
        cls = decl.get(c['class']) or names.get(c['class'], c['class'])
        head = '## %s **%s** — %s' % (cls, c['name'], word[c['kind']])
        if c['kind'] == 'renamed':
            head += ' (era %s)' % c['from'].split(':', 1)[1]
        out.append(head)
        out.append('')
        where = '[%s:%d](%s#L%d)' % (c['file'], c['line'], c['file'], c['line'])
        if c.get('movedFrom'):
            where += ', prima in %s' % c['movedFrom']
        if c.get('normative') is False:
            where += ' — non riguarda le release'
        out += [where, '']
        for p in c.get('properties', []):
            prop, _, var = p['property'].partition(':')
            label = labels.get((c['class'], prop)) or labels.get(('Example', prop)) or prop
            if var:
                label += ' ' + var
            out.append('- %s' % label)
            for x in p.get('removed', []):
                out.append('  - tolto: %s' % _short(x))
            for x in p.get('added', []):
                out.append('  - aggiunto: %s' % _short(x))
            for x in p.get('changed', []):
                out.append('  - cambiato: %s' % (_short(x['from']) if x['from'] == x['to'] else
                                                 '%s → %s' % (_short(x['from']), _short(x['to']))))
            if p.get('reordered'):
                out.append('  - stesso contenuto, ordine diverso')
        if c.get('impact'):
            short = [i.split(':', 1)[1] for i in c['impact']]
            shown = [n + (' (%s)' % names.get(i.split(':', 1)[0], i.split(':', 1)[0]) if short.count(n) > 1 else '')
                     for i, n in zip(c['impact'], short)]
            out += ['', 'Da rivedere, perché lo usano: %s.' % ', '.join(shown)]
        out.append('')
    return '\n'.join(out).rstrip('\n') + '\n'


def _short(text, n=140):
    text = re.sub(r' = \{.*$', '', text)
    return text if len(text) <= n else text[:n - 1].rstrip() + '…'
