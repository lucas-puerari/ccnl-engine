"""A call back to work after the working hours, as the caller states it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import require_bool, require_date

if TYPE_CHECKING:
    from datetime import date

__all__ = ["CallBackEvent"]

_FEATURE = "overtime"
_NAME = "CallBackEvent"


@dataclass(frozen=True)
class CallBackEvent:
    """One sudden call to overtime after the worker has left the workplace.

    Edilizia ANCE art. 54: "occasionalmente ed improvvisamente una prestazione
    straordinaria, dopo che questi abbia lasciato l'ufficio o il cantiere al
    termine del proprio orario normale".  The event pays what the CCNL adds to
    the overtime; the hours worked are an ``OvertimeEvent`` of their own.

    Attributes:
        event_date: Day of the call.
        at_night: Whether the work was done in the night hours of the CCNL.

    Raises:
        InvalidInputError: When a field is not of its type.
    """

    event_date: date
    at_night: bool = False

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, f"{_NAME}.event_date", feature=_FEATURE)
        require_bool(self.at_night, f"{_NAME}.at_night", feature=_FEATURE)
