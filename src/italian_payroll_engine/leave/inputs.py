"""Leave-taken event: paid leave the worker took in the period."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.amount.policies import in_engine_context
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.validators import (
    parse_enum,
    require_date,
    require_decimal,
    require_instance,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

__all__ = ["FerieDonation", "LeaveTakenEvent", "ferie_days_taken"]

_FEATURE = "leave"
_DONATION = "LeaveTakenEvent.donation"
_ZERO = Decimal(0)


@dataclass(frozen=True)
class FerieDonation:
    """Employer-approved annual receipts and use of donated working days.

    Use the year of receipt even if the authorised need continues later.
    Supply gross receipts for that year, prior use against those receipts,
    and, when the need ends, the unused days returned to the donors (zero
    if fully used). While the need continues, leave ``returned`` unset.
    The employer tracks eligibility, allocates days and reconciles donors'
    opening ferie balances. Donated days never become cashable ferie of
    the recipient.
    """

    received: Decimal
    used_before: Decimal
    returned: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("received", "used_before", "returned"):
            require_decimal(
                getattr(self, name),
                f"FerieDonation.{name}",
                feature=_FEATURE,
                minimum=_ZERO,
                optional=name == "returned",
            )

    @in_engine_context
    def check_usage(self, used: Decimal, *, annual_limit: int) -> None:
        """Check cumulative use and reconcile the unused part on closure.

        Raises:
            InvalidInputError: When the annual receipts exceed the limit,
                the run uses more than remains, or the return does not match.
        """
        require_decimal(used, "FerieDonation.used", feature=_FEATURE, minimum=_ZERO)
        if self.received > annual_limit:
            msg = f"donated ferie exceeds the annual limit of {annual_limit} days"
            raise InvalidInputError(msg, field=_DONATION, feature=_FEATURE)
        remaining = self.received - self.used_before
        if used > remaining:
            msg = f"only {remaining} donated days remain before this run"
            raise InvalidInputError(msg, field=_DONATION, feature=_FEATURE)
        unused = remaining - used
        if self.returned is not None and self.returned != unused:
            msg = f"return the unused {unused} day(s) to the donors when the need ends"
            raise InvalidInputError(msg, field=_DONATION, feature=_FEATURE)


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
        donation: Annual statement for ferie taken from a donation instead of
            personal accrual. Enter only approved use after exhausting the
            personal leave and time off required by the agreement.
    """

    event_date: date
    bucket: LeaveBucket
    quantity: Decimal
    donation: FerieDonation | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, "LeaveTakenEvent.event_date", feature=_FEATURE)
        bucket = parse_enum(
            self.bucket, LeaveBucket, "LeaveTakenEvent.bucket", feature=_FEATURE
        )
        object.__setattr__(self, "bucket", bucket)
        require_decimal(
            self.quantity, "LeaveTakenEvent.quantity", feature=_FEATURE, positive=True
        )
        if self.donation is not None:
            require_instance(self.donation, FerieDonation, _DONATION, feature=_FEATURE)
            if bucket is not LeaveBucket.FERIE:
                msg = "donated days can only be used for ferie"
                raise InvalidInputError(msg, field=_DONATION, feature=_FEATURE)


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
