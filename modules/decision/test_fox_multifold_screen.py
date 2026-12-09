"""Synthetic tests for FOX multi-fold research screen."""
import unittest
from modules.decision.fox_multifold_screen import MultiFoldCase, evaluate_multifold


def case(**changes):
    values = dict(
        ticker="SYNTH", as_of="2026-12-09", price_as_of="2026-12-08",
        current_price=100, horizon_years=6,
        bear_value=50, base_value=400, bull_value=600,
        bear_probability=.25, base_probability=.5, bull_probability=.25,
        distinct_causal_sources=("https://example.com/a", "https://example.com/b"),
        causal_runway="Verifiable catalyst in 2 quarters; scalable 6-year reinvestment runway",
        funding_survival_reviewed=True, governance_reviewed=True,
        dilution_included=True, assumptions_documented=True)
    values.update(changes)
    return MultiFoldCase(**values)


class MultiFoldScreenTests(unittest.TestCase):
    def test_qualifying_case_is_research_priority_not_trade(self):
        r = evaluate_multifold(case())
        self.assertEqual(r.state, "MULTIFOLD_RESEARCH_PRIORITY")
        self.assertEqual(r.base_multiple, 4)
        self.assertEqual(r.capital_deployment_rupees, 0)

    def test_missing_independent_evidence_blocks(self):
        r = evaluate_multifold(case(distinct_causal_sources=("https://example.com/a",)))
        self.assertEqual(r.state, "UNDERWRITING_INCOMPLETE")

    def test_sub_three_x_base_case_fails_economics(self):
        r = evaluate_multifold(case(base_value=250))
        self.assertEqual(r.state, "ECONOMIC_FAILURE")

    def test_probabilities_must_sum_to_one(self):
        with self.assertRaises(ValueError):
            evaluate_multifold(case(base_probability=.6))


if __name__ == "__main__":
    unittest.main()
