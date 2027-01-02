"""Direct checks of passages based on credited qualification service."""

from __future__ import annotations

from datetime import date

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


def test_distinguish_missing_service_and_conflicting_qualifications() -> None:
    """Do not substitute overall seniority or choose between two career clocks."""
    with pytest.raises(InvalidInputError, match="needs qualifying career months"):
        _credited_level(_D, _worker(None), _DAY, _STEPS)
    with pytest.raises(InvalidInputError, match="multiple career passages"):
        _credited_level(_D, _worker(300), _DAY, list(_D.role_transitions))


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
