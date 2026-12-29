"""Signed Art. 14 p. 40: inclusion is mandatory; conversion is declared."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_shift_leave_divisor_is_declared_not_signed() -> None:
    """Keep the contractual inclusion distinct from the chosen divisors."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/agreement"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    agreement = json.loads(path.read_text())
    clause = agreement["work_rules"]["shift_premiums_on_leave"]
    assert "agli effetti delle festività, delle ferie" in clause["location"]["quote"]
    assert "riposi aggiuntivi di cui all'art.9" in clause["location"]["quote"]
    assert "21.625" not in clause["location"]["quote"]
    assert "DECLARED" in clause["transformation"]
    average = Decimal(100)
    assert (average * 5 / Decimal("21.625")).quantize(Decimal("0.01")) == Decimal(
        "23.12"
    )
    assert (average * 5 / 25).quantize(Decimal("0.01")) == Decimal("20.00")
    assert (average * 5 / 173).quantize(Decimal("0.01")) == Decimal("2.89")
    assert (average * 5 / 180).quantize(Decimal("0.01")) == Decimal("2.78")
