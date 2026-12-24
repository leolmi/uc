"""Strumenti del nucleo UC.

Uso:
  python -I tools/uc.py parse <progetto> [--out <file>]   modello dell'ontologia in JSON
  python -I tools/uc.py check <progetto> [--json]          errori, avvisi e formato (ERR, WRN, INT, FMT)
  python -I tools/uc.py index <progetto> [--md]            indice: elementi, termini, usi (JSON o Markdown)
  python -I tools/uc.py map <progetto> [--out <file>]      mappa da esplorare nel browser (uc-map.html)
  python -I tools/uc.py diff <vecchio> <nuovo> [--md]       diff semantico fra due cartelle
                                                           (o modelli salvati con `parse --out`)
  python -I tools/uc.py diff <progetto> --from <rev> [--to <rev>] [--md]   ... fra revisioni git
  python -I tools/uc.py lexicon [--check]                  rigenera (o confronta) il lessico

Solo libreria standard; risultati deterministici.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from uclib import check, diff, index, lexicon, map as ucmap, model  # noqa: E402
from uclib.lexicon import read_text, write_text  # noqa: E402


def _emit(text, out):
    if out:
        write_text(out, text)
    else:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stdout.write(text)


def _side(path, ref):
    """Una versione del programma: una cartella, una revisione git, o un modello salvato (`parse --out`)."""
    if ref is None and path.endswith('.json') and os.path.isfile(path):
        return None, path
    return diff.at(path, ref)


def _model(root):
    if os.path.isfile(root):
        return json.loads(read_text(root))
    return model.parse_project(root)


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    out = None
    if '--out' in args:
        k = args.index('--out')
        out = args[k + 1]
        del args[k:k + 2]
    if cmd == 'lexicon':
        built = lexicon.dumps(lexicon.build())
        path = lexicon.path_for('it')
        if '--check' in args:
            saved = read_text(path) if os.path.exists(path) else ''
            if saved != built:
                print('il lessico non coincide con docs/07-ontology.md: rigeneralo con `uc.py lexicon`')
                return 1
            print('lessico allineato')
            return 0
        lexicon.write('it')
        print('scritto', os.path.relpath(path))
        return 0
    if cmd == 'parse':
        if len(args) != 1:
            print('uso: uc.py parse <progetto>')
            return 2
        m = model.parse_project(args[0])
        _emit(json.dumps(m, ensure_ascii=False, indent=1) + '\n', out)
        return 0
    if cmd == 'check':
        if len(args) < 1:
            print('uso: uc.py check <progetto> [--json] [--out <file>]')
            return 2
        m = model.parse_project(args[0])
        found = check.check(m, lexicon.load(m['language']))
        if '--json' in args:
            _emit(json.dumps(found, ensure_ascii=False, indent=1) + '\n', out)
        else:
            _emit(check.as_text(found), out)
        return 1 if any(f['severity'] == 'error' for f in found) else 0
    if cmd == 'index':
        if len(args) < 1:
            print('uso: uc.py index <progetto> [--md] [--out <file>]')
            return 2
        m = model.parse_project(args[0])
        lex = lexicon.load(m['language'])
        ix = index.build(m, os.path.abspath(args[0]), lex)
        if '--md' in args:
            _emit(index.as_markdown(ix, lex), out)
        else:
            _emit(json.dumps(ix, ensure_ascii=False, indent=1) + '\n', out)
        return 0
    if cmd == 'map':
        if len(args) != 1:
            print('uso: uc.py map <progetto> [--out <file>]')
            return 2
        m = model.parse_project(args[0])
        out = out or os.path.join(args[0], 'uc-map.html')
        data = ucmap.build(m, args[0], lexicon.load(m['language']))
        write_text(out, ucmap.as_html(data, args[0], out))
        print('scritto %s: %d compiti, %d azioni, %d punti da rivedere'
              % (out, sum(1 for t in data['tasks'] if not t.get('loose')), len(data['actions']), len(data['gaps'])))
        return 0
    if cmd == 'diff':
        md = '--md' in args
        args = [a for a in args if a != '--md']
        refs = {}
        for flag in ('--from', '--to'):
            if flag in args:
                k = args.index(flag)
                refs[flag] = args[k + 1]
                del args[k:k + 2]
        if '--from' in refs and len(args) == 1:
            sides = [(args[0], refs['--from']), (args[0], refs.get('--to'))]
        elif not refs and len(args) == 2:
            sides = [(args[0], None), (args[1], None)]
        else:
            print('uso: uc.py diff <vecchio> <nuovo> [--md] (cartelle o modelli .json) | uc.py diff <progetto> --from <rev> [--to <rev>] [--md]')
            return 2
        old_tmp, old_root = _side(*sides[0])
        new_tmp, new_root = _side(*sides[1])
        try:
            old_m = _model(old_root)
            new_m = _model(new_root)
            lex = lexicon.load(new_m['language'])
            d = diff.compare(old_m, new_m, old_root, new_root, lex)
        finally:
            for t in (old_tmp, new_tmp):
                if t:
                    t.cleanup()
        _emit(diff.as_markdown(d, lex) if md else json.dumps(d, ensure_ascii=False, indent=1) + '\n', out)
        return 0
    print('comando sconosciuto:', cmd)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
