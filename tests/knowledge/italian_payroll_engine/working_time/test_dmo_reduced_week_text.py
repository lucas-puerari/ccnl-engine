"""DMO arts. 118 to 120 (Testo Unico of 2025, PDF p. 40): 38 and 39 hours.

Art. 118 b) 39 hours (the text prints "9 ore"), "l'assorbimento di 36 ore di
permesso retribuito di cui al terzo comma dell'art. 141"; c) 38 hours, 72 "delle
quali 16 al primo comma dell'art. 141 e 56 al terzo comma"; art. 119, the large
shops, 38 hours with "le 56 ore [...] e le ulteriori 16 ore".  Art. 120: the hours
above that week "fino al raggiungimento dell'orario normale settimanale previsto
dall'art. 115" (40 hours) are paid "con le maggiorazioni previste dall'art. 132".
The normal week stays the one of 40 hours, whose divisor is 168 (art. 194).

Level IV, 1,823.00 a month, 1,823.00 / 168 = 10.8512 an hour:

- two hours above 38 or 39: 2 x 1.15 x 10.8512 = 24.96;
- eight hours at night (art. 134): 8 x 0.15 x 10.8512 = 13.02;
- one hour late (art. 220, PDF p. 62), "di importo pari alle spettanze
  corrispondenti al ritardo": 10.85, at 40 hours too.

A twelfth of the permits in March, in a firm of 20 (72 hours and 32): 39 hours
leave 72 - 36 = 36; 38 leave 72 - 56 = 16 and 32 - 16 = 16; the large shops
72 - 72 = 0 and 32.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent, NightShiftEvent, OvertimeEvent
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"
_DAY = date(2026, 3, 10)


@pytest.mark.parametrize("week", [38, 39, 40])
@pytest.mark.parametrize(
    ("event", "amount"),
    [
        (OvertimeEvent(_DAY, Decimal(2)), "24.96"),
        (NightShiftEvent(_DAY, hours=Decimal(8)), "13.02"),
        (
            AbsenceEvent(_DAY, Decimal(1), no_pay_due=False, suspends_accrual=False),
            "10.85",
        ),
    ],
    ids=["overtime", "night", "late"],
)
def test_the_hour_of_a_reduced_week(week: int, event: WorkEvent, amount: str) -> None:
    """The month over 168."""
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="IV",
        full_time_weekly_hours=WeeklyHours(Decimal(week)),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("week", "subsector", "rol", "abolished"),
    [
        (39, None, 36, 32),
        (38, None, 16, 16),
        (38, "grande_distribuzione", 0, 32),
    ],
    ids=["39-hours", "38-hours", "large-shops"],
)
def test_the_permits_a_reduced_week_absorbs(
    week: int, subsector: str | None, rol: int, abolished: int
) -> None:
    """A twelfth of the hours of a year that are left."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="IV",
        full_time_weekly_hours=WeeklyHours(Decimal(week)),
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
    )
    accrued = {b.bucket: round(b.accrued * 12, 6) for b in result.leave_balances}

    assert accrued[LeaveBucket.ROL] == rol
    assert accrued[LeaveBucket.EX_FESTIVITA] == abolished
