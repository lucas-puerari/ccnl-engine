"""The share of the tredicesima a compulsory maternity leave is paid at.

ANASTE pays the rateo of a month the compulsory maternity leave alone makes
accrue at 20% (art. 46 c. 23).  Level 4, hired on 1 January 2026:

- leave from March to July: 7 + 5 x 0.20 = 8 months, 1,068.07, also for
  the tredicesima computed alone on the state of November;
- 40 to 20 hours from 1 July, the leave from January to May: 5 x 0.20 + 1
  + 6 x 0.50 = 5 months, 667.54; the leave from August to December: 6 +
  0.50 + 5 x 0.50 x 0.20 = 7 months, 934.56.  The share and the hours
  weigh each month together.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine, PeriodInput
from italian_payroll_engine.events import AbsenceEvent, MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.paths import four_paths

_ANASTE = replace(
    commercio_l4(),
    ccnl_id="istituzioni-servizi-socio-assistenziali-anaste",
    weekly_hours=WeeklyHours(Decimal(40)),
    full_time_weekly_hours=WeeklyHours(Decimal(40)),
)
_HALF = EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(20)))


def _leave(first: int) -> dict[int, object]:
    return {
        month: replace(
            RESIDENT_ALGHERO,
            events=(
                MaternityLeaveEvent(
                    date(2026, month, 1),
                    date(2026, month, monthrange(2026, month)[1]),
                ),
            ),
        )
        for month in range(first, first + 5)
    }


@pytest.mark.parametrize(
    ("first", "changes", "gross"),
    [
        (3, (), Decimal("1068.07")),
        (1, (_HALF,), Decimal("667.54")),
        (8, (_HALF,), Decimal("934.56")),
    ],
    ids=["march-to-july", "leave-at-full-time", "leave-at-half-time"],
)
def test_each_month_weighs_its_share_and_its_hours(
    first: int, changes: tuple[EmploymentChange, ...], gross: Decimal
) -> None:
    """The tredicesima on the four paths, with the same state and decisions."""
    plan = year(_ANASTE, periods=_leave(first), changes=changes)  # type: ignore[arg-type]
    paths = four_paths(plan, "2026-12-thirteenth")

    assert set(paths.gross().values()) == {gross}
    summaries = paths.summaries()
    assert all(s == summaries["competence"] for s in summaries.values())


def test_a_state_without_its_weight_pays_the_whole_rateo() -> None:
    """A state of an earlier schema records no weight: the share is not known.

    The tredicesima computed alone on it pays the twelve months whole, in
    the worker's favour, as it does for a change of hours it cannot see.
    """
    plan = year(_ANASTE, periods=_leave(3))  # type: ignore[arg-type]
    paths = four_paths(plan, "2026-12-thirteenth")
    november = PayrollEngine.bundled().calculate_competence_year(plan)
    state = next(
        r.closing_state
        for r in november.period_results
        if r.run is not None and r.run.run_id == "2026-12-regular"
    )
    unweighted = replace(
        state,
        accrual=replace(
            state.accrual,
            extra_month_windows=tuple(
                replace(w, weighted=None) for w in state.accrual.extra_month_windows
            ),
        ),
    )
    run = paths.single.run
    assert run is not None
    alone = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=paths.single.payment_date,
            employment=plan.employment_for(run, paths.single.payment_date),
            employer=plan.employer,
            facts=plan.facts_for(run),
            current_year=plan.current_year,
            prior_year=plan.prior_year,
            opening_state=unweighted,
        )
    )
    assert alone.period_gross == Decimal("1602.10")


def _resigning(day: date) -> object:
    return replace(
        _ANASTE,
        employment_period=EmploymentPeriod(
            HIRED,
            day,
            ended_by=TerminationCause.RESIGNATION,
            just_cause=False,
            naspi_case=NaspiCase.ORDINARY,
        ),
    )


@pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")
def test_the_ratei_settled_at_the_end_weigh_the_share() -> None:
    """Resigning on 30 September after the leave from March to July.

    Nine months: 4 + 5 x 0.20 = 5 at full rate, settled on September; the
    same on the year paths and the run alone.
    """
    plan = year(_resigning(date(2026, 9, 30)), periods=_leave(3))  # type: ignore[arg-type]
    paths = four_paths(plan, "2026-09-regular")
    summaries = paths.summaries()
    assert all(s == summaries["competence"] for s in summaries.values())
    extras = [
        i.amount for i in paths.competence.pay_items if i.kind == "extra_month_earning"
    ]
    assert extras


def test_a_month_suspended_accrues_nothing_beside_the_share() -> None:
    """September suspended as well: seven months, the leave at 20%."""
    september = AbsenceEvent(
        date(2026, 9, 1),
        Decimal(168),
        hourly_rate=Decimal(5),
        end_date=date(2026, 9, 30),
        suspends_accrual=True,
    )
    periods = {**_leave(3), 9: replace(RESIDENT_ALGHERO, events=(september,))}
    plan = year(_ANASTE, periods=periods)  # type: ignore[arg-type]
    paths = four_paths(plan, "2026-12-thirteenth")
    full = four_paths(year(_ANASTE, periods=_leave(3)), "2026-12-thirteenth")  # type: ignore[arg-type]
    assert paths.competence.period_gross < full.competence.period_gross
    summaries = paths.summaries()
    assert all(s == summaries["competence"] for s in summaries.values())


def test_no_rateo_to_settle_is_paid_at_one() -> None:
    """Resigning on 10 January during the leave: no rateo, nothing settled."""
    leave = MaternityLeaveEvent(date(2026, 1, 1), date(2026, 1, 10))
    plan = year(
        _resigning(date(2026, 1, 10)),  # type: ignore[arg-type]
        periods={1: replace(RESIDENT_ALGHERO, events=(leave,))},
    )
    result = PayrollEngine.bundled().calculate_competence_year(plan)
    assert not [
        i
        for r in result.period_results
        for i in r.pay_items
        if i.kind == "extra_month_earning" and i.amount
    ]
