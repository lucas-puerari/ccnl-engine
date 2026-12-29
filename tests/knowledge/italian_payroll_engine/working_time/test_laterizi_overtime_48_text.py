"""Laterizi CCNL 12 February 2020, arts. 67 (operai) and 87 (impiegati), pp. 70-78.

Overtime starts beyond 40 weekly hours and pays 27% "fino a 48 ore
settimanali", 30% "oltre le 48 ore settimanali"; the holiday overtime pays
47% and 50% for the operai, 52% and 55% for the impiegati ("la maggiore
assorbe la minore"). The renewals of 2022 and 2025 leave both unchanged.

Four overtime hours on 12 March 2026, hourly base of the minimum and the
contingenza (operaio C 11.504, impiegato B 12.474):

- after 40 hours in the week: all at the lower rate;
- after 46: two hours at each rate;
- after 48: all at the higher rate;
- without the hours of the week: the lower rate, with a notice.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("laterizi-industria-f021")

_OPERAIO = (WorkerCategory.OPERAIO, "C")
_IMPIEGATO = (WorkerCategory.IMPIEGATO, "B")


def _run(
    worker: tuple[WorkerCategory, str], kind: OvertimeKind, before: Decimal | None
) -> PeriodResult:
    category, level = worker
    event = OvertimeEvent(
        date(2026, 3, 12), Decimal(4), kind=kind, weekly_hours_before=before
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="laterizi-industria-f021",
            level_code=level,
            category=category,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2020, 1, 1), None),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.parametrize(
    ("worker", "kind", "before", "paid"),
    [
        (_OPERAIO, OvertimeKind.WEEKDAY, Decimal(40), "58.44"),
        (_OPERAIO, OvertimeKind.WEEKDAY, Decimal(46), "59.13"),
        (_OPERAIO, OvertimeKind.WEEKDAY, Decimal(48), "59.82"),
        (_OPERAIO, OvertimeKind.HOLIDAY, Decimal(40), "67.65"),
        (_OPERAIO, OvertimeKind.HOLIDAY, Decimal(48), "69.03"),
        (_IMPIEGATO, OvertimeKind.WEEKDAY, Decimal(40), "63.37"),
        (_IMPIEGATO, OvertimeKind.WEEKDAY, Decimal(48), "64.86"),
        (_IMPIEGATO, OvertimeKind.HOLIDAY, Decimal(40), "75.84"),
        (_IMPIEGATO, OvertimeKind.HOLIDAY, Decimal(48), "77.34"),
    ],
    ids=[
        "operaio-27",
        "operaio-straddling-48",
        "operaio-30",
        "operaio-holiday-47",
        "operaio-holiday-50",
        "impiegato-27",
        "impiegato-30",
        "impiegato-holiday-52",
        "impiegato-holiday-55",
    ],
)
def test_overtime_pays_more_beyond_48_weekly_hours(
    worker: tuple[WorkerCategory, str],
    kind: OvertimeKind,
    before: Decimal,
    paid: str,
) -> None:
    """The rate of the hours up to and beyond 48 in the week."""
    assert _paid(_run(worker, kind, before)) == [Decimal(paid)]


def test_without_the_hours_of_the_week_the_lower_rate_with_a_notice() -> None:
    """The 27% without the hours worked before, and the tier left open."""
    result = _run(_OPERAIO, OvertimeKind.WEEKDAY, None)
    assert _paid(result) == [Decimal("58.44")]
    assert "overtime_tier_not_applied" in {i.code for i in result.issues}
