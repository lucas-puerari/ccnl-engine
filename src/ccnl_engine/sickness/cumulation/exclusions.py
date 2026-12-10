"""The absences the sick-pay and comporto counts of a CCNL leave out.

Esercizi cinematografici art. 64: "Nel computo del limite della
conservazione del posto e del trattamento economico [...] non saranno
conteggiate: - le assenze dovute a ricovero ospedaliero, compreso il day
hospital; - le terapie salvavita; - i periodi di assenza continuativa
superiori ad un mese dovuti a gravi patologie, entro il limite complessivo
di 90 giorni".  The hospital stays are
:attr:`~ccnl_engine.sickness.integration.cumulation.SicknessCumulation.hospital_excluded_from_counts`;
the therapy days are the stated ``SicknessEpisode.excluded_comporto_days``;
a continuous absence is an episode of a serious illness
(``SicknessEpisode.serious_illness``) longer than ``serious_after_days``,
whose days are left out up to ``serious_max_days`` over the window, the
earliest first, each day once.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = ["CountExclusions", "excluded_days"]


class CountExclusions(BaseModel):
    """The therapy days and serious illnesses both counts leave out.

    Attributes:
        therapy_days: Whether the stated therapy days are left out.
        serious_after_days: Days an episode of a serious illness must last
            for its days to be left out ("superiori ad un mese": 30).
        serious_max_days: Days of such episodes left out at most over the
            window ("entro il limite complessivo di 90 giorni").
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    therapy_days: bool = False
    serious_after_days: int = Field(ge=1)
    serious_max_days: int = Field(ge=1)
    provenance: RuleProvenance


def excluded_days(
    episodes: Iterable[SicknessEpisode],
    first: date,
    last: date,
    *,
    hospital: bool,
    other: CountExclusions | None,
) -> int:
    """Return the sick days from ``first`` to ``last`` the counts leave out.

    Returns:
        The days of the hospital stays when ``hospital``, of the therapy
        days and of the long serious episodes up to their maximum under
        ``other``, each day once.
    """
    ordered = sorted(episodes, key=lambda e: e.started_on)
    left: set[date] = set()
    if hospital:
        left.update(_stay_days(ordered, first, last))
    if other is None:
        return len(left)
    if other.therapy_days:
        left.update(
            d
            for episode in ordered
            for d in episode.excluded_comporto_days or ()
            if first <= d <= last
        )
    serious = [d for d in _serious_days(ordered, first, last, other) if d not in left]
    left.update(serious[: other.serious_max_days])
    return len(left)


def _stay_days(episodes: list[SicknessEpisode], first: date, last: date) -> list[date]:
    return [
        d
        for episode in episodes
        for start, end in episode.hospital_stays or ()
        for d in _days(max(start, first), min(end, last))
    ]


def _serious_days(
    episodes: list[SicknessEpisode], first: date, last: date, other: CountExclusions
) -> list[date]:
    return [
        d
        for episode in episodes
        if episode.serious_illness
        and (episode.ended_on - episode.started_on).days + 1 > other.serious_after_days
        for d in _days(max(episode.started_on, first), min(episode.ended_on, last))
    ]


def _days(start: date, end: date) -> list[date]:
    return [start + timedelta(days=i) for i in range((end - start).days + 1)]
