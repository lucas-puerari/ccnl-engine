"""Art. 17 holiday quotas of an hourly worker, with Art. 5 and 18 accruals."""

from __future__ import annotations

import pytest

from italian_payroll_engine import (
    InvalidInputError,
)
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays

pytestmark = pytest.mark.legal_scenario


def test_invalid_holiday_count_is_rejected() -> None:
    """A negative count must not create a negative eight-hour quota."""
    with pytest.raises(InvalidInputError):
        PaidHolidayDays(-1)
