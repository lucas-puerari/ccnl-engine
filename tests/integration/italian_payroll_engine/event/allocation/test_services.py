"""The events a run rejects before any handler posts them (July 2026).

The checks run in processing order, so the first event of that order that
fails names the error.  Every date below is outside July unless stated.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    AbsenceEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent


#: Pay of the month before a sickness, without other recurring payments.
_BEFORE = InpsSicknessBase(
    theoretical_pay=Decimal("1800.80"), recurring_annual=Decimal(0)
)


def _november(
    ccnl_id: str,
    level: str,
    *events: WorkEvent,
    segments: tuple[MonthSegment, ...] = (),
) -> PeriodResult:
    """Return November 2026 of an employee hired in 2020, on Sunday rest.

    Returns:
        The regular run, at the hours of the last of ``segments``, else 40.
    """
    full = WeeklyHours(Decimal(40))
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 11),
            payment_date=date(2026, 11, 30),
            run=PayrollRun(RunKind.REGULAR, 11, 2026),
            ccnl_id=ccnl_id,
            level_code=level,
            opening_state=PeriodState.zero(),
            events=events,
            roles=frozenset(),
            category=WorkerCategory.IMPIEGATO,
            seniority=SeniorityFact.since(
                date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            weekly_hours=segments[-1].weekly_hours if segments else full,
            full_time_weekly_hours=full,
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _amounts_of(result: PeriodResult, suffix: str) -> dict[str, Decimal]:
    """Return the event items whose id ends with ``suffix``.

    Returns:
        Each amount by its id without the run.
    """
    return {
        i.item_id.partition("_evt")[2]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id and i.item_id.endswith(suffix)
    }


def test_the_inps_days_of_two_sides_of_a_change_round_together() -> None:
    """Sick 9 to 15 November, half time from Sunday the 15th.

    INPS pays (1800.80 + 1800.80 x 2 / 12) / 30 = 70.031111 a day, half of it
    from the fourth day: 35.015556.  Four days are 140.06.  The Sunday has no
    unit of pay, so the three days before it, 105.05, take it at their
    cumulative value: 105.05 and 35.01, not 35.02.
    """
    full, half = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
    segments = (
        MonthSegment(date(2026, 11, 1), "4", full),
        MonthSegment(date(2026, 11, 15), "4", half),
    )
    sick = SicknessEpisode(
        "e", date(2026, 11, 9), date(2026, 11, 15), inps_base=_BEFORE
    )

    result = _november("commercio-confcommercio", "4", sick, segments=segments)

    assert _amounts_of(result, "_inps") == {
        "0_inps": Decimal("105.05"),
        "0_from_15_inps": Decimal("35.01"),
    }


def test_a_covered_month_asks_no_daily_quota_of_its_absence() -> None:
    """Sick 1 to 15 November, hours away without pay for the rest of it.

    AFAM operator, 1523.83 and 115.90 of allowance, 1639.73 a month.  The
    sickness takes 15 of 30 days, 819.87, and the absence all that is left,
    819.86.  The CCNL has no verified hourly base, and the covered month
    needs none.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 11),
            payment_date=date(2026, 11, 30),
            run=PayrollRun(RunKind.REGULAR, 11, 2026),
            ccnl_id="afam-aran",
            level_code="OPERATORE",
            opening_state=PeriodState.zero(),
            events=(
                SicknessEpisode("e", date(2026, 11, 1), date(2026, 11, 15)),
                AbsenceEvent(
                    date(2026, 11, 16),
                    Decimal(88),
                    end_date=date(2026, 11, 30),
                    no_pay_due=True,
                ),
            ),
            roles=frozenset(),
            category=WorkerCategory.IMPIEGATO,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    deducted = {
        i.item_id.partition("_evt")[2]: i.amount
        for i in result.pay_items
        if i.kind == "absence_deduction"
    }

    assert deducted == {"0_abs": Decimal("819.87"), "1": Decimal("819.86")}
