"""A tax year counts the ratei of the year before as a competence year does.

Commercio level 4 hired on 1 January 2026: the quattordicesima of June 2027
accrues from July 2026 to June 2027.  The 2026 year closes on a state that
records the hours and the absences of its months; opening 2027 on it, the
competence year and the tax year pay the same quattordicesima, also when
the plan is resumed after May and when December 2026 is paid in January.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearResult,
    PayrollEngine,
    PeriodResult,
    TaxYearPlan,
    TaxYearResult,
)
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.inputs import CurrentYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.paths import reloaded

if TYPE_CHECKING:
    from italian_payroll_engine.employment.inputs import Employment

_ENGINE = PayrollEngine.bundled()
_FULL = WeeklyHours(Decimal(40))
_AUGUST = AbsenceEvent(
    date(2026, 8, 1),
    Decimal(168),
    hourly_rate=Decimal(10),
    end_date=date(2026, 8, 31),
    suspends_accrual=True,
)


def _worker(hours: int) -> Employment:
    return replace(
        commercio_l4(),
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=_FULL,
    )


def _fourteenth(result: CompetenceYearResult | TaxYearResult) -> PeriodResult:
    return next(
        r
        for r in result.period_results
        if r.run is not None
        and r.run.run_kind is RunKind.FOURTEENTH
        and r.run.year == 2027
    )


def _both(
    first: int, second: int, *, absent: bool = False
) -> tuple[CompetenceYearResult, TaxYearResult]:
    """Return 2027 as a competence year and as a tax year, opened on 2026.

    Returns:
        The two results.
    """
    periods = {8: replace(RESIDENT_ALGHERO, events=(_AUGUST,))} if absent else None
    state = reloaded(
        _ENGINE.calculate_competence_year(
            year(_worker(first), periods=periods)
        ).next_opening_state
    )
    plan = replace(
        year(_worker(second)),
        year=2027,
        current_year=CurrentYearTaxFacts.employment_only(2027, HIRED),
    )
    return (
        _ENGINE.calculate_competence_year(replace(plan, opening_state=state)),
        _ENGINE.calculate_tax_year(TaxYearPlan(2027, (plan,), opening_state=state)),
    )


@pytest.mark.parametrize(
    ("first", "second", "gross"),
    [(40, 20, Decimal("1394.08")), (20, 40, Decimal("1394.07"))],
)
def test_the_hours_of_the_year_before_weigh_on_both_plans(
    first: int, second: int, gross: Decimal
) -> None:
    """Six ratei at the hours of 2026 and six at those of 2027, on both."""
    competence, tax = _both(first, second)
    assert _fourteenth(competence).period_gross == gross
    assert _fourteenth(tax).period_gross == gross


def test_an_absence_of_the_year_before_suspends_a_rateo_on_both_plans() -> None:
    """August 2026 suspended: eleven ratei, on both plans."""
    competence, tax = _both(40, 40, absent=True)
    full, _ = _both(40, 40)
    eleven = (_fourteenth(full).period_gross * 11 / 12).quantize(Decimal("0.01"))
    assert _fourteenth(competence).period_gross == pytest.approx(
        eleven, abs=Decimal("0.02")
    )
    assert _fourteenth(tax).period_gross == _fourteenth(competence).period_gross


def test_a_tax_year_resumed_after_may_pays_the_same() -> None:
    """The tax year resumed from its own state of May pays the same runs."""
    _, tax = _both(40, 20)
    may = next(
        r
        for r in tax.period_results
        if r.run is not None and r.run.run_kind is RunKind.REGULAR and r.run.month == 5
    )
    plan = replace(
        year(_worker(20)),
        year=2027,
        current_year=CurrentYearTaxFacts.employment_only(2027, HIRED),
    )
    resumed = _ENGINE.calculate_tax_year(
        TaxYearPlan(2027, (plan,), opening_state=may.closing_state)
    )
    assert _fourteenth(resumed).period_gross == _fourteenth(tax).period_gross
    assert resumed.closing_state == tax.closing_state


def test_a_december_paid_in_january_counts_once() -> None:
    """December 2026 paid on 13 January 2027 inside the tax year 2027.

    Its rateo of the quattordicesima counts once, at the hours of 2026:
    the tax year pays what the competence year 2027 opened after it pays.
    """
    late = {"2026-12-regular": date(2027, 1, 13)}
    first = year(_worker(40), payment_dates=late)
    competence_2026 = _ENGINE.calculate_competence_year(first)
    plan = replace(
        year(_worker(20)),
        year=2027,
        current_year=CurrentYearTaxFacts.employment_only(2027, HIRED),
    )
    competence = _ENGINE.calculate_competence_year(
        replace(plan, opening_state=competence_2026.next_opening_state)
    )
    tax_2026 = _ENGINE.calculate_tax_year(TaxYearPlan(2026, (first,)))
    tax = _ENGINE.calculate_tax_year(
        TaxYearPlan(
            2027,
            (first, plan),
            opening_state=_ENGINE.close_tax_year(tax_2026.closing_state),
        )
    )
    assert _fourteenth(tax).period_gross == _fourteenth(competence).period_gross


def _signature(result: PeriodResult) -> tuple[object, ...]:
    return (
        result.period_gross,
        sorted(
            (d.capability, d.reason_code, d.status.value, str(dict(d.inputs)))
            for d in result.decisions
        ),
        sorted((b.code.value, b.feature, b.detail) for b in result.blockers),
    )


@pytest.mark.parametrize(
    ("suspends", "gross"),
    [
        (True, Decimal("1703.86")),
        (False, Decimal("1858.75")),
        (None, Decimal("1858.75")),
    ],
)
def test_an_absence_of_a_december_paid_in_january_counts_on_every_path(
    suspends: bool | None, gross: Decimal
) -> None:
    """December 2026 absent and paid on 13 January 2027.

    The tax year 2027 runs it before the competence year 2027 its state
    was prepared on: the absence it records counts as it does resuming
    after it, and as in the competence year opened on 2026.  Eleven ratei
    when it suspends, twelve when not, the missing fact when unstated.
    """
    absence = AbsenceEvent(
        date(2026, 12, 1),
        Decimal(140),
        hourly_rate=Decimal(10),
        end_date=date(2026, 12, 31),
        suspends_accrual=suspends,
    )
    first = year(
        _worker(40),
        periods={12: replace(RESIDENT_ALGHERO, events=(absence,))},
        payment_dates={"2026-12-regular": date(2027, 1, 13)},
    )
    plan = replace(
        year(_worker(40)),
        year=2027,
        current_year=CurrentYearTaxFacts.employment_only(2027, HIRED),
    )
    tax_2026 = _ENGINE.calculate_tax_year(TaxYearPlan(2026, (first,)))
    tax = _ENGINE.calculate_tax_year(
        TaxYearPlan(
            2027,
            (first, plan),
            opening_state=_ENGINE.close_tax_year(tax_2026.closing_state),
        )
    )
    december = next(
        r
        for r in tax.period_results
        if r.run is not None and (r.run.year, r.run.month) == (2026, 12)
    )
    resumed = _ENGINE.calculate_tax_year(
        TaxYearPlan(2027, (plan,), opening_state=reloaded(december.closing_state))
    )
    competence = _ENGINE.calculate_competence_year(
        replace(
            plan,
            opening_state=reloaded(
                _ENGINE.calculate_competence_year(first).next_opening_state
            ),
        )
    )

    signature = _signature(_fourteenth(tax))
    assert signature[0] == gross
    assert _signature(_fourteenth(resumed)) == signature
    assert _signature(_fourteenth(competence)) == signature
