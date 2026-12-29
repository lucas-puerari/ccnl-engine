"""Commercio Confcommercio arts. 129 and 149, the quadri's overtime (2026 text).

Art. 129 (PDF p. 168): "ai Quadri si applicano le disposizioni di cui
all'art. 149".  Art. 149 (PDF p. 176): no special pay for the hours past
the normal ones, "salvo per i servizi di notte o nei giorni festivi": the
30% alone on the Sunday hours, the hour and 30% on the holidays, the hour
and 50% at night.  Level IV keeps the overtime of art. 152.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate

_CCNL = load_ccnl("commercio-confcommercio")
_MONDAY, _SUNDAY = date(2026, 3, 9), date(2026, 3, 8)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "kind", "day", "multiplier"),
    [
        ("Q", OvertimeKind.WEEKDAY, _MONDAY, Decimal(0)),
        ("Q", OvertimeKind.SUNDAY, _SUNDAY, Decimal("0.30")),
        ("Q", OvertimeKind.HOLIDAY, _MONDAY, Decimal("1.30")),
        ("Q", OvertimeKind.NIGHT, _MONDAY, Decimal("1.50")),
        ("4", OvertimeKind.WEEKDAY, _MONDAY, Decimal("1.15")),
        ("4", OvertimeKind.SUNDAY, _SUNDAY, Decimal("1.30")),
    ],
)
def test_the_overtime_of_the_quadri(
    level: str, kind: OvertimeKind, day: date, multiplier: Decimal
) -> None:
    """Two hours of each kind, at the hourly rate of 10."""
    bands = CCNLOvertimeBands.of(_CCNL, 2026, level)
    event = OvertimeEvent(day, Decimal(2), Decimal(10), kind=kind)

    assert resolve_overtime_rate(event, bands).multiplier == multiplier
