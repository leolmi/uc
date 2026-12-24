"""Fatti che le azioni e le reazioni producono, e quelli che fanno scattare una reazione.

Serve a sapere quali reazioni provoca un'azione. Riconosce solo i fatti che si leggono dalla forma
della frase: un concetto creato o eliminato. Per gli altri (un attributo che cambia, una condizione che
diventa vera) `trigger_of` risponde `None`: decide chi interpreta.
"""
from .model import classify_effect, entries


def object_of(e, effect, clause):
    """Il concetto che un effetto (o il fatto che attiva una reazione) crea o elimina."""
    refs = [r for r in e.get('refs', []) if r['line'] == effect['line'] and r['in'] == clause]
    if effect.get('kind') == 'Create':
        subject = effect.get('subject', '')
        found = [r['term'] for r in refs if subject.startswith((r.get('as') or r['term'], r['term']))]
        return max(found, key=len) if found else None
    if effect.get('kind') == 'Delete':
        return refs[-1]['term'] if refs else None
    return None


def facts_of(e):
    """I fatti che gli effetti di un'azione o di una reazione producono."""
    return {(x['kind'], object_of(e, x, 'effects')) for x in e.get('effects', [])
            if x.get('kind') in ('Create', 'Delete')}


def trigger_of(e):
    """Il fatto che fa scattare una reazione, o None se la forma non lo dice."""
    for v in e['clauses'].get('trigger', []):
        for it in entries(v):
            t = dict(classify_effect(it['text'], None), line=it['line'])
            return (t['kind'], object_of(e, t, 'trigger')) if t['kind'] in ('Create', 'Delete') else None
    return None


def provoked(reactions, facts):
    """Gli identificatori delle reazioni che quei fatti fanno scattare, anche attraverso altre reazioni."""
    out, facts = [], set(facts)
    while True:
        new = [r for r in reactions if r['id'] not in out and trigger_of(r) in facts]
        if not new:
            return out
        for r in new:
            out.append(r['id'])
            facts |= facts_of(r)
