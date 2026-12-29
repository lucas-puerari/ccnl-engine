"""Leave-taken event: paid leave the worker took in the period."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.validators import parse_enum, require_date, require_decimal

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

__all__ = ["LeaveTakenEvent", "ferie_days_taken"]

_FEATURE = "leave"


@dataclass(frozen=True)
class LeaveTakenEvent:
    """Paid leave taken in the period, in the unit of its bucket.

    The time off is paid at the normal rate: the monthly pay of the period
    already holds it, so the event adds no pay and deducts none; it
    consumes the balance of its bucket
    (:class:`~italian_payroll_engine.leave.balance.models.LeaveAccount`).  An unpaid
    absence is an :class:`~italian_payroll_engine.absence.inputs.AbsenceEvent`.

    Attributes:
        event_date: First day of the leave, within the period.
        bucket: Bucket the leave is taken from.
        quantity: Working days of ferie, on the week of the CCNL (six days
            for a CCNL that counts the week on six whatever the schedule),
            or the days or hours of a permit bucket, in its unit
            (:attr:`~italian_payroll_engine.leave.types.LeaveBucket.unit`).  Must be >
            0.
    """

    event_date: date
    bucket: LeaveBucket
    quantity: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, "LeaveTakenEvent.event_date", feature=_FEATURE)
        bucket = parse_enum(
            self.bucket, LeaveBucket, "LeaveTakenEvent.bucket", feature=_FEATURE
        )
        object.__setattr__(self, "bucket", bucket)
        require_decimal(
            self.quantity, "LeaveTakenEvent.quantity", feature=_FEATURE, positive=True
        )


def ferie_days_taken(events: Iterable[object]) -> Decimal:
    """Return the working days of ferie taken in the events of a run.

    Returns:
        The sum of the quantities taken from the ferie, zero without any.
    """
    return sum(
        (
            event.quantity
            for event in events
            if isinstance(event, LeaveTakenEvent) and event.bucket is LeaveBucket.FERIE
        ),
        Decimal(0),
    )
