"""Synthetic tests for FOX discovery sample integrity; no exchange feed."""
import unittest
from modules.decision.market_discovery_funnel import (
    IssuerObservation, Universe, validate_universe, prioritize_new_cases
)

def obs(ticker="AAA", **kw):
    d=dict(ticker=ticker,issuer=ticker+" Ltd",lane="OPERATING_INFLECTION",
           observed_on="2026-12-14",source_url="https://nseindia.com/filing",
           source_published_on="2026-12-13",signal="Sequential volume and order conversion improved",
           counter_evidence="Cash conversion not yet proven",state="INVESTIGATE",
           unfamiliar=True,valuation_complete=False,first_seen="2026-12-01",
           last_review="2026-12-14",next_evidence="Q3 results",owner="FOX",
           due="2027-01-31")
    d.update(kw)
    return IssuerObservation(**d)

class DiscoveryFunnelTests(unittest.TestCase):
    def test_actual_count_must_match_records(self):
        u=Universe("sample","NSE filings","2026-12-15T08:00:00Z","sample only",100,(obs(),))
        r=validate_universe(u,"2026-12-15")
        self.assertIn("Declared issuer count does not match observed issuer records",r["blockers"])
        self.assertEqual(r["issuers_with_observations"],1)
    def test_three_name_sample_is_never_market_wide(self):
        records=(obs("AAA"),obs("BBB"),obs("CCC"))
        u=Universe("three issuer sample","manual retrieval","2026-12-15T08:00:00Z",
                   "bounded sample; not exchange-wide",3,records)
        r=validate_universe(u,"2026-12-15")
        self.assertEqual(r["status"],"VALIDATED_SAMPLE")
        self.assertEqual(r["issuers_with_observations"],3)
        self.assertEqual(r["coverage"],"bounded sample; not exchange-wide")
    def test_add_requires_completed_valuation(self):
        u=Universe("sample","provider","2026-12-15T08:00:00Z","bounded",1,
                   (obs(state="RESEARCH_ADD",valuation_complete=False),))
        r=validate_universe(u,"2026-12-15")
        self.assertTrue(any("ADD without completed valuation" in x for x in r["blockers"]))
    def test_investigation_requires_owner_and_deadline(self):
        u=Universe("sample","provider","2026-12-15T08:00:00Z","bounded",1,
                   (obs(owner="",due=""),))
        r=validate_universe(u,"2026-12-15")
        self.assertTrue(any("ownership/deadline" in x for x in r["blockers"]))
    def test_future_source_rejected(self):
        u=Universe("sample","provider","2026-12-15T08:00:00Z","bounded",1,
                   (obs(source_published_on="2026-12-16"),))
        self.assertTrue(any("look-ahead" in x for x in validate_universe(u,"2026-12-15")["blockers"]))
    def test_priority_selects_unfamiliar_investigations(self):
        records=(obs("ZZZ",first_seen="2026-12-10"),
                 obs("AAA",first_seen="2026-12-01"),
                 obs("OLD",unfamiliar=False))
        self.assertEqual(tuple(x.ticker for x in prioritize_new_cases(records,2)),("AAA","ZZZ"))
    def test_no_records_cannot_claim_scan(self):
        u=Universe("claimed market","provider","2026-12-15T08:00:00Z","all NSE",0,())
        r=validate_universe(u,"2026-12-15")
        self.assertIn("No issuer records: no market screening may be claimed",r["blockers"])

if __name__ == "__main__":
    unittest.main()
