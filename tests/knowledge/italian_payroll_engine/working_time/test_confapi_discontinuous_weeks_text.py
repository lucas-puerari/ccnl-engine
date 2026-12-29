"""Unionmeccanica-Confapi 3 July 2017, art. 15 (pp. 86-87): the discontinui.

Hired for a normal week of 40, 44 or 48 hours: the hours from 40 "saranno
compensate con quote orarie di retribuzione [...] senza le maggiorazioni";
"tale retribuzione oraria si applica anche ai fini di tutti gli istituti
contrattuali".

Level 5 with one scatto, September 2026: 2,245.87 + 29.64 + 10.33 = 2,285.84.
At 44 hours x 1.1: 2,470.46 + 32.60 + 11.36 = 2,514.42; at 48 x 1.2: 2,695.04 +
35.57 + 12.40 = 2,743.01.  The hour is the same, 2,285.84 / 173 = 13.213.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveBucket, OvertimeEvent
from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_HIRED = date(2024, 1, 1)


@pytest.mark.parametrize(
    ("hours", "month", "permits", "yearly"),
    [
        pytest.param(40, "2285.84", "104", "485.00", id="40"),
        pytest.param(44, "2514.42", "114.4", "533.50", id="44"),
        pytest.param(48, "2743.01", "124.8", "582.00", id="48"),
    ],
)
def test_the_pay_follows_the_week(
    hours: int, month: str, permits: str, yearly: str
) -> None:
    """The month, the 104 hours of permits and the 485 euro, times the week.

    Ten hours of overtime past the week are worth the same at each: 13.213 x
    1.20 x 10 = 158.56.
    """
    week = (hours, hours)
    result = run(9, OvertimeEvent(date(2026, 9, 8), Decimal(10)), week=week)
    june = run(6, week=week, company_premium=False)
    accrued = {
        b.bucket: b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
    }

    assert result.period_gross == Decimal(month) + Decimal("158.56")
    assert accrued[LeaveBucket.ROL] == Decimal(permits)
    assert paid(june, "_evt0") == Decimal(yearly)


def test_a_day_of_ferie_is_a_sixth_of_the_week() -> None:
    """Point III: 1/6 of the weekly pay, x 1.2 on five days.

    48 hours: 48 x 13.213 = 634.22 a week, / 6 x 1.2 = 126.84 a day; a month of
    ferie, 20 / 12 of a day, 211.41.
    """
    result = run(
        9,
        week=(48, 48),
        ended=date(2026, 9, 30),
        ended_by=TerminationCause.RESIGNATION,
    )

    assert paid(result, "leave_ferie_2026-09-regular") == Decimal("211.41")


@pytest.mark.parametrize(
    ("month", "hired", "ended", "hours"),
    [
        pytest.param(6, date(2026, 6, 18), None, "3.76", id="hired-18-june"),
        pytest.param(9, _HIRED, date(2026, 9, 12), "3.47", id="ended-12-sept"),
    ],
)
def test_the_permits_of_a_month_in_part(
    month: int, hired: date, ended: date | None, hours: str
) -> None:
    """Art. 22 (p. 93): "in misura proporzionalmente ridotta per le frazioni".

    8.667 hours a month x 13 / 30 = 3.76; x 12 / 30 = 3.47.
    """
    result = run(month, hired=hired, ended=ended, ended_by=TerminationCause.RESIGNATION)
    accrued = {b.bucket: b.accrued for b in result.closing_state.accrual.leave.balances}

    assert round(accrued[LeaveBucket.ROL], 2) == Decimal(hours)
