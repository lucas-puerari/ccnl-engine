"""The level whose notice band the worker is read in."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from italian_payroll_engine.termination.notice.services import (
    _notice_level,
    notice_table,
)
from tests.unit.italian_payroll_engine.termination.notice.builders import notice_of

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_GOMMA = "gomma-plastica-federazione-gomma-plastica"


@pytest.mark.parametrize(
    ("cause", "hired", "level"),
    [
        (TerminationCause.RESIGNATION, date(2025, 12, 31), "first"),
        # Hired after the date of the clause, or dismissed: the level of the run.
        (TerminationCause.RESIGNATION, date(2026, 1, 1), "run"),
        (TerminationCause.DISMISSAL, date(2025, 12, 31), "run"),
        (None, date(2025, 12, 31), "run"),
    ],
)
def test_only_a_resigning_apprentice_is_read_at_the_first_level(
    cause: TerminationCause | None, hired: date, level: str
) -> None:
    """Gomma-plastica: for apprentices hired up to 31 December 2025."""
    ended = None if cause is None else date(2026, 6, 30)
    period = EmploymentPeriod(hired, ended, ended_by=cause)
    ctx = SimpleNamespace(
        request=SimpleNamespace(
            contract_type=Apprentice(12, initial_level="first"),
            employment_period=period,
        ),
        contract=SimpleNamespace(level=SimpleNamespace(code="run")),
    )

    assert _notice_level(cast("RunContext", ctx), notice_of(_GOMMA)) == level


@pytest.mark.parametrize(
    ("roles", "table"),
    [(frozenset({"integration_2019"}), "3A1"), (frozenset(), "1e2A"), (None, "1e2A")],
)
def test_a_role_may_move_the_notice_to_another_table(
    roles: frozenset[str] | None, table: str
) -> None:
    """ABI: level 1e2A of the 2019 integration reads the table of 3A1."""
    rules = notice_of("bancari-abi")
    (override,) = [r for r in rules.levels_by_role if r.role == "integration_2019"]

    level, source = notice_table(rules, "1e2A", roles, fixed_term=False)

    assert level == table
    expected = (
        override.provenance.location if table == "3A1" else rules.provenance.location
    )
    assert source == expected
