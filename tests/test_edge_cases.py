import unittest
from metrics.cac import calculate_cac, calculate_cac_by_channel
from metrics.roas import calculate_roas, calculate_blended_roas, calculate_target_roas
from metrics.ltv import calculate_ltv, calculate_ltv_cohort
from metrics.payback import (
    calculate_payback_period,
    calculate_cohort_payback,
    calculate_target_cac,
)
from metrics.funnel import calculate_conversion_rate, analyze_funnel, compare_funnels


class EdgeCases(unittest.TestCase):
    def test_ltv_has_explicit_observation_window(self):
        annual = calculate_ltv(1000, 10, 2, 24)
        half_year = calculate_ltv(1000, 10, 2, 24, observation_months=6)
        self.assertEqual(annual.aov, 50)
        self.assertEqual(annual.ltv, 200)
        self.assertEqual(half_year.ltv, 400)
        self.assertEqual(annual.confidence, "not_assessed")

    def test_targets_and_observed_cohort_recovery(self):
        self.assertEqual(calculate_target_roas(20, 0.4, 20)["target_roas"], 5)
        self.assertEqual(calculate_target_cac(6, 100, 0.5)["max_cac"], 300)
        self.assertEqual(
            calculate_cohort_payback([100, 100], 100, 0.5)["payback_months"], 2
        )
        self.assertEqual(
            calculate_payback_period(250, 100, 1, True, 0.1).payback_months, 2.3
        )
        self.assertEqual(calculate_payback_period(0, 0, 0).payback_months, 0)
        self.assertEqual(calculate_roas(0, 20, 0).margin_adjusted_roas, 0)

    def test_undefined_ratios_are_not_zero(self):
        self.assertIsNone(calculate_cac(100, 0, 0).cac)
        self.assertIsNone(calculate_roas(100, 0, gross_margin=0.4).roas)
        self.assertEqual(calculate_roas(100, 0, gross_margin=0.4).profit, 40)
        self.assertIsNone(calculate_payback_period(100, 10, 0).payback_months)

    def test_profit_requires_cost_basis(self):
        self.assertIsNone(calculate_roas(100, 20).profit)
        self.assertIsNone(
            calculate_blended_roas([{"name": "A", "revenue": 100, "spend": 20}])[
                "total_profit"
            ]
        )
        self.assertEqual(calculate_roas(100, 20, gross_margin=0).profit, -20)
        self.assertEqual(
            calculate_roas(100, 20, gross_margin=0.5, fixed_costs=10).break_even_roas, 3
        )

    def test_invalid_numeric_inputs(self):
        for bad in (-1, float("nan"), float("inf"), True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                calculate_cac(bad, 0, 2)
        for conversions, visitors in ((-1, 10), (11, 10), (1.5, 10)):
            with self.assertRaises(ValueError):
                calculate_conversion_rate(conversions, visitors)
        with self.assertRaises(ValueError):
            calculate_roas(100, 20, gross_margin=1.1)
        with self.assertRaises(ValueError):
            calculate_ltv(100, 2, 0)

    def test_confidence_level_is_computed_not_hardcoded(self):
        ninety = calculate_conversion_rate(50, 100, 0.9)["confidence_interval"]
        ninety_nine = calculate_conversion_rate(50, 100, 0.99)["confidence_interval"]
        self.assertGreater(ninety["lower"], ninety_nine["lower"])
        with self.assertRaises(ValueError):
            calculate_conversion_rate(1, 10, 1)

    def test_no_universal_health_or_budget_advice(self):
        self.assertIsNone(calculate_cac(100, 0, 10, ltv=100).is_healthy)
        self.assertIsNone(calculate_payback_period(100, 10, 0.5).is_healthy)
        self.assertIsNone(calculate_ltv(100, 10, 1, churn_rate=0).ltv)

    def test_zero_cost_channel_keeps_its_real_ranking(self):
        result = calculate_cac_by_channel(
            [
                {"name": "Free", "spend": 0, "customers": 10},
                {"name": "Paid", "spend": 20, "customers": 2},
            ]
        )
        self.assertEqual(result["channels"][0]["channel"], "Free")

    def test_funnel_propagates_improvement_through_downstream_stages(self):
        result = analyze_funnel(
            [
                {"name": "Visit", "count": 1000},
                {"name": "Cart", "count": 100},
                {"name": "Order", "count": 20},
            ]
        )
        self.assertEqual(
            result["optimization_opportunity"]["potential_additional_conversions"], 36
        )
        with self.assertRaises(ValueError):
            analyze_funnel([{"name": "A", "count": 1}, {"name": "B", "count": 2}])
        self.assertIsNone(
            compare_funnels(
                [{"name": "A", "count": 10}, {"name": "B", "count": 1}],
                [{"name": "A", "count": 10}, {"name": "B", "count": 1}],
            )["comparison"]["winner"]
        )

    def test_cohort_does_not_extrapolate_cumulative_growth(self):
        result = calculate_ltv_cohort(
            [
                {"month": 1, "customers": 10, "revenue": 100},
                {"month": 3, "customers": 5, "revenue": 50},
            ]
        )
        self.assertEqual(result["current_ltv"], 15)
        self.assertIsNone(result["projected_12m_ltv"])
        self.assertIsNone(calculate_cohort_payback([10, 0], cac=100)["payback_months"])


if __name__ == "__main__":
    unittest.main()
