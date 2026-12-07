"""The days a hospital stay starts the treatment of an episode anew.

Chimica art. 31 C (renewal of 2025): "il trattamento economico suindicato
ricomincia ex novo [...] 2) dal 15 esimo giorno di ricovero ospedaliero"
(``hospital_restart_day``), and "Qualora un unico evento morboso
continuativo abbia comportato l'esaurimento del trattamento economico
spettante, il trattamento stesso ricomincia ex novo in caso di ricovero
ospedaliero superiore a 10 giorni" (``exhausted_restart_stay_days``): from
the first day of the stay (maintainer decision of 2026-12-07,
worker-favourable reading).  Neither restarts the comporto.
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.sickness.cumulation.rules import CumulativeTreatment

__all__ = ["restart_day"]


def _nth_day(treatment: CumulativeTreatment, day: date) -> date | None:
    """Return the ``hospital_restart_day``-th day of the latest stay by ``day``.

    Returns:
        That day of the latest stay of the episode that reached it by
        ``day``; ``None`` without one.
    """
    nth = treatment.cumulation.hospital_restart_day
    if nth is None:
        return None
    starts = [
        first + timedelta(days=nth - 1)
        for first, last in treatment.episode.hospital_stays or ()
        if first + timedelta(days=nth - 1) <= min(last, day)
    ]
    return max(starts, default=None)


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
