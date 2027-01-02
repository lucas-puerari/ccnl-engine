"""The deductions on short sickness events and the employer option of them.

Igiene ambientale art. 43 G (:mod:`~italian_payroll_engine.sickness.short.models`)
applies only when the yearly absence rate of the company reaches 4.7%, a
fact of the employer: the option ``short_sickness_deductions``.  Without a
stated choice the deductions are not applied, the worker-favourable
default, and a short event of the run has a notice that does not block it.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employer.option.models import SHORT_APPLIED, SHORT_SICKNESS
from italian_payroll_engine.employer.option.rules import OPTIONS_FACT, option_choice
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.short.models import (
        ShortSicknessAllowance,
        ShortSicknessDeductions,
    )
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = [
    "applied_rules",
    "doubled_days",
    "short_notice",
    "short_rank",
    "with_short_deduction",
]

_ZERO = Decimal(0)


def _exempt(episode: SicknessEpisode) -> bool:
    return bool(
        episode.short_absence_exempt
        or episode.hospital_stays
        or episode.serious_illness
    )


def _event(spec: ShortSicknessDeductions, episode: SicknessEpisode) -> bool:
    return (
        episode.relapse_of is None
        and episode.days <= spec.max_days
        and not _exempt(episode)
    )


def _rank_past(
    spec: ShortSicknessDeductions,
    allowance: ShortSicknessAllowance,
    episode: SicknessEpisode,
    episodes: Iterable[SicknessEpisode],
) -> tuple[int, int]:
    """Return the rank of ``episode`` among the deducted events of its year.

    A relapse adds its days to the event it continues.  Of an episode begun in
    the year before, the days of this year count and the event does not.

    Returns:
        One plus the deducted events before it, zero while the allowance is
        not used up, and the days of absence of the year before it.
    """
    start = episode.started_on
    first, eve = date(start.year, 1, 1), start - timedelta(days=1)
    events = days = deducted = 0
    for e in sorted(episodes, key=lambda e: e.started_on):
        span = e.within(first, eve)
        if span is None or _exempt(e):
            continue
        past = events >= allowance.events or days > allowance.days
        deducted += past and e.started_on >= first and _event(spec, e)
        events += e.relapse_of is None and e.started_on >= first
        days += (span[1] - span[0]).days + 1
    past = events >= allowance.events or days > allowance.days
    return (deducted + 1 if past else 0), days


def short_rank(
    spec: ShortSicknessDeductions,
    episode: SicknessEpisode,
    episodes: Iterable[SicknessEpisode],
) -> tuple[int, int]:
    """Return the rank of ``episode`` among the short events of its year.

    Returns:
        One plus the short events of ``episodes`` that start earlier in the
        calendar year of the episode, and their sick days; the rank among the
        deducted events alone when the CCNL leaves some sickness free.
    """
    if spec.allowance is not None:
        return _rank_past(spec, spec.allowance, episode, episodes)
    year, start = episode.started_on.year, episode.started_on
    earlier = [
        e
        for e in episodes
        if _event(spec, e) and e.started_on.year == year and e.started_on < start
    ]
    return len(earlier) + 1, sum(e.days for e in earlier)


def with_short_deduction(
    pay: EpisodePay | None,
    episode: SicknessEpisode,
    span: tuple[date, date],
    terms: SicknessTerms,
) -> EpisodePay | None:
    """Return ``pay`` less the deduction of a short event, if one is due.

    The deduction is taken once, in the run of the first day of the event,
    from the employer pay of the waiting days and then of the integration:
    "fatto comunque salvo quanto indennizzato dall'INPS".

    Returns:
        ``pay`` unchanged without an applied rule, for an event that is
        not short or a run after its first day; else the reduced pay.
    """
    rules = terms.rules
    spec = None if rules is None else rules.ccnl.short_absence_deductions
    if pay is None or spec is None or span[0] != episode.started_on:
        return pay
    if not _event(spec, episode):
        return pay
    rank, days = short_rank(spec, episode, terms.history.earlier(episode))
    cut = min(money(spec.amount(rank, days)), pay.carenza + pay.integration)
    waiting = min(cut, pay.carenza)
    return replace(
        pay, carenza=pay.carenza - waiting, integration=pay.integration - cut + waiting
    )


def doubled_days(
    spec: ShortSicknessDeductions | None,
    episodes: Iterable[SicknessEpisode],
    first: date,
    last: date,
) -> int:
    """Return the sick days a comporto counts a second time.

    Returns:
        The days from ``first`` to ``last`` of the short events whose rank in
        their year reaches ``double_from_event``; zero without the rule.
    """
    if spec is None or spec.double_from_event is None:
        return 0
    listed = tuple(episodes)
    total = 0
    for episode in listed:
        span = episode.within(first, last)
        if span is None or not _event(spec, episode):
            continue
        if short_rank(spec, episode, listed)[0] >= spec.double_from_event:
            total += (span[1] - span[0]).days + 1
    return total


def _for_hours(
    spec: ShortSicknessDeductions, ctx: RunContext
) -> ShortSicknessDeductions:
    """Return ``spec`` in proportion to the hours of a part-time worker.

    Returns:
        ``spec`` for a full-time worker or unstated hours, or when the CCNL
        does not proportion the amounts; else the bands times the ratio.
    """
    weekly, full = ctx.request.weekly_hours, ctx.request.full_time_weekly_hours
    if not spec.part_time_proportional or weekly is None or full is None:
        return spec
    if weekly.value >= full.value:
        return spec
    ratio = Decimal(weekly.value) / Decimal(full.value)
    bands = tuple(b.model_copy(update={"amount": b.amount * ratio}) for b in spec.bands)
    return spec.model_copy(update={"bands": bands})


def applied_rules(
    rules: SicknessRules | None, ctx: RunContext
) -> tuple[SicknessRules | None, ShortSicknessDeductions | None]:
    """Return the sickness rules with the deductions the employer applies.

    Returns:
        The rules, with the deductions (in proportion to the hours of a
        part-time worker) when the employer states ``applied``, without
        them otherwise; and the deductions left out for want of a stated
        choice, which a short event notices.
    """
    spec = None if rules is None else rules.short_absence_deductions
    if rules is None or spec is None:
        return rules, None
    stated = ctx.request.employer.options
    declared = ctx.contract.ccnl.parameters.employer_options
    if option_choice(declared, stated, SHORT_SICKNESS) == SHORT_APPLIED:
        applied = _for_hours(spec, ctx)
        return rules.model_copy(update={"short_absence_deductions": applied}), None
    plain = rules.model_copy(update={"short_absence_deductions": None})
    return plain, None if SHORT_SICKNESS in stated else spec


def short_notice(
    spec: ShortSicknessDeductions | None, episode: SicknessEpisode
) -> CalculationIssue | None:
    """Return the notice of a short event under deductions left unapplied.

    Returns:
        A provisional notice naming the option when ``spec`` holds and the
        episode is a short event, else ``None``.
    """
    if spec is None or not _event(spec, episode):
        return None
    return CalculationIssue(
        code="short_sickness_deductions_unstated",
        capability="sickness",
        message=(
            f"the CCNL deducts {spec.bands[0].amount} or {spec.bands[-1].amount} "
            "EUR on the repeated short sickness events of a year, only in a "
            "company whose yearly absence rate reached 4.7%: not applied; state "
            "EmployerProfile.options"
            f"[{SHORT_SICKNESS!r}]"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=OPTIONS_FACT,
        blocks=False,
    )
