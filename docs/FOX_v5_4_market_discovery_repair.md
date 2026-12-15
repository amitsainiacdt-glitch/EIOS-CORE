# FOX v5.4 — Market Discovery and Decision-Closure Repair
Effective: 2026-12-15
Status: Research-policy and experimental helper specification only. This document does not establish exchange-wide data ingestion, production deployment, predictive alpha, or authority to trade.

## Problem being fixed
Recent research repeatedly deep-dived a small set of familiar names (including Jindal SAW, Jindal Stainless, Elecon, Greenply and CUMI) while producing no verified ADD. This is not evidence that the whole market has no opportunities. It is evidence that the discovery denominator and independent coverage were inadequate. A three-company comparison must never be represented as whole-market research.

## Mandatory two-layer research funnel
1. **Universe declaration:** Before screening, state the actual source universe, source/provider, retrieval timestamp, exchange/segment coverage, exclusions, stale/missing records and issuer count. If no broad exchange feed was actually retrieved, label the run `BOUNDED_SAMPLE`, name every issuer and never say "whole market screened".
2. **Independent discovery:** Run three separate lanes before anchored watchlists:
   - distressed durable quality: corporate-action-adjusted drawdowns, normalized profitability, franchise durability and survivability;
   - operating inflection: order intake versus deliveries, volume/price/spread, utilization, customer qualification, commissioning, receivables/collections and early cash indicators;
   - balance-sheet/special situations: debt reduction, refinancing, asset-sale cash actually received, project funding, dilution and contingent claims.
   Add capacity, import substitution/new products, cyclical recovery, credit recovery, business-model transformation and independently verified superinvestor transactions as cross-cutting engines.
3. **Candidate provenance:** Every lead needs ticker, issuer, lane, first-seen date, dated primary/credible source URL, publication date, source retrieval date, actual observed signal, counter-evidence, confidence, missing facts, next event, owner and due date. One URL repeated in multiple claims is one source, not independent corroboration.
4. **Quick economic triage:** For each candidate estimate price-implied sustainable earnings using a sector-appropriate multiple and dated market cap/share count. This is only triage, not final valuation. Mark assumptions and avoid false precision. Do not reject solely because trailing PAT/FCF is temporarily weak if a testable repair mechanism and funding runway exist.
5. **Complete up to five best independent cases:** Build attributable, fully diluted FY27–FY29 bear/base/bull cases; reconcile minorities, ESOP/warrants/QIP, lease-adjusted debt, recurring capex, working capital, tax, contingencies, governance and funding. Calculate reverse expectations, base CAGR, probability-weighted value, bear downside and upside/downside ratio. No invented earnings or price zones.
6. **Close cases, do not recycle them:** Every active investigation has a next evidence item and dated deadline. Report first-seen age separately from last substantive review age. Repeated WAIT without new source retrieval or quantified economic failure is a process failure. Move to the next unfamiliar candidate when primary evidence is inaccessible.
7. **Separate outcomes:** `RESEARCH_ADD`, `ECONOMIC_FAILURE`, `FATAL_RISK`, and `UNDERWRITING_INCOMPLETE`. A missing filing is not a negative economic verdict. A score prioritizes diligence only; it cannot approve ADD.
8. **Portfolio/legacy lanes:** After independent discovery, review every verified current holding and preserve historic unconfirmed holdings, EIP, 10x, near-ADD, BESS and superinvestor ledgers. Explicitly report checked/not checked. Never silently delete records.
9. **Honest denominator:** Publish issuers actually retrieved, issuer records actually screened, fresh leads, unfamiliar names, full models completed, ADDs, economic failures, fatal risks, incomplete cases >7/>14 days, false positives and missed opportunities. If there is no market-wide feed, disclose it prominently.
10. **Safety:** Research ADD is not a trade order. Capital deployment remains INR 0 until explicit user authorization.

## Acceptance criteria
- A 3-name comparison cannot pass as a broad-market scan.
- Zero ADD is not described as "no opportunities" unless a declared and actually completed universe was screened.
- No candidate is marked screened without issuer-specific retrieved evidence and a dated record.
- No model or entry zone is fabricated to meet a target count.
- At least three independent discovery lanes are reported separately.
- The five best new candidates are selected from the observed universe, not from familiar watchlists.
- Existing registries and historical zone versions remain append-only.

## Implementation boundary
The accompanying `market_discovery_funnel.py` is a deterministic validation and reporting helper only. It does not fetch exchange data, discover tickers, value securities, or connect to a production dashboard. Real exchange-wide discovery requires a separately tested, licensed/authorised point-in-time market and filings data pipeline. CI tests establish only helper behaviour.
