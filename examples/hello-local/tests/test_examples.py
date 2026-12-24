"""Un test per ogni esempio del programma e per ogni riga delle tabelle di casi (Action:Saluta)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from greetings import Refused, greet  # noqa: E402


class SalutaExamples(unittest.TestCase):
    def test_saluto(self):
        # Quando: un Visitatore esegue Saluta con Nome "Anna".
        self.assertEqual(greet("Anna"), "Ciao, Anna!")

    def test_nome_vuoto_o_di_soli_spazi__vuoto(self):
        with self.assertRaises(Refused) as r:
            greet("")
        self.assertEqual(r.exception.message, "Scrivi il tuo nome, al più 50 caratteri.")

    def test_nome_vuoto_o_di_soli_spazi__spazi(self):
        with self.assertRaises(Refused) as r:
            greet("   ")
        self.assertEqual(r.exception.message, "Scrivi il tuo nome, al più 50 caratteri.")

    def test_spazi_intorno_al_nome(self):
        # Quando: un Visitatore esegue Saluta con Nome "  Anna ".
        self.assertEqual(greet("  Anna "), "Ciao, Anna!")


if __name__ == "__main__":
    unittest.main()
