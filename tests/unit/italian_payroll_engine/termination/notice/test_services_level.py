"""The level whose notice band the worker is read in."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.termination.notice.services import (
    _notice_level,
    notice_table,
)
from tests.unit.italian_payroll_engine.termination.notice.builders import notice_of

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_GOMMA = "gomma-plastica-federazione-gomma-plastica"
_LEGNO = "legno-arredamento-federlegno"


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
    ("destination", "category", "months", "level"),
    [
        # Two levels below AS1 in the first year, one below in the second.
        ("AS1", WorkerCategory.OPERAIO, 2, "AE2"),
        ("AS1", WorkerCategory.OPERAIO, 18, "AE3"),
        ("AS1", None, 18, "AE3"),
        # AS3 has a notice of the operai alone: a clerk keeps that of AS4.
        ("AS4", WorkerCategory.OPERAIO, 18, "AS3"),
        ("AS4", WorkerCategory.IMPIEGATO, 18, "AS4"),
    ],
)
def test_an_apprentice_has_the_notice_of_the_present_level(
    destination: str, category: WorkerCategory | None, months: int, level: str
) -> None:
    """Legno 2016, PDF p. 32: the category "al momento della risoluzione"."""
    ccnl = load_ccnl(_LEGNO)
    ctx = SimpleNamespace(
        request=SimpleNamespace(
            contract_type=Apprentice(months), employment_period=None
        ),
        contract=SimpleNamespace(ccnl=ccnl, level=SimpleNamespace(code=destination)),
        worker_category=category,
    )
    rules = notice_of(_LEGNO)
    plain = rules.model_copy(update={"apprentice_current_level": False})

    assert _notice_level(cast("RunContext", ctx), rules) == level
    assert _notice_level(cast("RunContext", ctx), plain) == destination


def test_the_present_level_is_read_for_an_apprentice_alone() -> None:
    """A permanent worker has the notice of the level of the run."""
    ctx = SimpleNamespace(
        request=SimpleNamespace(contract_type=Permanent(), employment_period=None),
        contract=SimpleNamespace(level=SimpleNamespace(code="AS1")),
    )

    assert _notice_level(cast("RunContext", ctx), notice_of(_LEGNO)) == "AS1"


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
