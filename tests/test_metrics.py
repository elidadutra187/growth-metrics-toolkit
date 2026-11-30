import unittest
from metrics.cac import calculate_cac
from metrics.roas import calculate_roas
from metrics.funnel import calculate_conversion_rate, analyze_funnel


class MetricsTests(unittest.TestCase):
    def test_cac(self):
        result = calculate_cac(50000, 30000, 200, ltv=1200)
        self.assertEqual(result.cac, 400)
        self.assertEqual(result.ltv_cac_ratio, 3)

    def test_cac_without_customers(self):
        result = calculate_cac(100, 0, 0)
        self.assertFalse(result.is_healthy)
        self.assertIsNone(result.ltv_cac_ratio)

    def test_roas(self):
        result = calculate_roas(100000, 25000, gross_margin=0.4)
        self.assertEqual(result.roas, 4)

    def test_conversion_rate(self):
        result = calculate_conversion_rate(150, 5000)
        self.assertEqual(result["conversion_rate"], 3)
        self.assertLess(result["confidence_interval"]["lower"], 3)
        self.assertGreater(result["confidence_interval"]["upper"], 3)

    def test_funnel(self):
        result = analyze_funnel(
            [
                {"name": "Visit", "count": 1000},
                {"name": "Cart", "count": 100},
                {"name": "Order", "count": 20},
            ]
        )
        self.assertEqual(result["overall_conversion"], 2)
        self.assertEqual(result["biggest_drop_off"]["stage"], "Cart")
        self.assertEqual(result["bottom_of_funnel"], 20)


if __name__ == "__main__":
    unittest.main()
