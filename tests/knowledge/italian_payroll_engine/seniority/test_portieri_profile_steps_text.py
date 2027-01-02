"""Portieri, arts. 125 and 129: three-year steps and profile service floors."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.pay_item.facade import SeniorityEarning
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")


def test_a_portiere_promotion_preserves_the_old_profile_service_floor() -> None:
    """A5: 2 x 7.75 + 8 x 10; A6 from 1 Dec 2003: 7 x 10.

    March 16 splits 26 payable days into 12 and 14. Separately rounded,
    the step portions are 44.08 and 37.69.
    """
    hired = date(1995, 1, 1)
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id="portieri-fabbricati-confedilizia",
            level_code="A6",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact(
                0,
                hired,
                SenioritySource.EMPLOYER_RECORDS,
                promotion=SeniorityPromotion(date(2026, 3, 16), "A5"),
            ),
        ),
    )
    assert [
        item.amount for item in result.pay_items if isinstance(item, SeniorityEarning)
    ] == [Decimal("81.77")]
