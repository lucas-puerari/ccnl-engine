"""The absences the sick-pay and comporto counts of a CCNL leave out.

Esercizi cinematografici art. 64: "Nel computo del limite della
conservazione del posto e del trattamento economico [...] non saranno
conteggiate: - le assenze dovute a ricovero ospedaliero, compreso il day
hospital; - le terapie salvavita; - i periodi di assenza continuativa
superiori ad un mese dovuti a gravi patologie, entro il limite complessivo
di 90 giorni".  The hospital stays are
:attr:`~italian_payroll_engine.sickness.integration.cumulation.models.SicknessCumulation.hospital_excluded_from_counts`;
the therapy days are the stated ``SicknessEpisode.excluded_comporto_days``;
a continuous absence is an episode of a serious illness
(``SicknessEpisode.serious_illness``) longer than ``serious_after_days``,
whose days are left out up to ``serious_max_days`` over the window, the
earliest first, each day once.

Autoscuole art. 23 A c. 8: "si sommano tutti i periodi di assenza per
malattia, ad esclusione di quelli per T.B.C.": the stated days alone, no
serious illness.

Comparto Sanità art. 41 c. 1: the days of the therapies and of their stays
"sono esclusi dal computo [...] In tali giornate il dipendente ha diritto
all'intero trattamento economico": each such day is paid in full too, past
the months of full pay and past the comporto (``therapy_in_full``).
"""

from __future__ import annotations

from datetime import date, timedelta
from itertools import islice
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator

    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["CountExclusions", "excluded_days", "therapy_in_full"]


class CountExclusions(BaseModel):
    """The therapy days and serious illnesses both counts leave out.

    Attributes:
        therapy_days: Whether the stated days (therapies, T.B.C.) are left out.
        certified_hospital: Exclude hospital days of a stated qualifying serious
            illness alongside the stated treatment dates.
        therapy_in_full: Whether each of them is paid in full, whatever the
            count of the other days has reached.
        therapy_on_hourly_basis: Use the components of the contractual hourly
            quota for the full-pay target on certified treatment days.
        therapy_comporto_only: Keep the stated days in the ordinary pay
            count even though they are excluded from job protection.
        serious_after_days: Days an episode of a serious illness must last
            for its days to be left out ("superiori ad un mese": 30);
            ``None`` leaves none out.
        any_illness: Whether the long episodes need not be of a serious
            illness (Unimatica-Confapi art. 70: "i periodi di assenza
            continuativa superiori ad un mese" alone).
        serious_max_days: Days of such episodes left out at most over the
            window ("entro il limite complessivo di 90 giorni").
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    therapy_days: bool = False
    certified_hospital: bool = False
    therapy_in_full: bool = False
    therapy_on_hourly_basis: bool = False
    therapy_comporto_only: bool = False
    serious_after_days: int | None = Field(default=None, ge=1)
    any_illness: bool = False
    serious_max_days: int = Field(default=0, ge=0)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_serious(self) -> Self:
        if self.therapy_in_full and not self.therapy_days:
            msg = "therapy_in_full needs therapy_days"
            raise ValueError(msg)
        if (self.serious_after_days is None) != (self.serious_max_days == 0):
            msg = "serious_after_days and serious_max_days go together"
            raise ValueError(msg)
        return self


def therapy_in_full(
    other: CountExclusions | None, episode: SicknessEpisode, day: date
) -> bool:
    """Whether ``day`` is a therapy day the CCNL pays in full.

    Returns:
        ``True`` for a stated day of ``episode`` under ``therapy_in_full``.
    """
    if other is None or not other.therapy_in_full:
        return False
    return day in (episode.excluded_comporto_days or ()) or (
        other.certified_hospital and _certified_stay(episode, day)
    )


def _certified_stay(episode: SicknessEpisode, day: date) -> bool:
    """Identify a stay for a stated qualifying serious illness.

    Returns:
        Whether the day is within a stay for such an illness.
    """
    return _certified(episode) and any(
        first <= day <= last for first, last in episode.hospital_stays or ()
    )


def _certified(episode: SicknessEpisode) -> bool:
    """Use either existing declaration of the clause's qualifying condition.

    Returns:
        Whether the qualifying serious condition has been stated.
    """
    return episode.serious_illness is True or (
        episode.serious_illness_kind
        is SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
    )


def excluded_days(
    episodes: Iterable[SicknessEpisode],
    first: date,
    last: date,
    *,
    hospital: bool,
    other: CountExclusions | None,
    days: Callable[[date, date], int] | None = None,
    for_pay: bool = False,
) -> int:
    """Return the sick days from ``first`` to ``last`` the counts leave out.

    Returns:
        The days of the hospital stays when ``hospital``, of the therapy
        days and of the long serious episodes up to their maximum under
        ``other``, each day once; of them, those ``days`` counts when given.
    """
    ordered = sorted(episodes, key=lambda e: e.started_on)
    left: set[date] = set()
    if hospital:
        left.update(_stay_days(ordered, first, last))
    if other is None:
        return _counted(left, days)
    if other.therapy_days and not (for_pay and other.therapy_comporto_only):
        left.update(
            d
            for episode in ordered
            for d in episode.excluded_comporto_days or ()
            if first <= d <= last
        )
    if other.certified_hospital:
        left.update(_stay_days([e for e in ordered if _certified(e)], first, last))
    spans = _serious_spans(ordered, first, last, other)
    if not left:
        # A long illness counts its window again for every day of every month:
        # measure its stretch, not each day of it.
        return _measured(spans, other.serious_max_days, days)
    serious = (d for start, end in spans for d in _days(start, end) if d not in left)
    left.update(list(islice(serious, other.serious_max_days)))
    return _counted(left, days)


def _measured(
    spans: list[tuple[date, date]],
    maximum: int,
    days: Callable[[date, date], int] | None,
) -> int:
    """Return the first ``maximum`` days of ``spans``, those ``days`` counts.

    Returns:
        The same number as one day at a time, a stretch at a time.
    """
    found = 0
    for start, end in spans:
        taken = min((end - start).days + 1, maximum)
        if taken <= 0:
            continue
        maximum -= taken
        final = start + timedelta(days=taken - 1)
        found += taken if days is None else days(start, final)
    return found


def _counted(left: set[date], days: Callable[[date, date], int] | None) -> int:
    return len(left) if days is None else sum(days(d, d) for d in left)


def _stay_days(episodes: list[SicknessEpisode], first: date, last: date) -> list[date]:
    return [
        d
        for episode in episodes
        for start, end in episode.hospital_stays or ()
        for d in _days(max(start, first), min(end, last))
    ]


def _serious_spans(
    episodes: list[SicknessEpisode], first: date, last: date, other: CountExclusions
) -> list[tuple[date, date]]:
    """Return the days of the long serious episodes from ``first`` to ``last``.

    Returns:
        One stretch an episode, in date order; the episodes of a history never
        overlap.  A stretch outside the interval ends before it starts.
    """
    after = other.serious_after_days
    if after is None:
        return []
    return [
        (max(episode.started_on, first), min(episode.ended_on, last))
        for episode in episodes
        if (other.any_illness or episode.serious_illness)
        and (episode.ended_on - episode.started_on).days + 1 > after
    ]


def _days(start: date, end: date) -> Iterator[date]:
    return (start + timedelta(days=i) for i in range((end - start).days + 1))
