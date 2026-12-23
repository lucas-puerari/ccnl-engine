"""Refusal of overtime hours stated as rested where the CCNL has no bank.

``OvertimeEvent.banked`` defers the pay of the hours to a rest.  Without a
bank clause in force there is no rest to defer them to and the hours are to
be paid: Turismo art. 114 bis c. 5, adopted for the life of the contract of
2014, has expired since 1 July 2024.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRuleError

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.working_time.inputs import OvertimeEvent

__all__ = ["check_banked"]


def check_banked(
    event: OvertimeEvent, bank_share: Decimal | None, hourly_amount: Decimal | None
) -> None:
    """Check that the hours the caller states as banked have a bank rule.

    Args:
        event: The overtime event.
        bank_share: Share of the premium the CCNL pays at once on banked
            hours, ``None`` without a bank for this worker.
        hourly_amount: Fixed amount of the band of the event, ``None`` for
            a percentage band.

    Raises:
        MissingRuleError: When the CCNL has no bank for the banked hours, or
            their band pays an amount and not a percentage.
    """
    if not event.banked:
        return
    if bank_share is None:
        msg = (
            "The CCNL has no overtime bank for these hours, or no longer has "
            "one: the hours are to be paid"
        )
        remedy = (
            "State the hours with banked=False; where the CCNL keeps its bank "
            "to some workers, state the facts that make the worker one of them."
        )
    elif hourly_amount is not None:
        msg = "The overtime bank of the CCNL needs a percentage band for these hours"
        remedy = "State the hours with banked=False."
    else:
        return
    raise MissingRuleError(
        msg, as_of=event.event_date, feature="overtime", remediation=remedy
    )
