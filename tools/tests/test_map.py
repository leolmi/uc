"""Test della mappa: `python -I tools/tests/run.py`."""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

from uclib import lexicon, model  # noqa: E402
from uclib import map as ucmap  # noqa: E402
from uclib.lexicon import read_text, write_text  # noqa: E402

EXAMPLES = os.path.join(os.path.dirname(TOOLS), 'examples')
CARPOOL = os.path.join(EXAMPLES, 'carpool')
LIBRARY = os.path.join(EXAMPLES, 'library')


def build(path):
    m = model.parse_project(path)
    return ucmap.build(m, path, lexicon.load(m['language']))


def build_bare(path):
    """Il programma senza Funzionalità e Compiti scritti."""
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, 'project')
        shutil.copytree(path, root, ignore=shutil.ignore_patterns('features.uc.md'))
        uc = os.path.join(root, 'uc.md')
        write_text(uc, re.sub(r'(?m)^\d+\. Funzionalità .*\n', '', read_text(uc)))
        return build(root)


class MapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = build(CARPOOL)

    def test_tasks_reach_their_actions(self):
        t = next(t for t in self.d['tasks'] if t['name'] == 'Offrirsi di guidare')
        self.assertEqual([s['action'] for s in t['steps']], ['Offri auto', 'Cambia posti'])
        self.assertEqual([w['way'] for w in t['steps'][1]['ways']], [['Settimana', 'Dettaglio corsa']])
        self.assertEqual(self.d['gaps'], [])

    def test_features(self):
        f = {t['name']: t for t in self.d['features']}
        self.assertEqual(len(f), 6)
        self.assertEqual(f['Composizione dei trasporti']['concepts'], ['Concept:Figlio', 'Concept:Viaggio', 'Concept:Fermata'])
        self.assertEqual(f['Composizione dei trasporti']['actors'], ['Genitore'])

    def test_reactions_follow_effects(self):
        a = self.d['actions']
        self.assertEqual(a['Annulla allenamento']['reactions'], ['Reaction:Allenamento annullato'])
        self.assertEqual(a['Ripristina allenamento']['reactions'], [])

    def test_rules_of_other_elements(self):
        a = self.d['actions']
        self.assertEqual([r['message'] for r in a['Offri auto']['inherited']], ['Guidi già in questa corsa.'])
        # Lo stesso messaggio sta in due regole: per chi modifica e per chi elimina.
        self.assertIn('non possono cambiare', a['Modifica allenamento']['inherited'][0]['text'])
        self.assertIn('eliminato', a['Elimina allenamento']['inherited'][0]['text'])
        # Chi usa una condizione con un nome è da rivedere se la condizione cambia.
        rules = {r['term']: r['users'] for r in self.d['elements']['Module:Viaggi']['rules']}
        self.assertIn('Action:Fai salire', rules['aperta'])
        self.assertIn('Screen:Settimana', rules['senza passaggio'])

    def test_flows(self):
        f = self.d['flows']['a:Offri auto']
        reads = {r['id']: r['why'] for r in f['reads']}
        # L'Esonero non è nominato dall'azione: entra attraverso la condizione `da portare`.
        self.assertEqual({w['via'] for w in reads['Concept:Esonero']}, {'da portare'})
        self.assertNotIn('Concept:Genitore', reads)  # è l'attore, non un'informazione in più
        self.assertEqual([(w['how'], w['id']) for w in f['writes']], [('crea', 'Concept:Viaggio'), ('crea', 'Concept:Fermata')])
        auto = {w['id'] for w in self.d['flows']['a:Annulla allenamento']['writes'] if w['auto']}
        self.assertEqual(auto, {'Concept:Fermata', 'Concept:Viaggio'})
        self.assertEqual(self.d['flows']['q:Turni']['writes'], [])

    def test_reactions_are_nodes(self):
        f = self.d['flows']['r:Figlio tolto']
        self.assertEqual(f['cause'], ['a:Togli figlio'])
        group = next(t for t in self.d['features'] if t['name'] == 'Gestione del gruppo')
        self.assertEqual(group['reactions'], ['Figlio tolto'])
        d = build_bare(LIBRARY)
        f = d['flows']['r:Promemoria di scadenza']
        self.assertEqual(f['cause'], ['t:'])
        self.assertEqual([(w['how'], w['id']) for w in f['writes']], [('usa', 'ExternalSystem:Posta'), ('avvisa', 'Actor:Socio')])
        # Il Libro e la Copia entrano attraverso il testo del messaggio.
        self.assertEqual({r['id'] for r in f['reads']}, {'Concept:Prestito', 'Concept:Socio', 'Concept:Libro', 'Concept:Copia'})
        self.assertIn('Promemoria di scadenza', next(t for t in d['features'] if t['name'] == 'Prestiti')['reactions'])

    def test_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, 'carpool')
            shutil.copytree(CARPOOL, root)
            path = os.path.join(root, 'features.uc.md')
            write_text(path, read_text(path).replace('Azioni: Ritira auto.', 'Azioni: Ritira la macchina.')
                        .replace('Cambia posti, Ritira auto.', 'Cambia posti.'))
            d = build(root)
        self.assertEqual({g['kind'] for g in d['gaps']}, {'compito'})
        texts = ' '.join(g['text'] for g in d['gaps'])
        self.assertIn('ERR10: azione non definita in `Azioni:`: "Ritira la macchina"', texts)
        self.assertIn('WRN12: azione in nessuna funzionalità', texts)
        self.assertEqual([t['actions'] for t in d['features'] if t.get('loose')], [['Ritira auto']])
        self.assertTrue(any(t.get('loose') and t['actions'] == ['Ritira auto'] for t in d['tasks']))

    def test_page(self):
        html = ucmap.as_html(self.d, CARPOOL, os.path.join(CARPOOL, 'uc-map.html'))
        data = json.loads(re.search(r'id="data">(.*?)</script>', html, re.S).group(1))
        self.assertEqual(data['program']['name'], 'Passaggi')
        self.assertEqual(data['root'], '.')
        self.assertEqual(html, ucmap.as_html(build(CARPOOL), CARPOOL, os.path.join(CARPOOL, 'uc-map.html')))

    def test_two_actors(self):
        d = build(LIBRARY)
        self.assertEqual([g for g in d['gaps'] if g['kind'] != 'controllo'], [])
        f = {t['name']: t for t in d['features']}
        self.assertEqual(f['Consultazione del catalogo']['actors'], ['Bibliotecario', 'Socio'])
        self.assertEqual(f['Controllo delle scadenze']['reactions'], ['Promemoria di scadenza'])
        self.assertEqual(f['Consultazione del catalogo']['services'], ['Disponibilità libro'])
        self.assertEqual([r['id'] for r in d['flows']['s:Disponibilità libro']['reads']], ['Concept:Copia', 'Concept:Libro'])
        self.assertTrue(d['brief'].startswith('Una biblioteca presta libri ai propri soci e sa'))
        back = next(t for t in d['tasks'] if t['name'] == 'Restituire in tempo')
        self.assertEqual((back['actor'], back['reactions']), ('Socio', ['Promemoria di scadenza']))
        ways = {t['name']: [w['way'] for r in t['reads'] for w in r['ways']] for t in d['tasks']}
        self.assertEqual(ways['Trovare un libro da leggere'], [['I miei prestiti', 'Catalogo']])
        # `Prestiti scaduti` è anche una condizione: il Banco ne mostra il numero, non l'elenco.
        self.assertEqual(ways['Sollecitare chi è in ritardo'], [['Banco', 'Prestiti scaduti']])

    def test_without_tasks(self):
        d = build_bare(LIBRARY)
        self.assertFalse(d['declared'])
        self.assertEqual(d['features'][1]['services'], ['Disponibilità libro'])
        self.assertEqual([t['name'] for t in d['features']], ['Soci', 'Catalogo', 'Prestiti'])
        self.assertEqual(sorted({a for t in d['tasks'] for a in t['actions']}), sorted(d['actions']))


if __name__ == '__main__':
    unittest.main()
