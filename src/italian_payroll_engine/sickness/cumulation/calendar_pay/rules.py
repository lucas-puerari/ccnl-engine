"""An annual full-pay guarantee parallel to the ordinary sickness bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.calendar_pay.models import (
        CalendarFullPay,
    )
    from italian_payroll_engine.sickness.models import SicknessEpisode


def calendar_pay_rate(
    rule: CalendarFullPay | None,
    episode: SicknessEpisode,
    earlier: tuple[SicknessEpisode, ...],
    day: date,
    ordinary_rate: Decimal,
) -> Decimal:
    """Return the greater of the eligible calendar-year and ordinary targets.

    Returns:
        The unchanged ordinary rate outside the guarantee, full pay within it.
    """
    if rule is None or episode.inps_recognized is not True or ordinary_rate >= 1:
        return ordinary_rate
    start = date(day.year, 1, 1)
    used = sum(
        (last - first).days + 1
        for recorded in (*earlier, episode)
        if recorded.inps_recognized is True
        if (span := recorded.within(start, day)) is not None
        for first, last in (span,)
    )
    return Decimal(1) if used <= rule.days else ordinary_rate
