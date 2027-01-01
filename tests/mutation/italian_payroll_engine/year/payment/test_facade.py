"""The next run and the remaining payments of a plan, from the facade.

Commercio level 4, 2026: the first run is January, then February.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import localcontext
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ENGINE = PayrollEngine.bundled()
_PLAN = year(commercio_l4())


def _run(result: PeriodResult) -> str:
    assert result.run is not None
    return str(result.run.run_id)


def test_the_next_period_is_the_first_run_of_the_year() -> None:
    """The result carries the engine's mode and bundle as the year does."""
    engine = PayrollEngine.bundled(mode=EngineMode.OPERATIONAL)
    whole = engine.calculate_competence_year(_PLAN).period_results[0]

    first = engine.calculate_next_period(_PLAN)

    assert _run(first) == "2026-01-regular"
    assert first == whole


def test_only_the_next_run_is_computed() -> None:
    """A February event the year refuses does not stop the January run."""
    plan = _PLAN.with_events(2, NoticeIndemnityEvent(date(2026, 2, 14)))
    with pytest.raises(InvalidInputError):
        _ENGINE.calculate_competence_year(plan)

    assert _run(_ENGINE.calculate_next_period(plan)) == "2026-01-regular"


def test_the_state_given_or_else_the_plan_state_opens_the_run() -> None:
    """After January comes February, whichever of the two states says so."""
    january = _ENGINE.calculate_next_period(_PLAN).closing_state

    given = _ENGINE.calculate_next_period(_PLAN, january)
    planned = _ENGINE.calculate_next_period(replace(_PLAN, opening_state=january))

    assert _run(given) == _run(planned) == "2026-02-regular"


def test_the_next_period_does_not_depend_on_the_callers_decimals() -> None:
    """A caller working with three digits reads the same run."""
    expected = _ENGINE.calculate_next_period(_PLAN)

    with localcontext(prec=3):
        result = _ENGINE.calculate_next_period(_PLAN)

    assert result == expected


def test_remaining_payments_leave_out_the_runs_the_state_closed() -> None:
    """Without a state every run is left; after January, February is first."""
    january = _ENGINE.calculate_next_period(_PLAN).closing_state

    every = _ENGINE.remaining_payments(_PLAN)
    left = _ENGINE.remaining_payments(_PLAN, january)

    assert str(every[0].run_id) == "2026-01-regular"
    assert left == every[1:]


@pytest.mark.parametrize("method", ["remaining_payments", "calculate_next_period"])
def test_a_state_of_another_type_is_refused_by_name(method: str) -> None:
    """The error names the argument and what it must be."""
    with pytest.raises(InvalidInputError) as refused:
        getattr(_ENGINE, method)(_PLAN, "may")

    assert str(refused.value) == "state must be a PeriodState; got 'may'"
    assert refused.value.field == "state"
    assert refused.value.feature == "competence_year"


def test_a_state_that_closed_every_run_has_no_next_period() -> None:
    """The refusal names the state and the year of the plan."""
    closed = _ENGINE.calculate_competence_year(_PLAN).period_results[-1]

    with pytest.raises(InvalidInputError) as refused:
        _ENGINE.calculate_next_period(_PLAN, closed.closing_state)

    assert str(refused.value) == "the state has closed every run of the plan of 2026"
    assert refused.value.field == "state"
    assert refused.value.feature == "competence_year"
