"""Poste art. 78, pp. 147-148: what the TFR is made of.

The list names the "indennità di funzione Quadri", without a distinction
between staff and produzione, and the "indennità per lavoro notturno e
festivo, limitatamente ai casi in cui tali prestazioni vengano effettuate
perché previste nella programmazione dell'orario di lavoro su turni".

The accrual is the pay over 13.5.  Level C, September 2026: 1,957.42 / 13.5 =
144.99; with six planned night hours, 1,957.42 / 156 x 6 x 45.08% = 33.94
more, 147.51; with a planned Sunday, 22.37 more, 146.65.  Quadri, art. 21 c.
VIII, p. 55: 4,000 a year at A1, 4,700 in produzione; 2,250 and 2,800 at A2.
A1: (2,595.47 + 333.33) / 13.5 = 216.95 and (2,595.47 + 391.67) / 13.5 =
221.27.  A2: (2,356.36 + 187.50) / 13.5 = 188.43 and (2,356.36 + 233.33) /
13.5 = 191.83.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    WorkEvent,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("poste-italiane-k700")

_NIGHT = date(2026, 9, 15)
_SUNDAY = HolidayWorkEvent(
    date(2026, 9, 13),
    hours=Decimal("7.2"),
    kind=HolidayWorkKind.SUNDAY,
    regular=True,
)


def _accrual(level: str, *events: WorkEvent, roles: tuple[str, ...] = ()) -> Decimal:
    result = run(
        "regular",
        9,
        ccnl="poste-italiane-k700",
        events=events,
        employment={"level_code": level, "roles": frozenset(roles)},
    )
    (item,) = [i for i in result.pay_items if i.kind == "tfr_accrual_item"]
    return item.amount


@pytest.mark.parametrize(
    ("event", "accrual"),
    [
        (NightShiftEvent(_NIGHT, hours=Decimal(6), regular=True), "147.51"),
        (NightShiftEvent(_NIGHT, hours=Decimal(6), regular=False), "144.99"),
        (_SUNDAY, "146.65"),
    ],
    ids=["night", "occasional", "sunday"],
)
def test_the_planned_shifts_are_in_the_tfr(event: WorkEvent, accrual: str) -> None:
    """Art. 78: only the night and holiday work planned in the shifts."""
    assert _accrual("C", event) == Decimal(accrual)


@pytest.mark.parametrize(
    ("level", "roles", "accrual"),
    [
        ("A1", (), "216.95"),
        ("A1", ("produzione",), "221.27"),
        ("A2", (), "188.43"),
        ("A2", ("produzione",), "191.83"),
    ],
    ids=["a1-staff", "a1-produzione", "a2-staff", "a2-produzione"],
)
def test_the_function_allowance_is_in_the_tfr(
    level: str, roles: tuple[str, ...], accrual: str
) -> None:
    """Art. 78: the whole indennità di funzione, produzione included."""
    assert _accrual(level, roles=roles) == Decimal(accrual)
