"""Test del controllo: `python -I tools/tests/run.py`."""
import os
import sys
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

from uclib import check, lexicon, model  # noqa: E402

REPO = os.path.dirname(TOOLS)
FIXTURES = os.path.join(TOOLS, 'tests', 'fixtures')


def run(path):
    m = model.parse_project(path)
    return check.check(m, lexicon.load(m['language']))


class LibraryCheckTest(unittest.TestCase):
    def test_library_has_no_errors_nor_warnings(self):
        found = run(os.path.join(REPO, 'examples', 'library'))
        self.assertEqual([f for f in found if f['severity'] != 'format'], [])

    def test_cases_fixture_only_expected(self):
        codes = {f['code'] for f in run(os.path.join(FIXTURES, 'cases'))}
        self.assertNotIn('ERR15', codes)
        self.assertNotIn('ERR16', codes)


RESULTS_UC = '''# Programma: Prova

Versione: 0.1
Versione UC: 0.1
Lingua: italiano

## Lettura

Moduli:
1. Prova (main.uc.md): tutto.
'''

RESULTS_MAIN = '''# Modulo: Prova

# Attore: Visitatore

# Azione: Niente

Chi: un Visitatore.

Richiede:
- un Nome (testo), altrimenti "Manca il nome."

## Esempi

### Risultato inesistente
Quando: un Visitatore esegue Niente con Nome "Anna".
Allora: restituisce "Anna".

# Azione: Saluta

Chi: un Visitatore.

Richiede:
- un Nome (testo), altrimenti "Scrivi il tuo nome."

Restituisce: il testo "Ciao, {Nome}! {Cognome} {nome}".

## Esempi

### Saluto
Quando: un Visitatore esegue Saluta con Nome "Anna".
Allora: restituisce "Ciao, Anna!".

# Schermata: Inizio

Per: un Visitatore.
Iniziale: sì.

Mostra:
- il risultato di Saluta
- il risultato di Niente

Permette:
- Saluta
'''


class ResultsTest(unittest.TestCase):
    """Azioni che restituiscono: ERR19, segnaposto (ERR10), messaggi degli ingressi (WRN10), WRN11."""

    @classmethod
    def setUpClass(cls):
        import tempfile
        cls.tmp = tempfile.TemporaryDirectory()
        for name, text in (('uc.md', RESULTS_UC), ('main.uc.md', RESULTS_MAIN)):
            with open(os.path.join(cls.tmp.name, name), 'w', encoding='utf-8') as f:
                f.write(text)
        cls.found = run(cls.tmp.name)
        cls.m = model.parse_project(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def msgs(self, code):
        return sorted(f['message'] for f in self.found if f['code'] == code)

    def test_no_effects_no_result(self):
        self.assertEqual(self.msgs('ERR19'), ['azione senza effetti né risultato',
                                              "l'esempio verifica un risultato, ma l'azione non restituisce niente"])

    def test_placeholders(self):
        self.assertEqual(self.msgs('ERR10'), ["termine non definito: \"{Cognome}\"", 'termine non definito: "{nome}"'])

    def test_input_message(self):
        self.assertEqual(self.msgs('WRN10'), ['nessun esempio mostra il rifiuto "Manca il nome."',
                                              'nessun esempio mostra il rifiuto "Scrivi il tuo nome."'])

    def test_shown_result(self):
        self.assertEqual(self.msgs('WRN11'), ['mostra il risultato di Niente, che la schermata non permette'])

    def test_returned_parsed(self):
        saluta = next(e for e in self.m['elements'] if e['id'] == 'Action:Saluta')
        self.assertEqual(saluta['examples'][0]['returned'], '"Ciao, Anna!"')


class SimilarNamesTest(unittest.TestCase):
    """ERR18: nomi diversi con la stessa chiave; i plurali regolari e dichiarati non lo sono."""

    @classmethod
    def setUpClass(cls):
        model.parse_project(os.path.join(REPO, 'examples', 'library'))  # carica il lessico italiano

    def test_same_name(self):
        for a, b in [('Socio', 'Soci'), ('Copia', 'Copie'), ('Banca', 'Banche'), ('Sistema esterno', 'Sistemi esterni'),
                     ('Data di scadenza', 'Date di scadenza'), ('Catalogo', 'Cataloghi'), ('Città', 'Città')]:
            self.assertTrue(model.same_name(a, b), (a, b))
        for a, b in [('Saluta', 'Saluto'), ('Prestito', 'Presta'), ('Socio', 'Soci attivi')]:
            self.assertFalse(model.same_name(a, b), (a, b))

    def test_clashes(self):
        t = model.Terms()
        t.define('Saluta', 'Action', 'Action:Saluta', 'a.uc.md', 9)
        t.define('Saluto', 'Screen', 'Screen:Saluto', 'b.uc.md', 7)
        t.define('Uovo', 'Concept', 'Concept:Uovo', 'a.uc.md', 1)
        t.alias('Uova', 'Uovo')
        t.define('Uova', 'Module', 'Module:Uova', 'a.uc.md', 1)
        t.clashes()
        found = [c['names'] for e in t.defs.values() for c in e.get('clashes', [])]
        self.assertEqual(found, [['Saluta', 'Saluto']])


class DefectsCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.found = run(os.path.join(FIXTURES, 'defects'))
        cls.by_code = {}
        for f in cls.found:
            cls.by_code.setdefault(f['code'], []).append(f)

    def test_every_code(self):
        expected = {'ERR01', 'ERR03', 'ERR07', 'ERR08', 'ERR10', 'ERR11', 'ERR12', 'ERR13', 'ERR14', 'ERR15', 'ERR16', 'ERR17',
                    'WRN01', 'WRN02', 'WRN03', 'WRN04', 'WRN06', 'WRN07', 'WRN08', 'WRN09', 'WRN10', 'INT01', 'FMT01', 'FMT02'}
        self.assertEqual(set(self.by_code), expected)

    def test_details(self):
        msgs = lambda code: sorted(f['message'] for f in self.by_code[code])  # noqa: E731
        self.assertEqual(sorted(f['message'].rsplit('(', 1)[1][:-1] for f in self.by_code['ERR12']),
                         ['amountRounding', 'currency', 'textComparison', 'unavailableActions', 'unsavedChanges'])
        self.assertEqual(msgs('ERR13'), ['file non citato in `Moduli:` di uc.md',
                                         'il file "shipping.uc.md" del modulo "Spedizioni" non esiste'])
        self.assertEqual(msgs('ERR14'), ['dipendenza circolare: Ordini → Magazzino → Ordini'])
        self.assertEqual(msgs('ERR10'), ['termine non definito: "Fattura"'])
        self.assertEqual(msgs('ERR11'), ['clausola senza etichetta nota per Action: "Richede:"'])
        self.assertEqual(msgs('ERR16'), ['esempio citato non trovato nel modulo: "Ordine inesistente"',
                                         'nome di esempio ripetuto nel modulo: "Ordine semplice"'])
        self.assertEqual(msgs('WRN03'), ['stato irraggiungibile: "spedito" (nessun effetto lo assegna)'])
        self.assertEqual(msgs('WRN07'), ['"Codice cliente" assegnato dal sistema senza regola di assegnazione'])
        self.assertEqual([f['line'] for f in self.by_code['WRN08']], [18])
        self.assertEqual(msgs('ERR17'), ["l'attore Commesso è usato come dato ma non ha un concetto"])
        self.assertEqual(msgs('WRN10'), ['nessun esempio mostra il rifiuto "La giacenza non basta."'])
        self.assertEqual(msgs('WRN02'), ['precondizione senza messaggio di rifiuto', 'vincolo senza messaggio di rifiuto'])

    def test_text_output(self):
        text = check.as_text(self.found)
        self.assertIn('orders.uc.md:30 ERR07 parola vaga "spesso"', text)
        self.assertTrue(text.rstrip().endswith('di formato'))


if __name__ == '__main__':
    unittest.main()
