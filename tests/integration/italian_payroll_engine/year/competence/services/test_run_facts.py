"""Facts of a run the year does not compute are rejected, in both annual APIs.

A year collects the absences of every entry of ``periods`` to count the
extra-month ratei, while each payslip reads only the facts of its own run.
Facts keyed to a run outside the calendar of the year (an adjustment the
year does not run, an extra month the CCNL does not grant, a month outside
the employment) would cut the ratei and pay no item of their own, so the
plan is rejected before the first run is computed.  Scenario: the Concia D2
of :mod:`tests.knowledge.italian_payroll_engine.period.builders`, whose calendar has a
tredicesima paid in December and no quattordicesima.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine, TaxYearPlan
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    FACTS,
    competence_year,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine import CompetenceYearPlan

_ENGINE = PayrollEngine.bundled()
#: 160 hours of March that suspend the accrual of the ratei.
_ABSENCE = AbsenceEvent(
    event_date=date(2026, 3, 2),
    hours=Decimal(160),
    hourly_rate=Decimal(5),
    suspends_accrual=True,
)
_WITH_ABSENCE = replace(FACTS, events=(_ABSENCE,))
#: The same worker, hired on 1 April 2026.
_FROM_APRIL = replace(
    CONCIA_D2,
    employment_period=EmploymentPeriod(date(2026, 4, 1)),
    seniority=replace(new_hire(), as_of=date(2026, 4, 1)),
)


def _competence(plan: CompetenceYearPlan) -> object:
    return _ENGINE.calculate_competence_year(plan)


def _tax_year(plan: CompetenceYearPlan) -> object:
    return _ENGINE.calculate_tax_year(
        TaxYearPlan(tax_year=plan.year, competence_years=(plan,))
    )


_APIS: dict[str, Callable[[CompetenceYearPlan], object]] = {
    "competence_year": _competence,
    "tax_year": _tax_year,
}


def _plan(key: int | str, *, from_april: bool = False) -> CompetenceYearPlan:
    plan = competence_year(employment=_FROM_APRIL if from_april else CONCIA_D2)
    return replace(plan, periods={key: _WITH_ABSENCE})


@pytest.mark.parametrize("api", _APIS.values(), ids=_APIS.keys())
@pytest.mark.parametrize(
    ("key", "from_april", "run"),
    [
        pytest.param(
            "2026-03-adjustment", False, "2026-03-adjustment", id="adjustment"
        ),
        pytest.param(
            "2026-07-fourteenth", False, "2026-07-fourteenth", id="extra-month"
        ),
        pytest.param(2, True, "2026-02-regular", id="before-hire"),
    ],
)
def test_facts_of_a_run_the_year_does_not_compute_are_rejected(
    api: Callable[[CompetenceYearPlan], object],
    key: int | str,
    *,
    from_april: bool,
    run: str,
) -> None:
    """The plan names the run and the field before any payslip is computed."""
    with pytest.raises(InvalidInputError, match=run) as raised:
        api(_plan(key, from_april=from_april))

    assert raised.value.field == "CompetenceYearPlan.periods"
    assert f"periods names ['{run}'], not a run of 2026" in str(raised.value)


def test_facts_of_a_run_of_the_calendar_are_accepted() -> None:
    """The tredicesima and a month of the employment are runs of the year."""
    april = replace(_ABSENCE, event_date=date(2026, 4, 1))
    plan = replace(
        competence_year(employment=_FROM_APRIL),
        periods={
            "2026-04-regular": replace(FACTS, events=(april,)),
            "2026-12-thirteenth": FACTS,
        },
    )

    competence = _ENGINE.calculate_competence_year(plan)
    tax_year = _ENGINE.calculate_tax_year(
        TaxYearPlan(tax_year=2026, competence_years=(plan,))
    )

    for runs in (
        [str(p.run_id) for p in competence.coverage.assessed],
        [str(p.run_id) for p in tax_year.coverage.assessed],
    ):
        assert runs[0] == "2026-04-regular"
        assert "2026-12-thirteenth" in runs
