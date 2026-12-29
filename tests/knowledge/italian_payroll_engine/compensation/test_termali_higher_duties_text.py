"""Terme Federterme art. 16 II: the days of the duties of a higher level.

CCNL of 8 October 2024 (p. 32): "dovrà essere corrisposto un compenso di
importo non inferiore alla differenza fra la retribuzione minima tabellare
percepita e quella massima del predetto livello superiore".  A month split by
level pays the days of the higher duties at the higher level, the
contingenza included: the clause sets the least, the difference of the minimo.

March 2026, level 4 from the 10th to the 20th for a worker of level 5.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.compensation.test_termali_pay_items_text import (  # noqa: E501
    _worker,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER


def _elements(*segments: tuple[int, str]) -> dict[str, Decimal]:
    run = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=_worker(),
        employer=EMPLOYER,
        facts=PeriodFacts(),
        opening_state=fresh_tax_year(2026),
    )
    split = tuple(MonthSegment(date(2026, 3, day), level) for day, level in segments)
    result = calculate_period(
        run.calculation_request(month_segments=split),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return {
        i.item_id.removesuffix("_2026-03-regular"): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("base_salary", "allowance"))
    }


@pytest.mark.census("aziende-termali-federterme")
def test_the_days_of_the_higher_level_are_paid_at_it() -> None:
    """9 of the 22 working days of March: 1,056.20 against 940.47.

    940.47 + 115.73 x 9 / 22 = 987.81; the contingenza 513.32 + 1.54 x 9 / 22 =
    513.95; the EDR is the same at every level.
    """
    assert _elements((1, "5"), (10, "4"), (21, "5")) == {
        "base_salary": Decimal("987.81"),
        "allowance_CONTINGENZA": Decimal("513.95"),
        "allowance_EDR": Decimal("10.32"),
    }


@pytest.mark.census("aziende-termali-federterme")
def test_the_bagnino_passes_to_level_5_after_fifteen_months() -> None:
    """Note 1 of level 5 (p. 29): 15 months of the mansione at level 6.

    Begun on 10 December 2024, they end on 9 March 2026: 16 of the 22 working
    days at level 5, 825.28 x 6 / 22 + 940.47 x 16 / 22 = 225.08 + 683.98, the
    contingenza 139.33 + 373.32.  The caller states the day of the passage.
    """
    assert _elements((1, "6"), (10, "5")) == {
        "base_salary": Decimal("909.06"),
        "allowance_CONTINGENZA": Decimal("512.65"),
        "allowance_EDR": Decimal("10.32"),
    }
