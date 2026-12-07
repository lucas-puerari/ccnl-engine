"""Days a comporto window leaves out of its count, and an apprentice's window.

Igiene ambientale art. 43 B c. 3: the hospital stays "non si computano ai
fini del raggiungimento dei periodi di conservazione del posto [...] fino ad
un massimo complessivo di 120 giorni di calendario nel medesimo arco
temporale"; c. 4: for a serious illness the stays "ed i giorni di assenza
direttamente correlati alle citate terapie [...] fino ad un massimo
complessivo di 300 giorni".  Art. 14 c. 14: the apprentice keeps the job
for 240 days, "i periodi di franchigia [...] sono pari rispettivamente a 80
e 200 giorni".
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.sickness.comporto.models import ComportoWindow
    from ccnl_engine.sickness.cumulation.worker import SicknessWorker
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = ["excluded_days", "for_worker", "hospital_days"]


def hospital_days(episode: SicknessEpisode, first: date, last: date) -> int:
    """Return the hospital days of ``episode`` from ``first`` to ``last``.

    Returns:
        The days of its stated stays within the span, zero without stays.
    """
    return sum(
        max(0, (min(end, last) - max(start, first)).days + 1)
        for start, end in episode.hospital_stays or ()
    )


def _left_out(episode: SicknessEpisode, first: date, last: date) -> set[date]:
    """Return the days of ``episode`` a capped exclusion may leave out.

    Returns:
        The days of its hospital stays, and for a serious illness its
        therapy days (``excluded_comporto_days``), from ``first`` to ``last``.
    """
    days: set[date] = set()
    for start, end in episode.hospital_stays or ():
        low, high = max(start, first), min(end, last)
        days.update(low + timedelta(days=n) for n in range((high - low).days + 1))
    if episode.serious_illness:
        therapy = episode.excluded_comporto_days or ()
        days.update(day for day in therapy if first <= day <= last)
    return days


def excluded_days(
    window: ComportoWindow,
    episodes: Iterable[SicknessEpisode],
    first: date,
    last: date,
) -> int:
    """Return the days the capped exclusions of ``window`` leave out.

    The days of an illness that is not serious count against
    ``hospital_max_days``, those of a serious illness against
    ``serious_max_days``: each day once, the two maxima never summed for the
    same illness.

    Returns:
        The days left out from ``first`` to ``last``; zero without
        exclusions.
    """
    caps = window.exclusions
    if caps is None:
        return 0
    ordinary = serious = 0
    for episode in episodes:
        days = len(_left_out(episode, first, last))
        if episode.serious_illness:
            serious += days
        else:
            ordinary += days
    return min(ordinary, caps.hospital_max_days) + min(serious, caps.serious_max_days)


def for_worker(
    window: ComportoWindow | None, worker: SicknessWorker
) -> ComportoWindow | None:
    """Return the window of the worker: an apprentice's has its own limits.

    Returns:
        For an apprentice under a window with an ``apprentice`` comporto,
        the window with its days and exclusions; else ``window``.
    """
    if window is None or window.apprentice is None or not worker.apprentice:
        return window
    own = window.apprentice
    return window.model_copy(
        update={
            "comporto_days": own.comporto_days,
            "exclusions": own.exclusions,
            "apprentice": None,
        }
    )
