"""What a weather stop accepts, and how it reads its month."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.absence.insured.weather.inputs import (
    FEATURE,
    WeatherStopDay,
    WeatherStopEvent,
)
from italian_payroll_engine.absence.insured.weather.validators import (
    weather_stop_errors,
)
from italian_payroll_engine.errors import InvalidInputError

_DAY = WeatherStopDay(date(2026, 3, 3), Decimal(8), Decimal(3))
_NEXT = WeatherStopDay(date(2026, 3, 5), Decimal("2.5"))


def test_the_stops_of_a_month() -> None:
    """Two days, 10.5 hours, within the month and not within half of it."""
    event = WeatherStopEvent([_DAY, _NEXT])  # type: ignore[arg-type]
    assert event.days == (_DAY, _NEXT)
    assert event.event_date == date(2026, 3, 3)
    assert event.hours == Decimal("10.5")
    assert event.pending_hours == 0
    span = (date(2026, 3, 3), date(2026, 3, 5))
    assert event.within(*span) == span
    assert event.within(date(2026, 3, 4), date(2026, 3, 31)) is None
    assert event.within(date(2026, 3, 1), date(2026, 3, 4)) is None


@pytest.mark.parametrize("site", [Decimal(0), Decimal(24), None])
def test_a_day_holds_from_none_to_all_of_its_hours_on_the_site(
    site: Decimal | None,
) -> None:
    """24 hours is the longest stop of a day."""
    assert WeatherStopDay(date(2026, 3, 3), Decimal(24), site).on_site == site


@pytest.mark.parametrize(
    ("hours", "site", "field"),
    [
        (Decimal(0), None, "WeatherStopDay.hours"),
        (Decimal(25), None, "WeatherStopDay.hours"),
        (Decimal(4), Decimal(-1), "WeatherStopDay.on_site"),
        (Decimal(4), Decimal(5), "WeatherStopDay.on_site"),
    ],
)
def test_rejects_hours_out_of_the_day(
    hours: Decimal, site: Decimal | None, field: str
) -> None:
    """The hours on the site are among those of the stop."""
    with pytest.raises(InvalidInputError, match=field) as error:
        WeatherStopDay(date(2026, 3, 3), hours, site)
    assert (error.value.field, error.value.feature) == (field, FEATURE)


def test_rejects_a_day_that_is_not_a_date() -> None:
    """The month is read from the days."""
    with pytest.raises(InvalidInputError, match=r"WeatherStopDay\.day"):
        WeatherStopDay("2026-03-03", Decimal(8))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("days", "reason"),
    [
        ((), "at least a day"),
        ((_NEXT, _DAY), "in order"),
        ((_DAY, _DAY), "each once"),
        ((_DAY, WeatherStopDay(date(2026, 4, 1), Decimal(8))), "of one month"),
        ((_DAY, WeatherStopDay(date(2027, 3, 1), Decimal(8))), "of one month"),
    ],
)
def test_rejects_days_that_are_not_those_of_a_month(
    days: tuple[WeatherStopDay, ...], reason: str
) -> None:
    """One event holds the stops of one month."""
    with pytest.raises(InvalidInputError, match=reason) as error:
        WeatherStopEvent(days)
    assert error.value.field == "WeatherStopEvent.days"


def test_rejects_pending_hours_below_zero() -> None:
    """Hours of earlier months are a count."""
    with pytest.raises(InvalidInputError, match="pending_hours"):
        WeatherStopEvent((_DAY,), Decimal(-1))


def test_a_run_holds_one_event() -> None:
    """The 150 hours are of the month: two events would take them twice."""
    event = WeatherStopEvent((_DAY,))
    assert weather_stop_errors(("other", event)) == ()
    assert weather_stop_errors((event, WeatherStopEvent((_NEXT,)))) == (
        "2 WeatherStopEvent in one run: state its days in one event",
    )


@pytest.mark.parametrize(
    ("facts", "reason"),
    [
        ({"days_in_year": -1}, r"WeatherStopEvent\.days_in_year"),
        ({"days_in_year": "3"}, r"WeatherStopEvent\.days_in_year"),
        ({"other_cause": 1}, r"WeatherStopEvent\.other_cause"),
        ({"daily_pay_before": 50}, r"WeatherStopEvent\.daily_pay_before"),
        ({"daily_pay_before": Decimal(0)}, r"WeatherStopEvent\.daily_pay_before"),
    ],
    ids=["below-zero", "text", "number", "no-decimal", "no-pay"],
)
def test_rejects_the_facts_of_a_farm(facts: dict[str, Any], reason: str) -> None:
    """A whole number from zero and a bool; the days may be not stated."""
    with pytest.raises(InvalidInputError, match=reason) as error:
        WeatherStopEvent((_DAY,), **facts)
    assert error.value.feature == "weather_stop"


def test_the_facts_of_a_farm_not_stated() -> None:
    """The days of the year are unknown and the cause is the weather."""
    event = WeatherStopEvent((_DAY,))
    assert (event.days_in_year, event.other_cause) == (None, False)
    assert event.daily_pay_before is None
    assert WeatherStopEvent((_DAY,), days_in_year=0).days_in_year == 0
