"""Saturday overtime: its own band where the CCNL has one, else the weekday band.

- metalmeccanico-artigianato (2021 text, PDF p. 84): with a Monday-Friday
  week, Saturday overtime is paid 25% for the first 3 hours and 50% after:
  5 h x 12.00 = 3 x 15.00 + 2 x 18.00 = 81.00;
- metalmeccanico-federmeccanica (CCNL 2021, art. 7, PDF p. 162): "una
  maggiorazione nella misura del 50 per cento quando le prestazioni
  straordinarie superino le 2 ore": 2 x 15.00 + 3 x 18.00 = 84.00; the same
  clause in metalmeccanica-cooperative (p. 100);
- metalmeccanico-confapi has no Saturday band: Saturday overtime is
  straordinario diurno, 5 x 12.00 x 1.20 = 72.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)

_SATURDAY = date(2026, 3, 7)


@pytest.mark.parametrize(
    ("slug", "code", "pay"),
    [
        ("metalmeccanico-artigianato", "OT_SABATO", "81.00"),
        ("metalmeccanico-federmeccanica", "OT_SABATO", "84.00"),
        ("metalmeccanica-cooperative", "OT_SABATO", "84.00"),
        ("metalmeccanico-confapi", "OT_DIURNO", "72.00"),
    ],
    ids=["artisan", "federmeccanica", "cooperative", "falls_back_on_weekday"],
)
def test_saturday_band(slug: str, code: str, pay: str) -> None:
    """The Saturday band applies where it exists, else the weekday band."""
    event = OvertimeEvent(
        _SATURDAY, Decimal(5), Decimal("12.00"), None, OvertimeKind.SATURDAY
    )
    ccnl = load_ccnl(slug)
    level = "5" if slug == "metalmeccanico-artigianato" else None
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(ccnl, 2026, level))

    assert rate.band is not None
    assert rate.band.code == code
    assert Decimal(5) * Decimal("12.00") * rate.multiplier == Decimal(pay)
    assert rate.tiers == ()
