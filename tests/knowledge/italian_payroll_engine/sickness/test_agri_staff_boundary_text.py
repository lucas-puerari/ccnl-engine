"""Art. 39 A: three months full plus three months half, not an extra day."""

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from tests.knowledge.italian_payroll_engine.sickness.test_seniority_thresholds import (
    _months,
    _ten_days,
)

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def test_last_half_pay_day_is_day_180() -> None:
    """At EUR 100/day, day 180 pays EUR 50, day 181 pays EUR 0."""
    paid = _ten_days(
        "impiegati-tecnici-agricoli", WorkerCategory.IMPIEGATO, _months(0), 180
    )
    assert paid == 50
