"""The window, the hospital stays and the caps of a cumulated comporto.

The pieces of :class:`~ccnl_engine.sickness.cumulation.rules.CumulativeTreatment`
that read :class:`~ccnl_engine.sickness.comporto.chain.ChainComporto` (ANIA
artt. 44 and 46) and the fixed-term cap of the cumulation.
"""

from __future__ import annotations

import math
from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.sickness.cumulation.vertical.rules import counts_agreed_days
from ccnl_engine.sickness.cumulation.year.vertical.rules import agreed_days
from ccnl_engine.sickness.diagnosis import SeriousIllnessKind

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from ccnl_engine.sickness.comporto.chain import ChainComporto
    from ccnl_engine.sickness.cumulation.worker import SicknessWorker
    from ccnl_engine.sickness.integration.band.models import SicknessSeniorityBand
    from ccnl_engine.sickness.integration.cumulation import SicknessCumulation
    from ccnl_engine.sickness.integration.models import SicknessRules
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = [
    "capped",
    "chain_window_first",
    "counted_out",
    "counter",
    "extra_days",
    "hospital_excluded",
    "increased",
    "paid_before",
    "pays_over_comporto",
    "stay_overlap",
    "therapy",
    "treatment_days",
]

_THERAPY = SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
_DISABILITY = SeriousIllnessKind.ATTESTED_DISABILITY
_SHORT_WEEK = 5
_WEEK = 7

#: Days of an interval, its first and last day included.
type DayCount = Callable[[date, date], int]


def _calendar(first: date, last: date) -> int:
    return max((last - first).days + 1, 0)


def stay_overlap(
    stay: tuple[date, date], first: date, last: date, days: DayCount = _calendar
) -> int:
    """Return the days of ``stay`` from ``first`` to ``last``.

    Returns:
        The common days, counted by ``days``, zero when they do not meet.
    """
    return days(max(stay[0], first), min(stay[1], last))


def counter(cumulation: SicknessCumulation, worker: SicknessWorker) -> DayCount:
    """Return how the counts of the cumulation measure an interval.

    Unionchimica art. 45 (chimica-concia): "giorni 215 lavorativi [...]
    nell'arco degli ultimi 1.095 giorni".  A working day is a day of the
    worker's full-time week that is no national holiday; an unstated week
    counts Mondays to Fridays (general criterion of 2026-12-07: the
    worker-favourable reading, the fewer days counted).

    Returns:
        The calendar days of an interval, or its working days for a cumulation
        of them; for a vertical part time with its own limits, the agreed ones.
    """
    if counts_agreed_days(cumulation, worker):
        return lambda first, last: len(agreed_days(worker, first, last))
    if not cumulation.working_days:
        return _calendar
    week = worker.week_days or _SHORT_WEEK
    holidays = worker.holidays

    def working(first: date, last: date) -> int:
        if last < first:
            return 0
        weeks, rest = divmod((last - first).days + 1, _WEEK)
        tail = sum((first + timedelta(days=n)).weekday() < week for n in range(rest))
        off = () if holidays is None else holidays.between(first, last)
        return weeks * week + tail - sum(d.weekday() < week for d in off)

    return working


def treatment_days(
    rules: SicknessRules,
    episodes: Iterable[SicknessEpisode],
    first: date,
    day: date,
    days: DayCount,
) -> int:
    """Return the treatment days the comporto leaves out on ``day``.

    Unionchimica art. 45 (renewal of 5 December 2023): "vengono escluse dal
    computo del periodo di comporto le assenze per malattia effettuate per
    sottoporsi a terapie salvavita" (``SicknessEpisode.excluded_comporto_days``).

    Returns:
        The stated days from ``first`` to ``day`` that ``days`` counts, when
        the rules leave them out; else zero.
    """
    if not rules.excluded_treatment_days:
        return 0
    stated = {d for e in episodes for d in e.excluded_comporto_days or ()}
    return sum(days(d, d) for d in stated if first <= d <= day)


def chain_window_first(start: date, band: SicknessSeniorityBand, day: date) -> date:
    """Return the first day of a comporto over the chain that ends on ``day``.

    ANIA art. 46: "sono presi in considerazione i 40 mesi precedenti
    ciascun giorno di assenza", months of 30 days (``window_days``).

    Returns:
        The later of the chain's first day and the start of the band's
        ``window_days`` ending on ``day``; the chain's first day without one.
    """
    days = band.window_days
    if days is None:
        return start
    return max(start, day - timedelta(days=days - 1))


def pays_over_comporto(cumulation: SicknessCumulation) -> bool:
    """Whether the full-pay days are counted like the comporto.

    Returns:
        ``ChainComporto.pay_over_comporto``; ``False`` without chain limits.
    """
    limits = cumulation.chain_limits
    return limits is not None and limits.pay_over_comporto


def paid_before(cumulation: SicknessCumulation, chain_days: int) -> int:
    """Return the full-pay days the earlier episodes of the chain used.

    Returns:
        ``chain_days``; zero when ``ChainComporto.pay_per_episode`` starts
        the pay anew with each episode.
    """
    limits = cumulation.chain_limits
    return 0 if limits is not None and limits.pay_per_episode else chain_days


def _serious_on(limits: ChainComporto, day: date) -> bool:
    return limits.serious_from is None or day >= limits.serious_from


def therapy(cumulation: SicknessCumulation, episode: SicknessEpisode) -> bool:
    """Whether the episode is a serious illness under life-saving therapy.

    Returns:
        ``True`` for an episode of ``certified_related_life_saving_therapy``
        when the CCNL extends the comporto of the therapies: the kind
        implies the serious illness.
    """
    limits = cumulation.chain_limits
    return (
        limits is not None
        and limits.therapy_days is not None
        and episode.serious_illness_kind is _THERAPY
    )


def extra_days(cumulation: SicknessCumulation, episode: SicknessEpisode) -> int:
    """Return the days the therapy adds to the comporto and the full pay.

    Returns:
        ``therapy_days`` when :func:`therapy` holds for an episode ending
        on or after ``serious_from``, else zero.
    """
    limits = cumulation.chain_limits
    if limits is None or limits.therapy_days is None:
        return 0
    if not therapy(cumulation, episode) or not _serious_on(limits, episode.ended_on):
        return 0
    return limits.therapy_days


def _long(
    stays: Iterable[tuple[date, date]], more_than: int
) -> list[tuple[date, date]]:
    return [s for s in stays if (s[1] - s[0]).days + 1 > more_than]


def hospital_excluded(
    cumulation: SicknessCumulation,
    episodes: Iterable[SicknessEpisode],
    first: date,
    day: date,
    *,
    serious: bool,
    days: DayCount = _calendar,
) -> int:
    """Return the days of hospital stays the comporto leaves out on ``day``.

    The stays of every illness longer than ``hospital_comporto`` count up
    to its maximum.  A serious illness also leaves out, from
    ``serious_from``, the stays longer than ``serious_hospital`` up to its
    own maximum: each day once, the general rule taking the long stays
    first (ANIA art. 44: the two exclusions add up).

    Returns:
        The days left out within ``first`` to ``day``.
    """
    rule = cumulation.hospital_comporto
    limits = cumulation.chain_limits
    stays = [stay for e in episodes for stay in e.hospital_stays or ()]
    general = 0
    if rule is not None:
        found = sum(
            stay_overlap(s, first, day, days) for s in _long(stays, rule.more_than_days)
        )
        general = min(found, rule.max_days)
    extra = None if limits is None else limits.serious_hospital
    if not serious or extra is None or limits is None or not _serious_on(limits, day):
        return general
    found = sum(
        stay_overlap(s, first, day, days) for s in _long(stays, extra.more_than_days)
    )
    return min(found, general + extra.max_days)


def capped(cumulation: SicknessCumulation, worker: SicknessWorker, limit: int) -> int:
    """Return the comporto ``limit`` under the caps of the worker's contract.

    Returns:
        At most ``fixed_term_cap`` for a fixed-term worker and the comporto
        of the programme for an apprentice.
    """
    if worker.fixed_term:
        limit = min(limit, cumulation.fixed_term_cap(worker.contract_months) or limit)
    limits = cumulation.chain_limits
    if limits is None or not worker.apprentice:
        return limit
    days = limits.apprentice_days(worker.programme_months)
    return limit if days is None else min(limit, days)


def counted_out(
    cumulation: SicknessCumulation,
    episodes: Iterable[SicknessEpisode],
    first: date,
    day: date,
    days: DayCount = _calendar,
) -> int:
    """Return the days both counts leave out from ``first`` to ``day``.

    Assaeroporti G34 point 6: the hospital stays, and the certified
    continuous convalescence after one up to ``convalescence_max_days``
    from its first day (maintainer decision of 2026-12-07, worker-favourable
    reading: the limit is of each convalescence and only the days past it
    count).

    Returns:
        The days of the stays and of the convalescences within the window,
        counted by ``days``; zero when the CCNL does not leave the stays out
        of the counts.
    """
    if not cumulation.hospital_excluded_from_counts:
        return 0
    cap = cumulation.convalescence_max_days
    out = 0
    for episode in episodes:
        stays = episode.hospital_stays or ()
        out += sum(stay_overlap(s, first, day, days) for s in stays)
        if cap is None:
            continue
        for start, last in episode.convalescence or ():
            end = min(last, start + timedelta(days=cap - 1))
            out += stay_overlap((start, end), first, day, days)
    return out


def increased(
    cumulation: SicknessCumulation, episode: SicknessEpisode, limit: int
) -> int:
    """Return ``limit`` grown for an episode of an attested disability.

    Returns:
        ``limit`` times one plus ``disability_increase``, rounded up, for an
        episode of ``attested_disability``; else ``limit``.
    """
    share = cumulation.disability_increase
    if share is None or episode.serious_illness_kind is not _DISABILITY:
        return limit
    return math.ceil(limit * (1 + share))
