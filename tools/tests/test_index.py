"""Test dell'indice: `python -I tools/tests/run.py`.

Il risultato atteso dell'esempio `examples/library` è in `tests/expected/library.index.json`;
si rigenera con `UC_UPDATE_EXPECTED=1 python -I tools/tests/run.py`.
"""
import json
import os
import sys
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

from uclib import index, lexicon, model  # noqa: E402
from uclib.lexicon import read_text, write_text  # noqa: E402

REPO = os.path.dirname(TOOLS)
LIBRARY = os.path.join(REPO, 'examples', 'library')
EXPECTED = os.path.join(TOOLS, 'tests', 'expected', 'library.index.json')


def build(path):
    m = model.parse_project(path)
    lex = lexicon.load(m['language'])
    return index.build(m, path, lex), lex


HELLO = os.path.join(REPO, 'examples', 'hello')


class ProperNamesTest(unittest.TestCase):
    def test_plural_is_not_a_proper_name(self):
        # Il Programma e il Modulo Saluti hanno la chiave dell'Azione Saluta: `Saluti` non la nomina.
        ix, _ = build(HELLO)
        self.assertEqual([u['element'] for u in ix['elements']['Profile:Personale, locale']['uses']],
                         ['Program:Saluti'])
        self.assertEqual([u['element'] for u in ix['elements']['Action:Saluta']['usedBy']], ['Screen:Benvenuto'])


class IndexTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ix, cls.lex = build(LIBRARY)

    def test_expected(self):
        got = json.dumps(self.ix, ensure_ascii=False, indent=1) + '\n'
        if os.environ.get('UC_UPDATE_EXPECTED') or not os.path.exists(EXPECTED):
            write_text(EXPECTED, got)
        self.assertEqual(got, read_text(EXPECTED))
        again, _ = build(LIBRARY)
        self.assertEqual(again, self.ix)

    def test_groups_follow_reading_order(self):
        self.assertEqual([(g['kind'], g['name']) for g in self.ix['groups']],
                         [('program', 'Biblioteca'), ('module', 'Soci'), ('module', 'Catalogo'),
                          ('module', 'Prestiti'), ('module', 'Sistemi esterni'), ('module', 'Interazione'),
                          ('module', 'Funzionalità'), ('layout', 'classic'), ('profiles', 'profiles')])

    def test_element_span_and_definitions(self):
        copia = self.ix['elements']['Concept:Copia']
        self.assertEqual((copia['file'], copia['line'], copia['endLine']), ('catalog.uc.md', 24, 40))
        self.assertIn('Codice inventario', copia['defines'])

    def test_uses_resolve_to_declarations(self):
        uses = [u['element'] for u in self.ix['elements']['Action:Presta copia']['uses']]
        self.assertIn('Concept:Copia', uses)
        self.assertIn('Actor:Bibliotecario', uses)
        # `Prestito` non porta al modulo Prestiti, né `Libro` all'attributo Libro di Copia.
        self.assertNotIn('Module:Prestiti', uses)
        self.assertEqual(self.ix['elements']['Module:Prestiti']['usedBy'][0]['in'], ['uses'])
        used_by = {u['element'] for u in self.ix['elements']['Actor:Socio']['usedBy']}
        concept_used_by = {u['element'] for u in self.ix['elements']['Concept:Socio']['usedBy']}
        self.assertLess(len(used_by), len(concept_used_by))

    def test_same_name_is_resolved_by_context(self):
        uses = lambda i: [u['element'] for u in self.ix['elements'][i]['uses']]  # noqa: E731
        # Un attributo omonimo (`Stato` di Copia e di Socio) è quello del concetto che l'azione nomina.
        self.assertNotIn('Concept:Socio', uses('Action:Dismetti copia'))
        self.assertNotIn('Concept:Copia', uses('Concept:Socio'))
        # Un modulo si raggiunge solo da `Usa:` e `Moduli:`, e da lì solo il modulo.
        self.assertNotIn('Concept:Socio', uses('Module:Prestiti'))
        self.assertIn('Module:Soci', uses('Module:Prestiti'))
        # Una schermata omonima di un'interrogazione: da `Permette:` restano entrambe, da un'azione no.
        self.assertIn('Screen:Catalogo', uses('Screen:Banco'))
        self.assertNotIn('Screen:Prestiti scaduti', uses('Action:Presta copia'))
        self.assertEqual([u for u in uses('Window:Elenco') if u.startswith('Query:')], [])

    def test_terms(self):
        titolo = self.ix['terms']['Titolo']
        self.assertEqual(titolo['definedBy'][0]['element'], 'Concept:Libro')
        self.assertTrue(any(u['element'] == 'Action:Aggiungi libro' for u in titolo['usedAt']))

    def test_markdown(self):
        md = index.as_markdown(self.ix, self.lex)
        self.assertTrue(md.startswith('# Indice: Biblioteca 1.0\n'))
        self.assertIn('## Modulo: Catalogo — [catalog.uc.md](catalog.uc.md)', md)
        self.assertIn('- Concetto **Copia** — [catalog.uc.md:24-40](catalog.uc.md#L24)', md)
        self.assertIn('| Titolo | attributo o relazione [catalog.uc.md:13](catalog.uc.md#L13) |', md)


if __name__ == '__main__':
    unittest.main()
