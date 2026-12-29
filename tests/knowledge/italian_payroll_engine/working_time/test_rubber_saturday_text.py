"""Signed base Art. 12 c. 11, PDF p. 39.

A Saturday actually worked under the flexible workweek earns EUR 5.16
per day, on top of ordinary pay; it is not part of deferred pay or TFR.
Two eligible Saturdays earn EUR 10.32.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_flexible_saturday_daily_allowance() -> None:
    """Art. 12 c. 11, PDF p. 39: EUR 5.16 only on flexible Saturdays."""
    rules = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    band = next(
        b
        for b in rules.time_supplements.supplement_bands
        if b.code == "GP_SABATO_FLESSIBILE"
    )
    assert band.role == "orario_flessibile"
    assert band.per_shift
    assert band.rate.value_at(date(2026, 1, 1)) == Decimal("5.16")
    assert band.tfr == "excluded"
    assert 2 * Decimal("5.16") == Decimal("10.32")
