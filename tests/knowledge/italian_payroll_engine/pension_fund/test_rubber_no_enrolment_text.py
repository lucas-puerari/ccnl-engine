"""Signed 2023 renewal Title IV (PDF pp. 6-7) and pension Title III.

The EUR 14 health contribution is the employer's without a worker choice.
The voluntary pension fund has no contribution without enrolment; the
worker cannot be charged its 1.56% or the EUR 3.62 joining fee by default.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_no_pension_enrolment_still_pays_the_employer_health_fund() -> None:
    """No pension enrolment; health still costs 14.00 + 14.00 x 10% = 15.40."""
    result = regular_period(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        year=2026,
        month=1,
    )
    fund_items = {
        item.item_id: item.amount
        for item in result.pay_items
        if "fasg_p" in item.item_id or "FONDOGOMMAPLASTICA" in item.item_id
    }
    assert fund_items == {
        "fasg_p_2026-01-regular_er": Decimal("14.00"),
        "fasg_p_2026-01-regular_solidarity": Decimal("1.40"),
    }
