"""Terms that change inside a month, through the ordinary year API.

Commercio level 4 full time from 1 January 2026, 40 hours.  A change to 20
hours on 15 March pays March by stretches: the gross falls between the full-
and the part-time month, by the share of the payable days of each.  A
promotion on 10 March and part time from 20 March split March in three
stretches, ordered, that make one month together.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import CompetenceYearResult, PayrollEngine
from italian_payroll_engine.compensation.change.rules import blended_segments
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.employment.change.services import month_segments
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_FULL = WeeklyHours(Decimal(40))
_HALF = WeeklyHours(Decimal(20))


def _employment() -> object:
    return replace(commercio_l4(), weekly_hours=_FULL, full_time_weekly_hours=_FULL)


def _march(*changes: EmploymentChange) -> CompetenceYearResult:
    return _ENGINE.calculate_competence_year(
        year(_employment(), changes=changes)  # type: ignore[arg-type]
    )


def _gross(result: CompetenceYearResult, run_id: str) -> Decimal:
    return next(
        r.period_gross
        for r in result.period_results
        if r.run is not None and r.run.run_id == run_id
    )


def test_part_time_from_the_fifteenth_pays_march_by_stretches() -> None:
    """Between the full-time and the part-time March; April at part time."""
    full = _march()
    half = _march(EmploymentChange(date(2026, 3, 1), weekly_hours=_HALF))
    split = _march(EmploymentChange(date(2026, 3, 15), weekly_hours=_HALF))

    assert _gross(half, "2026-03-regular") < _gross(split, "2026-03-regular")
    assert _gross(split, "2026-03-regular") < _gross(full, "2026-03-regular")
    assert _gross(split, "2026-04-regular") == _gross(half, "2026-04-regular")
    june = "2026-06-fourteenth"
    # March accrues once, on its whole days, weighed by the hours of each
    # stretch: 14 full-time days of 31 from 15 March, 19 from 20 March.
    late = _march(EmploymentChange(date(2026, 3, 20), weekly_hours=_HALF))
    assert _gross(half, june) < _gross(split, june) < _gross(late, june)
    assert _gross(late, june) < _gross(full, june)


def test_two_changes_in_a_month_make_three_ordered_stretches() -> None:
    """Promotion on 10 March, part time from 20 March: 1-9, 10-19, 20-31."""
    plan = year(
        _employment(),  # type: ignore[arg-type]
        changes=(
            EmploymentChange(date(2026, 3, 10), level_code="3"),
            EmploymentChange(date(2026, 3, 20), weekly_hours=_HALF),
        ),
    )
    segments = month_segments(plan.timeline, PayrollRun.regular(2026, 3))

    assert [(s.starts_on.day, s.level_code, s.weekly_hours) for s in segments] == [
        (1, "4", _FULL),
        (10, "3", _FULL),
        (20, "3", _HALF),
    ]
    assert month_segments(plan.timeline, PayrollRun.regular(2026, 4)) == ()
    assert month_segments(plan.timeline, PayrollRun.thirteenth(2026, 12)) == ()
    result = _ENGINE.calculate_competence_year(plan)
    assert _gross(result, "2026-03-regular") > 0


def test_stretches_add_their_shares_once() -> None:
    """Each component is the sum of each stretch times its share."""
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
    other = MonthlyPayChain(base=Decimal(2000), seniority=Decimal(10), allowances=())
    blended = blended_segments(((chain, Decimal("0.25")), (other, Decimal("0.75"))))
    assert (blended.base, blended.seniority) == (Decimal("1750.00"), Decimal("7.50"))
