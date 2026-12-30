"""Days a comporto window leaves out of its count, and the window of a worker.

Igiene ambientale art. 43 B c. 3: the hospital stays "non si computano ai
fini del raggiungimento dei periodi di conservazione del posto [...] fino ad
un massimo complessivo di 120 giorni di calendario nel medesimo arco
temporale"; c. 4: for a serious illness the stays "ed i giorni di assenza
direttamente correlati alle citate terapie [...] fino ad un massimo
complessivo di 300 giorni".  Art. 14 c. 14: the apprentice keeps the job
for 240 days, "i periodi di franchigia [...] sono pari rispettivamente a 80
e 200 giorni".  Multiservizi art. 11: that of a fixed-term contract is "limitata
ad un periodo massimo pari ad un terzo della durata del contratto iniziale".
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.sickness.comporto.models import ComportoWindow
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.models import SicknessEpisode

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


def _stays(episode: SicknessEpisode, first: date, last: date) -> set[date]:
    """Return the days of the hospital stays of ``episode`` in the span.

    Returns:
        The days from ``first`` to ``last`` within its stated stays.
    """
    return _within(episode.hospital_stays or (), first, last)


def _within(spans: tuple[tuple[date, date], ...], first: date, last: date) -> set[date]:
    """Return the days of ``spans`` from ``first`` to ``last``.

    Returns:
        Each day once.
    """
    days: set[date] = set()
    for start, end in spans:
        low, high = max(start, first), min(end, last)
        days.update(low + timedelta(days=n) for n in range((high - low).days + 1))
    return days


def _therapy(episode: SicknessEpisode, first: date, last: date) -> set[date]:
    """Return the therapy days of a serious illness in the span.

    Returns:
        Its ``excluded_comporto_days`` from ``first`` to ``last``; none for
        an illness that is not serious.
    """
    if not episode.serious_illness:
        return set()
    therapy = episode.excluded_comporto_days or ()
    return {day for day in therapy if first <= day <= last}


def _whole_cases(
    window: ComportoWindow, episode: SicknessEpisode, first: date, last: date
) -> set[date]:
    """Return the days ``window`` leaves out with their case.

    Returns:
        Every day in the span of a serious illness; else the hospital stays,
        the first days of the convalescences and the stated days.
    """
    cases = window.cases_left_out
    if cases is None:
        return set()
    if episode.serious_illness:
        return _within(((episode.started_on, episode.ended_on),), first, last)
    reach = timedelta(days=cases.convalescence_max_days - 1)
    rest = tuple(
        (start, min(end, start + reach)) for start, end in episode.convalescence or ()
    )
    stated = {d for d in episode.excluded_comporto_days or () if first <= d <= last}
    return stated | _within((*(episode.hospital_stays or ()), *rest), first, last)


def excluded_days(
    window: ComportoWindow,
    episodes: Iterable[SicknessEpisode],
    first: date,
    last: date,
) -> int:
    """Return the days the cases or capped exclusions of ``window`` leave out.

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
        return sum(len(_whole_cases(window, e, first, last)) for e in episodes)
    ordinary = serious = 0
    for episode in episodes:
        stays = _stays(episode, first, last)
        therapy = _therapy(episode, first, last) - stays
        if episode.serious_illness:
            serious += len(stays) + len(therapy)
        else:
            ordinary += len(stays)
            serious += len(therapy)
    return min(ordinary, caps.hospital_max_days) + min(serious, caps.serious_max_days)


def for_worker(
    window: ComportoWindow | None, worker: SicknessWorker
) -> ComportoWindow | None:
    """Return the window of the worker, with the limits of the contract.

    Returns:
        For an apprentice under a window with an ``apprentice`` comporto,
        the window with its days and exclusions; for a fixed-term contract
        of a stated length, the part of it when the CCNL sets one and it is
        shorter; else ``window``.
    """
    if window is None:
        return None
    share, months = window.fixed_term_share, worker.contract_months
    if share is not None and worker.fixed_term and months is not None:
        days = min(window.comporto_days, share.days(months))
        window = window.model_copy(update={"comporto_days": days})
    if window.apprentice is None or not worker.apprentice:
        return window
    own = window.apprentice
    return window.model_copy(
        update={
            "comporto_days": own.comporto_days,
            "exclusions": own.exclusions,
            "apprentice": None,
        }
    )
