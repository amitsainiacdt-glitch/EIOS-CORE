"""Research-only multi-fold thesis screen.

This is a prioritisation aid, not a stock picker or trade signal.
It requires supplied, sourced scenarios; it never fabricates a valuation.
"""
from dataclasses import dataclass
from math import pow
from typing import Tuple


@dataclass(frozen=True)
class MultiFoldCase:
    ticker: str
    as_of: str
    price_as_of: str
    current_price: float
    horizon_years: int
    bear_value: float
    base_value: float
    bull_value: float
    bear_probability: float
    base_probability: float
    bull_probability: float
    distinct_causal_sources: Tuple[str, ...]
    causal_runway: str
    funding_survival_reviewed: bool
    governance_reviewed: bool
    dilution_included: bool
    assumptions_documented: bool


@dataclass(frozen=True)
class MultiFoldResult:
    state: str
    base_multiple: float
    bull_multiple: float
    base_cagr_pct: float
    bear_downside_pct: float
    upside_downside_ratio: float
    probability_weighted_multiple: float
    blockers: Tuple[str, ...]
    capital_deployment_rupees: int = 0


def evaluate_multifold(c: MultiFoldCase) -> MultiFoldResult:
    """Identify plausible multi-fold research leads; never issue a trade order."""
    numeric = (c.current_price, c.bear_value, c.base_value, c.bull_value)
    if not c.ticker.strip() or not c.as_of.strip() or not c.price_as_of.strip():
        raise ValueError("Ticker and as-of dates are required")
    if any(v <= 0 for v in numeric) or not 1 <= c.horizon_years <= 10:
        raise ValueError("Prices/values must be positive and horizon 1–10 years")
    probs = (c.bear_probability, c.base_probability, c.bull_probability)
    if any(p < 0 or p > 1 for p in probs) or abs(sum(probs) - 1) > 1e-8:
        raise ValueError("Scenario probabilities must be in [0,1] and sum to 1")

    base_multiple = c.base_value / c.current_price
    bull_multiple = c.bull_value / c.current_price
    base_cagr = (pow(base_multiple, 1 / c.horizon_years) - 1) * 100
    downside = max(0.0, (c.current_price - c.bear_value) / c.current_price * 100)
    upside = max(0.0, (c.base_value - c.current_price) / c.current_price * 100)
    ratio = float("inf") if downside == 0 and upside > 0 else (upside / downside if downside else 0.0)
    weighted = (c.bear_probability * c.bear_value +
                c.base_probability * c.base_value +
                c.bull_probability * c.bull_value) / c.current_price

    blockers = []
    if len(set(c.distinct_causal_sources)) < 2:
        blockers.append("Two genuinely distinct sources for causal evidence")
    if not c.causal_runway.strip():
        blockers.append("Falsifiable 2–4-quarter catalyst and 5–7-year growth runway")
    if not c.funding_survival_reviewed:
        blockers.append("Funding, cash conversion and downside survivability review")
    if not c.governance_reviewed:
        blockers.append("Governance and related-party review")
    if not c.dilution_included:
        blockers.append("Fully diluted share-count and dilution bridge")
    if not c.assumptions_documented:
        blockers.append("Sourced, documented scenario assumptions")

    if blockers:
        state = "UNDERWRITING_INCOMPLETE"
    elif base_multiple < 3.0 or c.horizon_years < 5 or c.horizon_years > 7:
        state = "ECONOMIC_FAILURE"
        blockers.append("Base case does not support at least 3x over a 5–7-year horizon")
    elif base_cagr < 18.0 or ratio < 2.0:
        state = "ECONOMIC_FAILURE"
        blockers.append("Base CAGR below 18% or base upside/bear downside below 2:1")
    else:
        state = "MULTIFOLD_RESEARCH_PRIORITY"
    return MultiFoldResult(state, base_multiple, bull_multiple, base_cagr,
                           downside, ratio, weighted, tuple(blockers))
