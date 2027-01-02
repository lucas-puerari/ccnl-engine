"""Direct checks of passages based on credited qualification service."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.role.rules import (
    _credited_level,
    with_role_transitions,
)
from italian_payroll_engine.compensation.entry.transition.rules import (
    require_effective_salary,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    Apprentice,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.entry.models import RoleTransition

_CCNL = load_ccnl("sanita-privata-aiop-aris")
_D = _CCNL.level_by_code("D")
_DAY = date(2026, 3, 1)
_HEALTH = "career_health_professional"
_STEPS = [r for r in _D.role_transitions if r.role == _HEALTH]


def _worker(months: int | None, *, apprentice: bool = False) -> Employment:
    """Construct an eligible worker with optional certified service.

    Returns:
        The worker with a qualification-specific count, if known.
    """
    return Employment(
        ccnl_id=_CCNL.meta.ccnl_id,
        level_code="D",
        roles=frozenset({_HEALTH}),
        contract_type=Apprentice(months_elapsed=0) if apprentice else Permanent(),
        seniority=None
        if months is None
        else SeniorityFact(
            310,
            date(2026, 2, 28),
            SenioritySource.EMPLOYER_RECORDS,
            career_months=months,
        ),
    )


def test_select_the_highest_earned_passage_without_accrued_scatti() -> None:
    """At 300 qualifying months D3 outranks D2, with no legacy scatto request."""
    worker = _worker(300)
    promoted = _credited_level(_D, worker, _DAY, _STEPS)
    level = require_effective_salary(
        _CCNL, promoted, worker.contract_type, _DAY, None, seniority=worker.seniority
    )
    assert level.code == "D3"
    assert promoted.transition_by == _DAY
    assert _credited_level(_D, _worker(179), _DAY, _STEPS) is _D
    assert _credited_level(_D, _worker(300, apprentice=True), _DAY, _STEPS) is _D


@pytest.mark.parametrize(
    ("months", "roles", "field", "message"),
    [
        (
            None,
            _STEPS,
            "Employment.seniority.career_months",
            "the role passage needs qualifying career months in the employer records",
        ),
        (
            300,
            list(_D.role_transitions),
            "Employment.roles",
            "multiple career passages",
        ),
    ],
    ids=["unknown-service", "two-clocks"],
)
def test_distinguish_missing_service_and_conflicting_qualifications(
    months: int | None, roles: list[RoleTransition], field: str, message: str
) -> None:
    """Do not substitute overall seniority or choose between two career clocks."""
    with pytest.raises(InvalidInputError) as error:
        _credited_level(_D, _worker(months), _DAY, roles)
    assert message in str(error.value)
    assert error.value.field == field
    assert error.value.feature == "base_salary"


def test_service_is_counted_to_the_end_of_the_previous_month() -> None:
    """A month completing on 1 March does not count for the March run."""
    worker = _worker(179)
    assert worker.seniority is not None
    worker = replace(
        worker, seniority=replace(worker.seniority, as_of=date(2026, 2, 1))
    )
    assert _credited_level(_D, worker, _DAY, _STEPS) is _D
    april = _credited_level(_D, worker, date(2026, 4, 1), _STEPS)
    assert april.transition_to == "D1"


@pytest.mark.parametrize(
    ("months", "destination"), [(179, None), (180, "D1"), (181, "D1"), (300, "D3")]
)
def test_credited_passages_use_the_service_threshold(
    months: int, destination: str | None
) -> None:
    """The career passage starts at its threshold, without changing another grade."""
    settled = with_role_transitions(_CCNL, _worker(months), _DAY)
    assert settled.level_by_code("D").transition_to == destination
    assert settled.level_by_code("D1") == _CCNL.level_by_code("D1")
