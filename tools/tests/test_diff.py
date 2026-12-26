"""Test del diff semantico: `python -I tools/tests/run.py`.

Le varianti si costruiscono in una cartella temporanea a partire da `examples/library`.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

from uclib import diff, lexicon, model  # noqa: E402
from uclib.lexicon import read_text, write_text  # noqa: E402

REPO = os.path.dirname(TOOLS)
LIBRARY = os.path.join(REPO, 'examples', 'library')


def edit(root, rel, old, new, count=1):
    path = os.path.join(root, rel)
    text = read_text(path).replace('\r\n', '\n')
    assert text.count(old) == count, (rel, old, text.count(old))
    write_text(path, text.replace(old, new))


def run(old_root, new_root):
    old_m, new_m = model.parse_project(old_root), model.parse_project(new_root)
    lex = lexicon.load(new_m['language'])
    return diff.compare(old_m, new_m, old_root, new_root, lex), lex


class DiffTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='uc-test-')
        self.new = os.path.join(self.tmp.name, 'library')
        shutil.copytree(LIBRARY, self.new)

    def tearDown(self):
        self.tmp.cleanup()

    def by_id(self, d):
        return {c['element']: c for c in d['changes']}

    def test_identical(self):
        d, _ = run(LIBRARY, self.new)
        self.assertEqual(d['changes'], [])

    def test_formatting_is_not_a_change(self):
        # Righe a capo diverse, spazi in più, punto finale tolto, una riga vuota in più.
        edit(self.new, 'catalog.uc.md', '# Concetto: Copia', '\n# Concetto: Copia')
        edit(self.new, 'catalog.uc.md', '- un Libro\n- uno Stato', '- un   Libro.\n- uno Stato')
        d, _ = run(LIBRARY, self.new)
        self.assertEqual(d['changes'], [])

    def test_changes(self):
        edit(self.new, 'catalog.uc.md', '- un Libro\n- uno Stato', '- un Libro\n- una Collocazione (testo), facoltativa\n- uno Stato')
        edit(self.new, 'catalog.uc.md', 'Dismetti copia', 'Elimina copia', 4)
        edit(self.new, 'uc.md', '- Fuso orario: Europe/Rome', '- Fuso orario: Europe/Zurich')
        d, lex = run(LIBRARY, self.new)
        self.assertEqual(d['summary'], {'added': 0, 'removed': 0, 'renamed': 1, 'changed': 2})
        c = self.by_id(d)
        self.assertEqual(c['Concept:Copia']['properties'],
                         [{'property': 'attributes', 'added': ['una Collocazione (testo), facoltativa']}])
        self.assertIn('Action:Presta copia', c['Concept:Copia']['impact'])
        self.assertEqual(c['Action:Elimina copia']['from'], 'Action:Dismetti copia')
        self.assertIn('Screen:Scheda libro', c['Action:Elimina copia']['impact'])
        conv = c['Program:Biblioteca']['properties'][0]
        self.assertEqual(conv['changed'], [{'from': 'Fuso orario: Europe/Rome', 'to': 'Fuso orario: Europe/Zurich'}])
        md = diff.as_markdown(d, lex)
        self.assertIn('## Azione **Elimina copia** — rinominato (era Dismetti copia)', md)
        self.assertIn('  - cambiato: Fuso orario: Europe/Rome → Fuso orario: Europe/Zurich', md)

    def test_version_only_needs_no_review(self):
        # Profili e layout citano il programma per nome: la versione e il loro elenco non li toccano.
        edit(self.new, 'uc.md', 'Versione: 1.1', 'Versione: 1.2')
        edit(self.new, 'uc.md', 'Profili noti:\n', 'Profili noti:\n- profiles/other.profile.uc.md: un altro\n')
        d, _ = run(LIBRARY, self.new)
        c = self.by_id(d)
        self.assertEqual(list(c), ['Program:Biblioteca'])
        self.assertNotIn('impact', c['Program:Biblioteca'])

    def test_features_do_not_touch_releases(self):
        edit(self.new, 'features.uc.md', 'Azioni: Presta copia, Restituisci copia.', 'Azioni: Presta copia.')
        edit(self.new, 'features.uc.md', 'Azioni: Iscrivi socio, Sospendi', 'Azioni: Restituisci copia, Iscrivi socio, Sospendi')
        edit(self.new, 'uc.md', 'che cosa fa il sistema e', 'che cosa fa la biblioteca e')
        d, lex = run(LIBRARY, self.new)
        c = self.by_id(d)
        self.assertEqual(set(c), {'Program:Biblioteca', 'Feature:Prestito e restituzione', 'Feature:Gestione dei soci'})
        self.assertEqual(c['Feature:Gestione dei soci']['properties'], [{'property': 'actions', 'added': ['Restituisci copia']}])
        self.assertTrue(all(x['normative'] is False and 'impact' not in x for x in c.values()))
        self.assertIn('Nessuna modifica riguarda le release', diff.as_markdown(d, lex))

    def test_features_are_not_to_review(self):
        edit(self.new, 'loans.uc.md', 'La copia non è disponibile.', 'La copia non si può prestare.', 2)
        d, lex = run(LIBRARY, self.new)
        c = self.by_id(d)['Action:Presta copia']
        self.assertNotIn('normative', c)
        self.assertEqual([i for i in c['impact'] if i.startswith(('Feature:', 'Task:'))], [])
        self.assertNotIn('Nessuna modifica riguarda', diff.as_markdown(d, lex))

    def test_adopting_features(self):
        # Un programma che dichiara per la prima volta le funzionalità non chiede niente alle release.
        old = os.path.join(self.tmp.name, 'old')
        shutil.copytree(LIBRARY, old, ignore=shutil.ignore_patterns('features.uc.md'))
        edit(old, 'uc.md', '6. Funzionalità (features.uc.md): che cosa fa il sistema e che cosa ne ottiene chi lo usa.\n', '')
        d, _ = run(old, LIBRARY)
        self.assertEqual([c['element'] for c in d['changes'] if c.get('normative') is not False], [])
        self.assertIn('Module:Funzionalità', self.by_id(d))

    def test_attribute_changed_by_name(self):
        edit(self.new, 'catalog.uc.md', '- un Libro\n- uno Stato', '- un Libro, facoltativo\n- uno Stato')
        d, _ = run(LIBRARY, self.new)
        props = self.by_id(d)['Concept:Copia']['properties']
        self.assertEqual(props, [{'property': 'attributes', 'changed': [{'from': 'un Libro',
                                                                          'to': 'un Libro, facoltativo'}]}])

    def test_added_and_removed(self):
        edit(self.new, 'loans.uc.md', '# Interrogazione: I miei prestiti', '# Interrogazione: Prestiti del socio')
        text = read_text(os.path.join(self.new, 'members.uc.md')).replace('\r\n', '\n')
        write_text(os.path.join(self.new, 'members.uc.md'), text + '\n# Attore: Volontario\n\nAiuta al banco.\n')
        d, _ = run(LIBRARY, self.new)
        kinds = {c['element']: c['kind'] for c in d['changes']}
        self.assertEqual(kinds.get('Actor:Volontario'), 'added')
        # Nome diverso e contenuto uguale: è una rinomina, non un'aggiunta più una rimozione.
        self.assertEqual(kinds.get('Query:Prestiti del socio'), 'renamed')

    def test_moved_to_other_file(self):
        block = read_text(os.path.join(self.new, 'catalog.uc.md')).replace('\r\n', '\n')
        start = block.index('# Servizio esposto: Disponibilità libro')
        moved = block[start:]
        write_text(os.path.join(self.new, 'catalog.uc.md'), block[:start])
        ext = read_text(os.path.join(self.new, 'external.uc.md')).replace('\r\n', '\n')
        write_text(os.path.join(self.new, 'external.uc.md'), ext.rstrip('\n') + '\n\n' + moved)
        d, _ = run(LIBRARY, self.new)
        c = self.by_id(d)['ExposedService:Disponibilità libro']
        self.assertEqual((c['kind'], c['movedFrom'], c.get('properties')), ('changed', 'catalog.uc.md', None))

    def test_git_revisions(self):
        git = ['git', '-C', self.tmp.name, '-c', 'user.name=uc', '-c', 'user.email=uc@example.invalid',
               '-c', 'commit.gpgsign=false', '-c', 'core.autocrlf=false']
        for args in (['init', '-q'], ['add', '.'], ['commit', '-q', '-m', 'v1']):
            subprocess.run(git + args, check=True, capture_output=True)
        edit(self.new, 'uc.md', '- Fuso orario: Europe/Rome', '- Fuso orario: Europe/Zurich')
        tmp, old_root = diff.at(self.new, 'HEAD')
        try:
            d, _ = run(old_root, self.new)
        finally:
            tmp.cleanup()
        self.assertEqual([c['element'] for c in d['changes']], ['Program:Biblioteca'])


class SavedModelTest(unittest.TestCase):
    def test_saved_model_as_old_version(self):
        """L'impronta di una release è il modello salvato: il diff lo accetta al posto della cartella."""
        lib = os.path.join(REPO, 'examples', 'library')
        uc = os.path.join(TOOLS, 'uc.py')
        with tempfile.TemporaryDirectory() as tmp:
            saved = os.path.join(tmp, 'program.model.json')
            subprocess.run([sys.executable, '-I', uc, 'parse', lib, '--out', saved], check=True)
            new = os.path.join(tmp, 'new')
            shutil.copytree(lib, new)
            edit(new, 'members.uc.md', 'Il socio è già cessato.', 'Il socio ha già cessato.', 2)
            out = subprocess.run([sys.executable, '-I', uc, 'diff', saved, new], check=True, capture_output=True)
            d = json.loads(out.stdout.decode('utf-8'))
            same = subprocess.run([sys.executable, '-I', uc, 'diff', saved, lib], check=True, capture_output=True)
        self.assertEqual([c['element'] for c in d['changes']], ['Action:Cessa socio'])
        self.assertEqual(json.loads(same.stdout.decode('utf-8'))['changes'], [])


if __name__ == '__main__':
    unittest.main()
