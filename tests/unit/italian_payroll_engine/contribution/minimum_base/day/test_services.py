"""The unpaid time of a run, read from its events and from the CCNL."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.contribution.minimum_base.day.models import (
    NO_ABSENCE,
    AbsentTime,
)
from italian_payroll_engine.contribution.minimum_base.day.services import (
    _fully_paid,
    _worked_week,
    run_absent_time,
)
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.events import AbsenceEvent, SickLeaveEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))
_COMMERCE = "commercio-confcommercio"
_METAL = "metalmeccanico-federmeccanica"
_LEVELS = {_COMMERCE: "4", _METAL: "C2", "sanita-privata-aiop-aris": "D"}


def _context(
    *events: WorkEvent,
    ccnl_id: str = _COMMERCE,
    days: int | None = 5,
    pattern: WorkPattern | None = None,
    weekly_hours: WeeklyHours | None = None,
) -> RunContext:
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl_id,
            level_code=_LEVELS[ccnl_id],
            employer=EmployerProfile(headcount=Headcount(10)),
            events=events,
            work_pattern=pattern,
            full_time_week_days=days,
            weekly_hours=weekly_hours,
        ),
        bundled_repository(),
        bundled_policies(),
    )


def _day(reason: str | None = None) -> AbsenceEvent:
    return AbsenceEvent(date(2026, 3, 10), _D(8), reason=reason, working_days=1)


def test_only_the_unpaid_absences_count() -> None:
    """A sick pay the caller states is no unpaid absence."""
    sick = SickLeaveEvent(date(2026, 3, 9), _D(20), sick_days=2)

    assert run_absent_time(_context(sick), _MARCH) == NO_ABSENCE
    assert run_absent_time(_context(sick, _day()), _MARCH) == AbsentTime(1, 1, _D(8))


def test_exact_days_do_not_convert_an_unpaid_week_to_six_days() -> None:
    """An exact five-day unpaid week removes five contributable days, not six."""
    event = AbsenceEvent(
        date(2026, 3, 9), _D(40), end_date=date(2026, 3, 13), working_days=5
    )
    ctx = _context(event)
    assert run_absent_time(ctx, _MARCH) == AbsentTime(6, 6, _D(40))
    assert run_absent_time(ctx, _MARCH, exact_days=True) == AbsentTime(5, 5, _D(40))


@pytest.mark.parametrize(
    ("reason", "rules", "expected"),
    [
        (
            "child_sickness",
            "bundled",
            AbsentTime(0, 1, None, MinimumBaseReason.ABSENCE_IN_MONTH),
        ),
        (None, "bundled", AbsentTime(1, 1, _D(8))),
        (None, "no-absence-rules", AbsentTime(1, 1, _D(8))),
        (None, "no-work-rules", AbsentTime(1, 1, _D(8))),
    ],
)
def test_only_a_reason_with_pay_shares_leaves_unpaid_hours_unknown(
    reason: str | None, rules: str, expected: AbsentTime
) -> None:
    """Federmeccanica pays part of child sickness; no applicable clause pays none."""
    ctx = _context(_day(reason), ccnl_id=_METAL)
    ccnl = ctx.contract.ccnl
    if rules == "no-work-rules":
        ccnl = ccnl.model_copy(update={"work_rules": None})
    elif rules == "no-absence-rules":
        assert ccnl.work_rules is not None
        work = ccnl.work_rules.model_copy(update={"absence_rules": None})
        ccnl = ccnl.model_copy(update={"work_rules": work})

    assert (
        run_absent_time(replace(ctx, contract=replace(ctx.contract, ccnl=ccnl)), _MARCH)
        == expected
    )


@pytest.mark.parametrize(
    ("pattern", "days", "weekly", "hours", "stated"),
    [
        (
            WorkPattern(weekday_hours=tuple(map(_D, (0, 8, 0, 0, 0, 4, 0)))),
            5,
            12,
            {1: 8, 5: 4},
            True,
        ),
        (None, 6, 36, {0: 6, 1: 6, 2: 6, 3: 6, 4: 6, 5: 6}, True),
        (
            WorkPattern(months=frozenset({3})),
            None,
            40,
            {0: 8, 1: 8, 2: 8, 3: 8, 4: 8},
            False,
        ),
    ],
)
def test_worked_week_uses_stated_hours_or_spreads_them_evenly(
    pattern: WorkPattern | None,
    days: int | None,
    weekly: int,
    hours: dict[int, int],
    *,
    stated: bool,
) -> None:
    """Keep the stated weekdays; otherwise divide weekly hours by six or five."""
    ctx = _context(pattern=pattern, days=days, weekly_hours=WeeklyHours(_D(weekly)))

    week = _worked_week(ctx, _MARCH[0])

    assert week.hours == {day: _D(value) for day, value in hours.items()}
    assert week.stated is stated


def test_absence_uses_daily_hours_in_force_at_the_start_of_the_span() -> None:
    """Before the divisor changes, eight hours fill a working day."""
    event = AbsenceEvent(date(2026, 3, 10), _D(8))
    ctx = _context(event)
    # 173 monthly hours round to 40 weekly (8/day); 195 give 45 (9/day).
    divisor = TimeSeries.model_validate({
        "periods": [
            {"valid_from": "2026-03-01", "valid_until": "2026-03-16", "value": "173"},
            {"valid_from": "2026-03-16", "valid_until": None, "value": "195"},
        ]
    })
    level = ctx.contract.level.model_copy(update={"hourly_divisor": divisor})
    ctx = replace(ctx, contract=replace(ctx.contract, level=level))

    assert run_absent_time(ctx, _MARCH) == AbsentTime(1, 1, _D(8))


def test_fully_paid_means_the_whole_contributable_wage() -> None:
    """Only a current share of one on the whole wage retains all INPS days."""
    agreement = "sanita-privata-aiop-aris"
    work = bundled_repository().load_ccnl(agreement).work_rules
    assert work is not None
    assert work.absence_rules is not None
    clause = next(r for r in work.absence_rules.reasons if r.reason == "study_exam")
    day = _day("study_exam")
    (share,) = clause.shares
    only_base = share.model_copy(update={"base": HourlyBaseMethod.MINIMO_TABELLARE})
    partial = share.model_copy(update={"share": _D("0.5")})
    assert _fully_paid(day, (clause,))
    assert not _fully_paid(day, ())
    assert not _fully_paid(day, (clause.model_copy(update={"shares": (only_base,)}),))
    assert not _fully_paid(day, (clause.model_copy(update={"shares": (partial,)}),))
    assert run_absent_time(_context(day, ccnl_id=agreement), _MARCH) == NO_ABSENCE
    assert run_absent_time(
        _context(day, _day(), ccnl_id=agreement), _MARCH
    ) == AbsentTime(1, 1, _D(8))
