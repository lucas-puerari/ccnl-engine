"""Hand oracle for the 1997 ANAS protocol, point 3."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.presence.rules import add_daily_presence
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.inputs import PeriodFacts

pytestmark = pytest.mark.census("anas")
_DAY = date(2026, 4, 27)
_RISK = frozenset({"risk_duty"})


@pytest.mark.parametrize(
    ("count", "expected"), [(8, "9.92"), (0, "0.00"), (None, None)]
)
def test_eligible_days(count: int | None, expected: str | None) -> None:
    """Six work days and two qualifying absences pay eight rates, not six."""
    chain = add_daily_presence(
        MonthlyPayChain(base=Decimal(0), seniority=Decimal(0), allowances=()),
        load_ccnl("anas").parameters.daily_presence_allowances,
        _DAY,
        _RISK,
        6,
        4,
        eligible_days=count,
    )
    assert tuple(amount for _, amount in chain.allowances) == (
        () if expected is None else (Decimal(expected),)
    )


def test_invalid_count() -> None:
    """The public fact rejects a count above even the longest month."""
    with pytest.raises(InvalidInputError, match="allowance_eligible_days"):
        PeriodFacts(allowance_eligible_days=32)
