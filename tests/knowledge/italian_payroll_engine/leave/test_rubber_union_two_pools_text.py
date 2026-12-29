"""Signed Art. 60 par. A cc. 10-13, 2020 PDF p. 90."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_union_paid_leave_has_separate_collective_pools() -> None:
    """The signed association pool is in addition to the RSU pool."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/census"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text())["requirements"]
    text = next(r for r in rows if r["id"] == "paid_leave_union_representatives")[
        "remediation"
    ]
    assert "permessi retribuiti per un monte ore annuo di 1,5 ore" in text
    assert "permessi retribuiti per un monte ore annuo pari a mezz'ora" in text
    assert "in forza all'unità" in text
    assert 20 * Decimal("1.5") == Decimal(30)
    assert 20 * Decimal("0.5") == Decimal(10)
    assert (Decimal("2162.08") / 173).quantize(Decimal("0.01")) == Decimal("12.50")
