"""Signed 2020 Art. 20 c. 2, PDF p. 46: wage delay and elected exit."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")

_CENSUS = Path(__file__).resolve().parents[4] / (
    "src/italian_payroll_engine/knowledge/census/"
    "gomma-plastica-federazione-gomma-plastica.json"
)


def test_late_payment_exit_includes_notice_as_well_as_tfr() -> None:
    """The signed worker-elected remedy includes notice indemnity."""
    rows = json.loads(_CENSUS.read_text())["requirements"]
    row = next(r for r in rows if r["id"] == "late_pay_interest_employer_delay")
    text = row["remediation"]
    assert "oltre 10 giorni" in text
    assert "facoltà di risolvere il rapporto" in text
    assert "TFR e della indennità di mancato preavviso" in text
    # D 2026 minimum, Art. 86 first-service dismissal: one month's notice.
    # Illustrative notice amount before other wage elements, not automatic cash.
    minimum = Decimal("2162.08")
    assert minimum * 1 == Decimal("2162.08")
