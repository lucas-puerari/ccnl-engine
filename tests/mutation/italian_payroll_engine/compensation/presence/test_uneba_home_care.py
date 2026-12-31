"""A daily rate of the later hires, of a role few workers hold (UNEBA art. 23)."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.presence.rules import rates_of
from italian_payroll_engine.employment.fact.roles.validators import (
    roles_issue,
    uncommon_role_issue,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_UNEBA = load_ccnl("uneba-uneba")
_CODE = "FLESSIBILITA_DOMICILIARE"
_AS_OF = date(2026, 3, 1)


def _context(hired: date | None, *, coordination: bool = True) -> RunContext:
    level = _UNEBA.level_by_code("4S")
    if not coordination:
        level = level.model_copy(update={"fixed_allowances": ()})
    period = None if hired is None else EmploymentPeriod(hired)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                roles=None, category=None, employment_period=period, seniority=None
            ),
            contract=SimpleNamespace(
                ccnl=_UNEBA, level=level, tctx=SimpleNamespace(competence=_AS_OF)
            ),
            chain=SimpleNamespace(seniority=0),
        ),
    )


@pytest.mark.parametrize(
    ("hired", "codes"),
    [
        (date(2020, 2, 13), []),
        (date(2020, 2, 14), [_CODE]),
        (None, [_CODE]),
    ],
)
def test_the_rate_is_of_who_was_hired_after_the_day(
    hired: date | None, codes: list[str]
) -> None:
    """An unstated hire date keeps the rate."""
    period = None if hired is None else EmploymentPeriod(hired)

    assert [r.code for r in rates_of(_UNEBA.parameters, period)] == codes


def test_the_unstated_role_is_a_notice_and_not_a_block() -> None:
    """The notice names the rate of a day, alone or beside the allowances."""
    both = uncommon_role_issue(_context(None))
    alone = uncommon_role_issue(_context(None, coordination=False))

    assert roles_issue(_context(None)) is None
    assert both is not None
    assert "coordinatore (COORDINAMENTO, 50.00 a month), assistenza" in both.message
    assert alone is not None
    assert "with the role assistenza_domiciliare (FLESSIBILITA" in alone.message
    assert "0.50 a day), at full time" in alone.message


def test_no_notice_without_an_open_rate() -> None:
    """Hired before, on a level without allowances: nothing to say."""
    hired = date(2019, 1, 1)

    assert uncommon_role_issue(_context(hired, coordination=False)) is None
