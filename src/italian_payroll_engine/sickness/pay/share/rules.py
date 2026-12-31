"""The integration of a CCNL that adds a fixed share of the pay to INPS.

Pubblici esercizi art. 250 c. 1 b): "una integrazione della indennità di
malattia corrisposta dall'INPS pari al 28 per cento della retribuzione".  The
share makes up no INPS shortfall.  A holiday of the holiday clause
(:class:`~italian_payroll_engine.sickness.holiday.models.SicknessHoliday`) reaches its
own
target: art. 131 c. 4 owes on it "una giornata di retribuzione contrattuale".
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.day.rules import SickDaySegment

__all__ = ["share_integration"]


def share_integration(
    segment: SickDaySegment, rules: SickPayRules, base: Decimal, insurer: Decimal
) -> Decimal | None:
    """Return the integration of a segment under an employer share.

    Args:
        segment: The indemnified days; a gross-basis holiday is one of its own.
        rules: The rules as far as INPS recognised the illness.
        base: The pay of the days.
        insurer: The INPS indemnity of the days.

    Returns:
        The share of the pay; on a covered holiday the higher of the share and
        what the target of the day exceeds the indemnity by; ``None`` for a CCNL
        without an employer share.
    """
    if rules.indemnity_additions is not None:
        return money(base * segment.employer_rate)
    share = rules.ccnl.employer_share
    if share is None:
        return None
    holiday = rules.ccnl.holiday
    if (
        holiday is None
        or not holiday.gross_basis
        or segment.first not in rules.holidays
    ):
        return money(base * segment.employer_rate)
    target = money(base * min(segment.worker_rate, holiday.rate))
    return max(money(base * min(segment.employer_rate, share)), target - insurer)
