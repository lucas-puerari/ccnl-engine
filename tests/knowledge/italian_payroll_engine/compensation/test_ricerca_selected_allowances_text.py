"""Research bodies: 2022-2024 C5 p. 58, 2025-2027 art. 14 and C6 p. 26.

C5 raises the entity allowance annually from 2024: IV by EUR 625.70.
The employer determines its existing allowance; an annual EUR 1,200
entitlement therefore becomes EUR 1,825.70 in 2026. C6 raises the
monthly researcher allowance in 2027 by I 8.20, II 6.80, III 5.90,
for thirteen payments, and leaves 2026 unchanged.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.compensation import (
    test_ricerca_salary_allowances_text as salary_tests,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


def test_entity_2024_increment_paid_from_employer_entitlement() -> None:
    """2022-2024 C5 p. 58: 1200 + 625.70 = 1825.70 in June."""
    result = commercio_run(
        BonusEvent(date(2026, 3, 10), Decimal("1825.70")),
        ccnl_id="enti-ricerca-aran",
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    assert [d.amount for d in result.decisions if d.capability == "bonus"] == [
        Decimal("1825.70")
    ]


@pytest.mark.parametrize(
    ("level", "before", "increment"),
    [("I", "173.95", "8.20"), ("II", "144.56", "6.80"), ("III", "124.26", "5.90")],
)
def test_2027_valorizzazione_increment(level: str, before: str, increment: str) -> None:
    """C6 p. 26: the monthly increment begins 1 January 2027."""
    old = commercio_run(
        ccnl_id="enti-ricerca-aran",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
    )
    new = salary_tests._run_2027(level, 3, date(2020, 1, 1))

    def allowance(result: PeriodResult) -> Decimal:
        return sum(
            (
                item.amount
                for item in result.pay_items
                if item.kind == "fixed_allowance_earning"
            ),
            Decimal(0),
        )

    assert allowance(old) == Decimal(before)
    assert allowance(new) == Decimal(before) + Decimal(increment)
