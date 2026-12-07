"""The window, the hospital stays and the caps of a cumulated comporto.

The pieces of :class:`~ccnl_engine.sickness.cumulation.rules.CumulativeTreatment`
that read :class:`~ccnl_engine.sickness.comporto.chain.ChainComporto` (ANIA
artt. 44 and 46) and the fixed-term cap of the cumulation.
"""

from __future__ import annotations

import math
from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.sickness.diagnosis import SeriousIllnessKind

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.sickness.comporto.chain import ChainComporto
    from ccnl_engine.sickness.cumulation.worker import SicknessWorker
    from ccnl_engine.sickness.integration.band.models import SicknessSeniorityBand
    from ccnl_engine.sickness.integration.models import SicknessCumulation
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = [
    "capped",
    "chain_window_first",
    "counted_out",
    "extra_days",
    "hospital_excluded",
    "increased",
    "paid_before",
    "pays_over_comporto",
    "stay_overlap",
    "therapy",
]

_THERAPY = SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
_DISABILITY = SeriousIllnessKind.ATTESTED_DISABILITY


def stay_overlap(stay: tuple[date, date], first: date, last: date) -> int:
    """Return the days of ``stay`` from ``first`` to ``last``.

    Returns:
        The common days, zero when they do not meet.
    """
    start, end = max(stay[0], first), min(stay[1], last)
    return max((end - start).days + 1, 0)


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
        days = sum(
            stay_overlap(s, first, day) for s in _long(stays, rule.more_than_days)
        )
        general = min(days, rule.max_days)
    extra = None if limits is None else limits.serious_hospital
    if not serious or extra is None or limits is None or not _serious_on(limits, day):
        return general
    days = sum(stay_overlap(s, first, day) for s in _long(stays, extra.more_than_days))
    return min(days, general + extra.max_days)


def capped(cumulation: SicknessCumulation, worker: SicknessWorker, limit: int) -> int:
    """Return the comporto ``limit`` under the caps of the worker's contract.

    Returns:
        At most ``fixed_term_comporto_days`` for a fixed-term worker and the
        comporto of the programme for an apprentice.
    """
    cap = cumulation.fixed_term_comporto_days
    if cap is not None and worker.fixed_term:
        limit = min(limit, cap)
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
) -> int:
    """Return the days both counts leave out from ``first`` to ``day``.

    Assaeroporti G34 point 6: the hospital stays, and the certified
    continuous convalescence after one up to ``convalescence_max_days``
    from its first day (maintainer decision of 2026-12-07, worker-favourable
    reading: the limit is of each convalescence and only the days past it
    count).

    Returns:
        The days of the stays and of the convalescences within the window;
        zero when the CCNL does not leave the stays out of the counts.
    """
    if not cumulation.hospital_excluded_from_counts:
        return 0
    cap = cumulation.convalescence_max_days
    days = 0
    for episode in episodes:
        days += sum(stay_overlap(s, first, day) for s in episode.hospital_stays or ())
        if cap is None:
            continue
        for start, last in episode.convalescence or ():
            end = min(last, start + timedelta(days=cap - 1))
            days += stay_overlap((start, end), first, day)
    return days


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
