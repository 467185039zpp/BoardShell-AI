import unittest
import fit


class FitTests(unittest.TestCase):
    def setUp(self):
        self.part = {'ref': 'J1', 'face': [20, 10, 10, 6], 'opening': [20, 10, 11, 7]}

    def test_exact_margin(self):
        self.assertEqual(fit.check([self.part], 0.5), [])

    def test_shift_and_recheck(self):
        self.part['opening'][0] += 2
        result = fit.check([self.part], 0.5)
        self.assertEqual(result[0]['shortfall_mm'], [2, 0])
        self.part['opening'] = result[0]['suggested_opening']
        self.assertEqual(fit.check([self.part], 0.5), [])

    def test_too_small(self):
        self.part['opening'][3] = 5
        self.assertEqual(fit.check([self.part], 0.5)[0]['shortfall_mm'], [0, 1])

    def test_missing_part_size(self):
        self.part['face'] = None
        self.assertEqual(fit.check([self.part], 0.5)[0]['status'], '未验证')

    def test_invalid_input(self):
        for bad in ([], [dict(self.part, face=[0, 0, -1, 1])]):
            with self.assertRaises(ValueError):
                fit.check(bad, 0.5)
