import unittest
from pathlib import Path
from board import panel


class BoardTest(unittest.TestCase):
    def test_move(self):
        source = Path(__file__).parent/'examples'/'lamp.epcb2'
        spec = {'margin_mm': .4, 'faces': {'J1': [5, 9, 3.5]}}
        data = panel(source, spec)
        self.assertAlmostEqual(data['width'], 48.26)
        self.assertAlmostEqual(data['ports'][0]['opening'][0], 10.16)
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp)/'shift.epcb2'
            s = source.read_text(encoding='utf-8')
            copy.write_text(s.replace('"x":400,"y":145,','"x":500,"y":145,'), encoding='utf-8')
            self.assertAlmostEqual(panel(copy, spec)['ports'][0]['opening'][0], 12.7)
