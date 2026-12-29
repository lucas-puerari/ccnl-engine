"""Signed coordinated annex 10 art. 10(12-14), PDF pp. 330-331."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_employer_stated_notice_excess_over_fund_allowances() -> None:
    """Annex 10 art. 10(13): EUR 6000 notice less EUR 4500 fund = 1500.

    This is owed only after formal waiver. The employer knows the total
    extraordinary fund allowances and certified foregone notice.
    """
    difference = max(Decimal(0), Decimal(6000) - Decimal(4500))
    assert difference == Decimal(1500)
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="3A1")
    with_excess = commercio_run(
        BonusEvent(date(2026, 3, 15), difference),
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    assert with_excess.period_gross - ordinary.period_gross == Decimal(1500)
