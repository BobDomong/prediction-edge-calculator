import unittest

from edge_calculator import calculate_edge, price_from_decimal_odds


class CalculateEdgeTests(unittest.TestCase):
    def test_positive_edge(self):
        result = calculate_edge(0.58, 0.52)
        self.assertAlmostEqual(result.edge, 0.06)
        self.assertAlmostEqual(result.expected_value_per_unit, 0.06)
        self.assertAlmostEqual(result.kelly_fraction, 0.06 / 0.48)
        self.assertAlmostEqual(result.capped_kelly_fraction, 0.03125)

    def test_no_edge_means_no_kelly(self):
        result = calculate_edge(0.50, 0.52)
        self.assertLess(result.edge, 0)
        self.assertEqual(result.kelly_fraction, 0.0)
        self.assertEqual(result.capped_kelly_fraction, 0.0)

    def test_kelly_cap_applies(self):
        result = calculate_edge(0.90, 0.50, kelly_cap=0.05, kelly_multiplier=1.0)
        self.assertEqual(result.capped_kelly_fraction, 0.05)

    def test_decimal_odds_conversion(self):
        self.assertAlmostEqual(price_from_decimal_odds(2.0), 0.5)
        self.assertAlmostEqual(price_from_decimal_odds(1.25), 0.8)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            calculate_edge(1.0, 0.5)
        with self.assertRaises(ValueError):
            calculate_edge(0.5, 0.0)
        with self.assertRaises(ValueError):
            price_from_decimal_odds(1.0)


if __name__ == "__main__":
    unittest.main()
