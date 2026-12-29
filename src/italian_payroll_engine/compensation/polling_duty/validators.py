"""The days of electoral duty checked against the employment and each other."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["polling_duty_errors"]


def polling_duty_errors(
    events: Iterable[object], employment: EmploymentPeriod | None
) -> tuple[str, ...]:
    """Return why the days of electoral duty of a run are not owed.

    Returns:
        One reason per event with a day outside the employment, already in
        another such event, or worked for the employer as a
        :class:`HolidayWorkEvent`, whose pay the same day then has.
    """
    stated = tuple(events)
    worked = {e.event_date for e in stated if isinstance(e, HolidayWorkEvent)}
    errors: list[str] = []
    seen: set[date] = set()
    for event in stated:
        if not isinstance(event, PollingDutyEvent):
            continue
        name = f"PollingDutyEvent of {event.event_date}"
        outside = [
            day
            for day in event.days
            if employment is not None
            and (
                day < employment.started_on
                or (employment.ended_on is not None and day > employment.ended_on)
            )
        ]
        if outside:
            errors.append(f"{name}: {outside[0]} is outside the employment")
        twice = sorted(seen.intersection(event.days))
        if twice:
            errors.append(
                f"{name}: {twice[0]} is in another PollingDutyEvent; a day of duty "
                "is paid or rested once"
            )
        both = sorted(worked.intersection(event.days))
        if both:
            errors.append(
                f"{name}: {both[0]} is also a HolidayWorkEvent; a day is spent at "
                "the polling station or at work"
            )
        seen.update(event.days)
    return tuple(errors)
