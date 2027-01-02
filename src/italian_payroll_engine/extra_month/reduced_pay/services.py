"""Pay shares of dated absences in a thirteenth-month accrual window."""

from __future__ import annotations

import calendar
from datetime import date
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
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.facade import WorkEvent

_ONE = Decimal(1)


def reduced_shares(
    ccnl: CCNL, events: Iterable[WorkEvent], level_code: str | None = None
) -> dict[date, Decimal]:
    """Return the lowest stated pay share for each reduced-pay absence day.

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
        shares = _event_shares(ccnl, event, listed, level_code)
        for day, share in shares.items():
            result[day] = min(result.get(day, _ONE), share)
    return result


def _event_shares(
    ccnl: CCNL,
    event: WorkEvent,
    events: tuple[WorkEvent, ...],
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
    if isinstance(event, SicknessEpisode):
        return _sickness_shares(ccnl, event, events)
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
    ccnl: CCNL, episode: SicknessEpisode, events: tuple[WorkEvent, ...]
) -> dict[date, Decimal]:
    """Count the illness days in the agreement's rolling pay bands.

    Returns:
        Days paid below the full contractual rate.
    """
    work = ccnl.work_rules
    rules = None if work is None else work.sickness_rules
    cumulation = None if rules is None else rules.cumulation
    if rules is None or cumulation is None or not cumulation.bands:
        return {}
    band = cumulation.bands[0]
    episodes = tuple(e for e in events if isinstance(e, SicknessEpisode))
    days = frozenset(
        day for item in episodes for day in absence_days(item.started_on, item.ended_on)
    )
    shares: dict[date, Decimal] = {}
    for day in absence_days(episode.started_on, episode.ended_on):
        if episode.service_cause is True or episode.serious_illness is True:
            continue
        year = day.year - cumulation.window_years
        start = date(
            year, day.month, min(day.day, calendar.monthrange(year, day.month)[1])
        )
        count = sum(start < past <= day for past in days)
        if count <= band.full_pay_days:
            continue
        step = next((s for s in band.steps if s.holds(count)), None)
        share = (
            cumulation.reduced_integration_rate
            if step is None
            else step.integration_rate
        )
        if share < _ONE:
            shares[day] = share
    return shares
