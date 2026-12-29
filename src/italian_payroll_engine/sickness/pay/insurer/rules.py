"""The INPS share of the days of a sick segment, and its part of the ratei."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.base.rules import indemnified_days, weekdays_only

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["inps_share", "ratei_of"]


def inps_share(
    segment: SickDaySegment,
    base: Decimal,
    inps_base: Decimal | None,
    terms: SicknessTerms,
) -> Decimal:
    """Return the INPS share of the days of one segment.

    Returns:
        The INPS daily base times the days of the segment INPS pays, when
        known; else the CCNL pay of its units; times the INPS rate.
    """
    if inps_base is None:
        return money(base * segment.inps_rate)
    first, last = segment.first, segment.last
    holidays = (
        frozenset() if terms.holidays is None else terms.holidays.between(first, last)
    )
    days = indemnified_days(first, last, holidays, weekdays=weekdays_only(terms))
    return money(inps_base * days * segment.inps_rate)


def ratei_of(
    segment: SickDaySegment,
    inps_base: Decimal | None,
    terms: SicknessTerms,
    integration: Decimal,
    share: Decimal,
) -> Decimal:
    """Return the INPS share of a segment that stands for the extra months.

    An indemnity above the CCNL pay is the worker's, "da parte dell'azienda
    non si fara luogo ne a pagamenti ne a ritenute" (Autoscuole art. 23 D c.
    6): a segment without a top-up records nothing.  The share is the same
    when INPS pays the worker directly.

    Returns:
        ``share`` of the INPS share of the days, unrounded; zero without a
        top-up or a daily base.
    """
    if not integration or inps_base is None:
        return Decimal(0)
    return share * inps_share(segment, Decimal(0), inps_base, terms)
