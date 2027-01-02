"""The unpaid time of a run, read from its events and from the CCNL."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.contribution.minimum_base.day.models import (
    NO_ABSENCE,
    AbsentTime,
)
from italian_payroll_engine.contribution.minimum_base.day.services import (
    _fully_paid,
    run_absent_time,
)
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.events import AbsenceEvent, SickLeaveEvent
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))


def _absent(ccnl_id: str, *events: WorkEvent, exact_days: bool = False) -> AbsentTime:
    ccnl = bundled_repository().load_ccnl(ccnl_id)
    request = SimpleNamespace(
        events=events,
        period_id=PeriodId(year=2026, month=3),
        work_pattern=None,
        full_time_week_days=5,
        full_time_weekly_hours=None,
        weekly_hours=None,
    )
    contract = SimpleNamespace(ccnl=ccnl, level=ccnl.levels[0])
    ctx = cast("RunContext", SimpleNamespace(request=request, contract=contract))
    return run_absent_time(ctx, _MARCH, exact_days=exact_days)


def _day(reason: str | None = None) -> AbsenceEvent:
    return AbsenceEvent(date(2026, 3, 10), _D(8), reason=reason, working_days=1)


def test_only_the_unpaid_absences_count() -> None:
    """A sick pay the caller states is no unpaid absence."""
    sick = SickLeaveEvent(date(2026, 3, 9), _D(20), sick_days=2)

    assert _absent("commercio-confcommercio", sick) == NO_ABSENCE
    assert _absent("commercio-confcommercio", sick, _day()) == AbsentTime(1, 1, _D(8))


def test_exact_days_do_not_convert_an_unpaid_week_to_six_days() -> None:
    """An exact five-day unpaid week removes five contributable days, not six."""
    event = AbsenceEvent(
        date(2026, 3, 9), _D(40), end_date=date(2026, 3, 13), working_days=5
    )
    assert _absent("commercio-confcommercio", event) == AbsentTime(6, 6, _D(40))
    assert _absent("commercio-confcommercio", event, exact_days=True) == AbsentTime(
        5, 5, _D(40)
    )


def test_an_absence_paid_in_part_says_no_hours() -> None:
    """Federmeccanica pays a part of the sickness of a child, for a time."""
    absent = _absent("metalmeccanico-federmeccanica", _day("child_sickness"))

    assert absent == AbsentTime(0, 1, None, MinimumBaseReason.ABSENCE_IN_MONTH)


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
    assert _absent(agreement, day) == NO_ABSENCE
    assert _absent(agreement, day, _day()) == AbsentTime(1, 1, _D(8))


def test_another_absence_of_the_same_ccnl_counts() -> None:
    """Without the reason the day is one without any pay."""
    assert _absent("metalmeccanico-federmeccanica", _day()) == AbsentTime(1, 1, _D(8))
