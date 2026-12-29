"""The day of an absent member of the crew, as the caller states it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import require_date, require_decimal, require_int

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

__all__ = ["FEATURE", "AbsentTeammateEvent"]

#: Capability of the shared pay.
FEATURE = "absent_teammate"
_NAME = "AbsentTeammateEvent"


@dataclass(frozen=True)
class AbsentTeammateEvent:
    """A day on which the crew did the work of an absent member.

    The pay the absent member would have had for the day is shared in equal
    parts among those who did the work (Federmeccanica, steel plants, Title II
    art. 9).  The same absence can be shared for the day it starts on only: a
    second day of it is refused by the CCNL, not by the run, which does not
    know the member.

    Attributes:
        event_date: The day.
        absent_pay: Gross pay (retribuzione globale di fatto) the absent
            member would have had for it; above 0.
        sharers: Members of the crew who did the work, this worker included;
            at least 1.
    """

    event_date: date
    absent_pay: Decimal
    sharers: int

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, f"{_NAME}.event_date", feature=FEATURE)
        require_decimal(
            self.absent_pay, f"{_NAME}.absent_pay", feature=FEATURE, positive=True
        )
        require_int(self.sharers, f"{_NAME}.sharers", feature=FEATURE, minimum=1)
