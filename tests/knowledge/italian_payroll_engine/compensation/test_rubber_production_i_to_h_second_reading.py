"""Signed 2025 renewal Art. 4 par. C cc. 16-18, PDF pp. 25-26."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

CENSUS = Path(__file__).resolve().parents[4] / (
    "src/italian_payroll_engine/knowledge/census/gomma-plastica-federazione-gomma-plastica.json"
)
AGREEMENT = Path(__file__).resolve().parents[4] / (
    "src/italian_payroll_engine/knowledge/agreement/gomma-plastica-federazione-gomma-plastica.json"
)


def test_only_named_production_jobs_move_after_probation() -> None:
    """«addetti alla conduzione ... o ... montaggio ed assemblaggio».

    C.17 changes the recorded level after probation, not every I worker's pay.
    January 2026 I EUR 1,614.73, H EUR 1,796.11: EUR 181.38/month.
    """
    census = json.loads(CENSUS.read_text())
    row = next(
        item
        for item in census["requirements"]
        if item["id"] == "base_salary_production_i_to_h"
    )
    assert "addetti alla conduzione di macchine di produzione" in row["remediation"]
    assert "montaggio ed assemblaggio" in row["remediation"]
    assert "dopo il superamento del periodo di prova" in row["remediation"]
    agreement = json.loads(AGREEMENT.read_text())
    minima = {}
    for level in agreement["levels"]:
        if level["code"] in {"I", "H"}:
            minima[level["code"]] = next(
                Decimal(period["value"])
                for period in level["base_salary"]["periods"]
                if period["valid_from"] == "2026-01-01"
            )
    assert minima["I"] == Decimal("1614.73")
    assert minima["H"] == Decimal("1796.11")
    assert minima["H"] - minima["I"] == Decimal("181.38")
