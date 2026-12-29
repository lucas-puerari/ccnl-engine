"""Unionmeccanica-Confapi: cash handling, union dues and the first category.

CCNL of 3 July 2017, art. 46 (p. 120): 6% of the minimo; art. 86 (p. 177): 1%
of the minimo of June, thirteen payments, from July.  Ipotesi of 26 May 2021,
art. 11 (pp. 8-9): the first category is closed to all but the inservienti.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")


def test_the_cash_handling_allowance() -> None:
    """2,245.87 x 6% = 134.75 a month, on the minimo alone; in the TFR."""
    result = run(9, roles=frozenset({"maneggio_denaro"}))

    assert result.period_gross - run(9, roles=frozenset()).period_gross == Decimal(
        "134.75"
    )


@pytest.mark.parametrize(
    ("month", "thirteenth", "amount"),
    [
        pytest.param(6, False, "21.74", id="june"),
        pytest.param(7, False, "22.46", id="july"),
        pytest.param(12, True, "22.46", id="thirteenth"),
    ],
)
def test_the_union_dues(month: int, amount: str, *, thirteenth: bool) -> None:
    """1% of 2,173.77, June 2025, until June 2026; of 2,245.87 from July."""
    result = run(month, thirteenth=thirteenth, dues_from=date(2026, 1, 1))
    dues = sum(i.amount for i in result.pay_items if i.item_id.startswith("union_dues"))

    assert dues == Decimal(amount)


@pytest.mark.parametrize(
    ("apprentice", "level", "told"),
    [
        pytest.param(None, "1", 1, id="first-category"),
        pytest.param(None, "2", 0, id="second-category"),
        pytest.param(Apprentice(0, "professionalizzante_24"), "3", 0, id="apprentice"),
    ],
)
def test_the_first_category_is_closed(
    apprentice: Apprentice | None, level: str, told: int
) -> None:
    """A level 1 keeps 1,639.96, and the run says 171.15 more is of level 2."""
    result = run(9, apprentice=apprentice, level=level)
    notices = [i for i in result.issues if i.code == "level_closed"]

    assert len(notices) == told
    assert all("171.15 a month higher" in i.message for i in notices)
    assert not any(i.blocks for i in notices)
    if apprentice is None and told:
        assert paid(result, "base_salary_2026-09-regular") == Decimal("1639.96")
