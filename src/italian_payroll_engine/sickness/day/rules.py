"""Classify the sick days of a month: waiting period, INPS bands, CCNL tiers.

Every day of an episode has an index, counted on through a relapse.  The
index decides, for that day:

- the *carenza*: the first ``carenza_days``, at the CCNL ``carenza`` rate;
- the INPS band and rate, while INPS covers the worker and the sick days of
  the calendar year are within its maximum
  (:mod:`~italian_payroll_engine.sickness.day.annual.rules`);
- the CCNL treatment: the integration rate of the day and whether it is
  past the comporto, from the index or from the sickness of several
  episodes (:mod:`~italian_payroll_engine.sickness.day.models`);
- for a fixed-term contract (D.L. 463/1983 art. 5), whether the day is
  within the days of work of the 12 months before the episode (c. 1) or
  within 30 a year when they were 30 or fewer (c. 3), INPS paying directly
  in the second case, beyond the days with this employer in the first
  (c. 5), and always under a regime that says so (operai agricoli).

The worker receives the higher of the CCNL target and the INPS indemnity, the
employer what INPS does not; days of the same treatment form a
:class:`SickDaySegment`, payable by the CCNL divisor
(:mod:`~italian_payroll_engine.sickness.day.unit.rules`).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.agricultural import rules as agricultural
from italian_payroll_engine.sickness.day.annual.rules import (
    InpsDays,
    JobState,
    daily_share,
)
from italian_payroll_engine.sickness.day.condition.rules import day_conditions
from italian_payroll_engine.sickness.day.fixed_term.rules import (
    FixedTermLimit,
    fixed_term_limit,
    paid_by_inps,
)
from italian_payroll_engine.sickness.day.previous.rules import used_before
from italian_payroll_engine.sickness.day.recognition.rules import (
    denied_day,
    recognised_share,
)
from italian_payroll_engine.sickness.day.worker.rules import (
    part_lost,
    rate_below_inps,
    training_waiting_rate,
    worker_rate,
)
from italian_payroll_engine.sickness.event.rules import illnesses_in_year
from italian_payroll_engine.sickness.history.models import unbroken_since
from italian_payroll_engine.sickness.holiday.rules import gross_holiday_boundary
from italian_payroll_engine.sickness.hospital.inpatient.rules import inpatient_day
from italian_payroll_engine.sickness.hospital.rules import paid_share
from italian_payroll_engine.sickness.owed.rules import owed_treatment

if TYPE_CHECKING:
    from collections.abc import Iterator

    from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory

__all__ = [
    "SickDayKind",
    "SickDaySegment",
    "classify_days",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)


class SickDayKind(StrEnum):
    """Treatment of a sick day.

    Attributes:
        CARENZA: Waiting period: no INPS indemnity.
        INDEMNIFIED: After the waiting period, within the comporto.
        BEYOND_COMPORTO: Past the comporto: INPS alone (art. 2110 c.c.).
        FIXED_TERM_LIMIT: Past the days a fixed-term contract pays (D.L.
            463/1983 art. 5): unpaid.
    """

    CARENZA = "carenza"
    INDEMNIFIED = "indemnified"
    BEYOND_COMPORTO = "beyond_comporto"
    FIXED_TERM_LIMIT = "fixed_term_limit"


#: Days INPS does not pay whatever the year has left.
_NO_INPS = frozenset({SickDayKind.CARENZA, SickDayKind.FIXED_TERM_LIMIT})


@dataclass(frozen=True)
class SickDaySegment:
    """Consecutive sick days of a month with the same treatment.

    Attributes:
        first: First day of the segment.
        last: Last day of the segment.
        first_index: Episode day index of :attr:`first`.
        kind: Treatment of the days.
        inps_rate: Share of the daily pay INPS pays.
        worker_rate: Share of the daily pay the worker receives.
        inps_direct: Whether INPS pays the worker, the employer advancing nothing.
        daily_share: Additional employer fraction of the reference-date wage.
        lost: Share of the daily pay INPS does not pay in a hospital stay and
            the CCNL does not make up; the integration is measured before it.
        restart: What the job bore on 1 January, when INPS had run out of
            days before it and its share of these days depends on that.
        ccnl_rate: CCNL rate below the INPS one, which the integration tops up.
    """

    first: date
    last: date
    first_index: int
    kind: SickDayKind
    inps_rate: Decimal
    worker_rate: Decimal
    inps_direct: bool = False
    daily_share: Decimal = _ZERO
    lost: Decimal = _ZERO
    ccnl_rate: Decimal | None = None
    restart: JobState | None = None
    inpatient_net: bool = False

    @property
    def employer_rate(self) -> Decimal:
        """Share of the daily pay the employer pays on top of INPS."""
        return self.worker_rate - self.inps_rate


@dataclass(frozen=True)
class _Day:
    """Treatment of one sick day."""

    kind: SickDayKind
    inps_rate: Decimal
    worker_rate: Decimal
    inps_direct: bool = False
    daily_share: Decimal = _ZERO
    lost: Decimal = _ZERO
    ccnl_rate: Decimal | None = None
    restart: JobState | None = None
    inpatient_net: bool = False


def _classify(
    index: int,
    day: date,
    rules: SickPayRules,
    inps: InpsDays,
    days: tuple[CcnlDay, FixedTermLimit | agricultural.AgriculturalLimit | None],
    daily_share: Decimal = _ZERO,
    *,
    hospital: bool = False,
    share: Decimal = _ONE,
    within: bool = True,
) -> _Day:
    """Return the kind, INPS rate and worker rate of sick day ``index``.

    A day of the probation, or before the service, a CCNL pays after has the
    INPS share alone; a day of a hospital stay adds the hospital share of the CCNL.
    ``share`` is the fraction of the band INPS pays on it (:mod:`..hospital`),
    ``within`` whether the day is within the INPS days of its year.

    Returns:
        The treatment; an ``employer_share`` adds to the INPS rate it pays.
    """
    ccnl, limit = days
    if limit is not None and not limit.allows(index, day, inps):
        return _Day(SickDayKind.FIXED_TERM_LIMIT, _ZERO, _ZERO)
    not_yet, stay = day_conditions(rules, ccnl, day, hospital=hospital)
    if index <= rules.inps.carenza_days:
        unpaid = not_yet or ccnl.beyond_comporto
        carenza = (
            _ZERO
            if unpaid
            else max(training_waiting_rate(rules, ccnl.carenza_rate), stay)
        )
        return _Day(SickDayKind.CARENZA, _ZERO, carenza, daily_share=daily_share)
    band = rules.inps.band_rate(index) if rules.inps_cover else _ZERO
    paid = band > _ZERO and within
    rate = band * share if paid else _ZERO
    direct = paid and paid_by_inps(index, rules, limit)
    if ccnl.beyond_comporto:
        return _Day(SickDayKind.BEYOND_COMPORTO, rate, rate, direct)
    if ccnl.employer_unpaid:
        return _Day(SickDayKind.INDEMNIFIED, rate, rate, direct)
    indemnified = _Day(SickDayKind.INDEMNIFIED, rate, rate, direct, daily_share)
    if not_yet:
        return replace(indemnified, ccnl_rate=_ZERO)
    follows = part_lost(rules.ccnl, hospital=hospital, holiday=day in rules.holidays)
    lost = band - rate if paid and follows else _ZERO
    return _integrated_day(
        indemnified, rules, ccnl, index, paid=paid, lost=lost, stay=stay
    )


def _integrated_day(
    day: _Day,
    rules: SickPayRules,
    ccnl: CcnlDay,
    index: int,
    *,
    paid: bool,
    lost: Decimal,
    stay: Decimal,
) -> _Day:
    """Apply the selected integration without changing the statutory rate.

    Returns:
        The day with an addition or with the existing target-based integration.
    """
    rate = day.inps_rate
    additive = rules.additive_rate(index, rate)
    if additive is not None:
        return replace(day, worker_rate=additive, daily_share=_ZERO)
    worker = worker_rate(ccnl, rules.ccnl, rate + lost, paid, stay)
    own = rate_below_inps(ccnl, worker, rate + lost)
    return replace(day, worker_rate=worker - lost, lost=lost, ccnl_rate=own)


def _job_state(day: _Day, rules: SickPayRules, index: int, length: int) -> JobState:
    """Return what the job bears on ``day``, a sick day without INPS.

    ``index`` and ``length`` are the day and the days of the episode, which a
    direct hourly pay of the employer (operai edili) reads.

    Returns:
        ``SUSPENDED`` past the comporto; ``PAID`` when the employer pays a
        part of the day, ``UNPAID`` otherwise.
    """
    if day.kind is SickDayKind.BEYOND_COMPORTO:
        return JobState.SUSPENDED
    excluded = rules.ccnl.apprentices_excluded and rules.worker.apprentice
    hourly = rules.ccnl.hourly_employer_integration
    direct = hourly.coefficient(index, length, _ZERO) if hourly else _ZERO
    pays = day.worker_rate + day.daily_share + direct > _ZERO and not excluded
    return JobState.PAID if pays else JobState.UNPAID


def _post_cap(
    kind: _Day,
    rules: SickPayRules,
    episode: SicknessEpisode,
    earlier: tuple[SicknessEpisode, ...],
    day: date,
    exhausted: bool,
) -> _Day:
    """Apply the contractual illness count only once the INPS cap is exceeded.

    Returns:
        The unchanged treatment, or the day with no employer integration.
    """
    limit = rules.ccnl.post_inps_max_episodes
    if limit is None or not exhausted or not rules.inps_cover:
        return kind
    if day in (episode.excluded_comporto_days or ()) or (
        episode.serious_illness and not rules.ccnl.post_inps_certified_days_only
    ):
        return kind
    if (
        not rules.inps_denied
        and illnesses_in_year(
            episode,
            earlier,
            day,
            therapy_only_exempt=rules.ccnl.post_inps_therapy_only_exempt,
        )
        <= limit
    ):
        return kind
    return replace(kind, worker_rate=kind.inps_rate, ccnl_rate=None)


def _walk(
    episode: SicknessEpisode,
    span: tuple[date, date],
    history: SicknessHistory,
    rules: SickPayRules,
    inps: InpsDays,
    *,
    chain_days: int | None = None,
) -> Iterator[tuple[date, int, _Day]]:
    """Yield each day of ``span`` with its index and treatment.

    Yields:
        ``(day, index, treatment)`` in day order.
    """
    offset = history.offset(episode)
    if chain_days is None:
        chain_days = history.chain_days(episode)
    ccnl = owed_treatment(rules.treatment(episode, history), episode, rules)
    since = unbroken_since(episode, history)
    limit = fixed_term_limit(episode, rules, since)
    required = rules.inps.min_daily_contributions
    stated = episode.daily_contributions
    if required is not None and stated is not None and stated < required:
        rules = replace(rules, inps_cover=False)
    rules = recognised_share(rules, episode)
    first, last = span
    inps.seed_prior(episode, first, rules)
    covered_days = inps.used
    if rules.inps_denied:
        inps = inps.apart(episode.episode_id)
    stays = episode.hospital_stays or ()
    earlier = history.earlier(episode)
    for step in range((last - first).days + 1):
        day = first + timedelta(days=step)
        index = offset + (day - episode.started_on).days + 1
        treatment = ccnl(index, day)
        extra = (
            daily_share(
                episode,
                day,
                rules,
                inps,
                beyond_comporto=treatment.beyond_comporto,
                chain_days=chain_days,
            )
            if rules.worker.hired_on is None or day >= rules.worker.hired_on
            else _ZERO
        )
        stay = any(start <= day <= end for start, end in stays)
        effective, treatment, inpatient = inpatient_day(
            rules, treatment, index, day, admitted=stay
        )
        treated = (treatment, limit)
        part = paid_share(effective, episode, day)
        job = None
        if (day.month, day.day) == (1, 1):
            free = (treatment, None)
            alone = _classify(
                index, day, effective, inps, free, extra, hospital=stay, within=False
            )
            job = _job_state(alone, rules, index, chain_days)
        annual_limit = rules.inps.annual_max_days
        exhausted = covered_days.get(day.year, 0) >= annual_limit
        within, state = inps.pays(day, since, annual_limit, job)
        kind = _classify(
            index,
            day,
            effective,
            inps,
            treated,
            extra,
            hospital=stay,
            share=part,
            within=within,
        )
        if rules.inps_cover and kind.kind not in _NO_INPS:
            kind = replace(kind, restart=state)
        kind = _post_cap(kind, effective, episode, earlier, day, exhausted)
        yield (
            day,
            index,
            denied_day(replace(kind, inpatient_net=inpatient), index, day, effective),
        )


def _accessory_exempt(episode: SicknessEpisode, day: date, ccnl: SicknessRules) -> bool:
    """Check statutory and contractual protections for a date of illness.

    Returns:
        Whether the day keeps its accessory pay.
    """
    return (
        (episode.service_cause is True and ccnl.service_cause_full_pay)
        or episode.serious_illness is True
        or day in (episode.excluded_comporto_days or ())
        or any(first <= day <= last for first, last in episode.hospital_stays or ())
        or (
            ccnl.hospital_convalescence_preserves_accessory
            and any(first <= day <= last for first, last in episode.convalescence or ())
        )
    )


def _same_accessory_window(
    episode: SicknessEpisode,
    previous: SickDaySegment,
    day: date,
    index: int,
    ccnl: SicknessRules,
) -> bool:
    """Check whether adjacent days share the first-days treatment.

    Returns:
        True if the accessory-pay cut does not change between them.
    """
    limit = ccnl.first_days_without_accessory_pay
    return limit is None or (
        (previous.first_index <= limit) == (index <= limit)
        and _accessory_exempt(episode, previous.last, ccnl)
        == _accessory_exempt(episode, day, ccnl)
    )


def classify_days(
    episode: SicknessEpisode,
    span: tuple[date, date],
    history: SicknessHistory,
    rules: SickPayRules,
    *,
    alternate_basis_days: frozenset[date] = frozenset(),
) -> tuple[SickDaySegment, ...]:
    """Return the sick days of ``span`` grouped by treatment.

    Returns:
        The segments of ``span`` in day order, using ``history`` and ``rules``;
        dates with a separate pay basis never share a segment with other dates.
    """
    history.check(episode, span[0])
    inps = used_before(episode, span[0], history, rules, _walk)
    segments: list[SickDaySegment] = []
    for day, index, treatment in _walk(episode, span, history, rules, inps):
        last = segments[-1] if segments else None
        if (
            last is not None
            and (last.first in alternate_basis_days) == (day in alternate_basis_days)
            and _same_accessory_window(episode, last, day, index, rules.ccnl)
            and all(getattr(last, k) == v for k, v in vars(treatment).items())
            and not gross_holiday_boundary(
                rules.ccnl.holiday, rules.holidays, day, last.last
            )
        ):
            segments[-1] = replace(last, last=day)
            continue
        segments.append(SickDaySegment(day, day, index, **vars(treatment)))
    return tuple(segments)
