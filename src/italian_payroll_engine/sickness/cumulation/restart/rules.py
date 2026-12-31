"""The days a stay, or the time since the full pay, starts the treatment anew.

Chimica art. 31 C (renewal of 2025): "il trattamento economico suindicato
ricomincia ex novo [...] 2) dal 15 esimo giorno di ricovero ospedaliero"
(``hospital_restart_day``), and "Qualora un unico evento morboso
continuativo abbia comportato l'esaurimento del trattamento economico
spettante, il trattamento stesso ricomincia ex novo in caso di ricovero
ospedaliero superiore a 10 giorni" (``exhausted_restart_stay_days``): from
the first day of the stay (maintainer decision of 2026-12-07,
worker-favourable reading).  Neither restarts the comporto.

Concia art. 60 C and Unionchimica art. 45 (renewal of 25 July 2013, p. 7:
"o comunque dopo 12 mesi dal giorno in cui è cessato il diritto al trattamento
economico al 100%"): a new episode starts the treatment anew some months after
the full pay ended (``restart_after_full_pay_months``).
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.limits.rules import counter
from italian_payroll_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.limits.rules import DayCount
    from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["chain_after_restart", "restart_day"]


def _restarts(episode: SicknessEpisode, ended: date | None, months: int | None) -> bool:
    """Return whether ``episode`` starts the treatment anew.

    Returns:
        Whether it starts ``months`` or more after the full pay ``ended``.
    """
    if months is None or ended is None:
        return False
    return episode.started_on >= months_after(ended, months)


def _first_past(count: DayCount, episode: SicknessEpisode, left: int) -> date:
    """Return the first day of ``episode`` past the ``left`` days it can use.

    Returns:
        The day whose ``count`` from the start of the episode passes ``left``;
        no count passes it before as many calendar days.
    """
    day = episode.started_on + timedelta(days=left)
    while count(episode.started_on, day) <= left:
        day += timedelta(days=1)
    return day


def chain_after_restart(
    treatment: CumulativeTreatment, linked: Iterable[SicknessEpisode], start: date
) -> tuple[int, date]:
    """Return the chain of the ``linked`` episodes after a restart past the full pay.

    Args:
        treatment: The treatment of the episode the chain ends with.
        linked: The earlier episodes of the chain, in start order.
        start: The first day of the chain.

    Returns:
        The days of the earlier episodes of the chain, measured as every count
        of the cumulation, and its first day.
    """
    months = treatment.cumulation.restart_after_full_pay_months
    count = counter(treatment.cumulation, treatment.worker)
    full = treatment.band.full_pay_days
    days, ended = 0, None
    for episode in linked:
        if _restarts(episode, ended, months):
            days, start, ended = 0, episode.started_on, None
        own = count(episode.started_on, episode.ended_on)
        if ended is None and days + own > full:
            ended = _first_past(count, episode, full - days)
        days += own
    if _restarts(treatment.episode, ended, months):
        return 0, treatment.episode.started_on
    return days, start


def _nth_day(treatment: CumulativeTreatment, day: date) -> date | None:
    """Return the ``hospital_restart_day``-th day of the latest stay by ``day``.

    Returns:
        That day of the latest stay of the episode that reached it by
        ``day``; ``None`` without one.
    """
    nth = treatment.cumulation.hospital_restart_day
    if nth is None:
        return None
    return max(
        (d for d in hospital_restart_dates(treatment.episode, nth) if d <= day),
        default=None,
    )


def hospital_restart_dates(episode: SicknessEpisode, nth: int) -> set[date]:
    """Find the qualifying days of the stated stays in the episode.

    Returns:
        The ``nth`` dates of stays that reach that length.
    """
    return {
        start + timedelta(days=nth - 1)
        for start, end in episode.hospital_stays or ()
        if (end - start).days + 1 >= nth
    }


def _exhausted(treatment: CumulativeTreatment, day: date) -> date | None:
    """Return the first day of the latest long stay after the pay ran out.

    Returns:
        The first day, by ``day``, of the latest stay of the episode longer
        than ``exhausted_restart_stay_days`` that starts after a day of the
        episode the treatment no longer paid; ``None`` without one.
    """
    more_than = treatment.cumulation.exhausted_restart_stay_days
    if more_than is None:
        return None
    found = None
    for first, last in sorted(treatment.episode.hospital_stays or ()):
        before = first - timedelta(days=1)
        long = (last - first).days + 1 > more_than
        within = treatment.episode.started_on <= before and first <= day
        if long and within and not treatment.paid_rate(before):
            found = first
    return found


def restart_day(treatment: CumulativeTreatment, day: date) -> date | None:
    """Return the day the treatment of the episode started anew by ``day``.

    Returns:
        The later of the restart days of the two rules, ``None`` without one.
    """
    days = [d for d in (_nth_day(treatment, day), _exhausted(treatment, day)) if d]
    return max(days, default=None)
