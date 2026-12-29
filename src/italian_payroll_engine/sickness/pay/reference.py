"""The CCNL treatment of a sick segment as a share of a contractual wage.

Cooperative agricole art. 63: the integration "dovrà assicurare a detti
operai, tra indennità di legge ed integrazione, un trattamento minimo nella
misura dell'80% della somma dei salari giornalieri tabellari, nazionale ed
integrativo, relativi alla qualifica di appartenenza, in vigore al 1°
febbraio dell'anno in corso"; for the operai a tempo determinato "pari
all'80% del salario medio convenzionale previsto dai decreti ministeriali".
The wage of an OTI is derived from its pay
(:mod:`~italian_payroll_engine.sickness.wage.rules`); a wage the episode states
(``SicknessEpisode.contractual_daily_wage_by_year``) replaces it, and is
the only one of an OTD.  The days are those
INPS pays (:func:`~italian_payroll_engine.sickness.base.rules.indemnified_days`); the
waiting days, which INPS does not pay, at the full target.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.base.rules import indemnified_days, weekdays_only
from italian_payroll_engine.sickness.day.rules import SickDayKind

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["episode_wages", "reference_wage_days", "with_reference_wage"]

_ZERO = Decimal(0)
_PAID = frozenset({SickDayKind.CARENZA, SickDayKind.INDEMNIFIED})


def episode_wages(episode: SicknessEpisode, terms: SicknessTerms) -> dict[int, Decimal]:
    """Return the contractual daily wage of each year of ``episode``.

    Returns:
        The wages derived for the run, those the episode states replacing
        them.
    """
    return {**terms.reference_wages, **(episode.contractual_daily_wage_by_year or {})}


def reference_wage_days(
    segment: SickDaySegment, wages: dict[int, Decimal], terms: SicknessTerms
) -> Decimal | None:
    """Return the contractual wage of the days of ``segment`` INPS pays.

    Returns:
        The sum, over the calendar years of the segment, of the wage of the
        year times its days INPS pays; ``None`` when a year has no wage.
    """
    holidays = terms.holidays
    weekdays = weekdays_only(terms)
    total = _ZERO
    for year in range(segment.first.year, segment.last.year + 1):
        if year not in wages:
            return None
        first = max(segment.first, date(year, 1, 1))
        last = min(segment.last, date(year, 12, 31))
        listed = frozenset() if holidays is None else holidays.between(first, last)
        days = indemnified_days(first, last, listed, weekdays=weekdays)
        total += wages[year] * days
    return total


def with_reference_wage(
    paid: tuple[Decimal, Decimal, Decimal],
    segment: SickDaySegment,
    episode: SicknessEpisode,
    terms: SicknessTerms,
    *,
    excluded: bool,
) -> tuple[Decimal, Decimal, Decimal]:
    """Return the pay of a segment whose target is a share of the wage.

    The employer pays the worker rate of the segment on the contractual
    wage less the INPS share: the share it advanced, or, when INPS pays the
    worker directly, the INPS rate on the same wage (an operaio agricolo a
    tempo determinato).  For an illness INPS has not recognised the worker
    rate is already the employer part alone and INPS pays nothing.  A
    segment with a year without a stated wage pays no integration.

    Returns:
        ``paid`` (INPS, integration, carenza), its employer pay replaced on
        a waiting or indemnified segment of a CCNL with a wage base;
        unchanged otherwise.
    """
    rules = terms.rules
    if (
        rules is None
        or not rules.ccnl.reference_wage_base
        or excluded
        or segment.kind not in _PAID
    ):
        return paid
    wage = reference_wage_days(segment, episode_wages(episode, terms), terms)
    if wage is None:
        employer = _ZERO
    else:
        insurer = money(wage * segment.inps_rate) if segment.inps_direct else paid[0]
        employer = max(_ZERO, money(wage * segment.worker_rate) - insurer)
    if segment.kind is SickDayKind.CARENZA:
        return paid[0], paid[1], employer
    return paid[0], employer, paid[2]
