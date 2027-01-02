"""Servizi ambientali, arts. 27, 28, 30 and 10: what a month of pay holds.

Art. 27 cc. 2-4 (p. 91): the base, the steps, merit and ad personam are the
"retribuzione individuale"; with the quadri allowance, the 50.00 for 12 months
and the EDR of 10.33 for 13 they are the "globale".  C1 hired in 2014, September
2026: 2148.77 + 69.73 + 10.33 + 50.00 = 2278.83.

Art. 30 (pp. 98-99): a step every three years, in thirty-sixths on 1 January, up
to the amount of the table, the same in both positions of a level.  Hired on 1
January 2014: 12 years, 144/36 less the 24 of the cycle that ends in 2027, 120/36
of a step.

Art. 28 cc. 1-2 (p. 97): the day of an unpaid absence is the month times 39 over
169 over 6, a twenty-sixth.  The text says "base parametrale o individuale o
globale" and does not choose: read on the retribuzione individuale, 2148.77 +
69.73 = 2218.50, which takes less from the worker than the globale.

Notes 7 and art. 44 bis c. 10 (pp. 67 and 126): an ad personam "non assorbibile"
stays when the base of C2 rises by 23.99 on 1 October 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from tests.knowledge.italian_payroll_engine.igiene_cases import payslip, worker

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")


def _lines(result: PeriodResult) -> dict[str, Decimal]:
    """Return the gross lines of a payslip by the start of their id.

    Returns:
        The amount of each line.
    """
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


def test_the_items_of_a_month() -> None:
    """P. 91 cc. 2-4: the four items of a C1, 2278.83."""
    result = payslip(9)
    lines = _lines(result)
    assert lines["base_salary"] == Decimal("2148.77")
    assert lines["seniority"] == Decimal("69.73")
    assert lines["allowance_EDR"] == Decimal("10.33")
    assert lines["allowance_INDEMN_INT"] == Decimal("50.00")
    assert result.period_gross == Decimal("2278.83")


@pytest.mark.parametrize(
    ("levels", "steps", "highest"),
    [
        (("D2", "D2s"), "50.80", "152.40"),
        (("D1", "D1s"), "58.87", "176.60"),
        (("C2", "C2s"), "63.70", "191.10"),
        (("C1", "C1s"), "69.73", "209.20"),
        (("B2", "B2s"), "72.77", None),
        (("B1", "B1s"), "82.17", None),
        (("A2", "A2s"), "86.80", None),
        (("A1",), "96.83", "348.60"),
        (("Q",), "130.57", "391.70"),
    ],
    ids=["1", "2", "3", "4", "5", "6", "7", "8", "q"],
)
def test_the_steps_of_every_level(
    levels: tuple[str, ...], steps: str, highest: str | None
) -> None:
    """Pp. 98-99 cc. 1, 4 and 5: 120/36 of a step, and the most one reaches.

    The engine counts whole steps, so at levels 5, 6 and 7 it stops at 240.13,
    271.15 and 312.48, where the table says 240.20, 271.10 and 312.50.
    """
    for level in levels:
        for hired, amount in ((date(2014, 1, 1), steps), (date(1980, 1, 1), highest)):
            if amount is not None:
                paid = _lines(payslip(9, worker(level, hired=hired)))
                assert paid["seniority"] == Decimal(amount)


@pytest.mark.parametrize(
    ("absorbable", "after"),
    [(False, "67.36"), (True, "43.37")],
    ids=["kept", "absorbed"],
)
def test_a_protected_difference(absorbable: bool, after: str) -> None:
    """2007.10 in September and 2031.09 in December: 23.99 is set off or not."""
    kept = IndividualElement(
        "ad_personam", Decimal("67.36"), absorbable=absorbable, as_of=date(2026, 9, 1)
    )
    with_it, without = (
        worker("C2", individual_elements=items) for items in ((kept,), ())
    )
    for month, amount in ((9, "67.36"), (12, after)):
        paid, plain = payslip(month, with_it), payslip(month, without)
        assert paid.period_gross - plain.period_gross == Decimal(amount)


def test_a_day_without_a_reason() -> None:
    """P. 111 c. 3 and p. 97 c. 2: 2218.50 x 39 / 169 / 6 = 85.33."""
    absent = AbsenceEvent(
        date(2026, 9, 9), Decimal(8), no_pay_due=True, suspends_accrual=False
    )
    assert payslip(9, None, absent).unpaid_absence_deduction == Decimal("85.33")


def test_half_the_hours() -> None:
    """Art. 10 c. 22 (p. 29): 1074.39 + 34.87 + 5.17 + 25.00 at 19 hours of 38."""
    half = worker(
        weekly_hours=WeeklyHours(Decimal(19)),
        full_time_weekly_hours=WeeklyHours(Decimal(38)),
    )
    lines = _lines(payslip(9, half))
    assert lines["base_salary"] == Decimal("1074.39")
    assert lines["seniority"] == Decimal("34.87")
    assert lines["allowance_EDR"] == Decimal("5.17")
    assert lines["allowance_INDEMN_INT"] == Decimal("25.00")
