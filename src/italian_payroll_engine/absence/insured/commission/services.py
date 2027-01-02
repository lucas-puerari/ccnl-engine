"""The days away whose pay holds no commissions, for the monthly minimum.

A worker paid by commission has a minimum each month, "tutte le volte che tale
minimo, tra stipendio e provvigione, non sia raggiunto" (Commercio art. 221).  The
days of an absence paid on the average commissions count towards it, or the
minimum would pay them again; a day paid without them does not:

- a sick day nobody pays (a waiting day left unpaid, the days past the comporto);
- a day the insurer alone pays, without a base the run can compute the indemnity
  on: it is then computed on the fixed pay of the run.

A day the employer pays at a lower rate (75% of a sickness, 60% of the waiting
days of an injury) counts whole: what it lacks is the rate of its own clause.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.count.rules import counted_from
from italian_payroll_engine.absence.insured.injury.integration.rules import (
    tops_up,
    worker_rules,
)
from italian_payroll_engine.absence.insured.maternity.base.rules import (
    maternity_daily_base,
)
from italian_payroll_engine.absence.insured.maternity.rules import top_up_of_category
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.event.facade import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.sickness.cure.rules import cure_terms
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.handlers import _span as episode_span
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.variable_pay.commission.rules import monthly_commission
from italian_payroll_engine.variable_pay.commission.window.rules import Window

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import date

    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["days_without_commissions"]

_ZERO = Decimal(0)
#: Monthly payments of a year: any number tells whether a base can be computed.
_MONTHS = Decimal(12)
_INSURED = (MaternityLeaveEvent, PaternityLeaveEvent, WorkInjuryEvent)


def _span(first: date, last: date) -> Iterator[date]:
    """Yield every date from ``first`` to ``last``.

    Yields:
        Both ends included.
    """
    for step in range((last - first).days + 1):
        yield first + timedelta(days=step)


def _holds(segment: SickDaySegment, *, excluded: bool, base: Decimal | None) -> bool:
    """Whether the pay of a sick day holds the commissions.

    Returns:
        True when the employer pays a part of the day, or INPS pays it on the
        ``base`` stated.
    """
    if segment.kind is SickDayKind.FIXED_TERM_LIMIT:
        return False
    if segment.inps_rate > _ZERO and base is not None:
        return True
    if excluded or segment.kind is SickDayKind.BEYOND_COMPORTO:
        return False
    return segment.ccnl_rate is None and segment.worker_rate > segment.inps_rate


def _unheld(pay: EpisodePay, *, excluded: bool) -> Iterator[date]:
    """Yield the days of an episode whose pay holds no commissions.

    Yields:
        Those of the segments without them (:func:`_holds`).
    """
    for segment in pay.segments:
        if not _holds(segment, excluded=excluded, base=pay.inps_base):
            yield from _span(segment.first, segment.last)


def _sick_days(
    episodes: tuple[SicknessEpisode, ...], terms: SicknessTerms
) -> Iterator[date]:
    """Yield the sick days of the run paid without commissions.

    Yields:
        Those of each episode, after the ones of the run before it.
    """
    for episode in episodes:
        own = cure_terms(terms, episode)
        span = episode_span(episode, own)
        pay = episode_pay(episode, span, own)
        rules = own.rules
        yield from (
            ()
            if pay is None or rules is None
            else _unheld(
                pay, excluded=rules.ccnl.apprentices_excluded and own.apprentice
            )
        )
        history = SicknessHistory(terms.history.with_episode(episode.through(span[1])))
        terms = replace(terms, history=history)


def _injury_days(event: WorkInjuryEvent, terms: InsuredTerms) -> Iterator[date]:
    """Yield the days of an injury INAIL alone pays.

    Yields:
        The days after the waiting period without a top-up of the CCNL.
    """
    clause = None if terms.rules is None else terms.rules.injury
    rules = (
        None
        if clause is None
        else worker_rules(
            clause, terms, event.injury_on, event.top_up_days_in_year or 0
        )
    )
    waiting = event.injury_on + timedelta(days=terms.injury_rates.carenza_days)
    owed = rules is not None and bool(
        rules.integration_bands or rules.integration_rate is not None
    )
    for day in _span(waiting + timedelta(days=1), event.ended_on):
        if rules is None or not owed or not tops_up(rules, event.injury_on, day):
            yield day


def _computable(base: InpsSicknessBase | None, terms: InsuredTerms) -> bool:
    """Whether the run computes the indemnity on the pay of the month before.

    Returns:
        False without that pay, or for a category whose base is not computed.
    """
    return maternity_daily_base(base, terms.category, _MONTHS)[0] is not None


def _maternity_days(event: MaternityLeaveEvent, terms: InsuredTerms) -> Iterator[date]:
    """Yield the days of a maternity leave INPS pays alone and without a base.

    Yields:
        The days past the period the CCNL tops up: those with a minimum of the
        commissions have one.
    """
    if _computable(event.maternity_base_pay, terms):
        return
    since = counted_from(event)
    rules, _ = top_up_of_category(
        terms.rules,
        terms.category,
        since,
        event.started_on,
        long_absence=event.long_absence_after_birth,
    )
    end = None if rules is None else rules.integration_end(since)
    for day in _span(event.started_on, event.ended_on):
        if end is None or day > end:
            yield day


def _insured_days(
    event: MaternityLeaveEvent | PaternityLeaveEvent | WorkInjuryEvent,
    terms: InsuredTerms,
) -> Iterator[date]:
    """Yield the days of ``event`` paid without commissions.

    Yields:
        Those of a paternity leave are all of them without a base.
    """
    if isinstance(event, WorkInjuryEvent):
        yield from _injury_days(event, terms)
    elif isinstance(event, MaternityLeaveEvent):
        yield from _maternity_days(event, terms)
    elif not _computable(event.paternity_base_pay, terms):
        yield from event.days


def days_without_commissions(ctx: RunContext) -> frozenset[date]:
    """Return the days away that do not count towards the monthly minimum.

    Returns:
        Their dates; none for a CCNL without the minimum, for a worker without
        average commissions or on another run than the regular one.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    work = ccnl.work_rules
    if (
        ctx.run_kind is not RunKind.REGULAR
        or work is None
        or work.commission_guarantee is None
        or not monthly_commission(ccnl, request, Window.OTHER)
    ):
        return frozenset()
    sick = tuple(e for e in request.events if isinstance(e, SicknessEpisode))
    insured = tuple(e for e in request.events if isinstance(e, _INSURED))
    days = set(_sick_days(sick, sickness_terms(ctx))) if sick else set()
    if insured:
        terms = insured_terms(ctx)
        for event in insured:
            days.update(_insured_days(event, terms))
    return frozenset(days)
