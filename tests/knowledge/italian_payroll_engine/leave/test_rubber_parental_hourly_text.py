"""Signed 2023 renewal Art. 34 par. B c. 5-bis, PDF pp. 16-17."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_renewal_sets_hourly_parental_leave_blocks() -> None:
    """Shift work requires four-hour blocks, not an unrestricted day fraction."""
    root = Path(__file__).resolve().parents[4]
    path = root / "src/italian_payroll_engine/knowledge/census"
    rows = json.loads(
        (path / "gomma-plastica-federazione-gomma-plastica.json").read_text()
    )["requirements"]
    note = next(r for r in rows if r["id"] == "parental_leave_hourly_groups")[
        "remediation"
    ]
    assert "c. 5-bis" in note
    assert "shift workers only four-hour blocks" in note
    assert "at most 20 hours weekly" in note
    # D 2026 minimum: four hours' underlying wage at the Art. 18 divisor;
    # this is a scheduling value, NOT a new parental benefit.
    assert (Decimal("2162.08") / 173 * 4).quantize(Decimal("0.01")) == Decimal("49.99")
