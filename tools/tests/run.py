"""Tutti i test degli strumenti: `python -I tools/tests/run.py`."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromNames(['test_parser', 'test_check', 'test_index', 'test_diff', 'test_map', 'test_hook'])
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
