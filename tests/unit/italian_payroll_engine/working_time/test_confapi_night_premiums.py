"""Hand oracle: the ordinary night premiums of Metalmeccanico Confapi.

Art. 29 row b (p. 101 of the CCNL 3 July 2017): night work until 22:00
25%, after 22:00 35% for the workers not on shifts, 25% for shift workers;
the night starts 12 hours after the start of the morning shift.  Level 4,
March 2026: (2049.91 + EDR 10.33) / 173 = 11.909; 2 h x 25% = 5.95, 6 h x
35% = 25.01, 6 h x 25% = 17.86.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import NightShiftEvent


def test_before_22_is_a_boolean() -> None:
    """``1`` is not a flag."""
    with pytest.raises(InvalidInputError, match="before_22"):
        NightShiftEvent(date(2026, 3, 10), hours=Decimal(2), before_22=1)  # type: ignore[arg-type]
