"""Silk finishing, signed 2022 PDF pp. 172-174.

The 2026 renewal salaries at levels 3 and 5 are EUR 1,853.17 and
EUR 2,037.96: their midpoint is EUR 1,945.565, rounded to EUR 1,945.57.
Page 173 lists the level 2 finishing supplement EUR 8.80 and level 7
EUR 14.25. Its level 2 annual award EUR 778.82 gives 20% / 12 =
EUR 12.98 and 40% / 12 = EUR 25.96; a prior recipient gets
EUR 778.82 / 12 = EUR 64.90 from hire.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    IndividualElement,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _pay(
    level: str,
    *roles: str,
    hired: date = date(2026, 3, 1),
    elements: tuple[IndividualElement, ...] = (),
) -> dict[str, Decimal]:
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code=level,
        roles=frozenset(roles),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        individual_elements=elements,
    )
    result = regular_period(employment=worker, year=2026, month=3)
    return {item.item_id: item.amount for item in result.pay_items}


def _amount(pay: dict[str, Decimal], code: str) -> Decimal:
    return sum(
        (amount for key, amount in pay.items() if code in key), Decimal(0)
    ).quantize(Decimal("0.01"))


def test_photo_designer_monthly_average() -> None:
    """P. 172: 1853.17 + (2037.96 - 1853.17) / 2 = 1945.57."""
    pay = _pay("3", "silk_finishing_photo_designer")
    assert _amount(pay, "SILK_FINISH_PHOTO_AVERAGE") == Decimal("92.40")
    assert _amount(pay, "base_salary") + _amount(
        pay, "SILK_FINISH_PHOTO_AVERAGE"
    ) == Decimal("1945.57")


def test_engraving_designer_monthly_average() -> None:
    """P. 173: engraving designers have the same midpoint, EUR 1945.57."""
    pay = _pay("3", "silk_finishing_engraving_designer")
    assert _amount(pay, "SILK_FINISH_ENGRAVING_AVERAGE") == Decimal("92.40")
    assert _amount(pay, "base_salary") + _amount(
        pay, "SILK_FINISH_ENGRAVING_AVERAGE"
    ) == Decimal("1945.57")


@pytest.mark.parametrize(("level", "expected"), [("2", "8.80"), ("7", "14.25")])
def test_finishing_supplement_by_level(level: str, expected: str) -> None:
    """P. 173: additional monthly integration at levels 2 and 7."""
    assert _amount(_pay(level, "silk_finishing"), "SILK_FINISH_SUPPLEMENT") == Decimal(
        expected
    )
    assert _amount(_pay(level), "SILK_FINISH_SUPPLEMENT") == 0


def test_incumbent_frozen_finishing_award() -> None:
    """P. 173: frozen company sum supplied as EUR 42.00, not the level table."""
    pay = _pay(
        "2",
        "silk_finishing_award_incumbent",
        hired=date(1999, 1, 1),
        elements=(
            IndividualElement(
                code="finishing_frozen_award",
                monthly=Decimal("42.00"),
                absorbable=False,
            ),
        ),
    )
    assert _amount(pay, "finishing_frozen_award") == Decimal("42.00")
    assert _amount(pay, "SILK_FINISH_SILK_AWARD") == 0


@pytest.mark.parametrize(
    ("hired", "expected"),
    [(date(2025, 4, 1), "0"), (date(2025, 3, 1), "12.98"), (date(2024, 9, 1), "25.96")],
)
def test_finishing_award_tenure(hired: date, expected: str) -> None:
    """Only hires without prior receipt take the tiers.

    2022 pp. 173-174: months 1-12 0%, 13-18 20%, 19-24 40%, 25-30 60%, 31-36 80%,
    month 37 onward 100%. Prior recipients get 778.82 / 12 = 64.90
    immediately; month 13 pays 778.82 / 12 x 20% = 12.98.
    """
    pay = _pay("2", "silk_finishing_award_new_hire", hired=hired)
    assert _amount(pay, "SILK_FINISH_SILK_AWARD") == Decimal(expected)
    previous = _pay("2", "silk_finishing_award_previous_hire")
    assert _amount(previous, "SILK_FINISH_SILK_AWARD_PREVIOUS") == Decimal("64.90")
