"""Prove non derivate da esempi (contate a parte): regole che nessun esempio copre, e il servizio locale."""

import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import serve  # noqa: E402
from greetings import Refused, greet  # noqa: E402


class NameLength(unittest.TestCase):
    """Richiede: un Nome (testo di al più 50 caratteri). Proposta di esempio per il programma."""

    def test_50_caratteri(self):
        self.assertEqual(greet("a" * 50), "Ciao, %s!" % ("a" * 50))

    def test_51_caratteri(self):
        with self.assertRaises(Refused) as r:
            greet("a" * 51)
        self.assertEqual(r.exception.message, "Scrivi il tuo nome, al più 50 caratteri.")


class Service(unittest.TestCase):
    """Screen:Benvenuto e Action:Saluta attraverso il servizio locale."""

    @classmethod
    def setUpClass(cls):
        cls.server = serve(0)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = "http://127.0.0.1:%d" % cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def post(self, body):
        req = urllib.request.Request(self.url + "/saluta", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read().decode("utf-8"))

    def test_pagina(self):
        with urllib.request.urlopen(self.url + "/") as r:
            self.assertIn("<h1>Benvenuto</h1>", r.read().decode("utf-8"))

    def test_saluta(self):
        self.assertEqual(self.post({"nome": "Anna"}), {"risultato": "Ciao, Anna!"})

    def test_nome_mancante(self):
        self.assertEqual(self.post({}), {"rifiutata": "Scrivi il tuo nome, al più 50 caratteri."})


if __name__ == "__main__":
    unittest.main()
