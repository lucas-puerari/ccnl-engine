"""The preview refuses a payment date a closed run no longer has (review M28).

January is closed on the 28th with ``calculate_next_period``; the same plan
reopened with January on the 25th is refused by the calculation, and now by
``plan_payments`` and ``remaining_payments`` too.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_ENGINE = PayrollEngine.bundled()
_START = date(2025, 1, 1)


def _plan() -> CompetenceYearPlan:
    employment = Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        contract_type=Permanent(),
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(_START),
        seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
    )
    return CompetenceYearPlan(
        year=2026, employment=employment, employer=EmployerProfile(Headcount(50))
    )


def test_a_moved_closed_run_is_refused_by_every_entry_point() -> None:
    """Explicit state and state carried by the plan alike."""
    plan = _plan()
    state = _ENGINE.calculate_next_period(plan).closing_state
    moved = replace(plan, payment_dates={1: date(2026, 1, 25)})

    for call in (
        lambda: _ENGINE.plan_payments(replace(moved, opening_state=state)),
        lambda: _ENGINE.remaining_payments(moved, state),
        lambda: _ENGINE.remaining_payments(replace(moved, opening_state=state)),
        lambda: _ENGINE.calculate_next_period(moved, state),
    ):
        with pytest.raises(InvalidInputError, match="already closed with another"):
            call()


def test_the_unchanged_date_resumes_after_the_closed_run() -> None:
    """Same date: the preview lists February on."""
    plan = _plan()
    state = _ENGINE.calculate_next_period(plan).closing_state

    remaining = _ENGINE.remaining_payments(plan, state)

    assert str(remaining[0].run_id) == "2026-02-regular"
    assert len(_ENGINE.plan_payments(replace(plan, opening_state=state))) == 13


def test_a_later_run_may_still_move() -> None:
    """Only the closed run is held: February may move to the 20th."""
    plan = _plan()
    state = _ENGINE.calculate_next_period(plan).closing_state
    moved = replace(plan, payment_dates={2: date(2026, 2, 20)})

    remaining = _ENGINE.remaining_payments(moved, state)

    assert remaining[0].payment_date == date(2026, 2, 20)


def test_a_closed_year_has_nothing_left() -> None:
    """Every run closed with its own payment: zero remaining."""
    plan = _plan()
    year = _ENGINE.calculate_competence_year(plan)
    state = year.period_results[-1].closing_state

    assert _ENGINE.remaining_payments(plan, state) == ()


def test_a_run_of_an_earlier_tax_year_is_not_compared() -> None:
    """A 2027 state no longer lists the 2026 payments: March may not be checked.

    The calculation does not compute a run of a closed tax year again, so the
    preview of the 2026 plan has nothing left, whatever its dates.
    """
    plan = _plan()
    year = _ENGINE.calculate_competence_year(plan)
    december = year.period_results[-1].closing_state
    state = _ENGINE.calculate_next_period(replace(plan, year=2027), december)
    moved = replace(plan, payment_dates={3: date(2026, 3, 20)})

    assert state.closing_state.tax_year == 2027
    assert _ENGINE.remaining_payments(moved, state.closing_state) == ()
