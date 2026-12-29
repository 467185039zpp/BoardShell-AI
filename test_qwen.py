import unittest
from qwen import parse

class TestQwen(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(parse('{"margin_mm":0.4,"faces":{"J1":[6,9,3]}}')['qwen']['faces']['J1'],[6,9,3])

    def test_invalid(self):
        for s in ['{}','{"margin_mm":0.4,"faces":{"J1":[null,9,3]}}','{"margin_mm":0.4,"faces":{"J1":[6,0,3]}}']:
            with self.assertRaises(ValueError):
                parse(s)
