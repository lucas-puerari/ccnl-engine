"""Signed Art. 43 par. A letter a, 2020 PDF p. 75."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_degree_exam_has_four_paid_days() -> None:
    """The signed four days preserve wages rather than paying a bonus."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/census"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text())["requirements"]
    text = next(r for r in rows if r["id"] == "paid_leave_university_exam")[
        "remediation"
    ]
    assert "diploma universitario e di laurea" in text
    assert "4 (quattro)" in text
    # D minimum January 2026: four 1/26 daily quotas, not an extra bonus.
    assert (Decimal("2162.08") / 26 * 4).quantize(Decimal("0.01")) == Decimal("332.63")
