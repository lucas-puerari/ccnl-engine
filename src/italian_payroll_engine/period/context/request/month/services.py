"""The pay chains of a month whose terms change inside it."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.completion.rules import training_end
from italian_payroll_engine.compensation.change.rules import (
    MonthSegment,
    blended_segments,
    segment_shares,
)
from italian_payroll_engine.compensation.change.stretch.models import MonthChains
from italian_payroll_engine.compensation.duties.rules import terms_day, with_duties
from italian_payroll_engine.compensation.payment_day.rules import pay_until
from italian_payroll_engine.employment.contract.types import Permanent
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.context.request.chain.services import (
    base_chain,
    with_change,
)
from italian_payroll_engine.period.context.request.month.seniority.rules import (
    stretch_seniorities,
)
from italian_payroll_engine.period.context.request.net_cap.services import (
    stretch_capped,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.change.rules import MonthChange
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["month_chains", "training_end_in_month", "training_stretch"]


def training_stretch(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    kind: RunKind,
) -> MonthChains | None:
    """Return the chains of a month the apprenticeship training ends inside.

    The days up to the end are paid as an apprentice, the days after it at
    the level attained, each by its share of the payable days of the month,
    as a promotion inside the month (D.Lgs. 81/2015 art. 42 c. 4: at the end
    of the training the employment goes on as an ordinary one).  A CCNL
    without a daily quota keeps the whole month as an apprentice.

    Returns:
        The chains of the month; ``None`` when the training does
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
    paid, whole = (
        (
            base_chain(request, contract, worker_category, part_time=part_time)[0],
            base_chain(qualified, contract, worker_category, part_time=part_time)[0],
        )
        for part_time in (True, False)
    )
    _, scaling = base_chain(request, contract, worker_category)
    paid = stretch_capped(request, contract, worker_category, paid, scaling)
    month, full_time = (
        blended_segments(((before, shares[0]), (after, shares[1])))
        for before, after in (paid, whole)
    )
    before, after = paid
    return MonthChains(
        month,
        full_time,
        ((first, before), (segments[1].starts_on, after)),
        whole,
        segments,
    )


def training_end_in_month(
    request: PeriodCalculationRequest, contract: RunContract, kind: RunKind
) -> date | None:
    """Return the last day of training of an apprentice when the month runs on.

    An employment that ends with the training, or before it, has no day at the
    level attained: "Durante il periodo di preavviso continua a trovare
    applicazione la disciplina del contratto di apprendistato" (D.Lgs. 81/2015
    art. 42 c. 4; in the same words Pulizia artigianato art. 58 point 15, 2022).

    Returns:
        The day the training ends, when it ends inside the month of a
        regular or termination run before its last day and the employment goes
        on after it; ``None`` otherwise.
    """
    apprentice = request.contract_type
    if not isinstance(apprentice, Apprentice) or kind not in {
        RunKind.REGULAR,
        RunKind.TERMINATION,
    }:
        return None
    period = request.employment_period
    hired = None if period is None else period.started_on
    first = contract.tctx.competence
    end = training_end(contract.ccnl, contract.level, apprentice, hired, first)
    ended = None if period is None else period.ended_on
    if end is None or (ended is not None and ended <= end):
        return None
    last = date(first.year, first.month, monthrange(first.year, first.month)[1])
    return end if first <= end < last else None


def with_segments(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    training_end: date | None = None,
) -> MonthChains:
    """Return the chain and the full-time chain of a month paid by stretches.

    Each stretch of ``request.month_segments`` is priced at its level and
    weekly hours, with the increments of
    :func:`~italian_payroll_engine.period.context.request.month.seniority.rules.stretch_seniorities`,
    and weighs its share of the payable days of the month
    (:func:`~italian_payroll_engine.compensation.change.rules.segment_shares`).  An
    apprenticeship whose training ends on ``training_end`` adds a stretch
    from the next day, unless one starts on it, and every stretch from it
    is priced as an ordinary employment (D.Lgs. 81/2015 art. 42 c. 4).

    Returns:
        The chains of the month.
    """
    if training_end is not None:
        request = replace(
            request,
            month_segments=_with_stretch(
                request.month_segments, training_end + timedelta(days=1)
            ),
        )
    shares = segment_shares(request, contract.ccnl)
    parts, full, stretches = [], [], []
    owned = zip(  # pragma: no mutate
        request.month_segments, shares, stretch_seniorities(request), strict=True
    )
    for segment, share, seniority in owned:
        qualified = training_end is not None and segment.starts_on > training_end
        terms = replace(
            request,
            level_code=segment.level_code,
            weekly_hours=segment.weekly_hours,
            contract_type=Permanent() if qualified else request.contract_type,
            seniority=seniority,
        )
        level = replace(contract, level=contract.ccnl.level_by_code(segment.level_code))
        chain, _ = base_chain(terms, level, worker_category)
        day = segment.starts_on
        chain = with_duties(chain, terms, contract.ccnl, day)
        parts.append((chain, share))
        stretches.append((segment.starts_on, chain))
        whole, _ = base_chain(terms, level, worker_category, part_time=False)
        whole = with_duties(whole, terms, contract.ccnl, day, part_time=False)
        full.append((whole, share))
    month, full_time = (blended_segments(tuple(p)) for p in (parts, full))
    return MonthChains(
        month,
        full_time,
        tuple(stretches),
        tuple(c for c, _ in full),
        request.month_segments,
    )


def _with_stretch(
    segments: tuple[MonthSegment, ...], day: date
) -> tuple[MonthSegment, ...]:
    """Return ``segments`` with one starting on ``day``, at the terms of that day.

    Returns:
        The segments in day order; unchanged when one already starts on
        ``day``.
    """
    if any(s.starts_on == day for s in segments):
        return segments
    current = [s for s in segments if s.starts_on < day][-1]
    added = replace(current, starts_on=day)
    return tuple(sorted((*segments, added), key=lambda s: s.starts_on))


def month_chains(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    month: tuple[MonthChange | None, RunKind],
    chains: tuple[MonthlyPayChain, MonthlyPayChain],
) -> MonthChains:
    """Return the chain and full-time chain of a month paid by stretches.

    The stretches the request states, split again on the day after the
    apprenticeship training ends inside the month, each priced at the
    contract in force on its first day; else a promotion inside the month,
    else the end of the training inside it (:func:`training_stretch`);
    ``chains`` when the terms hold the whole month, with the difference for
    higher duties done in all of it.

    Returns:
        The chains of the month, with the one of each stretch.
    """
    change, kind = month
    if request.month_segments:
        end = training_end_in_month(request, contract, kind)
        return with_segments(request, contract, worker_category, end)
    if change is not None:
        return with_change(request, contract, worker_category, change, chains)
    stretch = training_stretch(request, contract, worker_category, kind)
    if stretch is not None:
        return stretch
    day, ccnl = terms_day(request, kind), contract.ccnl
    until = pay_until(
        ccnl.parameters.extra_month_pay, request.run, request.employment_period
    )
    day = day if until is None else min(day, until)
    whole, full_time = chains
    return MonthChains(
        with_duties(whole, request, ccnl, day),
        with_duties(full_time, request, ccnl, day, part_time=False),
    )
