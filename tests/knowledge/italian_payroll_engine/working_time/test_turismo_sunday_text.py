"""Turismo art. 126 c. 1 (2010 scan, pp. 121-122) on the base of art. 152 (2024).

"ai lavoratori che [...] godano del riposo settimanale in giornata diversa
dalla domenica, verrà corrisposta una indennità in cifra fissa pari al dieci
per cento della quota oraria della paga base e della contingenza per
ciascuna ora di lavoro ordinario effettivamente prestato di domenica."  The
agreement of 5 July 2024 (p. 42) makes the paga base "conglobata": the
contingenza is in the minimo.  Level 4, March 2026: 1,660.69 / 172 = 9.6552
an hour; 8 Sunday hours x 10% = 7.72.  May 2026: 1,695.69 / 172 x 10% x 8
= 7.89.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import HolidayWorkKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(month: int, sunday: date) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="turismo-federalberghi",
            level_code="4",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(
                HolidayWorkEvent(sunday, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("month", "sunday", "amount"),
    [(3, date(2026, 3, 1), "7.72"), (5, date(2026, 5, 3), "7.89")],
    ids=["march", "may"],
)
def test_ordinary_sunday_work_pays_ten_percent_per_hour(
    month: int, sunday: date, amount: str
) -> None:
    """10% of the hourly paga base conglobata for each Sunday hour."""
    result = _run(month, sunday)
    (item,) = (i for i in result.pay_items if i.item_id.endswith("_evt0"))

    assert item.amount == Decimal(amount)
