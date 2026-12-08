"""
Universe Builder — explicit, file-backed discovery universe.

This module intentionally does not invent a universe or fetch market data.
Configure EIOS_DISCOVERY_UNIVERSE_PATH to a UTF-8 JSON snapshot with:
{
  "as_of_date": "YYYY-MM-DD",
  "source": "provenance / source URL",
  "companies": [
    {"company_name": "...", "ticker": "...", "sector": "...", "industry": "..."}
  ]
}

Missing, stale-schema, empty, or malformed inputs fail loudly. A configured
universe is not proof of exhaustive market coverage; callers must report its
source, as-of date, and issuer count.
"""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path
from typing import Any

from modules.discovery.discovery_candidate import DiscoveryCandidate


class UniverseInputError(ValueError):
    """Raised when a real, auditable discovery universe is unavailable."""


class UniverseBuilder:
    """Build candidates from an explicitly configured JSON universe snapshot."""

    ENV_VAR = "EIOS_DISCOVERY_UNIVERSE_PATH"
    DEFAULT_PATH = Path("data/discovery/universe.json")

    def __init__(self, source_path: str | Path | None = None) -> None:
        configured = source_path or os.environ.get(self.ENV_VAR)
        self.source_path = Path(configured) if configured else self.DEFAULT_PATH

    def build(self) -> list[DiscoveryCandidate]:
        if not self.source_path.is_file():
            raise UniverseInputError(
                f"Discovery universe missing: {self.source_path}. "
                f"Provide a dated issuer universe JSON or set {self.ENV_VAR}. "
                "No demo-company fallback is permitted."
            )

        try:
            payload: Any = json.loads(self.source_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise UniverseInputError(
                f"Cannot read discovery universe {self.source_path}: {exc}"
            ) from exc

        if not isinstance(payload, dict):
            raise UniverseInputError("Universe root must be a JSON object.")

        as_of = payload.get("as_of_date")
        source = payload.get("source")
        records = payload.get("companies")
        try:
            date.fromisoformat(as_of)
        except (TypeError, ValueError) as exc:
            raise UniverseInputError("Universe requires valid ISO as_of_date (YYYY-MM-DD).") from exc
        if not isinstance(source, str) or not source.strip():
            raise UniverseInputError("Universe requires non-empty source provenance.")
        if not isinstance(records, list) or not records:
            raise UniverseInputError("Universe companies must be a non-empty list.")

        candidates: list[DiscoveryCandidate] = []
        seen: set[str] = set()
        for index, record in enumerate(records):
            if not isinstance(record, dict):
                raise UniverseInputError(f"companies[{index}] must be an object.")
            fields = ("company_name", "ticker", "sector", "industry")
            if any(not isinstance(record.get(key), str) or not record[key].strip() for key in fields):
                raise UniverseInputError(
                    f"companies[{index}] requires non-empty company_name, ticker, sector, industry."
                )
            ticker = record["ticker"].strip().upper()
            if ticker in seen:
                raise UniverseInputError(f"Duplicate ticker in universe: {ticker}.")
            seen.add(ticker)
            candidates.append(
                DiscoveryCandidate(
                    company_name=record["company_name"].strip(),
                    ticker=ticker,
                    sector=record["sector"].strip(),
                    industry=record["industry"].strip(),
                    source=f"{source.strip()} (universe as of {as_of})",
                    discovery_notes=[
                        f"Universe snapshot as of {as_of}; membership is not a research signal."
                    ],
                )
            )
        return candidates
