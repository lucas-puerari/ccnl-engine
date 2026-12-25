"""The cumulation of a vertical part-timer, in agreed working days."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.employment.full_time.rules import is_vertical
from ccnl_engine.sickness.integration.band.models import SicknessDayBand

if TYPE_CHECKING:
    from ccnl_engine.sickness.cumulation.vertical.models import VerticalWeek
    from ccnl_engine.sickness.cumulation.worker import SicknessWorker
    from ccnl_engine.sickness.integration.cumulation import SicknessCumulation

__all__ = ["counts_agreed_days", "with_vertical_limits"]

_SHORT_WEEK = 5
_MONTHS = 12


def counts_agreed_days(cumulation: SicknessCumulation, worker: SicknessWorker) -> bool:
    """Return whether the counts are of the days the worker agreed to work.

    Returns:
        Whether the CCNL has limits for a vertical part time and the worker
        states a pattern of one.
    """
    return cumulation.vertical is not None and is_vertical(
        worker.work_pattern, worker.week_days
    )


def _share(worker: SicknessWorker) -> Decimal:
    """Return the hours of the worker over those of a full time.

    Returns:
        The share of the week, times the months of the year worked.
    """
    pattern = worker.work_pattern
    months = None if pattern is None else pattern.months
    share = worker.hours_share
    return share if months is None else share * len(months) / _MONTHS


def _days(days: int, share: Decimal) -> int:
    """Return ``days`` in proportion, the whole days a count can reach.

    Returns:
        The whole part, as the first count past 77.4 days is 78; at least
        one day.
    """
    return max(int(days * share), 1)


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
    if rule is None or not counts_agreed_days(cumulation, worker):
        return cumulation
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
