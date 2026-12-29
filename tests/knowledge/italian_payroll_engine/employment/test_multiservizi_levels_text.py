"""Multiservizi ANIP art. 10 (CCNL of 8 June 2021, PDF pp. 22-33): the categories.

Levels II to VI name impiegati and operai: the worker's category sets the
scatti (art. 22 of the text of 2011) and the notice (art. 57).

Hired in January 2018, paid in March 2026.  Level 3 is 1,369.30 without the
scatti:

- operaio: one quota of 58.18 after four years: 1,427.48;
- impiegato: four biennial scatti, 64.78 of 2020 and of 2022 (the first
  amount of the series), 68.17 of 2024, 70.20 of 2026: 267.93, so 1,637.23.

Dismissed on 31 March, the month counting thirteenth and fourteenth (x 14 /
12): the operaio has 15 days, 1,665.39 / 2 = 832.70; the impiegato, between
five and ten years, a month and a half, 1,910.10 x 1.5 = 2,865.15.  At level
6 the same impiegato has two months: 2,140.86 x 14 / 12 x 2 = 4,995.34.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    dismissed,
    march_run,
    notice_paid,
)

pytestmark = pytest.mark.census("multiservizi-anip")

_CCNL = "multiservizi-anip"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("category", "gross"),
    [(_O, "1427.48"), (_I, "1637.23")],
    ids=["operaio", "impiegato"],
)
def test_the_scatti_of_each_category(category: WorkerCategory, gross: str) -> None:
    """One quota for the operaio, four biennial scatti for the impiegato."""
    assert march_run(_CCNL, "3", category).period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "category", "amount"),
    [("3", _O, "832.70"), ("3", _I, "2865.15"), ("6", _I, "4995.34")],
    ids=["operaio-of-3", "impiegato-of-3", "impiegato-of-6"],
)
def test_the_notice_of_each_category(
    level: str, category: WorkerCategory, amount: str
) -> None:
    """Fifteen days, a month and a half, two months."""
    assert notice_paid(dismissed(_CCNL, level, category)) == [Decimal(amount)]


@pytest.mark.parametrize("level", ["2", "3", "4", "5", "6"])
def test_a_run_without_the_category_asks_for_it(level: str) -> None:
    """The scatti differ by category: none is paid, and the run names the fact."""
    result = march_run(_CCNL, level, None)

    (asked,) = (i for i in result.issues if i.code == "seniority_category_unknown")
    assert asked.fact == "category"
    (paid,) = (d.amount for d in result.decisions if d.capability == "seniority")
    assert paid is None
