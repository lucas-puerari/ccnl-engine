"""Vigilanza ASSIV, servizi fiduciari: the ferie of a leaver (2013).

CCNL 8 April 2013, ADAPT copy.  Art. 19 of the section (PDF p. 115): "22 giorni
lavorativi per l'orario di lavoro articolato su 5 giorni settimanali e di 26
[...] su 6".  Art. 87 of the general part (p. 61): a twelfth for each month of
service, "le frazioni di mese superiori a 15 giorni verranno considerate mese
intero".  Art. 10 (p. 111): the daily pay is over 22 or 26.

Level D, hired in 2025, 1262.86 in March 2026: one month of ferie settled at
1262.86 x 22 / 12 / 22 = 105.24 on five days, x 26 / 12 / 26 = 105.24 on six.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("vigilanza-privata-assiv-sf")


def _leaver(week: int, last_day: int) -> PeriodResult:
    period = EmploymentPeriod(
        date(2025, 1, 1),
        date(2026, 3, last_day),
        ended_by=TerminationCause.RESIGNATION,
    )
    return commercio_run(
        ccnl_id="vigilanza-privata-assiv-sf",
        level_code="D",
        employment_period=period,
        full_time_week_days=week,
    )


@pytest.mark.parametrize(
    ("week", "days"), [(5, 22), (6, 26)], ids=["five-days", "six-days"]
)
def test_the_ferie_of_the_week(week: int, days: int) -> None:
    """A month earns a twelfth of 22 or 26 days, paid over the same divisor."""
    result = _leaver(week, 31)
    leave = result.closing_state.accrual.leave
    assert leave is not None
    (ferie,) = leave.balances
    (paid,) = (d for d in result.decisions if d.reason_code == "residual_leave_paid")

    assert ferie.accrued_twelfths == days
    assert paid.inputs["ferie_divisor"] == days
    assert amounts(result, "leave_ferie") == [Decimal("105.24")]


@pytest.mark.parametrize(
    ("last_day", "paid"),
    [(16, ["105.24"]), (15, [])],
    ids=["sixteen-days", "fifteen-days"],
)
def test_the_month_of_the_exit(last_day: int, paid: list[str]) -> None:
    """March counts past 15 days of service only."""
    result = _leaver(6, last_day)

    assert amounts(result, "leave_ferie") == [Decimal(a) for a in paid]
