"""The TFR advances of a run checked against the employment."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["tfr_advance_errors"]


def tfr_advance_errors(
    events: Iterable[object], employment: EmploymentPeriod | None
) -> tuple[str, ...]:
    """Return why a TFR advance does not fall in the employment.

    Returns:
        One reason per advance dated before the hire or after the end;
        empty when the employment period is not tracked.
    """
    if employment is None:
        return ()
    first, last = employment.started_on, employment.ended_on
    return tuple(
        f"TfrAdvanceEvent of {event.event_date} is outside the employment "
        f"({first} to {last}): an advance is paid while the employment lasts"
        for event in events
        if isinstance(event, TfrAdvanceEvent)
        and (event.event_date < first or (last is not None and event.event_date > last))
    )
