"""The days of a work injury past the time it accrues the extra months.

A CCNL ends the accrual after a number of days of the injury
(``InjuryRules.extra_months_until``) or after those of the band of the
worker's seniority, counted over the injuries of 365 days
(``InjuryRules.extra_month_bands``, CCNL lavoro domestico arts. 29 and 39).
With a seniority not stated the days of the longest band end the accrual: the
run reports the missing seniority of its increments, and no day is cut on a
guess.  :func:`late_injury_days` gives the days.
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.extra_month.days.rules import absence_days

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.absence.insured.injury.models import (
        InjuryExtraMonthBand,
        InjuryRules,
    )
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.seniority.inputs import SeniorityFact

__all__ = ["late_injury_days"]

_YEAR = timedelta(days=365)


def _rules(ccnl: CCNL | None) -> InjuryRules | None:
    rules = None if ccnl is None else ccnl.work_rules
    insured = None if rules is None else rules.insured_absence
    return None if insured is None else insured.injury


def _band_days(bands: tuple[InjuryExtraMonthBand, ...], months: int | None) -> int:
    """Return the days of the band of ``months`` of seniority.

    Returns:
        The days of the last band whose start is at most ``months``; the
        most of any band when the seniority is not known.
    """
    if months is None:
        return max(b.days for b in bands)
    return [b for b in bands if b.seniority_months_from <= months][-1].days


def _days_past(
    injuries: list[WorkInjuryEvent],
    bands: tuple[InjuryExtraMonthBand, ...],
    seniority: SeniorityFact | None,
) -> frozenset[date]:
    """Return the days of ``injuries`` past those of their band.

    The days run "nell'anno solare, intendendosi per tale il periodo di 365
    giorni decorrenti dall'evento" (art. 29 c. 2): from each injury on, the
    days of every injury of its 365 days count together.

    Returns:
        The days counted after those of the band of the injury day.
    """
    days = frozenset(
        day for e in injuries for day in absence_days(e.injury_on, e.ended_on)
    )
    past: set[date] = set()
    for injury in injuries:
        start = injury.injury_on
        months = None if seniority is None else seniority.service_months_on(start)
        window = sorted(day for day in days if start <= day < start + _YEAR)
        past.update(window[_band_days(bands, months) :])
    return frozenset(past)


def late_injury_days(
    events: Iterable[WorkEvent],
    ccnl: CCNL | None,
    seniority: SeniorityFact | None = None,
) -> frozenset[date]:
    """Return the injury days that accrue no extra month.

    Args:
        events: Every event of the year, of any run.
        ccnl: The contract, whose injury clause ends the accrual.
        seniority: The recognised seniority, which selects the band.

    Returns:
        The days past ``extra_months_until`` or past those of the band;
        empty without the clause.
    """
    rules = _rules(ccnl)
    if rules is None:
        return frozenset()
    injuries = [e for e in events if isinstance(e, WorkInjuryEvent)]
    if rules.extra_month_bands:
        return _days_past(injuries, rules.extra_month_bands, seniority)
    until = rules.extra_months_until
    if until is None:
        return frozenset()
    return frozenset(
        day
        for event in injuries
        for day in absence_days(event.injury_on, event.ended_on)
        if (day - event.injury_on).days >= until
    )
