"""The cumulation of a vertical part-timer, in agreed working days."""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.full_time.rules import is_vertical
from italian_payroll_engine.sickness.integration.band.models import SicknessDayBand
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.vertical.models import VerticalWeek
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )

__all__ = ["counts_agreed_days", "with_vertical_limits"]

_SHORT_WEEK = 5
_MONTHS = 12
_YEAR_DAYS = 365
#: The limits of a seniority band in calendar days.
_LIMITS = (
    "full_pay_days",
    "comporto_days",
    "serious_full_pay_days",
    "serious_comporto_days",
)


def counts_agreed_days(cumulation: SicknessCumulation, worker: SicknessWorker) -> bool:
    """Return whether the counts are of the days the worker agreed to work.

    Returns:
        Whether the CCNL has limits for a vertical part time and the worker
        states a pattern of one; ``False`` for a cap of calendar days.
    """
    rule = cumulation.vertical
    table = rule is not None and rule.weeks is not None
    return table and is_vertical(worker.work_pattern, worker.week_days)


def _capped(cumulation: SicknessCumulation, share: Decimal) -> SicknessCumulation:
    """Return the cumulation whose comporto is at most ``share`` of a year.

    Returns:
        The seniority bands with the comporto, and the days it pays, cut there.
    """
    most = int(share * _YEAR_DAYS)
    bands = tuple(
        band.model_copy(
            update={
                "comporto_days": min(band.comporto_days, most),
                "steps": tuple(
                    step.model_copy(update={"day_from": min(step.day_from, most + 1)})
                    for step in band.steps
                ),
            }
        )
        for band in cumulation.bands
    )
    return cumulation.model_copy(update={"bands": bands})


def _share(worker: SicknessWorker) -> Decimal:
    """Return the hours of the worker over those of a full time.

    Returns:
        The share of the week, times the months of the year worked.
    """
    pattern = worker.work_pattern
    months = None if pattern is None else pattern.months
    share = worker.hours_share
    return share if months is None else share * len(months) / _MONTHS


def _days(days: int, share: Decimal | Fraction) -> int:
    """Return ``days`` in proportion, the whole days a count can reach.

    Returns:
        The whole part, as the first count past 77.4 days is 78; at least
        one day.
    """
    return max(int(days * share), 1)


def _of_days_worked(
    cumulation: SicknessCumulation, worker: SicknessWorker
) -> SicknessCumulation:
    """Return the cumulation in proportion to the days and months worked.

    Returns:
        The seniority bands with every limit in calendar days cut to the days
        worked over those of the full-time week, whatever their hours.
    """
    pattern = present(worker.work_pattern)
    share = Fraction(
        _MONTHS if pattern.months is None else len(pattern.months), _MONTHS
    )
    if pattern.weekday_hours is not None:
        worked = sum(1 for hours in pattern.weekday_hours if hours)
        share *= min(Fraction(worked, worker.week_days or _SHORT_WEEK), Fraction(1))
    bands = tuple(
        band.model_copy(
            update={
                name: _days(limit, share)
                for name in _LIMITS
                if (limit := getattr(band, name)) is not None
            }
        )
        for band in cumulation.bands
    )
    return cumulation.model_copy(update={"bands": bands})


def proportional_limit(
    cumulation: SicknessCumulation, worker: SicknessWorker, limit: int
) -> int:
    """Scale job protection independently of lookback and pay bands.

    Returns:
        The proportional calendar ceiling for an eligible vertical schedule.
    """
    if cumulation.vertical_comporto_proportion is None or not is_vertical(
        worker.work_pattern, worker.week_days
    ):
        return limit
    return _days(limit, _share(worker))


def with_vertical_limits(
    cumulation: SicknessCumulation, worker: SicknessWorker
) -> SicknessCumulation:
    """Return the cumulation with the limits of a vertical part time.

    The other durations the CCNL states in calendar days, the comporto of a
    fixed-term contract and the days a disability adds, take the rate the
    table gives the days paid whole (129 or 154 for 180).

    Returns:
        ``cumulation`` itself for any other worker.
    """
    rule = cumulation.vertical
    if rule is None or not is_vertical(worker.work_pattern, worker.week_days):
        return cumulation
    if rule.days_worked:
        return _of_days_worked(cumulation, worker)
    if rule.weeks is None:
        return _capped(cumulation, present(rule.year_share))
    share = _share(worker)
    week: VerticalWeek = rule.weeks[(worker.week_days or _SHORT_WEEK) - _SHORT_WEEK]
    band = cumulation.bands[0]
    rate = share * week.full_pay_days / band.full_pay_days
    full = _days(week.full_pay_days, share)
    paid = max(_days(week.full_pay_days + week.reduced_days, share), full)
    comporto = max(_days(week.comporto_days, share), paid)
    after = SicknessDayBand(day_from=paid + 1, integration_rate=Decimal(0))
    update: dict[str, object] = {
        "bands": (
            band.model_copy(
                update={
                    "full_pay_days": full,
                    "comporto_days": comporto,
                    "steps": (after,),
                }
            ),
        )
    }
    months, term = worker.contract_months, cumulation.fixed_term_comporto_share
    if term is not None and months is not None:
        update["fixed_term_comporto_share"] = None
        update["fixed_term_comporto_days"] = _days(term.days(months), rate)
    if cumulation.disability is not None:
        update["disability"] = cumulation.disability.scaled(rate)
    return cumulation.model_copy(update=update)
