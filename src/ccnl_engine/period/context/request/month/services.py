"""The pay chains of a month whose terms change inside it."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.apprenticeship.completion import training_end
from ccnl_engine.compensation.change.rules import (
    MonthSegment,
    blended_segments,
    segment_shares,
)
from ccnl_engine.employment.contract.types import Permanent
from ccnl_engine.employment.inputs import Apprentice
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.period.context.request.chain import (
    base_chain,
    with_change,
    with_segments,
)
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.compensation.change.rules import MonthChange
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.period.context.agreement.services import RunContract
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["month_chains", "training_end_in_month", "training_stretch"]


def training_stretch(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    kind: RunKind,
) -> tuple[MonthlyPayChain, MonthlyPayChain] | None:
    """Return the chains of a month the apprenticeship training ends inside.

    The days up to the end are paid as an apprentice, the days after it at
    the level attained, each by its share of the payable days of the month,
    as a promotion inside the month (D.Lgs. 81/2015 art. 42 c. 4: at the end
    of the training the employment goes on as an ordinary one).  A CCNL
    without a daily quota keeps the whole month as an apprentice.

    Returns:
        The chain and the full-time chain; ``None`` when the training does
        not end inside the month of a regular or termination run, or the
        month already has stretches of its own.
    """
    end = training_end_in_month(request, contract, kind)
    if end is None or request.month_segments:
        return None
    first = contract.tctx.competence
    segments = (
        MonthSegment(first, request.level_code, request.weekly_hours),
        MonthSegment(end + timedelta(days=1), request.level_code, request.weekly_hours),
    )
    try:
        shares = segment_shares(
            replace(request, month_segments=segments), contract.ccnl
        )
    except InvalidInputError:
        return None
    qualified = replace(request, contract_type=Permanent())
    chains = []
    for part_time in (True, False):
        parts = (
            (
                base_chain(request, contract, worker_category, part_time=part_time)[0],
                shares[0],
            ),
            (
                base_chain(qualified, contract, worker_category, part_time=part_time)[
                    0
                ],
                shares[1],
            ),
        )
        chains.append(blended_segments(parts))
    return chains[0], chains[1]


def training_end_in_month(
    request: PeriodCalculationRequest, contract: RunContract, kind: RunKind
) -> date | None:
    """Return the last day of training of an apprentice when the month runs on.

    Returns:
        The day the training ends, when it ends inside the month of a
        regular or termination run before its last day; ``None`` otherwise.
    """
    apprentice = request.contract_type
    if not isinstance(apprentice, Apprentice) or kind not in {
        RunKind.REGULAR,
        RunKind.TERMINATION,
    }:
        return None
    period = request.employment_period
    hired = None if period is None else period.started_on
    end = training_end(contract.ccnl, contract.level, apprentice, hired)
    first = contract.tctx.competence
    last = date(first.year, first.month, monthrange(first.year, first.month)[1])
    return end if end is not None and first <= end < last else None


def month_chains(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    month: tuple[MonthChange | None, RunKind],
    chains: tuple[MonthlyPayChain, MonthlyPayChain],
) -> tuple[MonthlyPayChain, MonthlyPayChain]:
    """Return the chain and full-time chain of a month paid by stretches.

    The stretches the request states, split again on the day after the
    apprenticeship training ends inside the month, each priced at the
    contract in force on its first day; else a promotion inside the month,
    else the end of the training inside it (:func:`training_stretch`);
    ``chains`` when the terms hold the whole month.

    Returns:
        The chain and the full-time chain of the month.
    """
    change, kind = month
    if request.month_segments:
        end = training_end_in_month(request, contract, kind)
        return with_segments(request, contract, worker_category, end)
    if change is not None:
        return with_change(request, contract, worker_category, change, chains)
    stretch = training_stretch(request, contract, worker_category, kind)
    return chains if stretch is None else stretch
