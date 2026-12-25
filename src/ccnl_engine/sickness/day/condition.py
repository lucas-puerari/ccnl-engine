"""The CCNL conditions of a sick day: probation, service and hospital stay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.sickness.cumulation.rules import CcnlDay
    from ccnl_engine.sickness.day.models import SickPayRules

__all__ = ["day_conditions"]

_ZERO = Decimal(0)


def day_conditions(
    rules: SickPayRules, ccnl: CcnlDay, day: date, *, hospital: bool
) -> tuple[bool, Decimal]:
    """Return whether the CCNL does not pay ``day`` yet, and its stay share.

    Returns:
        The flag of a day in a probation, or before the service, the CCNL
        pays after; and the hospital share of the day, zero off a stay, on
        such a day or past the comporto.
    """
    until = rules.worker.probation_until
    not_yet = rules.ccnl.after_probation and until is not None and day <= until
    entitlement = rules.ccnl.entitlement
    if entitlement is not None:
        not_yet = not_yet or entitlement.before_service(day, rules.worker.hired_on)
    stay = rules.ccnl.hospital_employer_share
    if stay is None or not hospital or not_yet or ccnl.beyond_comporto:
        return not_yet, _ZERO
    return not_yet, stay
