"""The cash value of the board and lodging a live-in worker does not take.

CCNL lavoro domestico of 28 October 2025 (Assindatcolf PDF, sha256
122ca6a72196a835976abac7fb988dc1502973941d52891a546512347fdc9dcf): Art. 36
c. 3 values the board and lodging of the convivente by Tabella F, monthly
= daily x 30 (2026: 2.33 + 2.33 + 2.00 = 6.66 a day, 199.80 a month); on
the days the worker does not take them (ferie, Art. 17 c. 7; sospensioni,
Art. 18 c. 1; congedo matrimoniale, Art. 24 c. 2; illness outside hospital
and the employer's home, Art. 27 c. 9) the employer pays that value in
cash.  Ten days: 199.80 / 30 x 10 = 66.60.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import (
    InvalidInputError,
)
from italian_payroll_engine.events import BoardLodgingEvent


@pytest.mark.parametrize("days", [0, 32])
def test_the_days_fall_in_the_month(days: int) -> None:
    """From 1 to the days of the month."""
    with pytest.raises(InvalidInputError, match=r"BoardLodgingEvent\.days"):
        BoardLodgingEvent(date(2026, 3, 9), days)


def test_february_has_28_days() -> None:
    """29 days do not fit February 2026."""
    with pytest.raises(InvalidInputError, match="at most 28"):
        BoardLodgingEvent(date(2026, 2, 9), 29)
