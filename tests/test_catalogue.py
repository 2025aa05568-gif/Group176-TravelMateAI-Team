import unittest, tempfile
from pathlib import Path
from catalogue import load_attractions
class CatalogueTests(unittest.TestCase):
    def test_load(self): self.assertGreater(len(load_attractions()), 9)
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError): load_attractions(Path(d)/'missing.json')
    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.json'; p.write_text('{')
            with self.assertRaises(ValueError): load_attractions(p)
