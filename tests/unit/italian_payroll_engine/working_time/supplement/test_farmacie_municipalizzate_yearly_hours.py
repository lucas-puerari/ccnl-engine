"""Farmacie municipalizzate art. 13 cc. 3-3 bis: Sunday and holiday by yearly hours.

Before the renewal of 15 September 2026, 20% and 50% past the first 80 hours
of the calendar year; from it, 40% and 60% past the first 96.  The event
states which side of the threshold its hours are on (service): the rate
beyond is 2.5 times the rate within until 14 September 2026, 1.5 times from
15 September.  The trasferta (art. 26 c. 3 c) pays 1.5% of the monthly pay
only for a night away.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent


def test_the_service_of_a_holiday_must_be_a_code() -> None:
    """A blank service is rejected."""
    with pytest.raises(InvalidInputError, match=r"HolidayWorkEvent\.service"):
        HolidayWorkEvent(date(2026, 10, 4), hours=Decimal(8), service=" ")
