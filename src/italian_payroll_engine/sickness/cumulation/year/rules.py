"""Per-episode sick pay with a comporto or a carenza counted over episodes.

A CCNL may keep the per-episode rates and still count over several
episodes:

- the comporto: sick days of the year or a rolling window, or one illness
  by seniority (Commercio Art. 186, Edilizia ANCE Art. 26, ABI Art. 66);
- statutory pay of the last illness past a summed comporto (ABI Art. 66);
- the carenza: reduced from the n-th event of the year; relapses continue
  their event and exempt events do not count.

Incomplete history or unstated exemptions take higher pay and are reported.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import cached_property
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.full_time.rules import is_vertical
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError
from italian_payroll_engine.sickness.comporto.models import window_of, window_of_illness
from italian_payroll_engine.sickness.comporto.rules import (
    excluded_days,
    for_worker,
    hospital_days,
)
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.cumulation.year.cap.rules import year_capped
from italian_payroll_engine.sickness.cumulation.year.count.rules import count_day
from italian_payroll_engine.sickness.cumulation.year.history.rules import history_reach
from italian_payroll_engine.sickness.cumulation.year.minimum.rules import last_period
from italian_payroll_engine.sickness.cumulation.year.previous.rules import (
    previous_year_rate,
)
from italian_payroll_engine.sickness.cumulation.year.serious.rules import (
    certified_limit,
    protect_diagnosis,
    serious_rate,
)
from italian_payroll_engine.sickness.cumulation.year.vertical.rules import (
    vertical_beyond,
)
from italian_payroll_engine.sickness.day.episode_extension.rules import (
    disability_days,
    disability_limit,
    disability_window,
    serious_limit,
    serious_window,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.event.rules import event_rate, event_unsure
from italian_payroll_engine.sickness.history.models import relapse_chain
from italian_payroll_engine.sickness.short.rules import doubled_days
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.sickness.comporto.models import (
        ComportoBand,
        ComportoWindow,
    )
    from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode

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
    def vertical_ratio(self) -> Decimal:
        """Agreed vertical hours as a fraction of full-year full-time hours.

        Raises:
            InvalidInputError: When the stated hours are outside the full-time range.
        """
        if not self.rules.vertical_window_proportional or not is_vertical(
            self.worker.work_pattern, self.worker.week_days
        ):
            return _ONE
        pattern = self.worker.work_pattern
        ratio = self.worker.hours_share
        if pattern is not None and pattern.months is not None:
            ratio *= Decimal(len(pattern.months)) / Decimal(12)
        if not 0 < ratio <= 1:
            msg = "vertical hours must be between zero and full-time hours"
            raise InvalidInputError(
                msg,
                field="Employment.weekly_hours",
                feature="sickness",
            )
        return ratio

    @cached_property
    def window(self) -> ComportoWindow | None:
        """Comporto window of the seniority, illness and contract.

        Raises:
            InvalidInputError: When a proportional window has no day-based limit.
        """
        serious = bool(self.episode.serious_illness)
        window = window_of_illness(
            self.rules.comporto_windows, self._months, serious=serious
        )
        seniority = self.worker.seniority
        if seniority is not None:
            for candidate in self.rules.comporto_windows:
                threshold = candidate.seniority_after_months
                if threshold is None or self._months != threshold:
                    continue
                anniversary = day_after_months(
                    seniority.as_of, threshold - seniority.months
                )
                if self.episode.started_on > anniversary:
                    window = candidate
        window = for_worker(window, self.worker)
        if window is not None and self.vertical_ratio != 1:
            days = window.window_days
            if days is None:
                msg = "proportional vertical window requires a day-based window"
                raise InvalidInputError(
                    msg,
                    field="SicknessRules.comporto_windows",
                    feature="sickness",
                )
            window = window.model_copy(
                update={
                    "comporto_days": max(
                        1, int(window.comporto_days * self.vertical_ratio)
                    ),
                    "window_days": max(1, int(days * self.vertical_ratio)),
                }
            )
        extended = serious_window(
            window, self.episode.serious_illness, self.rules.serious_comporto_days
        )
        days = None if extended is None else self._disabled(extended.comporto_days)
        return disability_window(extended, self.worker.disabled, days)

    @cached_property
    def band(self) -> ComportoBand | None:
        """Comporto band of the seniority on the first day of the episode.

        An unknown seniority takes the first band.
        """
        return window_of(self.rules.comporto_bands, self._months)

    @property
    def limit(self) -> int:
        """Comporto of one illness, extended only for a timely certified episode."""
        band = self.band
        plain = certified_limit(self.episode, self.rules)
        plain = plain or self.rules.max_duration_days
        ordinary = plain if band is None else self.limit_of(band)
        extended = self.rules.single_episode_comporto_days
        certified = self.episode.same_episode_certified_on
        if (
            extended is not None
            and certified is not None
            and self.chain[-1].started_on <= certified <= self.episode.ended_on
            and self.year_days(certified) < ordinary
            and all(
                e in self.chain or e.ended_on < date(self.episode.started_on.year, 1, 1)
                for e in self.earlier
            )
        ):
            ordinary = max(ordinary, extended)
        if self.vertical_ratio != 1:
            ordinary = max(1, int(ordinary * self.vertical_ratio))
        ordinary = serious_limit(
            ordinary, self.episode.serious_illness, self.rules.serious_comporto_days
        )
        days = self._disabled(ordinary)
        return disability_limit(ordinary, self.worker.disabled, days)

    def _disabled(self, ordinary: int) -> int | None:
        """Return the comporto of a certified disabled worker, if the CCNL has one.

        Returns:
            That of :func:`disability_days` at the seniority of the illness.
        """
        first = self.episode.started_on
        return disability_days(self.rules, self._months, first, ordinary)

    def limit_of(self, band: ComportoBand) -> int:
        """Select the documented diagnosis-specific limit, if provided.

        Returns:
            The qualifying limit, otherwise the ordinary limit.
        """
        kind = self.episode.serious_illness_kind
        certified = certified_limit(self.episode, self.rules)
        if certified is not None:
            return certified
        if band.oncological_comporto_days is None:  # Studi: the stated illness
            serious = bool(self.episode.serious_illness)
        elif kind is SeriousIllnessKind.ONCOLOGICAL:  # ABI c. 5
            return band.oncological_comporto_days
        else:  # ABI c. 4: a documented diagnosis only
            serious = kind is not None
        ordinary = band.days_from(self.chain[-1].started_on)
        return (band.serious_comporto_days or ordinary) if serious else ordinary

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
            and self.offset + self.episode.days
            > bands[0].days_from(self.chain[-1].started_on)
        )

    @cached_property
    def ranks(self) -> tuple[int, int]:
        """Lowest and highest possible carenza event ranks of the episode.

        The lowest rank follows every earlier event not known exempt, the
        highest only those known not exempt; a relapse takes the rank of the
        event it continues, the full rate when that event is not recorded.
        """
        events, first = self.rules.carenza_by_event, self.chain[-1]
        if events is None or first.relapse_of is not None:
            return 1, 1
        end = first.started_on
        start = date(end.year, 1, 1)
        same = [
            e for e in self.earlier if not e.relapse_of and start <= e.started_on < end
        ]
        exempt = events.exemptions  # every event counts without exemptions
        stated = sum(not exempt or e.short_absence_exempt is False for e in same)
        possible = sum(not exempt or e.short_absence_exempt is not True for e in same)
        return 1 + possible, 1 + stated

    @property
    def carenza_rate(self) -> Decimal:
        """Carenza rate of the episode: the higher one when the rank is unsure."""
        return self._carenza_rate(1)

    def _carenza_rate(self, waiting_day: int) -> Decimal:
        """Carenza rate of a waiting day: higher when the rank is unsure.

        Returns:
            The applicable rate for this waiting day.
        """
        events = self.rules.carenza_by_event
        if self.episode.short_absence_exempt and (not events or events.exemptions):
            return self.rules.carenza_integration_rate
        if events is None:
            rate = previous_year_rate(self, waiting_day)
        else:
            rate = events.rate_of(self.ranks[1], waiting_day)
        return min(self.rules.carenza_integration_rate, rate)

    @property
    def exemption_reach(self) -> bool:
        """Whether an unstated exemption could lower the carenza paid."""
        low, high = self.ranks
        if self.rules.event_pay is not None:
            return event_unsure(self, self.rules.event_pay)
        events = self.rules.carenza_by_event
        exempt = self.episode.short_absence_exempt is True
        if exempt or not events or not events.exemptions:
            return False
        if all(
            events.rate_of(high, day) == events.rate_of(low, day) == _ONE
            for day in (1, 2, 3)
        ):
            return False
        return (
            any(
                events.rate_of(low, day) != events.rate_of(high, day)
                for day in (1, 2, 3)
            )
            or self.episode.short_absence_exempt is None
        )

    @property
    def history_reach(self) -> bool:
        """Whether sick days before the known history could change the count."""
        return history_reach(self)

    def day(self, index: int, day: date) -> CcnlDay:
        """Return the CCNL treatment of ``day``.

        Args:
            index: Episode day index of the relapse chain.
            day: The sick day.

        Returns:
            Whether the day is past a comporto (of the illness, year or
            window), and its rates, none past the integration cap of the year.

        Raises:
            MissingRequiredFactError: Fixed-term length was not supplied.
        """
        count = count_day(self, index, day, self.chain)
        beyond = self._beyond(day, count)
        share = self.rules.fixed_term_comporto_share
        if share is not None and self.worker.fixed_term:
            months = self.worker.contract_months
            if months is None:
                msg = "state FixedTerm.planned_months for the sickness limit"
                raise MissingRequiredFactError(
                    msg,
                    feature="sickness",
                    remediation="State the planned length of the contract in months.",
                )
            first = self.worker.hired_on or min(
                e.started_on for e in (*self.earlier, self.episode)
            )
            beyond = beyond or self.days_from(first, day) > share.days(months)
        serious = event_rate(self, index, day)
        serious = serious_rate(self, day, count) if serious is None else serious
        certified = self._certified_share(day, count)
        serious = serious if certified is None else certified
        vertical = vertical_beyond(self, day)
        treatment = CcnlDay(
            beyond_comporto=beyond if vertical is None else vertical,
            rate=self.target_rate(index) if serious is None else serious,
            carenza_rate=self._carenza_rate(index) if serious is None else serious,
            employer_unpaid=certified is not None and not certified,
        )
        last = protect_diagnosis(
            self, day, last_period(self.rules, self._months, index, treatment)
        )
        if self.rules.excluded_treatment_days and day in (
            self.episode.excluded_comporto_days or ()
        ):
            return last  # a treatment day is out of the days of the year too
        episodes = (*self.earlier, self.episode)
        return year_capped(self.rules, lambda: self.year_days(day), last, episodes, day)

    def _protected(self, day: date) -> int:
        rule = self.rules.disability_extension
        certified = self.episode.intensive_support_disability_illness is True
        return 0 if rule is None else rule.protected_on(day, certified=certified)

    def _beyond(self, day: date, count: int) -> bool:
        """Return whether ``day``, the ``count``-th, is past a comporto.

        Returns:
            One number over the days counted back: the window alone ends the
            job, not the relapses of an illness spread over a longer time.
        """
        window, protected = self.window, self._protected(day)
        limit = max(self.limit, protected)
        if window is None:
            return count > limit
        most = max(self.limit_of(window), protected)
        alone = window.window_days is not None and most == limit
        return self.window_days(window, day) > most or (count > limit and not alone)

    def _certified_share(self, day: date, count: int) -> Decimal | None:
        rule, window = self.rules.disability_extension, self.window
        if rule is None or not self._protected(day):
            return None
        counted = count if window is None else self.window_days(window, day)
        ordinary = self.limit if window is None else self.limit_of(window)
        return rule.certified_share(counted, ordinary)

    @cached_property
    def chain(self) -> tuple[SicknessEpisode, ...]:
        """The episode and the recorded episodes it continues, the first last."""
        return relapse_chain(self.episode, self.earlier)
