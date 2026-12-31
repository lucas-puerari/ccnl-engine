"""The months of a sickness-pay tier: of 30 days, or of the calendar."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.integration.tier.models import SicknessTier

_ZERO = Decimal(0)


def _days(tier: SicknessTier, started_on: date | None) -> list[int]:
    return [i for i in range(1, 400) if tier.holds(i, started_on)]


def test_months_of_30_days() -> None:
    """The second and third month are days 31 to 90 whatever the start."""
    tier = SicknessTier(month_from=2, month_until=4, integration_rate=_ZERO)

    assert not tier.calendar_months
    assert _days(tier, None) == list(range(31, 91))
    assert _days(tier, date(2026, 1, 9)) == list(range(31, 91))


@pytest.mark.parametrize(
    ("started_on", "last_day"),
    [
        pytest.param(date(2026, 1, 9), date(2026, 7, 8), id="mid-month"),
        pytest.param(date(2026, 3, 1), date(2026, 8, 31), id="first-of-the-month"),
        pytest.param(date(2026, 3, 31), date(2026, 9, 30), id="no-31-september"),
        pytest.param(date(2026, 8, 31), date(2027, 2, 28), id="no-31-february"),
        pytest.param(date(2026, 8, 28), date(2027, 2, 27), id="28-february"),
    ],
)
def test_six_months_of_the_calendar(started_on: date, last_day: date) -> None:
    """The seventh month starts the day after the sixth ends."""
    tier = SicknessTier(month_from=7, integration_rate=_ZERO, calendar_months=True)

    first = _days(tier, started_on)[0]

    assert started_on + timedelta(days=first - 1) == last_day + timedelta(days=1)
    assert first > 181


def test_a_calendar_tier_that_ends() -> None:
    """From 9 January the second and third month are 9 February to 8 April."""
    tier = SicknessTier(
        month_from=2, month_until=4, integration_rate=_ZERO, calendar_months=True
    )

    assert _days(tier, date(2026, 1, 9)) == list(range(32, 91))


def test_days_that_add_up_keep_months_of_30() -> None:
    """Without one first day the months of the calendar are not known."""
    tier = SicknessTier(month_from=7, integration_rate=_ZERO, calendar_months=True)

    assert _days(tier, None)[0] == 181
