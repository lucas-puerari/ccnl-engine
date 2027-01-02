"""Confimi CCNL of 7 June 2021 art. 34, PDF p. 149: 173 hours per month.

At level 5 from June 2026, EUR 2,251.35 / 173 x 4 x 1.20 = EUR 62.47
for four daytime overtime hours outside shifts.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("metalmeccanico-confimi-pmi")
def test_four_daytime_hours_on_the_art_34_divisor() -> None:
    """The art. 34 divisor is sourced and produces the hand-calculated amount."""
    slug = "metalmeccanico-confimi-pmi"
    day = date(2026, 6, 10)
    divisor = load_ccnl(slug).parameters.hourly_divisor.period_at(day)
    assert divisor is not None
    assert divisor.value == Decimal(173)
    assert divisor.provenance is not None
    assert divisor.provenance.location is not None
    assert divisor.provenance.location.section == "Art. 34 - Mensilizzazione"
    assert divisor.provenance.location.page == "149"

    extra = OvertimeEvent(day, Decimal(4), kind=OvertimeKind.WEEKDAY)
    result = regular_period(ccnl_id=slug, level_code="5", month=6, events=(extra,))
    assert sum(i.amount for i in result.pay_items if "_evt0" in i.item_id) == Decimal(
        "62.47"
    )
