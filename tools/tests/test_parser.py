"""Test del lessico e del parser.

    python -I tools/tests/run.py

I risultati attesi sono in `tests/expected/`; per rigenerarli dopo una modifica voluta:

    UC_UPDATE_EXPECTED=1 python -I tools/tests/run.py
"""
import copy
import json
import os
import sys
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

from uclib import lexicon, model  # noqa: E402
from uclib.lexicon import read_text, write_text  # noqa: E402

REPO = os.path.dirname(TOOLS)
EXPECTED = os.path.join(TOOLS, 'tests', 'expected')
PROJECTS = {
    'library': os.path.join(REPO, 'examples', 'library'),
    'cases': os.path.join(TOOLS, 'tests', 'fixtures', 'cases'),
}


def dump(m):
    return json.dumps(m, ensure_ascii=False, indent=1) + '\n'


class LexiconTest(unittest.TestCase):
    def test_lexicon_in_sync(self):
        saved = read_text(lexicon.path_for('it'))
        self.assertEqual(saved, lexicon.dumps(lexicon.build()),
                         'tools/lexicon/it.json non coincide con docs/07-ontology.md: python -I tools/uc.py lexicon')

    def test_declarations(self):
        lex = lexicon.load('italiano')
        self.assertEqual(lex['declarations']['Concetto']['class'], 'Concept')
        self.assertEqual(lex['declarations']['Sistema esterno']['class'], 'ExternalSystem')
        self.assertFalse(lex['declarations']['Garanzie']['named'])
        labels = {c['label'] for c in lex['classes']['Action']['clauses']}
        self.assertEqual(labels, {'Chi:', 'Richiede:', 'Quando:', 'Effetto:', 'Restituisce:'})

    def test_values(self):
        values = lexicon.load('italiano')['values']
        self.assertEqual(values['Convention']['timeZone'], ['Fuso orario'])
        self.assertEqual(values['ValueType']['amount'], ['importo'])
        self.assertIn('suo', values['Diagnostic']['pronoun'])
        self.assertEqual(model.value_of('ValueType', 'testo, formato "C-"'), 'text')
        self.assertEqual(model.value_of('ValueType', 'quantità in kg'), 'quantity')
        self.assertIsNone(model.value_of('ValueType', 'indirizzo email'))

    def test_attribute_rejection_message(self):
        a = model.parse_attribute('un Nome (testo), unico, altrimenti "Esiste già, con questo nome."')
        self.assertEqual(a['rejectionMessage'], 'Esiste già, con questo nome.')
        self.assertEqual((a['name'], a['unique'], a.get('qualifiers')), ('Nome', True, None))

    def test_forms_come_from_lexicon(self):
        lex = copy.deepcopy(lexicon.load('italiano'))
        lex['values']['Effect']['create'] = ['makes']
        lex['values']['Grammar']['indefiniteArticle'] = ['a', 'an']
        lex['values']['Attribute']['optional'] = ['optional']
        try:
            model.use_lexicon(lex)
            e = model.classify_effect('makes a Loan with the data', model.Terms())
            self.assertEqual((e['kind'], e['subject']), ('Create', 'Loan with the data'))
            a = model.parse_attribute('a Note (testo), optional')
            self.assertEqual((a['name'], a['cardinality'], a.get('optional')), ('Note', '0..1', True))
            self.assertIsNone(model.classify_effect('si crea un Prestito', model.Terms())['kind'])
        finally:
            model.use_lexicon(lexicon.load('italiano'))


class ExpectedTest(unittest.TestCase):
    def test_expected_models(self):
        for name, path in PROJECTS.items():
            with self.subTest(project=name):
                got = dump(model.parse_project(path))
                self.assertEqual(got, dump(model.parse_project(path)), 'risultato non deterministico')
                target = os.path.join(EXPECTED, name + '.model.json')
                if os.environ.get('UC_UPDATE_EXPECTED') or not os.path.exists(target):
                    os.makedirs(EXPECTED, exist_ok=True)
                    write_text(target, got)
                self.assertEqual(got, read_text(target))


class LibraryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = model.parse_project(PROJECTS['library'])
        cls.e = {e['id']: e for e in cls.m['elements']}

    def test_program(self):
        p = self.m['program']
        self.assertEqual((p['name'], p['version'], p['language']), ('Biblioteca', '1.1', 'italiano'))
        self.assertEqual([x['file'] for x in p['modules']],
                         ['members.uc.md', 'catalog.uc.md', 'loans.uc.md', 'external.uc.md', 'interaction.uc.md',
                          'features.uc.md'])
        self.assertTrue(p['intent'].startswith('Una biblioteca presta libri'))
        self.assertIn({'kind': 'currency', 'label': 'Valuta', 'value': 'euro', 'line': 55}, p['conventions'])

    def test_concept(self):
        c = self.e['Concept:Copia']
        self.assertEqual(c['plural'], 'Copie')
        self.assertEqual(c['states'], ['disponibile', 'in prestito', 'in riparazione', 'dismessa'])
        self.assertEqual(c['initialState'], 'disponibile')
        a = {x['name']: x for x in c['attributes']}
        self.assertTrue(a['Codice inventario']['assignedBySystem'])
        self.assertTrue(a['Codice inventario']['unique'])

    def test_rules(self):
        kinds = [r['kind'] for r in self.e['Concept:Prestito']['rules']]
        self.assertEqual(kinds, ['Derivation', 'NamedCondition', 'NamedCondition', 'Constraint', 'Constraint'])
        self.assertEqual(self.e['Concept:Prestito']['rules'][3]['rejectionMessage'],
                         'Il socio ha raggiunto il limite di prestiti.')

    def test_more_actors(self):
        for i in ('Query:Catalogo', 'Screen:Catalogo'):
            self.assertEqual([w['actor'] for w in self.e[i]['who']], ['Bibliotecario', 'Socio'])

    def test_action(self):
        a = self.e['Action:Presta copia']
        self.assertEqual(a['who'][0]['actor'], 'Bibliotecario')
        self.assertEqual([p['rejectionMessage'] for p in a['preconditions']],
                         ['La tessera del socio non è attiva.', 'Il socio ha prestiti scaduti da restituire.',
                          'La copia non è disponibile.'])
        self.assertEqual([x['kind'] for x in a['effects']], ['Create', 'Set'])
        ex = a['examples'][1]
        self.assertEqual((ex['name'], ex['executes'], ex['rejected']),
                         ('Limite raggiunto', 'Presta copia', 'Il socio ha raggiunto il limite di prestiti.'))

    def test_terms_and_refs(self):
        texts = {t['text'] for t in self.m['terms']}
        self.assertTrue({'Socio', 'Copia', 'Data di scadenza', 'Posta', 'Elenco soci'} <= texts)
        refs = {r['term'] for r in self.e['Action:Restituisci copia']['refs']}
        self.assertTrue({'Prestito', 'Multa', 'Calcola multa', 'Copia'} <= refs)
        unresolved = {u['word'] for e in self.m['elements'] for u in e.get('unresolved', [])}
        self.assertEqual(unresolved, set())

    def test_screen_and_external(self):
        s = self.e['Screen:Banco']
        self.assertTrue(s['initial'])
        self.assertEqual([x['target'] for x in s['allows']], ['Elenco soci', 'Catalogo', 'Restituzione', 'Prestiti scaduti'])
        p = self.e['ExternalSystem:Posta']
        self.assertEqual(p['capabilities'][0]['outcomes'], ['inviato', 'non recapitabile'])

    def test_features_and_tasks(self):
        f = self.e['Feature:Consultazione del catalogo']
        self.assertEqual([x['name'] for x in f['queries'] + f['services']], ['Catalogo', 'Disponibilità libro'])
        # `Catalogo` è anche un modulo e una schermata: la clausola dice che è l'interrogazione.
        self.assertEqual([r['class'] for r in f['refs'] if r['in'] == 'queries'], ['Query'])
        t = self.e['Task:Restituire in tempo']
        self.assertEqual((t['who'][0]['actor'], t['result'][:7]), ('Socio', 'sa che '))
        # Il nome è un titolo, non un termine.
        self.assertNotIn('Restituire in tempo', {x['text'] for x in self.m['terms']})

    def test_calculation_table(self):
        ex = self.e['Procedure:Calcola multa']['examples'][0]
        self.assertEqual(ex['tableKind'], 'calculation')
        self.assertEqual(ex['table']['header'], ['Giorni di ritardo', 'Multa'])


class CasesTest(unittest.TestCase):
    def test_cases_and_reuse(self):
        m = model.parse_project(PROJECTS['cases'])
        e = {x['id']: x for x in m['elements']}
        exs = {x['name']: x for x in e['Action:Prenota sala']['examples']}
        cases = exs['Persone e orari']
        self.assertEqual(cases['givenFrom'], 'Sala piccola')
        self.assertEqual(cases['tableKind'], 'cases')
        self.assertEqual(cases['placeholders'], ['Fine', 'Persone'])
        self.assertEqual(len(cases['table']['rows']), 3)
        more = exs["Sala piena di un'altra"]
        self.assertEqual(more['givenFrom'], 'Sala piccola')
        self.assertEqual(len(more['given']), 1)
        rules = e['Concept:Prenotazione']['rules']
        self.assertEqual([r['kind'] for r in rules], ['Derivation', 'NamedCondition', 'Constraint', 'Constraint'])
        self.assertIn('Durata', {t['text'] for t in m['terms']})


if __name__ == '__main__':
    unittest.main()
