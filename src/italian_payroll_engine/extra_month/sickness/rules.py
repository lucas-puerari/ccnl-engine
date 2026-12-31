"""The days of a sickness past the time it accrues the extra months.

A CCNL may accrue them "nei limiti del periodo di conservazione del posto"
(lavoro domestico art. 39 c. 3, ``SicknessCumulation.extra_months_within_comporto``):
the days past the comporto
(:mod:`~italian_payroll_engine.sickness.cumulation.past.rules`) accrue
nothing, nor do the days a certified disability adds to it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.past.rules import days_past_comporto

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["late_sickness_days"]


def late_sickness_days(
    events: Iterable[WorkEvent],
    recorded: Iterable[SicknessEpisode],
    ccnl: CCNL | None,
    worker: SicknessWorker | None = None,
) -> frozenset[date]:
    """Return the sick days that accrue no extra month.

    Args:
        events: Every event of the year, of any run.
        recorded: The episodes the opening state records.
        ccnl: The contract, whose clause ends the accrual.
        worker: The facts that select the comporto; ``None`` for none stated.

    Returns:
        The days past the comporto; empty without the clause.
    """
    work = None if ccnl is None else ccnl.work_rules
    rules = None if work is None else work.sickness_rules
    cumulation = None if rules is None else rules.cumulation
    if rules is None or cumulation is None:
        return frozenset()
    leave = cumulation.leave_past_comporto
    if not cumulation.extra_months_within_comporto and not (
        leave is not None and leave.disability_stops_extra_months
    ):
        return frozenset()
    past = days_past_comporto(events, recorded, rules, cumulation, worker)
    return past.every if cumulation.extra_months_within_comporto else past.disability
