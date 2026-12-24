"""Test del controllo: `python -I tools/tests/run.py`."""
import os
import sys
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

from uclib import check, index, lexicon, model  # noqa: E402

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


FEATURES_MAIN = '''# Modulo: Prova

# Concetto: Nota

Ha:
- un Titolo (testo)

# Attore: Autore

# Azione: Scrivi nota

Chi: un Autore.

Richiede:
- un Titolo (testo)

Effetto:
- si crea una Nota con il Titolo

# Azione: Cancella nota

Chi: un Autore.

Richiede:
- una Nota

Effetto:
- si elimina la Nota

# Reazione: Nota scritta

Quando: si crea una Nota.

Effetto:
- si registra la Nota

# Reazione: Pulizia

Ogni giorno alle 08:00.

Effetto:
- si registra la Nota

# Interrogazione: Note

Chi: un Autore.
Elenca: le Note.
Ordinati per: Titolo.
%s'''


class FeaturesTest(unittest.TestCase):
    """Funzionalità e Compiti: ERR10, ERR20, ERR21, WRN12."""

    def found(self, text):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in (('uc.md', RESULTS_UC), ('main.uc.md', FEATURES_MAIN % text)):
                with open(os.path.join(tmp, name), 'w', encoding='utf-8') as f:
                    f.write(body)
            return [(f['code'], f['element'], f['message']) for f in run(tmp)
                    if f['code'] in ('ERR01', 'ERR07', 'ERR10', 'ERR11', 'ERR20', 'ERR21', 'WRN12', 'FMT01', 'FMT02')
                    or 'calendar' in f['message']]

    def test_none_declared(self):
        self.assertEqual(self.found(''), [])

    def test_complete(self):
        # `Nota scritta` la provoca Scrivi nota: non va citata. Nessun avviso per ciò che nessun compito cita.
        self.assertEqual(self.found('''
# Funzionalità: Scrittura

Consulta: Note.
Azioni: Scrivi nota e Cancella nota.
Reazioni: Pulizia.

# Compito: Ritrovare le idee

Per: un Autore.
Risultato: ritrova spesso le sue idee, anche dopo giorni.
Consulta: Note.
'''), [])

    def test_defects(self):
        got = self.found('''
# Funzionalità: Scrittura

Azioni: Scrivi nota, Riscrivi nota.

# Funzionalità: Revisione

Azioni: Scrivi nota.
Consulta: Nota.

# Funzionalità: Vuota

Non cita niente.

# Compito: Senza niente

# Compito: Per nessuno

Per: un Lettore.
Risultato: legge.
Consulta: Note.
''')
        self.assertEqual({(c, e) for c, e, _ in got}, {
            ('ERR10', 'Feature:Scrittura'), ('ERR10', 'Feature:Revisione'), ('ERR21', 'Feature:Revisione'),
            ('FMT02', 'Feature:Revisione'), ('ERR20', 'Feature:Vuota'), ('ERR20', 'Task:Senza niente'),
            ('ERR10', 'Task:Per nessuno'), ('WRN12', 'Action:Cancella nota'), ('WRN12', 'Query:Note'),
            ('WRN12', 'Reaction:Pulizia')})
        self.assertEqual(len([1 for c, e, _ in got if e == 'Task:Senza niente']), 3)
        self.assertIn('interrogazione non definita in `Consulta:`: "Nota"', [m for _, _, m in got])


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


TRAINING_MAIN = '''# Modulo: Allenamenti

Regole:
- La Chiusura di una Corsa è l'Inizio dell'Allenamento.
- Una Corsa è aperta quando adesso è prima della Chiusura della Corsa.
- Un Allenamento non può avere due Corse uguali.

## Esempi

### Corsa chiusa
Quando: un Genitore esegue Aggiungi allenamento con Inizio 17:30.
Allora: esiste un Allenamento con Inizio 17:30

# Concetto: Allenamento

Ha:
- un Inizio (ora)
- zero o più Corse

# Valore: Corsa

Ha:
- una Data (data)

# Attore: Genitore

# Azione: Aggiungi allenamento

Chi: un Genitore.

Richiede:
- un Inizio (ora)

Effetto:
- si crea un Allenamento con Inizio l'Inizio

## Esempi

### Nuovo
Quando: un Genitore esegue Aggiungi allenamento con Inizio 17:30.
Allora: esiste un Allenamento con Inizio 17:30

# Schermata: Settimana

Per: un Genitore.
Iniziale: sì.

Mostra:
- gli Allenamenti

Permette:
- %s

# Schermata: Allenamenti

Per: un Genitore.

Mostra:
- gli Allenamenti

Permette:
- Aggiungi allenamento
'''


class ModuleRulesAndScreenNamesTest(unittest.TestCase):
    """`Regole:` in un modulo; schermata con il nome al plurale di un concetto; tipo premesso al nome."""

    def project(self, entry):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in (('uc.md', RESULTS_UC.replace('1. Prova', '1. Allenamenti')),
                               ('main.uc.md', TRAINING_MAIN % entry)):
                with open(os.path.join(tmp, name), 'w', encoding='utf-8') as f:
                    f.write(text)
            m = model.parse_project(tmp)
            found = check.check(m, lexicon.load(m['language']))
            return m, index.build(m, tmp, lexicon.load(m['language'])), found

    def codes(self, found):
        return sorted(f['code'] for f in found if f['code'] in ('ERR10', 'ERR11', 'ERR18', 'INT01', 'WRN08', 'FMT02'))

    def test_module_rules(self):
        m, _, found = self.project('andare a Allenamenti')
        mod = next(e for e in m['elements'] if e['class'] == 'Module')
        self.assertEqual([x['kind'] for x in mod['rules']], ['Derivation', 'NamedCondition', 'Constraint'])
        self.assertEqual([x['name'] for x in mod['examples']], ['Corsa chiusa'])
        self.assertIn('Chiusura', [t['text'] for t in m['terms']])
        self.assertIn(mod['line'] + 5, [f['line'] for f in found if f['code'] == 'WRN02'])
        self.assertEqual(self.codes(found), [])

    def test_screen_reached(self):
        for entry in ('andare a Allenamenti', 'andare alla Schermata Allenamenti', 'tornare a Allenamenti'):
            m, _, found = self.project(entry)
            self.assertEqual(self.codes(found), [], entry)
            s = next(e for e in m['elements'] if e['id'] == 'Screen:Settimana')
            self.assertEqual((s['allows'][0]['kind'], s['allows'][0]['target']), ('Navigation', 'Allenamenti'))

    def test_screen_not_reached(self):
        # Il concetto al singolare non è la schermata, e un altro tipo premesso la esclude.
        for entry in ('Aggiungi allenamento, per ciascun Allenamento', 'vedere il Concetto Allenamenti'):
            self.assertEqual(self.codes(self.project(entry)[2]), ['WRN08'], entry)

    def test_unknown_after_kind(self):
        self.assertIn('ERR10', self.codes(self.project('andare alla Schermata Partite')[2]))

    def test_index_uses_kind(self):
        _, ix, _ = self.project('andare alla Schermata Allenamenti')
        self.assertEqual([u['element'] for u in ix['elements']['Screen:Settimana']['uses'] if u['in'] == ['allows']],
                         ['Screen:Allenamenti'])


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
