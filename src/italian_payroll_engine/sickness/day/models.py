"""INPS and CCNL rules a sick day is classified with.

The CCNL treatment of a day comes from one of two models of
:class:`~italian_payroll_engine.sickness.integration.models.SicknessRules`:

- per episode: the index of the day in its episode and the relapses it
  continues selects the tier (months of 30 days, or of the calendar for one
  unbroken sickness when the tier says so) and ends the comporto
  past ``max_duration_days``;
- cumulated: the sick days of several episodes are counted
  (:mod:`~italian_payroll_engine.sickness.cumulation.rules`).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field, replace
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.rules import (
    CcnlDay,
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.cumulation.vertical.rules import (
    with_vertical_limits,
)
from italian_payroll_engine.sickness.cumulation.year.contract_length.rules import (
    for_contract,
)
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.day.episode_extension.rules import (
    full_from_first_day,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from italian_payroll_engine.sickness.indemnity.models import InpsSickPayRates
    from italian_payroll_engine.sickness.integration.band.models import (
        IndemnityAdditions,
    )
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory

__all__ = ["DayTreatment", "SickPayRules"]

#: CCNL treatment of a sick day of an episode, from its relapse-chain index
#: and its date.
type DayTreatment = Callable[[int, date], CcnlDay]


@dataclass(frozen=True)
class SickPayRules:
    """INPS and CCNL rules a sick day is classified with.

    Attributes:
        inps: Statutory INPS waiting period, bands and annual maximum.
        inps_cover: Whether INPS pays the indemnity to the worker; ``None``
            when the bundle does not say.  Without cover INPS pays nothing.
        ccnl: CCNL integration rates, tiers and comporto.
        worker: Seniority, hire date and known sickness history, read by
            a cumulated CCNL treatment.
        fixed_term: Whether the contract is fixed-term, whose sickness pay
            is limited by D.L. 463/1983 art. 5.
        holidays: The national holidays the CCNL holiday target applies on
            (``SicknessRules.holiday``), Sundays not included.
        inps_denied: Whether INPS has not recognised the episode
            (``SicknessEpisode.inps_recognized`` is ``False``): it pays no
            indemnity and its days use none of its annual maximum.
        seasonal_direct: Whether INPS pays a seasonal worker directly
            (:mod:`~italian_payroll_engine.sickness.seasonal.rules`); ``None`` unknown.
        pay_share: Share of the monthly pay the CCNL treatment is measured on.
        indemnity_additions: Selected employer additions in place of a pay target.
        additions_recognised: Whether the insurer recognised this episode.
    """

    inps: InpsSickPayRates
    inps_cover: bool | None
    ccnl: SicknessRules
    worker: SicknessWorker = field(default_factory=SicknessWorker)
    fixed_term: bool = False
    holidays: frozenset[date] = frozenset()
    inps_denied: bool = False
    seasonal_direct: bool | None = False
    pay_share: Decimal = Decimal(1)
    indemnity_additions: IndemnityAdditions | None = None
    additions_recognised: bool = False

    @property
    def paid_directly(self) -> bool:
        """Whether INPS pays every day of the fixed-term contract directly."""
        statute = self.inps.fixed_term
        return self.fixed_term and statute is not None and statute.paid_directly

    def additive_rate(self, index: int, insurer_rate: Decimal) -> Decimal | None:
        """Apply the selected additive rule.

        Returns:
            The covered day's total rate, or ``None`` for an ordinary target.
        """
        additions = self.indemnity_additions
        if additions is None:
            return None
        if insurer_rate and self.additions_recognised:
            return insurer_rate + additions.rate_at(index)
        return insurer_rate

    def target_rate(self, index: int, started_on: date | None = None) -> Decimal:
        """Return the CCNL integration target of episode day ``index``.

        Args:
            index: Day of the episode and of those it continues.
            started_on: First day of an episode that continues no other.

        Returns:
            The rate of the day band ``index`` falls in, else of the tier of
            its month of sickness, the flat rate when none matches.
        """
        band = next((b for b in self.ccnl.day_bands if b.holds(index)), None)
        if band is not None:
            return band.integration_rate
        tiers = sorted(self.ccnl.tiers, key=lambda t: t.month_from, reverse=True)
        tier = next((t for t in tiers if t.holds(index, started_on)), None)
        return (
            self.ccnl.full_pay_integration_rate
            if tier is None
            else tier.integration_rate
        )

    def _per_episode(
        self, index: int, day: date, *, started_on: date | None
    ) -> CcnlDay:
        """Return the treatment of episode day ``index`` of the per-episode model.

        Returns:
            The day past ``max_duration_days`` is past the comporto; the
            rate is the one of its tier.
        """
        del day
        return CcnlDay(
            beyond_comporto=index > self.ccnl.max_duration_days,
            rate=self.target_rate(index, started_on),
            carenza_rate=self.ccnl.carenza_integration_rate,
        )

    def cumulative(
        self, episode: SicknessEpisode, history: SicknessHistory
    ) -> CumulativeTreatment | None:
        """Return the cumulated treatment of ``episode``, if the CCNL has one.

        Returns:
            The treatment after the recorded episodes that started before
            it, ``None`` for a per-episode CCNL.
        """
        cumulation = self.ccnl.cumulation
        if cumulation is None:
            return None
        if self.fixed_term:
            cumulation = cumulation.in_proportion(self.worker.contract_months)
            cumulation = cumulation.for_paid_period(
                episode.prior_worked_days,
                episode.started_on,
                episode.certified_until or episode.ended_on,
                contract_days=self.worker.contract_days(),
            )
        cumulation = with_vertical_limits(cumulation, self.worker)
        return CumulativeTreatment(
            self.ccnl, cumulation, episode, history.earlier(episode), self.worker
        )

    def year(
        self, episode: SicknessEpisode, history: SicknessHistory
    ) -> YearTreatment | None:
        """Return the per-episode treatment counted over several episodes.

        Returns:
            The treatment, ``None`` unless the CCNL counts its comporto over
            the calendar year or windows, or by seniority, caps the
            integration of the year, or lowers the carenza by event.
        """
        ccnl = self.ccnl
        counted = ccnl.comporto_windows or ccnl.comporto_bands
        if not counted and not ccnl.counts_the_year:
            return None
        return YearTreatment(
            for_contract(ccnl, self.worker),
            episode,
            history.earlier(episode),
            self.worker,
            partial(self.target_rate, started_on=_unbroken_from(episode)),
            history.offset(episode),
        )

    def treatment(
        self, episode: SicknessEpisode, history: SicknessHistory
    ) -> DayTreatment:
        """Return the CCNL treatment of the days of ``episode``.

        A CCNL that pays the carenza only past a minimum length of the
        sickness (``carenza_min_days``) pays no waiting day of a shorter
        episode, one that pays the first waiting day only past a minimum
        (``carenza_first_day_min_days``) does not pay that day; the length
        is the one of the certificates the run knows.  A holiday the CCNL
        pays in a sickness is due on such a day too: it is the pay of the
        holiday, not of the waiting period (Turismo art. 127 c. 4).

        Returns:
            A function of the relapse-chain index and the date of a day.
        """
        base_treatment = self._treatment(episode, history)

        def with_episode_length(index: int, day: date) -> CcnlDay:
            treated = full_from_first_day(
                self.ccnl, episode, index, base_treatment(index, day)
            )
            if (
                self.ccnl.service_cause_full_pay
                and episode.service_cause is True
                and not treated.beyond_comporto
            ):
                return replace(
                    treated,
                    rate=Decimal(1),
                    carenza_rate=Decimal(1),
                    uncovered_only=False,
                )
            return treated

        length = (episode.ended_on - episode.started_on).days
        unpaid_from = _unpaid_carenza_from(self.ccnl, length)
        if unpaid_from is None:
            return self._with_holidays(with_episode_length)

        def unpaid_carenza(index: int, day: date) -> CcnlDay:
            ccnl_day = with_episode_length(index, day)
            if index > unpaid_from:
                return ccnl_day
            return replace(ccnl_day, carenza_rate=Decimal(0))

        return self._with_holidays(unpaid_carenza)

    def _with_holidays(self, treatment: DayTreatment) -> DayTreatment:
        """Return ``treatment`` with the holiday target on the holidays.

        Returns:
            The treatment, the target of a holiday within the comporto
            raised to the CCNL holiday rate.
        """
        holiday = self.ccnl.holiday
        if holiday is None or not self.holidays:
            return treatment
        rate = holiday.rate

        def on_holiday(index: int, day: date) -> CcnlDay:
            ccnl_day = treatment(index, day)
            if (
                day not in self.holidays
                or ccnl_day.beyond_comporto
                or ccnl_day.employer_unpaid
            ):
                return ccnl_day
            return replace(
                ccnl_day,
                rate=max(ccnl_day.rate, rate),
                carenza_rate=max(ccnl_day.carenza_rate, rate),
            )

        return on_holiday

    def _treatment(
        self, episode: SicknessEpisode, history: SicknessHistory
    ) -> DayTreatment:
        """Return the treatment of the model of the CCNL, before the carenza.

        Returns:
            The cumulated, calendar-year or per-episode treatment.
        """
        cumulative = self.cumulative(episode, history)
        if cumulative is not None:
            return cumulative.day
        year = self.year(episode, history)
        if year is not None:
            return year.day
        return partial(self._per_episode, started_on=_unbroken_from(episode))


def _unbroken_from(episode: SicknessEpisode) -> date | None:
    """Return the first day of a sickness that continues no other one.

    Returns:
        The first day, ``None`` for a relapse.
    """
    return episode.started_on if episode.relapse_of is None else None


#: Episode index past every waiting day: the whole carenza is unpaid.
_EVERY_DAY = sys.maxsize


def _unpaid_carenza_from(ccnl: SicknessRules, length: int) -> int | None:
    """Return the last waiting day the CCNL leaves unpaid for ``length``.

    Args:
        ccnl: The sickness rules of the CCNL.
        length: Calendar days of the episode past its first day.

    Returns:
        The episode index up to which the carenza is unpaid: under
        ``carenza_min_days`` every waiting day, or those of
        ``SicknessEntitlement.short_unpaid_days``; the first under
        ``carenza_first_day_min_days``; ``None`` when all are paid.
    """
    if ccnl.carenza_min_days is not None and length < ccnl.carenza_min_days:
        entitlement = ccnl.entitlement
        unpaid = None if entitlement is None else entitlement.short_unpaid_days
        return unpaid or _EVERY_DAY
    first = ccnl.carenza_first_day_min_days
    if first is not None and length < first:
        return 1
    return None
