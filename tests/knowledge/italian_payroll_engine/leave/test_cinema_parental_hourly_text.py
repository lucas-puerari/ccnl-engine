"""Esercizi cinematografici art. 65 (CCNL 2023-2026, p. 50): fractions of a day.

"Il permesso per congedi parentali o maternità/paternità potrà essere
fruito anche per frazioni di giornata."  The CCNL regulates the leave by
the hour and sets no size of a fraction nor hours of a day, so a day of
leave is the average daily hours (INPS circ. 152/2015 par. 2.2) and the
half day of the general criterion does not apply.  Art. 24 (p. 28) refers
to the law: the other reading, half a day at a time, is in the provenance.

Level 4, March 2026, 1590.07 a month, divisor 173, an average day of 8
hours; the child born on 1 June 2025.

- Deduction of 8 hours: 1590.07 / 173 * 8 = 73.53.
- Indemnity of one day: (1590.07 / 30 + 1590.07 * 2 / 360) * 0.80 with the
  rateo of the 13th and of the 14th = 61.836 * 0.80 = 49.47.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
)
from tests.integration.italian_payroll_engine.absence.insured.parental.test_handlers import (  # noqa: E501
    _amounts,
    _run,
)


@pytest.mark.parametrize(
    ("hours", "days"),
    [(2, (2, 3, 4, 5)), (4, (2, 3)), (8, (2,))],
    ids=["a-quarter-of-a-day", "half-a-day", "a-whole-day"],
)
def test_the_leave_can_be_any_fraction_of_a_day(
    hours: int, days: tuple[int, ...]
) -> None:
    """Eight hours are one day of leave, however they are split."""
    leave = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, d), Decimal(hours)) for d in days),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        protection_ended_on=date(2025, 9, 1),
        local_hourly_agreement=False,
    )

    result = _run(leave, ccnl_id="esercizi-cinematografici-anec", level_code="4")

    amounts = _amounts(result)
    assert amounts["absence_deduction"] == ("abs", Decimal("73.53"))
    assert amounts["maternity_item"] == ("inps", Decimal("49.47"))
