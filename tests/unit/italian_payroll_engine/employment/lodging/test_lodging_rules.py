"""The Portieri service lodging in a run (art. 119, art. 134 c. 3-4).

A2 in March 2026: Tabella A-bis prints the conventional TFR values 19.34
(alloggio), 1.72 (energia) and 1.72 (riscaldamento), 22.78 a month, which
enter the TFR base only; no on-call duty.  The fringe benefit of art. 51 c. 4
lett. c TUIR is 30% of rendita plus employer expenses less rent, over 12.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.lodging.rules import _month_share
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
)


@pytest.mark.parametrize(
    ("period", "share"),
    [
        (None, Decimal(1)),
        (EmploymentPeriod(date(2026, 1, 1)), Decimal(1)),
        (EmploymentPeriod(date(2026, 2, 15)), Decimal(14) / Decimal(28)),
        (
            EmploymentPeriod(date(2026, 1, 1), ended_on=date(2026, 2, 7)),
            Decimal(7) / Decimal(28),
        ),
        (
            EmploymentPeriod(date(2026, 2, 3), ended_on=date(2026, 2, 3)),
            Decimal(1) / Decimal(28),
        ),
        (EmploymentPeriod(date(2026, 1, 1), ended_on=date(2026, 1, 20)), Decimal(0)),
    ],
    ids=[
        "none",
        "from-before",
        "from-the-15th",
        "to-the-7th",
        "one-day",
        "ended-before",
    ],
)
def test_month_share_counts_the_days_employed(
    period: EmploymentPeriod | None, share: Decimal
) -> None:
    """February 2026: the calendar days employed over 28."""
    assert _month_share(period, 2026, 2) == share
