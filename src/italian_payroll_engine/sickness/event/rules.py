"""The rate of a sick day by the number of its event in the calendar year.

Logistica, cooperative section art. 63 A (p. 101): c. 14 pays the first event
of the year in full from the first day, the second at 90% from the second,
the third at 80% from the third, any other at 70% from the fourth, up to 180
days in the year; c. 15 pays the hospital stays, the day hospital, the
dialysis and the diseases of INPS circular 95/2016 in full for 240 days, and
"il precedente comma non trova applicazione" to them: they are no event of the
count and no day of the 180.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.base.normal.rules import normal_share
from italian_payroll_engine.sickness.event.models import EventPay, YearBandPay
from italian_payroll_engine.sickness.event.year.rules import band_rate
from italian_payroll_engine.sickness.history.models import (
    INJURY_RECORD_PREFIX,
    relapse_chain,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["event_rate", "event_unsure", "on_event_base"]

_ZERO = Decimal(0)


def on_event_base(
    rules: SicknessRules | None, chain: MonthlyPayChain | None
) -> SicknessRules | None:
    """Return ``rules`` with the event rates on the pay the clause measures.

    Returns:
        ``rules``, or a copy whose event rates are lowered to the share of
        the normal pay in the monthly pay of ``chain``.
    """
    pay = None if rules is None else rules.event_pay
    if rules is None or chain is None or not isinstance(pay, EventPay):
        return rules
    if not pay.normal_pay:
        return rules
    lowered = pay.lowered(normal_share(chain))
    return rules.model_copy(update={"event_pay": lowered})


def _exempt(episode: SicknessEpisode) -> bool | None:
    """Return whether the case is one the clause pays apart.

    Returns:
        ``True`` for a serious illness, a hospital stay or a case the caller
        states exempt; ``False`` when stated not; ``None`` when not known.
    """
    if episode.serious_illness or episode.hospital_stays:
        return True
    return episode.short_absence_exempt


def _numbers(treatment: YearTreatment) -> tuple[int, int]:
    """Return the lowest and the highest number the event may have.

    A relapse has the number of the event it continues.

    Returns:
        One more than the earlier events of the year known to count, and one
        more than those that may.
    """
    start = treatment.chain[-1].started_on
    same = [
        _exempt(e)
        for e in treatment.earlier
        if e.relapse_of is None and date(start.year, 1, 1) <= e.started_on < start
    ]
    return 1 + same.count(False), 1 + len(same) - same.count(True)


def _counted_spell(
    episode: SicknessEpisode, first: date, day: date, *, therapy_only_exempt: bool
) -> bool:
    """Select a spell that counts towards the calendar-year illness limit.

    Returns:
        Whether the spell has relevant days so far this year. Under the
        favourable reading at least one of those days must be ordinary.
    """
    span = episode.within(first, day)
    if span is None or episode.episode_id.startswith(INJURY_RECORD_PREFIX):
        return False
    if not therapy_only_exempt:
        return True
    start, end = span
    certified = sum(start <= d <= end for d in (episode.excluded_comporto_days or ()))
    return certified < (end - start).days + 1


def illnesses_in_year(
    episode: SicknessEpisode,
    earlier: tuple[SicknessEpisode, ...],
    day: date,
    *,
    therapy_only_exempt: bool,
) -> int:
    """Count the illnesses that have touched the calendar year through ``day``.

    Returns:
        The number of distinct recorded sickness chains with a counted spell,
        including the current one and excluding job-protection injury records.
    """
    first = date(day.year, 1, 1)
    return len({
        relapse_chain(e, earlier)[-1].episode_id
        for e in (*earlier, episode)
        if _counted_spell(e, first, day, therapy_only_exempt=therapy_only_exempt)
    })


def _year_days(treatment: YearTreatment, day: date) -> int:
    """Return the days of the calendar year up to ``day`` that c. 14 pays.

    Returns:
        The sick days of the year, less those of the exempt cases.
    """
    first = date(day.year, 1, 1)
    spans = (
        e.within(first, day)
        for e in (*treatment.earlier, treatment.episode)
        if not _exempt(e)
    )
    return sum((s[1] - s[0]).days + 1 for s in spans if s is not None)


def event_rate(treatment: YearTreatment, index: int, day: date) -> Decimal | None:
    """Return the rate of ``day`` under a pay by the event, or day, of the year.

    An earlier case not known exempt or not takes the number that pays more.

    Returns:
        The rate, zero past the days the clause pays; ``None`` when the CCNL
        has no such pay.
    """
    rules = treatment.rules
    if rules.full_pay_certified_events and _exempt(treatment.episode):
        return rules.full_pay_integration_rate
    pay = rules.event_pay
    if pay is None:
        return None
    if isinstance(pay, YearBandPay):
        return band_rate(treatment, pay, index, day)
    if _exempt(treatment.episode):
        return pay.exempt_rate if index <= pay.exempt_days else _ZERO
    if _year_days(treatment, day) > pay.year_days:
        return _ZERO
    return pay.rate_of(_numbers(treatment)[0], index)


def event_unsure(treatment: YearTreatment, pay: EventPay | YearBandPay) -> bool:
    """Return whether an unstated exemption could change the pay of the event.

    Returns:
        ``True`` when the number of the event is not sure and the events it
        may be differ, or when a case paid less than in full may be exempt;
        ``False`` under a pay by the day of the year, where an illness with
        no stated stay or therapy is an ordinary one.
    """
    exempt = _exempt(treatment.episode)
    if exempt or isinstance(pay, YearBandPay):
        return False
    low, high = (pay.events[min(n, len(pay.events)) - 1] for n in _numbers(treatment))
    return low != high or (exempt is None and low != pay.events[0])
