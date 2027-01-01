"""The signed GPG thirteenth allowance cannot leak to other pay bases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _pay(
    ccnl: str, month: int, average: Decimal | None, *, extra: str = "thirteenth"
) -> list[Decimal]:
    """Return the thirteenth-only allowance amounts, if any.

    Returns:
        The pay items with the presence-average code.
    """
    run = (
        PayrollRun.thirteenth(2026, month)
        if extra == "thirteenth"
        else PayrollRun.fourteenth(2026, month)
    )
    result = commercio_run(
        month=month,
        run=run,
        ccnl_id=ccnl,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(thirteenth_presence_average=average),
    )
    return amounts(result, "allowance_thirteenth_presence_average")


def test_the_allowance_requires_a_value_even_in_the_thirteenth() -> None:
    """No historical average means no invented daily allowances."""
    assert _pay("vigilanza-privata-assiv", 12, None) == []
    assert _pay("vigilanza-privata-assiv", 12, Decimal(0)) == []


def test_only_the_thirteenth_pays_the_stated_year_average() -> None:
    """Ten 5.61 nights and ten 3.12 risk days every month make 87.30."""
    assert _pay("vigilanza-privata-assiv", 12, Decimal("87.30")) == [Decimal("87.30")]
    assert (
        _pay("vigilanza-privata-assiv", 6, Decimal("87.30"), extra="fourteenth") == []
    )


def test_absent_clause_refuses_a_stated_average() -> None:
    """The optional input may not change another CCNL's calculation."""
    with pytest.raises(InvalidInputError, match="no clause puts daily presence"):
        _pay("uneba-uneba", 12, Decimal("87.30"))
