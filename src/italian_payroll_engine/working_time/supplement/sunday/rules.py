"""Night hours of a Sunday sent as an ordinary night, paid below their row.

A CCNL that counts the Sundays among the festive days pays their night hours
at the row of the festive night work, also when the weekly rest falls on
another day (Federmeccanica art. 7 rows h and i).  The event of an ordinary
night cannot say whether there is that rest: the run pays the ordinary night
and names the kinds of the right event.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.facade import NightShiftEvent, ShiftWorkEvent
from italian_payroll_engine.working_time.event_kinds import HolidayWorkKind

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import HolidayWorkEvent
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

__all__ = ["SUNDAY_NIGHT_AS_ORDINARY", "sunday_night_issue"]

#: Issue of a Sunday night paid as an ordinary one.
SUNDAY_NIGHT_AS_ORDINARY = "sunday_night_paid_as_ordinary_night"
_SUNDAY = 6
_KINDS = {
    NightShiftEvent: (
        "night_work",
        HolidayWorkKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
        HolidayWorkKind.NIGHT_HOLIDAY,
    ),
    ShiftWorkEvent: (
        "shift_work",
        HolidayWorkKind.NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST,
        HolidayWorkKind.NIGHT_HOLIDAY_SHIFT,
    ),
}


def sunday_night_issue(
    event: NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent, band: SupplementBand
) -> CalculationIssue | None:
    """Return the notice of a Sunday night paid as an ordinary night.

    Args:
        event: The event as sent.
        band: The band that pays it.

    Returns:
        ``None`` on another day, for holiday work, and where the CCNL has no
        row of its own for those hours (``band.sunday_apart``).
    """
    if not band.sunday_apart or event.event_date.weekday() != _SUNDAY:
        return None
    if type(event) not in _KINDS:
        return None
    capability, with_rest, without = _KINDS[type(event)]
    return CalculationIssue(
        SUNDAY_NIGHT_AS_ORDINARY,
        f"{event.event_date.isoformat()} is a Sunday, a festive day of the CCNL, "
        f"and {type(event).__name__} pays its night hours as an ordinary night "
        f"(band {band.code}): send HolidayWorkEvent with kind {with_rest.value} "
        f"when the weekly rest falls on another day, {without.value} when it "
        "does not",
        CalculationStatus.PROVISIONAL,
        capability=capability,
        cause=IssueCause.CONDITION,
    )
