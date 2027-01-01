"""Noleggio autobus ANAV art. 47: when an increment starts and a promotion.

Art. 47 c. 2-3: an increment runs from the month after the biennium, or
from the first day of its own month when more than 15 days of it remain
after the biennium completes.  Art. 47 c. 5: on a promotion the matured
increments keep the amount of the level of origin.  A1 33.10, A2 32.19 an
increment (c. 1).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.pay_item.facade import SeniorityEarning

pytestmark = pytest.mark.census("noleggio-autobus-conducente-anav")


_CCNL = "noleggio-autobus-conducente-anav"


def _seniority(
    hired: date, month: int, promotion: SeniorityPromotion | None = None
) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="A1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact(
                    0, hired, SenioritySource.EMPLOYER_RECORDS, promotion=promotion
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if isinstance(i, SeniorityEarning)),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("hired", "march", "april"),
    [
        (date(2024, 3, 3), "33.10", "33.10"),  # 28 days of March left
        (date(2024, 3, 15), "33.10", "33.10"),  # 16 days left: more than 15
        (date(2024, 3, 16), "0", "33.10"),  # 15 days left: the next month
        (date(2024, 3, 20), "0", "33.10"),
    ],
)
def test_the_increment_starts_in_its_month_with_more_than_15_days_left(
    hired: date, march: str, april: str
) -> None:
    """The biennium completes in March 2026."""
    assert _seniority(hired, 3) == Decimal(march)
    assert _seniority(hired, 4) == Decimal(april)


def test_a_promotion_keeps_the_matured_increments() -> None:
    """From 1 January 2020, promoted from A2 to A1 on 1 July 2025.

    Two increments matured in A2 (January 2022 and 2024) keep 32.19; the
    third (January 2026) is A1's 33.10: 2 x 32.19 + 33.10 = 97.48, not
    3 x 33.10 = 99.30.
    """
    promotion = SeniorityPromotion(date(2025, 7, 1), "A2")
    assert _seniority(date(2020, 1, 1), 3, promotion) == Decimal("97.48")
