"""FOX market-discovery funnel validator (research helper; no market data ingestion).

Only issuer records with observed provenance count as screened. This module
cannot discover companies or claim exchange-wide coverage. It validates an
already retrieved sample and emits honest sample metrics.
"""
from dataclasses import dataclass
from datetime import date
from typing import Tuple
from urllib.parse import urlparse

VALID_LANES = frozenset({
    "DISTRESSED_QUALITY", "OPERATING_INFLECTION", "BALANCE_SHEET_REPAIR",
    "CAPACITY_UTILISATION", "ORDERS_TO_REVENUE", "CYCLICAL_RECOVERY",
    "NEW_PRODUCT_IMPORT_SUBSTITUTION", "CREDIT_RECOVERY",
    "BUSINESS_MODEL_TRANSFORMATION", "SUPERVESTOR_TRANSACTION",
})
VALID_STATES = frozenset({
    "INVESTIGATE", "UNDERWRITING_INCOMPLETE", "RESEARCH_ADD",
    "ECONOMIC_FAILURE", "FATAL_RISK",
})

@dataclass(frozen=True)
class IssuerObservation:
    ticker: str
    issuer: str
    lane: str
    observed_on: str
    source_url: str
    source_published_on: str
    signal: str
    counter_evidence: str
    state: str
    unfamiliar: bool = True
    valuation_complete: bool = False
    first_seen: str = ""
    last_review: str = ""
    next_evidence: str = ""
    owner: str = ""
    due: str = ""

@dataclass(frozen=True)
class Universe:
    name: str
    provider: str
    retrieved_at: str
    coverage: str
    declared_issuer_count: int
    records: Tuple[IssuerObservation, ...]
    exclusions: Tuple[str, ...] = ()


def _https(url):
    p = urlparse(url)
    return p.scheme == "https" and bool(p.netloc)


def validate_universe(u: Universe, as_of: str):
    """Validate actual observed records; never inflate coverage from a label."""
    today = date.fromisoformat(as_of)
    blockers = []
    if not u.name.strip() or not u.provider.strip() or not u.coverage.strip():
        blockers.append("Universe/provider/coverage declaration missing")
    try:
        retrieved = date.fromisoformat(u.retrieved_at[:10])
        if retrieved > today:
            blockers.append("Universe retrieval is after report date")
    except (TypeError, ValueError):
        blockers.append("Universe retrieval timestamp missing/invalid")
    if u.declared_issuer_count < 0 or u.declared_issuer_count != len(u.records):
        blockers.append("Declared issuer count does not match observed issuer records")
    seen = set()
    valid = []
    for r in u.records:
        if not r.ticker.strip() or r.ticker in seen:
            blockers.append("Missing or duplicate ticker")
            continue
        seen.add(r.ticker)
        try:
            observed = date.fromisoformat(r.observed_on)
            published = date.fromisoformat(r.source_published_on)
            if observed > today or published > today:
                blockers.append(f"{r.ticker}: look-ahead observation/source")
        except (TypeError, ValueError):
            blockers.append(f"{r.ticker}: invalid observation/publication date")
        if not _https(r.source_url) or not r.signal.strip():
            blockers.append(f"{r.ticker}: source URL or observed signal missing")
        if r.lane not in VALID_LANES or r.state not in VALID_STATES:
            blockers.append(f"{r.ticker}: unsupported lane/state")
        if r.state in ("INVESTIGATE", "UNDERWRITING_INCOMPLETE"):
            if not (r.first_seen and r.last_review and r.next_evidence and r.owner and r.due):
                blockers.append(f"{r.ticker}: incomplete case ownership/deadline")
        if r.state == "RESEARCH_ADD" and not r.valuation_complete:
            blockers.append(f"{r.ticker}: ADD without completed valuation")
        if r.ticker not in seen:
            continue
        valid.append(r)
    if not u.records:
        blockers.append("No issuer records: no market screening may be claimed")
    # A broad label never upgrades a sample. Coverage is based on actual issuer records.
    return {
        "status": "VALIDATED_SAMPLE" if not blockers else "INVALID_OR_INCOMPLETE_SAMPLE",
        "universe": u.name,
        "provider": u.provider,
        "coverage": u.coverage,
        "issuers_declared": u.declared_issuer_count,
        "issuers_with_observations": len(valid),
        "fresh_unfamiliar_leads": sum(r.unfamiliar for r in valid),
        "new_investigate": sum(r.state in ("INVESTIGATE", "UNDERWRITING_INCOMPLETE") for r in valid),
        "full_models": sum(r.valuation_complete for r in valid),
        "research_adds": sum(r.state == "RESEARCH_ADD" for r in valid),
        "economic_failures": sum(r.state == "ECONOMIC_FAILURE" for r in valid),
        "fatal_risks": sum(r.state == "FATAL_RISK" for r in valid),
        "lanes_covered": tuple(sorted({r.lane for r in valid})),
        "blockers": tuple(dict.fromkeys(blockers)),
        "capital_deployment_rupees": 0,
    }


def prioritize_new_cases(records: Tuple[IssuerObservation, ...], limit: int = 5):
    """Return up to limit unfamiliar investigations; no synthetic score or ADD."""
    if limit < 1:
        raise ValueError("limit must be positive")
    eligible = [r for r in records if r.unfamiliar and
                r.state in ("INVESTIGATE", "UNDERWRITING_INCOMPLETE")]
    # Stable ordering by oldest first-seen, then ticker; selection is transparent.
    return tuple(sorted(eligible, key=lambda r: (r.first_seen or "9999-12-31", r.ticker))[:limit])
