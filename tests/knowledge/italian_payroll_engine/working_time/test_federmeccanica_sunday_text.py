"""Sundays of Federmeccanica: worked with the rest on another day, 4 October.

CCNL 22 November 2025, definitive text, Sez. IV Tit. III arts. 7 and 9 (pp.
120-121 and 123-124).  C3 in September 2026: minimo 2,211.43 and one scatto
29.64, 2,241.07 a month, over 173 the hour is 12.954162.

    f) 'straordinario festivo con riposo compensativo' 35%:
       12.954162 x 4 x 1.35 = 69.95
    m) the same at night 55%, on shifts 50%:
       12.954162 x 4 x 1.55 = 80.32; x 4 x 1.50 = 77.72
    e) 'straordinario festivo' 55%: 80.32; l) at night 75%, on shifts 65%:
       12.954162 x 4 x 1.75 = 90.68; x 4 x 1.65 = 85.50
    d) 'festivo con riposo compensativo' 10%: 12.954162 x 8 x 0.10 = 10.36
    i) 'notturno festivo con riposo compensativo' 35%:
       12.954162 x 8 x 0.35 = 36.27
    b) 'notturno' 30% from 22:00, 20% before:
       12.954162 x 8 x 0.30 = 31.09; x 8 x 0.20 = 20.73

4 October 2026 is a Sunday: 2,241.07 / 26 = 86.20 on top of the month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_SUNDAY = date(2026, 9, 6)
_MONDAY = date(2026, 9, 7)
_NOTICE = "sunday_night_paid_as_ordinary_night"


@pytest.mark.parametrize(
    ("kind", "shifts", "amount"),
    [
        pytest.param(OvertimeKind.SUNDAY, False, "69.95", id="day-with-rest"),
        pytest.param(OvertimeKind.SUNDAY, True, "69.95", id="day-with-rest-shifts"),
        pytest.param(OvertimeKind.NIGHT_SUNDAY, False, "80.32", id="night-with-rest"),
        pytest.param(
            OvertimeKind.NIGHT_SUNDAY, True, "77.72", id="night-with-rest-shifts"
        ),
        pytest.param(OvertimeKind.HOLIDAY, False, "80.32", id="day-without-rest"),
        pytest.param(OvertimeKind.REST_DAY, False, "80.32", id="on-the-rest-day"),
        pytest.param(
            OvertimeKind.NIGHT_HOLIDAY, False, "90.68", id="night-without-rest"
        ),
        pytest.param(
            OvertimeKind.NIGHT_HOLIDAY, True, "85.50", id="night-without-rest-shifts"
        ),
    ],
)
def test_the_overtime_of_a_sunday(
    kind: OvertimeKind, shifts: bool, amount: str
) -> None:
    """Rows e), f), l) and m) of the table."""
    event = OvertimeEvent(_SUNDAY, Decimal(4), kind=kind, in_periodic_shift=shifts)
    assert paid(run(9, event), "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        pytest.param(HolidayWorkKind.SUNDAY, "10.36", id="day"),
        pytest.param(
            HolidayWorkKind.NIGHT_HOLIDAY_COMPENSATORY_REST, "36.27", id="night"
        ),
    ],
)
def test_the_ordinary_hours_of_a_sunday_with_the_rest(
    kind: HolidayWorkKind, amount: str
) -> None:
    """Rows d) and i): eight ordinary hours, the rest on another day."""
    result = run(9, HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=kind))
    assert paid(result, "_evt0") == Decimal(amount)
    assert _NOTICE not in {issue.code for issue in result.issues}


@pytest.mark.parametrize(
    ("before_22", "amount"),
    [
        pytest.param(False, "31.09", id="from-22"),
        pytest.param(True, "20.73", id="early"),
    ],
)
def test_a_sunday_night_sent_as_an_ordinary_night(before_22: bool, amount: str) -> None:
    """Row b) is paid, and the notice names the kinds of rows h) and i)."""
    sunday = run(9, NightShiftEvent(_SUNDAY, hours=Decimal(8), before_22=before_22))
    monday = run(9, NightShiftEvent(_MONDAY, hours=Decimal(8), before_22=before_22))
    assert paid(sunday, "_evt0") == paid(monday, "_evt0") == Decimal(amount)
    notice = next(issue for issue in sunday.issues if issue.code == _NOTICE)
    assert "night_holiday_compensatory_rest" in notice.message
    assert _NOTICE not in {issue.code for issue in monday.issues}


@pytest.mark.parametrize("category", [OPERAIO, IMPIEGATO])
def test_the_fourth_of_october_on_a_sunday(category: WorkerCategory) -> None:
    """Art. 9: 1/26 of the monthly pay on top of it, 2,327.27 in all."""
    result = run(10, category=category)
    assert paid(result, "sunday_holiday_2026-10-regular") == Decimal("86.20")
    assert result.period_gross == Decimal("2327.27")
