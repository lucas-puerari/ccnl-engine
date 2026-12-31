"""CCNL sick pay counted over the sickness of several episodes.

Count the economic progression on the treatment chain when ``reset_after_days``
links episodes, otherwise on the dates in the window. The band sets full pay,
then steps or a reduced rate. Job protection is a separate rolling count.
An agreement may also reduce pay for short events by their rank in the year.

The band is the one of the first day of the episode; what the days before
:attr:`SicknessWorker.known_from` could change is reported by
:mod:`~italian_payroll_engine.sickness.cumulation.results`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from functools import cached_property
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.events import rules as events
from italian_payroll_engine.sickness.cumulation.exclusions.rules import excluded_days
from italian_payroll_engine.sickness.cumulation.extended import rules as ext
from italian_payroll_engine.sickness.cumulation.limits import rules as lim
from italian_payroll_engine.sickness.cumulation.restart.annual.rules import (
    annual_restart_counts,
)
from italian_payroll_engine.sickness.cumulation.restart.rules import (
    chain_after_restart,
    restart_day,
)
from italian_payroll_engine.sickness.cumulation.shared.rules import absence_days
from italian_payroll_engine.sickness.cumulation.term import rules as term
from italian_payroll_engine.sickness.cumulation.worker.models import (
    ShortAbsence,
    SicknessWorker,
)
from italian_payroll_engine.sickness.medical.rules import split_visit_days
from italian_payroll_engine.sickness.window.rules import window_start

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.band.models import (
        SicknessSeniorityBand,
    )
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = [
    "CcnlDay",
    "CumulativeTreatment",
    "ShortAbsence",
    "SicknessWorker",
]

_ONE = Decimal(1)


@dataclass(frozen=True)
class CcnlDay:
    """CCNL treatment of one sick day.

    Attributes:
        beyond_comporto: Whether the day is past the comporto.
        rate: Integration target of an indemnified day.
        carenza_rate: Share of the daily pay of a waiting day.
        uncovered_only: Whether the rate is paid only on a day INPS does not.
        employer_unpaid: Protected day after the agreement's employer-paid
            limit: the insurer's indemnity remains, even on a holiday.
    """

    beyond_comporto: bool
    rate: Decimal
    carenza_rate: Decimal
    uncovered_only: bool = False
    employer_unpaid: bool = False


@dataclass(frozen=True)
class CumulativeTreatment:
    """CCNL treatment of the days of one episode, after the earlier ones.

    Attributes:
        rules: CCNL sickness rules.
        cumulation: Their cumulation; the rules carry it.
        episode: The episode, from its first day.
        earlier: Recorded episodes that started before it, in start order.
        worker: Seniority, hire date and known history of the worker.
    """

    rules: SicknessRules
    cumulation: SicknessCumulation
    episode: SicknessEpisode
    earlier: tuple[SicknessEpisode, ...]
    worker: SicknessWorker = field(default_factory=SicknessWorker)

    def band_on(self, day: date) -> SicknessSeniorityBand:
        """Return the band of the seniority on ``day``, the first if unknown."""
        seniority = self.worker.seniority
        months = 0 if seniority is None else seniority.months_at(day)
        return term.band_of(self.cumulation, self.worker, months)

    @cached_property
    def band(self) -> SicknessSeniorityBand:
        """Seniority band on the first day of the episode."""
        band = term.calendar_band(self, self.band_on(self.episode.started_on))
        rounded = self.cumulation.fixed_term_rounded_pay
        if self.worker.fixed_term and rounded is not None:
            months = rounded.months(self.worker)
            if months is not None:
                return rounded.band(band, months)
        return band

    @cached_property
    def chain(self) -> tuple[int, date]:
        """Days of the earlier episodes of the chain, and its first day.

        The chain goes back while fewer than ``reset_after_days`` days of
        work separate two episodes; a window count has none before it.
        """
        start, days = self.episode.started_on, 0
        reset = self.cumulation.reset_after_days
        if reset is None:
            return days, start
        linked: list[SicknessEpisode] = []
        for previous in reversed(self.earlier):
            worked = (start - previous.ended_on).days - 1
            if worked >= reset:
                break
            linked.insert(0, previous)
            start = previous.started_on
        return chain_after_restart(self, linked, start)

    @cached_property
    def _annual_counts(self) -> dict[date, int]:
        """The dated economic progression with an annual full-pay cap."""
        return annual_restart_counts(self)

    def chain_days(self, day: date) -> int:
        """Return the days of the treatment chain up to ``day``.

        Returns:
            The chain's earlier days plus the episode's, measured as every
            count of the cumulation (:func:`~italian_payroll_engine.sickness.cumulation.
            limits.counter`) and at most the sick days of the band's own
            ``window_days``; a window's sick days without a chain.
        """
        if self.band.annual_full_pay_days is not None:
            return self._annual_counts.get(day, 0)
        if self.cumulation.reset_after_days is None:
            return ext.pay_count(self, day, self._pay_window_days(day))
        if lim.pays_over_comporto(self.cumulation):
            return self.comporto_count(day)
        count = lim.counter(self.cumulation, self.worker)
        restart = restart_day(self, day)
        if restart is not None:
            return count(restart, day)
        earlier = lim.paid_before(self.cumulation, self.chain[0])
        first = self.episode.started_on
        excluded = self.cumulation.excluded_from_counts
        if excluded is not None and excluded.certified_hospital:
            return self._sick_days_from(first, day, for_pay=True)
        return ext.pay_count(
            self, day, self._within_window(earlier + count(first, day), day)
        )

    def _pay_window_days(self, day: date) -> int:
        """Count the sickness and any shared injury days for the pay band.

        Returns:
            The number of accrued absence days in the economic window.
        """
        if (month := self.band.pay_year_start_month) is not None:
            first = date(day.year - (day.month < month), month, 1)
        elif (months := self.band.pay_window_months) is not None:
            first = window_start(day, 0, months)
        else:
            first = self.window_first(day)
        sick = self._sick_days_from(first, day, for_pay=True)
        if not self.cumulation.share_with_injury:
            return sick
        injuries = tuple(
            (start + timedelta(days=1), end) for start, end in self.worker.injury_spans
        )
        return sick + absence_days(injuries, first, day)

    def _within_window(self, chained: int, day: date) -> int:
        """Return the ``chained`` days, at most those of the pay window.

        Unionchimica art. 45 counts the pay and the comporto over "gli ultimi
        1.095 giorni": the restart of 2013 cannot make older days count.

        Returns:
            ``chained``; the sick days of the band's ``window_days`` when
            fewer and the comporto is over the window, not over the chain.
        """
        if self.band.window_days is None or self.cumulation.comporto_over_chain:
            return chained
        return min(chained, self.window_days(day))

    def window_first(self, day: date) -> date:
        """Return the first day of the window of the band that ends on ``day``.

        Returns:
            The first day of the treatment chain for a comporto over the
            chain, within the band's ``window_days``; else the start of the
            band's own window, else of the ``window_years`` of the cumulation.
        """
        if self.cumulation.comporto_over_chain:
            return lim.chain_window_first(self.chain[1], self.band, day)
        if (days := self.band.window_days) is not None:
            return day - timedelta(days=days - 1)
        months = self.band.window_months
        if months is None:
            return window_start(day, self.cumulation.window_years)
        return window_start(day, 0, months)

    def _sick_days_from(self, first: date, day: date, *, for_pay: bool = False) -> int:
        """Count sick days from a fixed date.

        Returns:
            The sick days up to ``day`` since ``first``.
        """
        days = lim.counter(self.cumulation, self.worker)
        episodes = [e for e in (*self.earlier, self.episode) if self._counted(e)]
        episodes, visits = split_visit_days(
            episodes, first, day, self.cumulation.medical_visit_hours_per_day
        )
        sick = visits + ext.sick_days(self.cumulation, episodes, first, day, days)
        other = self.cumulation.excluded_from_counts
        if other is not None:
            hospital = self.cumulation.hospital_excluded_from_counts
            return sick - excluded_days(
                episodes,
                first,
                day,
                hospital=hospital,
                other=other,
                days=days,
                for_pay=for_pay,
            )
        return sick - lim.counted_out(self.cumulation, episodes, first, day, days)

    def window_days(self, day: date) -> int:
        """Return the sick days within the window that ends on ``day``.

        Returns:
            The recorded sick days from the start of the window, plus the
            episode up to ``day``.
        """
        return self._sick_days_from(self.window_first(day), day)

    def comporto_count(self, day: date) -> int:
        """Return the sick days the comporto counts on ``day``.

        Returns:
            :meth:`window_days` less the days of long hospital stays the
            CCNL leaves out, up to their maximum, and the treatment days.
        """
        first, serious = self.window_first(day), self.special_eligible()
        episodes = [e for e in (*self.earlier, self.episode) if self._counted(e)]
        days = lim.counter(self.cumulation, self.worker)
        excluded = events.hospital_left_out(
            self.cumulation, episodes, first, day, serious=serious, days=days
        )
        therapy = term.therapy_left_out(
            self.cumulation,
            lim.treatment_days(self.rules, episodes, first, day, days),
            self.comporto_limit(),
        )
        return self.window_days(day) - excluded - therapy

    def comporto_limit(self) -> int:
        """Return the comporto of the band, extended for a serious illness.

        Returns:
            ``serious_comporto_days`` for a serious illness when the band
            has it, else ``comporto_days``; for a fixed-term worker at most
            the ``fixed_term_comporto_days`` of the cumulation.
        """
        band = self.band
        extended = band.serious_comporto_days
        serious = extended is not None and self.special_eligible()
        limit = extended if serious and extended is not None else band.comporto_days
        limit = max(
            lim.increased(self.cumulation, self.episode, limit)
            + lim.extra_days(self.cumulation, self.episode),
            self.prolonged_limit(),
        )
        limit = term.capped(self.cumulation, self.worker, limit)
        return term.disabled_limit(self.cumulation, self.worker.disabled, limit)

    def prolonged_limit(self) -> int:
        """Return the comporto prolungato the history reaches, else zero.

        Returns:
            :meth:`ProlongedComporto.limit` of the illnesses of the window.
        """
        rule, start = self.cumulation.prolonged, self.episode.started_on
        if rule is None:
            return 0
        months = 0 if (s := self.worker.seniority) is None else s.months_at(start)
        past = [e for e in self.earlier if e.ended_on >= self.window_first(start)]
        gap = (start - past[-1].ended_on).days - 1 if past else None
        return rule.limit([e.days for e in past], self.episode.days, gap, months)

    def special_eligible(self) -> bool:
        """Check this episode's eligibility for extended limits.

        Returns:
            Whether the episode qualifies for the extended limits.
        """
        if self.cumulation.qualifying_kinds:
            return self.episode.serious_illness_kind in self.cumulation.qualifying_kinds
        return self.episode.serious_illness is True or lim.therapy(
            self.cumulation, self.episode
        )

    def full_pay_limit(self) -> int:
        """Return the full-pay limit for this episode's qualifying condition.

        Returns:
            Extended full-pay days when eligible, else ordinary full-pay days.
        """
        extended = self.band.serious_full_pay_days
        if extended is not None and self.special_eligible():
            return extended + lim.extra_days(self.cumulation, self.episode)
        return lim.increased(self.cumulation, self.episode, ext.full_pay_days(self))

    def _counted(self, episode: SicknessEpisode) -> bool:
        """Return whether ``episode`` counts toward the comporto.

        Returns:
            ``False`` for a serious illness the CCNL leaves out of it.
        """
        rule = self.cumulation.serious_illness
        serious = rule is not None and rule.outside_comporto and episode.serious_illness
        check = (
            self.cumulation.periodic_checks_outside_comporto
            and episode.periodic_check is True
        )
        return not (serious or check)

    @cached_property
    def short(self) -> ShortAbsence:
        """Rate of the first days of the episode as a short absence.

        An exempt absence is neither reduced nor counted.  The rank of the
        episode ranges from one after the absences of its year known not
        exempt to one after every one not known exempt; when the two ranks
        pay differently, or the episode's own exemption is not stated and a
        rank reduces it, the higher pay is applied and the rate is unknown.
        """
        short = self.cumulation.short_absences
        episode = self.episode
        if short is None or episode.days > short.max_days:
            return ShortAbsence()
        same_year = [
            e
            for e in self.earlier
            if e.started_on.year == episode.started_on.year and e.days <= short.max_days
        ]
        stated = sum(e.short_absence_exempt is False for e in same_year)
        possible = sum(e.short_absence_exempt is not True for e in same_year)
        low, high = short.rate_of(1 + stated), short.rate_of(1 + possible)
        if episode.short_absence_exempt is True or high == _ONE:
            return ShortAbsence()
        if episode.short_absence_exempt is None:
            return ShortAbsence(unknown=True)
        return ShortAbsence(low, unknown=low != high)

    def day(self, index: int, day: date) -> CcnlDay:
        """Return the CCNL treatment of ``day``.

        Args:
            index: Day of the illness and the relapses it continues, against
                the comporto of one illness when the band sets one.
            day: The sick day.

        Returns:
            Whether the day is past the comporto of the window or of the
            illness, and its rates.
        """
        if (end := self._fixed_term_protection_end) is not None and day > end:
            return CcnlDay(
                beyond_comporto=True, rate=Decimal(0), carenza_rate=Decimal(0)
            )
        single = self._single_limit()
        rate = self.paid_rate(day)
        count, limit = self.comporto_count(day), self.comporto_limit()
        extra = self.band.extra_rate(count)
        rate = rate if extra is None else extra
        extension = ext.continuous_extension(self, day, limit) if count > limit else 0
        if limit < count <= limit + extension and not ext.pay_excluded(self, day):
            rate = self.cumulation.reduced_integration_rate
        short = self.cumulation.short_absences
        first_days = 0 if short is None else short.first_days
        if (day - self.episode.started_on).days < first_days:
            rate = min(rate, self.short.rate)
        treated = CcnlDay(
            beyond_comporto=count > limit + extension
            or (single is not None and index > single),
            rate=rate,
            carenza_rate=min(self.rules.carenza_integration_rate, rate),
            uncovered_only=self.cumulation.reduced_uncovered_only
            and rate < self.rules.full_pay_integration_rate,
        )
        return term.therapy_day(self, day, ext.disability_day(self, day, treated))

    @cached_property
    def _fixed_term_protection_end(self) -> date | None:
        """The contract end when it limits job protection."""
        rule = self.cumulation.fixed_term_paid_period
        if not self.worker.fixed_term or rule is None or not rule.scale_by_contract:
            return None
        return self.worker.protection_ends_on()

    def paid_rate(self, day: date) -> Decimal:
        """Return the integration rate of ``day`` by the treatment chain.

        Returns:
            :meth:`_rate` of the chain's count on ``day``.
        """
        return self._rate(self.chain_days(day), day)

    def _single_limit(self) -> int | None:
        band = self.band
        if band.single_comporto_days is None or band.serious_comporto_days is None:
            return band.single_comporto_days
        serious = max(band.single_comporto_days, band.serious_comporto_days)
        return serious if self.special_eligible() else band.single_comporto_days

    def _rate(self, count: int, day: date) -> Decimal:
        """Return the integration rate of ``day``, the ``count``-th of the chain.

        A serious illness the CCNL treats apart is paid in full for its days
        and at the reduced rate after them; otherwise the band decides, a
        long hospital stay paying a reduced day in full.

        Returns:
            The rate of the day.
        """
        serious = self.cumulation.serious_illness
        if (
            serious is not None
            and serious.full_pay_days is not None
            and self.episode.serious_illness
        ):
            if serious.in_full_on(self.episode.started_on, day):
                return self.rules.full_pay_integration_rate
            return self.cumulation.reduced_integration_rate
        band = self.band
        if count <= self.full_pay_limit() or ext.pay_excluded(self, day):
            return self.rules.full_pay_integration_rate
        step = band.step_rate(count, serious=self.special_eligible())
        rate = self.cumulation.reduced_integration_rate if step is None else step
        return self._hospital(day, rate)

    def _hospital(self, day: date, rate: Decimal) -> Decimal:
        """Return the rate of a reduced day, full within a long hospital stay.

        Returns:
            The full-pay rate for a day of a stay longer than the CCNL days,
            within the days paid in full at most; ``rate`` otherwise.
        """
        stay = self.cumulation.hospital_stay
        if stay is None:
            return rate
        days = self.episode.long_stay_days(stay.more_than_days, day)
        if 0 < days <= stay.max_full_days:
            return self.rules.full_pay_integration_rate
        return rate

    def first_reduced(self) -> date:
        """Return the first day of the episode past the full-pay days.

        Returns:
            The day; it precedes the episode when the chain had already
            used the full-pay days.  For a window count, or one in working
            days, the first day of the episode whose count passes the
            full-pay days, or the day after the episode when none does.
        """
        cumulation = self.cumulation
        by_day = cumulation.working_days or lim.pays_over_comporto(cumulation)
        if (
            by_day
            or cumulation.reset_after_days is None
            or cumulation.pay_count is not None
        ):
            first, last = self.episode.started_on, self.episode.ended_on
            days = (first + timedelta(days=n) for n in range((last - first).days + 1))
            return next(
                (d for d in days if self.chain_days(d) > self.full_pay_limit()),
                last + timedelta(days=1),
            )
        offset = self.full_pay_limit() - lim.paid_before(self.cumulation, self.chain[0])
        return self.episode.started_on + timedelta(days=offset)
