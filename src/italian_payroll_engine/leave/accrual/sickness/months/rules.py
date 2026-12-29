"""Whole calendar months of sickness for the annual ferie reduction."""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["sick_month_adjustment", "sick_month_notice"]

SICKNESS_HISTORY = "leave_sickness_history_unknown"


def _whole_months(ctx: RunContext) -> int:
    """Count fully covered months from January through the competence month.

    Returns:
        The number of calendar months covered by the union of recorded and
        current sick episodes, without double counting overlapping episodes.
    """
    period = ctx.request.period_id
    episodes: Iterable[SicknessEpisode] = (
        *ctx.opening.accrual.sickness_episodes,
        *(e for e in ctx.request.events if isinstance(e, SicknessEpisode)),
    )
    count = 0
    for month in range(1, period.month + 1):
        first = date(period.year, month, 1)
        last = date(period.year, month, calendar.monthrange(period.year, month)[1])
        covered = {
            date.fromordinal(ordinal)
            for e in episodes
            for ordinal in range(
                max(first, e.started_on).toordinal(),
                min(last, e.ended_on).toordinal() + 1,
            )
        }
        count += len(covered) == (last - first).days + 1
    return count


def sick_month_adjustment(ctx: RunContext) -> Decimal:
    """Return twelfths removed this month, including the December clawback.

    Returns:
        Zero for a month not wholly sick or among the first six whole sick
        months; minus one thereafter, and minus six more if all twelve months
        were wholly sick at December. Unknown prior months do not count.
    """
    period = ctx.request.period_id
    total = _whole_months(ctx)
    if total <= 6:
        return Decimal(0)
    first = date(period.year, period.month, 1)
    last = date(
        period.year, period.month, calendar.monthrange(period.year, period.month)[1]
    )
    episodes = (
        *ctx.opening.accrual.sickness_episodes,
        *(e for e in ctx.request.events if isinstance(e, SicknessEpisode)),
    )
    current = all(
        any(e.started_on <= day <= e.ended_on for e in episodes)
        for day in (
            date.fromordinal(n) for n in range(first.toordinal(), last.toordinal() + 1)
        )
    )
    return (
        Decimal(-1 - (6 if period.month == 12 and total == 12 else 0))
        if current
        else Decimal(0)
    )


def sick_month_notice(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Report missing earlier sickness history without blocking the run.

    Returns:
        A final nonblocking notice when the recorded episodes do not cover
        the whole competence year up to this month.
    """
    start = ctx.opening.accrual.sickness_known_from
    if ctx.opening.history_known and (
        start is None or start <= date(ctx.cp.year, 1, 1)
    ):
        return ()
    return (
        CalculationIssue(
            code=SICKNESS_HISTORY,
            message=(
                "Earlier sickness history is unknown; only recorded whole months "
                "count toward the six-month ferie protection."
            ),
            status=CalculationStatus.FINAL,
            capability="leave",
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )
