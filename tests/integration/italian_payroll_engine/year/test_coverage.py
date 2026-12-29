"""The payments the totals of a year hold, beside the totals.

Commercio level 4, 20 hours from 16 March: the year sums every payment;
resumed after May it sums June onwards, and says so.  An empty call is
partial; a year with uncovered months lists them.  The JSON carries it.
"""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import CompetenceYearPlan, PayrollEngine
from italian_payroll_engine.inputs import EmploymentChange, WeeklyHours
from italian_payroll_engine.results import result_to_json
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_FULL = WeeklyHours(Decimal(40))


def _plan() -> CompetenceYearPlan:
    worker = replace(commercio_l4(), weekly_hours=_FULL, full_time_weekly_hours=_FULL)
    change = EmploymentChange(date(2026, 3, 16), weekly_hours=WeeklyHours(Decimal(20)))
    return year(worker, changes=(change,))


def test_a_resumed_year_says_its_totals_start_after_the_state() -> None:
    """Six payments closed before June: partial, and the JSON tells it."""
    plan = _plan()
    whole = _ENGINE.calculate_competence_year(plan)
    may = whole.period_results[4].closing_state
    resumed = _ENGINE.calculate_competence_year(replace(plan, opening_state=may))

    assert not whole.coverage.is_partial
    assert whole.coverage.closed == ()
    assert resumed.coverage.is_partial
    assert resumed.coverage.closed == may.cash.payments
    assert len(resumed.coverage.closed) == 5
    assert resumed.coverage.assessed == whole.coverage.assessed[5:]
    assert resumed.annual_gross < whole.annual_gross

    derived = json.loads(result_to_json(resumed))["derived"]["coverage"]["fields"]
    assert len(derived["closed"]["$tuple"]) == 5
    assert derived["uncovered"] == {"$tuple": []}


def test_an_empty_call_is_partial() -> None:
    """A plan its state has closed computes nothing: partial, nothing assessed."""
    plan = _plan()
    closed = _ENGINE.calculate_competence_year(plan).closing_state
    empty = _ENGINE.calculate_competence_year(replace(plan, opening_state=closed))
    assert empty.coverage.assessed == ()
    assert empty.coverage.is_partial


def test_the_uncovered_months_are_listed() -> None:
    """The Tecnologo table starts on 25 February: January and February out."""
    worker = replace(
        commercio_l4(),
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
    )
    plan = year(worker)
    plan = replace(plan, employer=replace(plan.employer, contractual_funds=None))
    result = _ENGINE.calculate_competence_year(plan)
    assert [p.run_id.month for p in result.coverage.uncovered] == [1, 2]
    assert result.coverage.is_partial
