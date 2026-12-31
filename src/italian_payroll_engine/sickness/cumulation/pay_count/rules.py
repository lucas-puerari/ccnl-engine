"""The sick days the count of the pay limits leaves out or counts twice.

Unionmeccanica-Confapi art. 55 point 3 (CCNL 3 July 2017, pp. 138-139):

- "Fatti salvi i periodi di conservazione del posto sopra definiti, nel
  computo dei limiti di trattamento economico non saranno conteggiati e
  quindi retribuiti ad intera retribuzione globale: a) i periodi di ricovero
  ospedaliero di durata superiore a 10 giorni continuativi, fino ad un
  massimo di" 60, 75, 90 days by seniority, "b) i periodi di malattia di
  durata superiore a 21 giorni continuativi" up to the same days, "e
  comunque fino ad un limite massimo di 120 giorni complessivi per gli
  eventi di cui alle lettere a) e b) unitariamente considerati";
- "l'ottava e le successive assenze di durata non superiore a 5 giorni
  verranno computate in misura doppia ai fini del calcolo dei limiti di
  trattamento economico; a tali effetti non verranno considerate le assenze
  dovute a ricovero ospedaliero, compreso il day hospital".

Both are counted over the window of the cumulation that ends on the day.
The days of a qualifying stay or illness are left out whole, the earliest
first, a stay before an illness (maintainer decision of 2026-12-07, general
criterion 1: the reading that leaves out more days); they still count for
the comporto.  An absence with a stated hospital stay is not a short one.
"""

from __future__ import annotations

import itertools
from datetime import date, timedelta
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["PayCountBand", "PayCountRules", "doubled_short_days", "excluded_pay_days"]


class PayCountBand(BaseModel):
    """The days of each kind left out of the pay count from a seniority.

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            band applies.
        max_days: Days of the stays, and days of the long illnesses, left
            out at most over the window.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    max_days: int = Field(ge=1)


class PayCountRules(BaseModel):
    """What the count of the full and reduced pay days leaves out or doubles.

    Attributes:
        hospital_more_than_days: A stay longer than these consecutive days
            is left out; ``None`` leaves ordinary stays in the count.
        illness_more_than_days: An episode longer than these calendar days
            is left out; ``None`` leaves ordinary episodes in the count.
        certified_treatment: The caller's certified treatment dates share the
            hospital allowance, even when outside a stay.
        bands: The days of each kind left out at most, by seniority, the
            first from 0 months.
        total_max_days: Days of both kinds left out at most.
        short_max_days: Days of an absence that is short; zero disables doubling.
        short_double_from: Rank in the window of the first short absence
            whose days count twice.
        provenance: Source of the pay exclusions.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hospital_more_than_days: int | None = Field(default=None, ge=0)
    illness_more_than_days: int | None = Field(default=None, ge=1)
    certified_treatment: bool = False
    bands: tuple[PayCountBand, ...] = Field(min_length=1)
    total_max_days: int = Field(ge=1)
    short_max_days: int = Field(default=0, ge=0)
    short_double_from: int = Field(default=1, ge=1)
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _increasing(self) -> Self:
        starts = [b.seniority_months_from for b in self.bands]
        if starts[0] != 0 or any(b <= a for a, b in itertools.pairwise(starts)):
            msg = f"pay count bands must start at 0 months and increase; got {starts}"
            raise ValueError(msg)
        return self

    def max_of(self, months: int) -> int:
        """Return the days of each kind left out at ``months`` of seniority.

        Returns:
            The ``max_days`` of the last band the seniority reaches.
        """
        return [b for b in self.bands if b.seniority_months_from <= months][-1].max_days


def _span(first: date, last: date) -> list[date]:
    return [first + timedelta(days=n) for n in range((last - first).days + 1)]


def _candidates(
    rules: PayCountRules, episodes: Iterable[SicknessEpisode], first: date, last: date
) -> tuple[set[date], set[date]]:
    """Return the days of the long stays and of the long illnesses.

    Returns:
        Both sets of days, from ``first`` to ``last``.
    """
    stays: set[date] = set()
    illness: set[date] = set()
    for episode in episodes:
        minimum = rules.hospital_more_than_days
        for start, end in episode.hospital_stays or ():
            if minimum is not None and (end - start).days + 1 > minimum:
                stays.update(_span(max(start, first), min(end, last)))
        if rules.certified_treatment:
            stays.update(
                d for d in episode.excluded_comporto_days or () if first <= d <= last
            )
        minimum = rules.illness_more_than_days
        if minimum is not None and episode.days > minimum:
            illness.update(
                _span(max(episode.started_on, first), min(episode.ended_on, last))
            )
    return stays, illness


def excluded_pay_days(
    rules: PayCountRules,
    episodes: Iterable[SicknessEpisode],
    window: tuple[date, date],
    months: int,
) -> frozenset[date]:
    """Return the sick days of ``window`` the pay count leaves out.

    Args:
        rules: The rules of the count.
        episodes: The episodes of the window.
        window: Its first and last day.
        months: Completed months of seniority of the band.

    Returns:
        The days of the long stays and of the long illnesses, the earliest
        first, a stay day before an illness day, up to the days of the band
        of each kind and the total.
    """
    stays, illness = _candidates(rules, episodes, *window)
    cap = rules.max_of(months)
    left: list[date] = []
    taken = {True: 0, False: 0}
    for day in sorted(stays | illness):
        kind = day in stays and taken[True] < cap
        if not kind and (day not in illness or taken[False] >= cap):
            continue
        taken[kind] += 1
        left.append(day)
    return frozenset(left[: rules.total_max_days])


def doubled_short_days(
    rules: PayCountRules,
    episodes: Iterable[SicknessEpisode],
    window: tuple[date, date],
) -> int:
    """Return the sick days of ``window`` the pay count adds once more.

    Returns:
        The days within the window of each short absence without a
        hospital stay from the ``short_double_from``-th of the window, in
        start order.
    """
    first, last = window
    short = sorted(
        (
            e
            for e in episodes
            if e.days <= rules.short_max_days
            and not e.hospital_stays
            and e.within(first, last) is not None
        ),
        key=lambda e: e.started_on,
    )
    doubled = 0
    for episode in short[rules.short_double_from - 1 :]:
        start, end = max(episode.started_on, first), min(episode.ended_on, last)
        doubled += (end - start).days + 1
    return doubled
