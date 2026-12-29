"""Check the weather stops of a run against each other."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.weather.inputs import WeatherStopEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__ = ["weather_stop_errors"]


def weather_stop_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Return why a run cannot hold the weather stops of ``events``.

    The hours the employer advances are counted over the month: two events
    would each take them whole.

    Returns:
        One reason when the run states more than one event, else none.
    """
    stops = sum(1 for e in events if isinstance(e, WeatherStopEvent))
    if stops <= 1:
        return ()
    return (f"{stops} WeatherStopEvent in one run: state its days in one event",)
