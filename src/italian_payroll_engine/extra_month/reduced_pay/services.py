"""Pay shares of dated absences in a thirteenth-month accrual window."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.criminal.rules import REASON, applicable_rule
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from italian_payroll_engine.absence.insured.parental.rules import allocate
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.rules import parental_shares
from italian_payroll_engine.absence.paid.models import paid_share
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import (
    SicknessHistory,
    relapse_chain,
)
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.facade import WorkEvent

_ONE = Decimal(1)


def reduced_shares(
    ccnl: CCNL,
    events: Iterable[WorkEvent],
    level_code: str | None = None,
    *,
    worker: SicknessWorker | None = None,
    recorded: tuple[SicknessEpisode, ...] = (),
) -> dict[date, Decimal]:
    """Return the lowest stated pay share for each reduced-pay absence day.

    Args:
        ccnl: The contract, with its clause on the reduced ratei.
        events: The absences whose days lose a part of the rateo.
        level_code: The level of the worker.
        worker: The facts the sick pay is counted with.
        recorded: Illnesses of earlier runs, counted in the bands only.

    Returns:
        Calendar days at their contractual share; empty without the clause.
        Unknown pay remains whole until the caller supplies the missing fact.
    """
    clause = ccnl.parameters.thirteenth_reduced_pay
    if clause is None or not clause.enabled:
        return {}
    result: dict[date, Decimal] = {}
    listed = tuple(events)
    for event in listed:
        if clause.preserve_parental and isinstance(event, ParentalLeaveEvent):
            continue
        shares = (
            _sickness_shares(ccnl, event, listed, worker, recorded)
            if isinstance(event, SicknessEpisode)
            else _event_shares(ccnl, event, level_code)
        )
        for day, share in shares.items():
            result[day] = min(result.get(day, _ONE), share)
    return result


def _event_shares(
    ccnl: CCNL,
    event: WorkEvent,
    level_code: str | None = None,
) -> dict[date, Decimal]:
    """Use the agreement's absence rates.

    Returns:
        Known pay shares keyed by calendar day.
    """
    work = ccnl.work_rules
    if work is None:
        return {}
    if isinstance(event, AbsenceEvent):
        return _absence_shares(ccnl, event, level_code)
    if isinstance(event, ParentalLeaveEvent):
        return _parental_shares(ccnl, event)
    return {}


def _absence_shares(
    ccnl: CCNL, event: AbsenceEvent, level_code: str | None = None
) -> dict[date, Decimal]:
    """Return the named absence's share, unless its accrual is suspended.

    Returns:
        The daily shares, empty when the pay or the accrued days are unknown.
    """
    work = ccnl.work_rules
    if work is None or event.suspends_accrual is True:
        return {}
    if event.reason == REASON and (rule := applicable_rule(ccnl, level_code)):
        return dict.fromkeys(event.days, rule.table_share)
    rules = work.absence_rules
    if rules is None or event.reason is None:
        return {}
    return {
        day: rate.share
        for day in event.days
        if (rate := paid_share(rules.reasons, event.reason, day)) is not None
    }


def _parental_shares(ccnl: CCNL, event: ParentalLeaveEvent) -> dict[date, Decimal]:
    """Return parental leave shares including the employer's top-up.

    Returns:
        The share paid on each date of the leave.
    """
    days = allocate(event, load_insured_absence_rates().parental)
    work = ccnl.work_rules
    insured = None if work is None else work.insured_absence
    clauses = () if insured is None else insured.employer_paid
    clause = next((c for c in clauses if c.leave is PublicLeave.PARENTAL), None)
    if clause is None:
        return {
            day: share
            for day, rate in days.rates.items()
            if (share := rate or Decimal(0)) < _ONE
        }
    before = clause.max_days if event.prolonged else event.topped_up_days_before
    shares = parental_shares(
        days.rates, clause, (clause.max_days or 0) if before is None else before
    )
    return {day: share for day, share in shares.items() if share < _ONE}


def _sickness_shares(
    ccnl: CCNL,
    episode: SicknessEpisode,
    events: tuple[WorkEvent, ...],
    worker: SicknessWorker | None = None,
    recorded: tuple[SicknessEpisode, ...] = (),
) -> dict[date, Decimal]:
    """Pay each illness day of the ratei at the rate of its sick pay.

    The certified therapy, the service cause, the bands of a fixed term and
    the months of a CCNL without a cumulation are those of the sick pay.

    Returns:
        Days paid below the full contractual rate.
    """
    work = ccnl.work_rules
    rules = None if work is None else work.sickness_rules
    if rules is None or (episode.serious_illness and rules.serious_day_bands):
        return {}
    facts = SicknessWorker() if worker is None else worker
    others = (*recorded, *(e for e in events if isinstance(e, SicknessEpisode)))
    history = SicknessHistory(_other_episodes(episode, others))
    treatment = SickPayRules(
        inps=load_sick_pay_rates(),
        inps_cover=None,
        ccnl=rules,
        worker=facts,
        fixed_term=facts.fixed_term,
    ).treatment(episode, history)
    before = sum(e.days for e in relapse_chain(episode, history.episodes)[1:])
    shares: dict[date, Decimal] = {}
    days = sorted(absence_days(episode.started_on, episode.ended_on))
    for index, day in enumerate(days, before + 1):
        paid = treatment(index, day)
        share = Decimal(0) if paid.beyond_comporto else paid.rate
        if share < _ONE:
            shares[day] = share
    return shares


def _other_episodes(
    episode: SicknessEpisode, others: Iterable[SicknessEpisode]
) -> tuple[SicknessEpisode, ...]:
    """Return each other illness once, as far as it is known.

    Returns:
        The entry of each identifier that ends last, in start order.
    """
    known = {e.episode_id: e for e in sorted(others, key=lambda e: e.ended_on)}
    known.pop(episode.episode_id, None)
    return tuple(sorted(known.values(), key=lambda e: e.started_on))
