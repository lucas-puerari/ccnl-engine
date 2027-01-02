"""Telecomunicazioni art. 36 cc. 10-11: the company pay of a sick worker.

Coordinated text of the CCNL of 11 November 2025, PDF p. 96: "Nel caso di
assenza per malattia al lavoratore non in prova [...] 180 giorni di calendario
ad intera retribuzione; [...] 185 giorni di calendario al 50%".

Level C1, 1,988.73 a month, 76.49 a day over 26.  Sick from Monday 2 to Friday
20 March 2026: 17 working days of six a week, 1,300.32.  The worker in
probation has no company pay and loses them; the others lose nothing.  For a
whole month past the 180th day the half is due, 994.37, and 994.36 is lost.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")


def _lost(month: int, first: date, last: date, period: EmploymentPeriod) -> Decimal:
    """Return the pay the month loses: the absence less what is paid for it.

    Returns:
        The pay taken off less the waiting days, the INPS and the company pay.
    """
    result = run_tlc(
        month,
        events=(SicknessEpisode("s", first, last),),
        period=period,
    )
    paid = {i.item_id: i.amount for i in result.pay_items if "_evt" in i.item_id}
    return 2 * paid[f"2026-{month:02d}-regular_evt0_abs"] - sum(
        paid.values(), Decimal(0)
    )


def test_no_company_pay_in_probation() -> None:
    """Hired on 1 January with six months of probation."""
    period = EmploymentPeriod(date(2026, 1, 1), probation_until=date(2026, 6, 30))

    assert _lost(3, date(2026, 3, 2), date(2026, 3, 20), period) == Decimal("1300.32")


def test_whole_pay_after_probation() -> None:
    """The first 180 days of the three years."""
    period = EmploymentPeriod(date(2025, 1, 1))

    assert _lost(3, date(2026, 3, 2), date(2026, 3, 20), period) == Decimal("0.00")


def test_half_pay_after_180_days() -> None:
    """Sick from 1 January: September is past the 180th day, 29 June."""
    period = EmploymentPeriod(date(2025, 1, 1))

    assert _lost(9, date(2026, 1, 1), date(2026, 9, 30), period) == Decimal("994.36")
