import unittest
from pathlib import Path
class AppSourceTests(unittest.TestCase):
    def test_syntax(self):
        p=Path(__file__).resolve().parents[1]/'app.py'
        compile(p.read_text(encoding='utf-8'),str(p),'exec')
