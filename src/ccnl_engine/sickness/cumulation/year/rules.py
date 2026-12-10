"""Per-episode sick pay with a comporto or a carenza counted over episodes.

A CCNL may keep the per-episode rates and still count over several
episodes:

- the comporto: the sick days of every episode of the calendar year,
  against ``max_duration_days`` (Commercio Art. 186);
- the comporto: the sick days of the months of a window that end on the
  day, against the days of the window of the worker's seniority, on top of
  ``max_duration_days`` for one illness (Edilizia ANCE Art. 26: nine months
  in 20, twelve in 24 above three and a half years);
- the comporto of one illness by the worker's seniority, in place of
  ``max_duration_days`` (ABI Art. 66 c. 1: 6 to 22 months);
- past a comporto summed over windows, the statutory pay the last illness
  keeps (ABI Art. 66 c. 3: R.D.L. 1825/1924);
- the carenza: paid at a lower rate from the n-th event of the year
  (:class:`~ccnl_engine.sickness.integration.condition.models.CarenzaByEvent`).  A
  relapse continues its event; an event the CCNL exempts is not counted.

The count reads the recorded episodes.  When the history is known only from
a day after the start of the year or of the window, or an earlier event
does not say whether the CCNL exempts it, the count can be wrong: the
higher pay is applied and the treatment says so
(:attr:`YearTreatment.history_reach`, :attr:`YearTreatment.exemption_reach`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import cached_property
from typing import TYPE_CHECKING

from ccnl_engine.sickness.comporto.models import window_of, window_of_illness
from ccnl_engine.sickness.comporto.rules import excluded_days, for_worker, hospital_days
from ccnl_engine.sickness.cumulation.rules import CcnlDay
from ccnl_engine.sickness.cumulation.year.cap import year_capped
from ccnl_engine.sickness.cumulation.year.minimum import last_period
from ccnl_engine.sickness.diagnosis import SeriousIllnessKind
from ccnl_engine.sickness.short.rules import doubled_days

if TYPE_CHECKING:
    from collections.abc import Callable

    from ccnl_engine.sickness.comporto.models import ComportoBand, ComportoWindow
    from ccnl_engine.sickness.cumulation.rules import SicknessWorker
    from ccnl_engine.sickness.integration.models import SicknessRules
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = ["YearTreatment"]

_ONE = Decimal(1)


def _overlap(episode: SicknessEpisode, first: date, last: date) -> int:
    span = episode.within(first, last)
    return 0 if span is None else (span[1] - span[0]).days + 1


@dataclass(frozen=True)
class YearTreatment:
    """CCNL treatment of the days of one episode, counted over episodes.

    Attributes:
        rules: CCNL sickness rules, with a calendar-year comporto, comporto
            windows or bands, or a carenza by event.
        episode: The episode.
        earlier: Recorded episodes that started before it.
        worker: Seniority and known history of the worker; the history is
            complete from ``known_from``, all of it when ``None``.
        target_rate: Integration target of an episode day index.
        offset: Sick days of the episodes the episode continues as a relapse.
    """

    rules: SicknessRules
    episode: SicknessEpisode
    earlier: tuple[SicknessEpisode, ...]
    worker: SicknessWorker
    target_rate: Callable[[int], Decimal]
    offset: int = 0

    def year_days(self, day: date) -> int:
        """Return the sick days of the calendar year of ``day`` up to ``day``.

        Returns:
            The recorded days of the year and those of the episode.
        """
        return self.days_from(date(day.year, 1, 1), day)

    def days_from(self, first: date, day: date) -> int:
        """Return the sick days from ``first`` up to ``day``.

        Returns:
            The recorded days and those of the episode.
        """
        episodes = (*self.earlier, self.episode)
        days = sum(_overlap(e, first, day) for e in episodes)
        if self.rules.excluded_treatment_days:
            days -= sum(
                first <= excluded <= day
                for e in episodes
                for excluded in e.excluded_comporto_days or ()
            )
        return days

    def window_days(self, window: ComportoWindow, day: date) -> int:
        """Return the sick days of ``window`` ending on ``day``.

        Returns:
            The days from the start of the window, less the days of the
            hospital stays when the window leaves them out and the days its
            capped exclusions leave out.
        """
        episodes = (*self.earlier, self.episode)
        first = window.first_day(day, [(e.started_on, e.ended_on) for e in episodes])
        days = self.days_from(first, day)
        if window.hospital_excluded:
            days -= sum(hospital_days(e, first, day) for e in episodes)
        doubled = doubled_days(
            self.rules.short_absence_deductions, episodes, first, day
        )
        return days - excluded_days(window, episodes, first, day) + doubled

    @cached_property
    def _months(self) -> int:
        """Seniority months on the first day of the episode, ``0`` if unknown."""
        seniority = self.worker.seniority
        return 0 if seniority is None else seniority.months_at(self.episode.started_on)

    @cached_property
    def window(self) -> ComportoWindow | None:
        """Comporto window of the seniority (first if unknown), illness, contract."""
        serious = bool(self.episode.serious_illness)
        window = window_of_illness(
            self.rules.comporto_windows, self._months, serious=serious
        )
        return for_worker(window, self.worker)

    @cached_property
    def band(self) -> ComportoBand | None:
        """Comporto band of the seniority on the first day of the episode.

        An unknown seniority takes the first band.
        """
        return window_of(self.rules.comporto_bands, self._months)

    @property
    def limit(self) -> int:
        """Comporto of one illness: of the seniority band, if the CCNL has bands."""
        band = self.band
        return self._limit(band) if band is not None else self.rules.max_duration_days

    def _limit(self, band: ComportoBand) -> int:
        """Select the documented diagnosis-specific limit, if provided.

        Returns:
            The qualifying limit, otherwise the ordinary limit.
        """
        kind = self.episode.serious_illness_kind
        if band.oncological_comporto_days is None:  # Studi: the stated illness
            serious = bool(self.episode.serious_illness)
        elif kind is SeriousIllnessKind.ONCOLOGICAL:  # ABI c. 5
            return band.oncological_comporto_days
        else:  # ABI c. 4: a documented diagnosis only
            serious = kind is not None
        extended = band.serious_comporto_days or band.comporto_days
        return extended if serious else band.comporto_days

    @property
    def seniority_reach(self) -> bool:
        """Whether an unknown seniority could keep the job past the first band.

        The days of the episode and of those it continues pass the comporto
        of the first band, and a later band would give more.
        """
        bands = self.rules.comporto_bands
        return (
            self.worker.seniority is None
            and len(bands) > 1
            and self.offset + self.episode.days > bands[0].comporto_days
        )

    @cached_property
    def _events(self) -> tuple[Decimal, Decimal]:
        """Carenza rates of the lowest and of the highest rank of the episode.

        The lowest rank follows every earlier event not known exempt, the
        highest only those known not exempt; a relapse takes the rank of the
        event it continues, the full rate when that event is not recorded.
        """
        events, first = self.rules.carenza_by_event, self._chain[-1]
        if events is None or first.relapse_of is not None:
            return _ONE, _ONE
        end = first.started_on
        start = date(end.year, 1, 1)
        same = [
            e for e in self.earlier if not e.relapse_of and start <= e.started_on < end
        ]
        exempt = events.exemptions  # every event counts without exemptions
        stated = sum(not exempt or e.short_absence_exempt is False for e in same)
        possible = sum(not exempt or e.short_absence_exempt is not True for e in same)
        return events.rate_of(1 + possible), events.rate_of(1 + stated)

    @property
    def carenza_rate(self) -> Decimal:
        """Carenza rate of the episode: the higher one when the rank is unsure."""
        events = self.rules.carenza_by_event
        if self.episode.short_absence_exempt and (not events or events.exemptions):
            return self.rules.carenza_integration_rate
        return min(self.rules.carenza_integration_rate, self._events[1])

    @property
    def exemption_reach(self) -> bool:
        """Whether an unstated exemption could lower the carenza paid."""
        low, high = self._events
        events = self.rules.carenza_by_event
        exempt = self.episode.short_absence_exempt is True
        if exempt or high == _ONE == low or not events or not events.exemptions:
            return False
        return low != high or self.episode.short_absence_exempt is None

    @property
    def history_reach(self) -> bool:
        """Whether sick days before the known history could change the count."""
        known = self.worker.known_from
        start = self.episode.started_on
        firsts = [date(start.year, 1, 1)] if self.rules.counts_the_year else []
        if self.window is not None:
            firsts.append(self.window.first_day(start))
        return known is not None and bool(firsts) and known > min(firsts)

    def day(self, index: int, day: date) -> CcnlDay:
        """Return the CCNL treatment of ``day``.

        Args:
            index: Episode day index of the relapse chain.
            day: The sick day.

        Returns:
            Whether the day is past a comporto (of the illness, year or
            window), and its rates, none past the integration cap of the year.
        """
        limit = self.limit
        count = self._count(index, day)
        window = self.window
        summed = window is not None and self.window_days(window, day) > self._limit(
            window
        )
        serious = self._serious_rate(day, count)
        treatment = CcnlDay(
            beyond_comporto=count > limit or summed,
            rate=self.target_rate(index) if serious is None else serious,
            carenza_rate=self.carenza_rate if serious is None else serious,
        )
        last = last_period(self.rules, self._months, index, treatment)
        return year_capped(self.rules, lambda: self.year_days(day), last)

    def _count(self, index: int, day: date) -> int:
        """Count the day against one illness, excluding qualifying treatment.

        Returns:
            Days counted toward the episode or calendar-year limit.
        """
        count = self.year_days(day) if self.rules.comporto_calendar_year else index
        if not self.rules.excluded_treatment_days or self.rules.comporto_calendar_year:
            return count
        return count - sum(
            excluded <= day
            for e in self._chain
            for excluded in e.excluded_comporto_days or ()
        )

    @cached_property
    def _chain(self) -> tuple[SicknessEpisode, ...]:
        """The episode and the recorded episodes it continues, the first last."""
        chain = [self.episode]
        while (previous := chain[-1].relapse_of) is not None:
            found = next((e for e in self.earlier if e.episode_id == previous), None)
            if found is None or found in chain:
                break
            chain.append(found)
        return tuple(chain)

    def _serious_rate(self, day: date, count: int) -> Decimal | None:
        """Rate of the additional days (Studi art. 121), carenza days included.

        Returns:
            The rate of the serious-illness band holding on the day, if any.
        """
        if not self.episode.serious_illness:
            return None
        window = self.window
        paid_count = self.window_days(window, day) if window is not None else count
        bands = self.rules.serious_day_bands
        band = next((b for b in bands if b.holds(paid_count)), None)
        return None if band is None else band.integration_rate
