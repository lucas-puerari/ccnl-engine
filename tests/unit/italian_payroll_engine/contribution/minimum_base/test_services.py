"""Minimum INPS base of a run by qualifica, through the period calculation.

INPS circ. 6/2026 allegato 1, Tabella A: the daily minimum of a qualifica
other than the 58.13 of D.L. 463/1983 art. 7 c. 1 (Agricoltura: impiegato
67.84, dirigente 128.65, operaio 51.70, kept by art. 7 c. 5 from the
adjustment to 58.13).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.contribution.minimum_base.services import (
    _position,
    _scheduled_days,
    run_minimum_base,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import (
    WorkPattern,
)
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.events import AbsenceEvent, MaternityLeaveEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
)
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("pattern", "expected"),
    [
        (None, None),
        (WorkPattern(months=frozenset({3})), None),
        (WorkPattern(weekday_hours=tuple(map(Decimal, (0, 0, 0, 0, 1, 8, 0)))), 2),
    ],
)
def test_scheduled_days(pattern: WorkPattern | None, expected: int | None) -> None:
    """An explicit calendar can include Saturdays but exclude Sundays."""
    request = SimpleNamespace(work_pattern=pattern)
    ctx = cast("RunContext", SimpleNamespace(request=request))
    assert _scheduled_days(ctx, (date(2026, 3, 27), date(2026, 3, 29))) == expected


@pytest.mark.parametrize(
    ("partial", "use_schedule", "scheduled", "absent"),
    [(True, True, 20, 5), (True, False, None, 6), (False, True, None, 6)],
)
def test_only_partial_months_using_the_pattern_count_exact_absences(
    *, partial: bool, use_schedule: bool, scheduled: int | None, absent: int
) -> None:
    """From March 4 there are 20 weekdays; one unpaid week is 5, not 6."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2026, 3, 4)) if partial else None,
            work_pattern=WorkPattern(
                weekday_hours=tuple(map(Decimal, (8, 8, 8, 8, 8, 0, 0)))
            ),
            events=(
                AbsenceEvent(
                    date(2026, 3, 9),
                    Decimal(40),
                    end_date=date(2026, 3, 13),
                    working_days=5,
                ),
            ),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    position = _position(ctx, run_events(ctx).totals, use_schedule=use_schedule)
    assert (position.scheduled_days, position.absent.days) == (scheduled, absent)
    assert position.span == ((date(2026, 3, 4), date(2026, 3, 31)) if partial else None)


_MARCH = PeriodCalculationRequest(
    period_id=PeriodId(year=2026, month=3),
    payment_date=date(2026, 3, 31),
    ccnl_id="commercio-confcommercio",
    level_code="4",
    employer=EmployerProfile(headcount=Headcount(10)),
)
_ZERO = Decimal(0)
_NO_EVENTS = _EventTotals(_ZERO, _ZERO, _ZERO, _ZERO, _ZERO, _ZERO, _ZERO)


def _context(request: PeriodCalculationRequest) -> RunContext:
    """Build the context without calculating a payslip.

    Returns:
        The normalized context for the request.
    """
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(
    ("kind", "adds_to_month", "extra_month"),
    [
        (RunKind.REGULAR, False, False),
        (RunKind.ADJUSTMENT, True, False),
        (RunKind.THIRTEENTH, True, True),
    ],
)
def test_adjustment_and_thirteenth_add_to_the_regular_month(
    kind: RunKind, *, adds_to_month: bool, extra_month: bool
) -> None:
    """An adjustment and a thirteenth add pay rather than posting monthly pay."""
    ctx = _context(replace(_MARCH, run=PayrollRun(kind, 3, 2026)))

    position = _position(ctx, _NO_EVENTS, use_schedule=False)

    assert position.adds_to_month is adds_to_month
    assert position.extra_month is extra_month
    assert position.month_pay == ctx.regular_gross


@pytest.mark.parametrize(
    ("worked_hours", "counted_hours", "span"),
    [
        (None, Decimal(176), (date(2026, 3, 1), date(2026, 3, 31))),
        (ContributableHours(Decimal(8), (Decimal(8),)), None, None),
    ],
    ids=["calendar", "declared"],
)
def test_only_calendar_counted_hours_supply_a_full_month_span(
    worked_hours: ContributableHours | None,
    counted_hours: Decimal | None,
    span: tuple[date, date] | None,
) -> None:
    """March has 22 weekdays at eight hours, unlike the declared eight hours."""
    ctx = _context(
        replace(
            _MARCH,
            ccnl_id="portieri-fabbricati-confedilizia",
            level_code="B1",
            work_pattern=WorkPattern(tuple(map(Decimal, (8, 8, 8, 8, 8, 0, 0)))),
            ordinary_hours_worked=worked_hours,
        )
    )

    position = _position(ctx, _NO_EVENTS, use_schedule=False)

    assert position.counted_hours == counted_hours
    assert position.span == span
    assert position.hourly is (counted_hours is None)


@pytest.mark.parametrize("presence_days", [None, 2])
def test_home_piecework_uses_the_minimum_for_days_of_presence(
    presence_days: int | None,
) -> None:
    """Home work uses paid days, not the hours behind the EUR 50 tariff pay.

    The 58.13 a day is the general minimum of INPS circ. 6/2026, which its
    par. 3.3 applies to home work.
    """
    ctx = _context(
        replace(
            _MARCH,
            ccnl_id="comunicazione-artigianato-confartigianato",
            category=WorkerCategory.OPERAIO,
            roles=frozenset({"lavorante_a_domicilio"}),
            home_work=HomeWorkFacts(Decimal(50)),
            presence_days=presence_days,
        )
    )

    minimum = run_minimum_base(ctx, _NO_EVENTS)

    assert minimum is not None
    if presence_days is None:
        assert minimum.reason is MinimumBaseReason.PRESENCE_DAYS_UNKNOWN
    else:
        assert minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM
        assert minimum.minimum == Decimal("58.13") * 2


@pytest.mark.parametrize(
    ("start", "covers", "indemnified", "unread"),
    [
        (date(2026, 3, 1), (DayCover.INSURER,), True, None),
        (date(2026, 3, 2), (DayCover.INSURER,), False, None),
        (date(2026, 3, 2), (), False, MinimumBaseReason.ABSENCE_IN_MONTH),
    ],
)
def test_position_distinguishes_full_partial_and_unread_leave_cover(
    start: date,
    covers: tuple[DayCover, ...],
    *,
    indemnified: bool,
    unread: MinimumBaseReason | None,
) -> None:
    """A benefit on some days is not the same as figurative cover on every day."""
    ctx = _context(
        replace(_MARCH, events=(MaternityLeaveEvent(start, date(2026, 3, 31)),))
    )

    position = _position(ctx, replace(_NO_EVENTS, covers=covers), use_schedule=False)

    assert position.suspended is True
    assert position.benefit is bool(covers)
    assert position.indemnified is indemnified
    assert position.unread is unread


@pytest.mark.parametrize(
    ("contract", "pattern", "reason"),
    [
        (Apprentice(6, track="livelli_2_5"), None, MinimumBaseReason.APPRENTICE),
        (
            Permanent(),
            WorkPattern(months=frozenset({4})),
            MinimumBaseReason.MONTH_NOT_WORKED,
        ),
    ],
    ids=["apprentice", "vertical-part-time-outside-working-months"],
)
def test_excluded_month_has_no_minimum(
    contract: Apprentice | Permanent,
    pattern: WorkPattern | None,
    reason: MinimumBaseReason,
) -> None:
    """Apprentices and idle vertical part-timers are not subject to the floor."""
    ctx = _context(replace(_MARCH, contract_type=contract, work_pattern=pattern))

    minimum = run_minimum_base(ctx, _NO_EVENTS)

    assert minimum is not None
    assert minimum.reason is reason
    assert minimum.minimum is None


def test_only_ordinary_event_pay_counts_toward_the_monthly_minimum() -> None:
    """EUR 90 joins the actual base, but EUR 60 of it is paid beside the month."""
    ctx = _context(
        replace(
            _MARCH,
            employment_period=EmploymentPeriod(
                date(2026, 3, 1), date(2026, 3, 20), ended_by=TerminationCause.DISMISSAL
            ),
            run=PayrollRun(RunKind.TERMINATION, 3, 2026),
        )
    )
    actual = ctx.monthly_gross + Decimal(90)
    compared = ctx.monthly_gross + Decimal(30)

    minimum = run_minimum_base(
        ctx, replace(_NO_EVENTS, inps_base=Decimal(90), end_inps_base=Decimal(60))
    )

    assert minimum is not None
    assert minimum.actual == actual
    assert minimum.compared == compared
    assert minimum.end_pay == Decimal(60)


@pytest.mark.parametrize(
    ("ccnl", "level", "day_hours", "days", "daily"),
    [
        ("funzioni-centrali-aran", "FUNZIONARI", Decimal("7.2"), 3, Decimal("58.20")),
        ("commercio-confcommercio", "4", Decimal(8), 4, Decimal("58.13")),
    ],
)
def test_partial_month_uses_schedule_only_without_a_sourced_monthly_count(
    ccnl: str, level: str, day_hours: Decimal, days: int, daily: Decimal
) -> None:
    """March 27-31 has three scheduled weekdays but four non-Sundays.

    INPS circ. 6/2026, annex 1, Table A sets EUR 58.20 per day for public
    impiegati; the private worker takes the general floor of EUR 58.13.
    """
    ctx = _context(
        replace(
            _MARCH,
            ccnl_id=ccnl,
            level_code=level,
            employment_period=EmploymentPeriod(date(2026, 3, 27)),
            work_pattern=WorkPattern((day_hours,) * 5 + (_ZERO, _ZERO)),
        )
    )
    expected_bound = daily * days

    minimum = run_minimum_base(ctx, _NO_EVENTS)

    assert minimum is not None
    assert minimum.bound == expected_bound
