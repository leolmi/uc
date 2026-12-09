"""Passo di consolidamento di un'estrazione UC: misura, confronta con il passo precedente, dà l'esito.

Uso:
  python -I consolidate.py <progetto.uc> [--max <n>] [--dry]

Esegue il controllo deterministico del nucleo sul progetto, toglie gli avvisi motivati in
`extraction/consolidation/accepted.md`, salva il passo in `extraction/consolidation/pass-NN.json`
e stampa che cosa è stato risolto, che cosa è nuovo, che cosa resta, quali elementi sono spariti
e l'esito:

  clean      nessun errore e nessun avviso non motivato            (codice di uscita 0)
  continue   ci sono difetti, e l'ultimo passo ne ha tolti          (1)
  stalled    due passi di seguito senza togliere nessun difetto     (2)
  regressed  difetti in più del passo precedente, o elementi spariti (3)
  limit      troppi passi con difetti aperti                        (4)

Un elemento rinominato non è sparito se la rinomina è dichiarata in
`extraction/consolidation/renames.md` (righe `| Classe:Nome vecchio | Classe:Nome nuovo | motivo |`).
Una motivazione copre i difetti che c'erano quando è stata scritta: se sotto la stessa riga ne
compaiono altri, l'esito è `regressed`. Con `--dry` non salva il passo. Solo libreria standard; stesso progetto, stessa uscita.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))

from uclib import check, lexicon, model  # noqa: E402
from uclib.lexicon import read_text, write_text  # noqa: E402

FOLDER = os.path.join('extraction', 'consolidation')
ACCEPTED = 'accepted.md'
RENAMES = 'renames.md'
VERDICTS = ['clean', 'continue', 'stalled', 'regressed', 'limit']
# Classi che fanno il contenuto del programma: se un elemento sparisce, il passo ha tolto qualcosa.
CONTENT = ('Concept', 'Value', 'Actor', 'Action', 'Reaction', 'Schedule', 'Procedure', 'Query', 'Message',
           'ExposedService', 'ExternalSystem', 'Screen', 'Path', 'Window')


def key(f):
    """Un difetto senza la riga: le righe si spostano a ogni correzione, il difetto resta lo stesso."""
    return '%s | %s | %s | %s' % (f['code'], f['file'], f.get('element') or '-', f['message'])


def accepted(folder):
    """Le righe della tabella di `accepted.md`: | codice | file | elemento | messaggio | motivo | fonte |."""
    path = os.path.join(folder, ACCEPTED)
    out, bad = {}, []
    if not os.path.isfile(path):
        return out, bad
    for line in read_text(path).split('\n'):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 6 or not re.match(r'^[A-Z]{3}\d\d$', cells[0]):
            continue
        k = '%s | %s | %s | %s' % (cells[0], cells[1], cells[2] or '-', cells[3])
        if cells[0].startswith('ERR') or not cells[4] or not cells[5]:
            bad.append(k)
        else:
            out[k] = cells[4]
    return out, bad


def renames(folder):
    path = os.path.join(folder, RENAMES)
    out = {}
    if os.path.isfile(path):
        for line in read_text(path).split('\n'):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            ids = [c for c in cells[:2] if re.match(r'^[A-Z]\w+:.+', c)]
            if len(cells) >= 3 and len(ids) == 2 and cells[2]:
                out[cells[0]] = cells[1]
    return out


def lost_elements(last, now):
    """Gli elementi del passo precedente che non ci sono più, tolte le rinomine dichiarate."""
    names = now.get('renames', {})
    return sorted(i for i in set(last['elements']) - set(now['elements']) if names.get(i) not in now['elements'])


def grown(last, now):
    """Le motivazioni sotto cui sono comparsi difetti nuovi."""
    before = last.get('acceptedCount', {})
    return sorted(k for k, n in now['acceptedCount'].items() if k in before and n > before[k])


def examples_of(m):
    return sum(len(e.get('examples', [])) for e in m['elements'])


def measure(project):
    m = model.parse_project(project)
    found = check.check(m, lexicon.load(m['language']))
    folder = os.path.join(project, FOLDER)
    acc, bad = accepted(folder)
    keys = sorted({key(f) for f in found})
    open_keys = [k for k in keys if k not in acc]
    sev = {key(f): f['severity'] for f in found}
    count = {}
    for f in found:
        count[key(f)] = count.get(key(f), 0) + 1
    by_code = {}
    for k in open_keys:
        by_code[k.split(' | ')[0]] = by_code.get(k.split(' | ')[0], 0) + 1
    return {
        'program': (m['program'] or {}).get('name'),
        'open': open_keys,
        'accepted': sorted(k for k in keys if k in acc),
        'acceptedCount': {k: count[k] for k in keys if k in acc},
        'renames': renames(folder),
        'acceptedUnused': sorted(k for k in acc if k not in keys),
        'acceptedRefused': bad,
        'errors': sum(1 for k in open_keys if sev[k] == 'error'),
        'warnings': sum(1 for k in open_keys if sev[k] == 'warning'),
        'format': sum(1 for k in open_keys if sev[k] == 'format'),
        'byCode': dict(sorted(by_code.items())),
        'elements': sorted(e['id'] for e in m['elements'] if e['class'] in CONTENT),
        'examples': examples_of(m),
    }, found


def passes(folder):
    if not os.path.isdir(folder):
        return []
    names = sorted(n for n in os.listdir(folder) if re.match(r'^pass-\d\d\.json$', n))
    return [json.loads(read_text(os.path.join(folder, n))) for n in names]


def verdict(now, before, limit):
    if before and (lost_elements(before[-1], now) or grown(before[-1], now)):
        return 'regressed'
    if not now['open'] and not now['acceptedRefused']:
        return 'clean'
    if before:
        last = before[-1]
        if lost_elements(last, now) or grown(last, now) or len(now['open']) > len(last['open']):
            return 'regressed'
        still = len(now['open']) >= len(last['open'])
        if still and len(before) >= 2 and len(last['open']) >= len(before[-2]['open']):
            return 'stalled'
    # Contano solo i passi con difetti aperti: quelli puliti fra una rilettura e l'altra no.
    if sum(1 for p in before if p['open']) + 1 >= limit:
        return 'limit'
    return 'continue'


def report(now, before, v, found):
    out = ['Passo %02d — %s' % (len(before) + 1, now['program'] or '')]
    out.append('%d errori, %d avvisi, %d di formato; %d avvisi motivati (in %d righe); %d elementi, %d esempi'
               % (now['errors'], now['warnings'], now['format'], sum(now['acceptedCount'].values()),
                  len(now['accepted']), len(now['elements']), now['examples']))
    if now['byCode']:
        out.append('Per codice: ' + ', '.join('%s %d' % kv for kv in now['byCode'].items()))
    if before:
        last = before[-1]
        fixed = sorted(set(last['open']) - set(now['open']))
        new = sorted(set(now['open']) - set(last['open']))
        out.append('Rispetto al passo precedente: %d risolti, %d nuovi, %d rimasti'
                   % (len(fixed), len(new), len(now['open']) - len(new)))
        for k in new:
            out.append('  nuovo: ' + k)
        for i in lost_elements(last, now):
            out.append('  elemento sparito (se è una rinomina, dichiararla in %s): %s' % (RENAMES, i))
        for k in grown(last, now):
            out.append('  difetti nuovi sotto una motivazione esistente (%d, erano %d): %s'
                       % (now['acceptedCount'][k], last['acceptedCount'][k], k))
    for k in now['acceptedRefused']:
        out.append('  motivazione rifiutata (un errore non si motiva; servono motivo e fonte): ' + k)
    for k in now['acceptedUnused']:
        out.append('  motivazione non più necessaria, da togliere: ' + k)
    if now['open']:
        out.append('Da correggere:')
        lines = {}
        for f in found:
            lines.setdefault(key(f), []).append(f['line'])
        for k in now['open']:
            code, file, element, message = k.split(' | ', 3)
            out.append('  %s:%s %s %s' % (file, ','.join(str(n) for n in sorted(lines[k])), code, message))
    out.append('Esito: ' + v)
    return '\n'.join(out) + '\n'


def main(argv):
    argv = list(argv)
    limit = 12
    if '--max' in argv:
        k = argv.index('--max')
        limit = int(argv[k + 1])
        del argv[k:k + 2]
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 1:
        print(__doc__)
        return 64
    project = args[0]
    folder = os.path.join(project, FOLDER)
    now, found = measure(project)
    before = passes(folder)
    v = verdict(now, before, limit)
    now['verdict'] = v
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stdout.write(report(now, before, v, found))
    if '--dry' not in argv:
        os.makedirs(folder, exist_ok=True)
        write_text(os.path.join(folder, 'pass-%02d.json' % (len(before) + 1)),
                   json.dumps(now, ensure_ascii=False, indent=1) + '\n')
    return VERDICTS.index(v)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
