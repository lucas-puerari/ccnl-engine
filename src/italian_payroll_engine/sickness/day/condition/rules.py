"""The CCNL conditions of a sick day: probation, service and hospital stay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
    from italian_payroll_engine.sickness.day.models import SickPayRules

__all__ = ["day_conditions", "in_probation", "starts_after_probation"]

_ZERO = Decimal(0)


def starts_after_probation(rules: SickPayRules) -> bool:
    """Return whether the CCNL pays this worker only after the probation.

    Returns:
        False for a clause of the apprentices alone and another contract.
    """
    scope = rules.ccnl.after_probation
    return rules.worker.apprentice if scope == "apprentices" else scope


def in_probation(rules: SickPayRules, day: date) -> bool:
    """Return whether ``day`` is in a probation the CCNL treatment starts after.

    Returns:
        False when the CCNL has no such condition or its end is not stated.
    """
    until = rules.worker.probation_until
    return starts_after_probation(rules) and until is not None and day <= until


def day_conditions(
    rules: SickPayRules, ccnl: CcnlDay, day: date, *, hospital: bool
) -> tuple[bool, Decimal]:
    """Return whether the CCNL does not pay ``day`` yet, and its stay share.

    Returns:
        The flag of a day in a probation, or before the service, the CCNL
        pays after; and the hospital share of the day, zero off a stay, on
        such a day or past the comporto.
    """
    not_yet = in_probation(rules, day)
    entitlement = rules.ccnl.entitlement
    if entitlement is not None:
        not_yet = not_yet or entitlement.before_service(day, rules.worker.hired_on)
    stay = rules.ccnl.hospital_employer_share
    if stay is None or not hospital or not_yet or ccnl.beyond_comporto:
        return not_yet, _ZERO
    return not_yet, stay
