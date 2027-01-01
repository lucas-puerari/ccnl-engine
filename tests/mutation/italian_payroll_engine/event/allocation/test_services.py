"""The events a run rejects before any handler posts them (July 2026).

The checks run in processing order, so the first event of that order that
fails names the error.  Every date below is outside July unless stated.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.context.models import EffectiveDateContext
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.allocation import services
from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkInjuryEvent,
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
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.event.total.handlers import _EventAccumulator
    from italian_payroll_engine.sickness.day.models import SickPayRules

_JULY = EffectiveDateContext.from_period(2026, 7, date(2026, 7, 31))
_FIRST, _LAST = date(2026, 7, 1), date(2026, 7, 31)


def _ctx(*, shared: bool = False, counts: bool = False) -> _EventHandlerCtx:
    """Return a run context whose injury pool and visit rule are as stated.

    Only the fields the checks read are set; the handlers are never reached.

    Returns:
        The context with the injury pool and the visit rule given.
    """
    insured = SimpleNamespace(
        rules=SimpleNamespace(injury=SimpleNamespace(shared_comporto=shared))
    )
    cumulation = SimpleNamespace(
        medical_visit_hours_per_day=Decimal(6) if counts else None
    )
    rules = SimpleNamespace(ccnl=SimpleNamespace(cumulation=cumulation))
    sickness = SicknessTerms(
        employed=(_FIRST, _LAST), rules=cast("SickPayRules", rules)
    )
    return cast("_EventHandlerCtx", SimpleNamespace(insured=insured, sickness=sickness))


def _run(events: tuple[WorkEvent, ...], ctx: _EventHandlerCtx) -> None:
    """Run the checks of ``events`` in July; no handler is reached on a raise."""
    services._run_handlers(
        events,
        ctx,
        ("test", _JULY),
        cast("_EventAccumulator", None),
    )


def _parental(first: date, last: date) -> ParentalLeaveEvent:
    """Return a parental leave with no earlier leave taken.

    Returns:
        The leave from ``first`` to ``last``.
    """
    return ParentalLeaveEvent(
        first, last, date(2020, 1, 1), ParentalLeaveTaken(0, 0, 0)
    )


@pytest.mark.parametrize(
    ("shared", "index", "rejected"),
    [(True, 1, "WorkInjuryEvent"), (False, 0, "SicknessEpisode")],
)
def test_a_shared_pool_processes_the_injury_by_its_date_before_sickness(
    shared: bool, index: int, rejected: str
) -> None:
    """Injury 1 to 3 June and sickness 10 to 12 June, both before July.

    With a shared injury pool both are rank 0, so the earlier injury is
    checked first.  Without the pool the sickness is processed first.
    """
    sick = SicknessEpisode("sick", date(2026, 6, 10), date(2026, 6, 12))
    injury = WorkInjuryEvent(date(2026, 6, 1), date(2026, 6, 3))
    with pytest.raises(InvalidInputError, match=rf"event {index} \({rejected}\)"):
        _run((sick, injury), _ctx(shared=shared))


@pytest.mark.parametrize(
    ("counts", "index", "rejected"),
    [(True, 1, "MedicalVisitEvent"), (False, 0, "SicknessEpisode")],
)
def test_a_visit_counted_as_sickness_is_processed_by_its_date(
    counts: bool, index: int, rejected: str
) -> None:
    """A visit of 1 June, three hours, and sickness of 10 to 12 June.

    A counted visit (rank 0) sorts by date before the sickness, so it is
    checked first.  An uncounted visit keeps its place after the sickness.
    """
    sick = SicknessEpisode("sick", date(2026, 6, 10), date(2026, 6, 12))
    visit = MedicalVisitEvent(date(2026, 6, 1), hours=Decimal(3))
    with pytest.raises(InvalidInputError, match=rf"event {index} \({rejected}\)"):
        _run((sick, visit), _ctx(counts=counts))


def test_a_counted_visit_may_not_fall_on_a_day_of_sickness() -> None:
    """A three-hour visit and a sickness both on 10 July are an overlap.

    Under the converted model the visit counts as sickness, so it is rejected
    on the sick day.
    """
    sick = SicknessEpisode("sick", date(2026, 7, 10), date(2026, 7, 10))
    visit = MedicalVisitEvent(date(2026, 7, 10), hours=Decimal(3))
    with pytest.raises(InvalidInputError, match="overlaps another absence"):
        _run((sick, visit), _ctx(counts=True))


def test_a_leave_without_pay_may_not_share_a_day_with_sickness() -> None:
    """Sickness 10 to 11 July and a parental leave 11 to 12 July hold 11 July.

    A leave without employer pay and another suspension cannot hold one day.
    """
    sick = SicknessEpisode("sick", date(2026, 7, 10), date(2026, 7, 11))
    leave = _parental(date(2026, 7, 11), date(2026, 7, 12))
    with pytest.raises(InvalidInputError, match="both hold 2026-07-11"):
        _run((sick, leave), _ctx())


@pytest.mark.parametrize("hours", [Decimal(241), Decimal("240.01")])
def test_an_absence_over_240_hours_in_a_period_is_rejected(hours: Decimal) -> None:
    """An absence states more than 0 and at most 240 hours per period."""
    event = AbsenceEvent(date(2026, 7, 10), hours)
    with pytest.raises(InvalidInputError, match=r"<= 240 per period"):
        services._check_event_date(event, _JULY, 0)


def test_an_absence_of_240_hours_in_a_period_is_accepted() -> None:
    """240 hours is the limit itself, so it passes the check."""
    services._check_event_date(AbsenceEvent(date(2026, 7, 10), Decimal(240)), _JULY, 0)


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


def test_the_inps_days_of_a_month_of_one_pay_round_by_segment() -> None:
    """Sick 5 to Sunday 15 November, level I of the ANINSEI schools.

    INPS pays (1800.80 + 1800.80 / 12) / 30 = 65.028889 a day, half of it
    from the fourth day: 32.514444.  The employer share changes on the
    eleventh day, the Sunday: 7 days are 227.60 and the last is 32.51, 260.11
    together.  Only the parts of a month that changes carry their cents.
    """
    sick = SicknessEpisode(
        "e", date(2026, 11, 5), date(2026, 11, 15), inps_base=_BEFORE
    )

    result = _november("scuole-private-laiche-aninsei", "I", sick)

    assert _amounts_of(result, "_inps") == {"0_inps": Decimal("260.11")}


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
