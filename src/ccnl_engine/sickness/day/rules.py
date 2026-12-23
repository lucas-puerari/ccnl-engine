"""Classify the sick days of a month: waiting period, INPS bands, CCNL tiers.

Every day of an episode has an index, counted on through a relapse.  The
index decides, for that day:

- the *carenza*: the first ``carenza_days``, at the CCNL ``carenza`` rate;
- the INPS band and rate, while INPS covers the worker and has paid fewer
  than its annual maximum of days in the calendar year of the day;
- the CCNL treatment: the integration rate of the day and whether it is
  past the comporto, from the index or from the sickness of several
  episodes (:mod:`~ccnl_engine.sickness.day.models`);
- for a fixed-term contract (D.L. 463/1983 art. 5), whether the day is
  within the days of work of the 12 months before the episode (c. 1) or
  within 30 a year when they were 30 or fewer (c. 3), INPS paying directly
  in the second case, beyond the days with this employer in the first
  (c. 5), and always under a regime that says so (operai agricoli).

The worker receives the higher of the CCNL target and the INPS indemnity, the
employer what INPS does not; days of the same treatment form a
:class:`SickDaySegment`, payable by the CCNL divisor (:func:`segment_units`).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from ccnl_engine.compensation.proration.rules import payable_days
from ccnl_engine.sickness.agricultural import rules as agricultural
from ccnl_engine.sickness.day.annual import InpsDays, daily_share, take
from ccnl_engine.sickness.day.condition import day_conditions
from ccnl_engine.sickness.day.previous import used_before
from ccnl_engine.sickness.day.recognition import denied_day, recognised_share
from ccnl_engine.sickness.day.worker import rate_below_inps, worker_rate
from ccnl_engine.sickness.holiday.rules import gross_holiday_boundary
from ccnl_engine.sickness.hospital.rules import paid_share
from ccnl_engine.sickness.window.rules import window_start

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ccnl_engine.absence.models import DailyDivisorMethod
    from ccnl_engine.sickness.cumulation.rules import CcnlDay
    from ccnl_engine.sickness.day.models import DayTreatment, SickPayRules
    from ccnl_engine.sickness.models import SicknessEpisode, SicknessHistory

__all__ = [
    "SickDayKind",
    "SickDaySegment",
    "classify_days",
    "segment_units",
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


@dataclass(frozen=True)
class _FixedTermLimit:
    """Days of an episode a fixed-term contract pays (D.L. 463/1983 art. 5).

    Attributes:
        days: Days of the episode paid at most (c. 1); ``None`` under c. 3.
        direct_after: Episode day after which INPS pays its share directly
            (c. 3 and c. 5); ``None`` when the employer advances every day.
        short_days: Days of the calendar year of c. 3.
    """

    days: int | None
    direct_after: int | None
    short_days: int

    def allows(self, index: int, day: date, inps: InpsDays) -> bool:
        if self.days is not None:
            return index <= self.days
        return take(inps.short_term, day, self.short_days)


def _fixed_term_limit(
    episode: SicknessEpisode, rules: SickPayRules
) -> _FixedTermLimit | agricultural.AgriculturalLimit | None:
    """Return the limit of a fixed-term episode, ``None`` without one.

    Returns:
        INPS paying directly where the regime says so (in the elenchi days);
        else the days with this employer in the 12 months before the episode;
        ``None`` for an open-ended contract or the days of work not stated.
    """
    worked, statute = episode.prior_worked_days, rules.inps.fixed_term
    if not rules.fixed_term or statute is None:
        return None
    short = statute.short_work_days
    if statute.paid_directly:
        listed = agricultural.agricultural_limit(episode.agricultural_days, rules.inps)
        return listed or _FixedTermLimit(rules.inps.annual_max_days, 0, short)
    if worked is None:
        return None
    if worked <= short:
        return _FixedTermLimit(None, 0, short)
    hired = rules.worker.hired_on
    start = episode.started_on
    if hired is None:
        return _FixedTermLimit(worked, None, short)
    year_before = window_start(start - timedelta(days=1), 1)
    employed = (start - max(hired, year_before)).days
    return _FixedTermLimit(worked, max(employed, 0), short)


def _paid_by_inps(
    index: int,
    rules: SickPayRules,
    limit: _FixedTermLimit | agricultural.AgriculturalLimit | None,
) -> bool:
    """Return whether INPS pays the indemnity of day ``index`` to the worker.

    Returns:
        ``True`` for a seasonal worker the employer does not advance it to, and
        past the days it advances to another fixed-term worker.
    """
    after = None if limit is None else limit.direct_after
    return rules.seasonal_direct is True or (after is not None and index > after)


def _classify(
    index: int,
    day: date,
    rules: SickPayRules,
    inps: InpsDays,
    days: tuple[CcnlDay, _FixedTermLimit | agricultural.AgriculturalLimit | None],
    daily_share: Decimal = _ZERO,
    *,
    hospital: bool = False,
    share: Decimal = _ONE,
) -> _Day:
    """Return the kind, INPS rate and worker rate of sick day ``index``.

    A day of the probation of a CCNL that pays after it has the INPS share
    alone; a day of a hospital stay adds the hospital share of the CCNL.
    ``share`` is the fraction of the band INPS pays on it (:mod:`..hospital`).

    Returns:
        The treatment; an ``employer_share`` adds to the INPS rate it pays.
    """
    ccnl, limit = days
    if limit is not None and not limit.allows(index, day, inps):
        return _Day(SickDayKind.FIXED_TERM_LIMIT, _ZERO, _ZERO)
    on_probation, stay = day_conditions(rules, ccnl, day, hospital=hospital)
    if index <= rules.inps.carenza_days:
        unpaid = on_probation or ccnl.beyond_comporto
        carenza = _ZERO if unpaid else max(ccnl.carenza_rate, stay)
        return _Day(SickDayKind.CARENZA, _ZERO, carenza, daily_share=daily_share)
    band = rules.inps.band_rate(index) if rules.inps_cover else _ZERO
    paid = band > _ZERO and inps.take(day, rules.inps.annual_max_days)
    rate = band * share if paid else _ZERO
    direct = paid and _paid_by_inps(index, rules, limit)
    if ccnl.beyond_comporto:
        return _Day(SickDayKind.BEYOND_COMPORTO, rate, rate, direct)
    kind = SickDayKind.INDEMNIFIED
    if on_probation:
        return _Day(kind, rate, rate, direct, daily_share, ccnl_rate=_ZERO)
    follows = rules.ccnl.integration_follows_indemnity and day not in rules.holidays
    lost = band - rate if paid and follows else _ZERO
    worker = worker_rate(ccnl, rules.ccnl, rate + lost, paid, stay)
    own = rate_below_inps(ccnl, worker, rate + lost)
    return _Day(kind, rate, worker - lost, direct, daily_share, lost, own)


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
    ccnl: DayTreatment = rules.treatment(episode, history)
    limit = _fixed_term_limit(episode, rules)
    required = rules.inps.min_daily_contributions
    stated = episode.daily_contributions
    if required is not None and stated is not None and stated < required:
        rules = replace(rules, inps_cover=False)
    rules = recognised_share(rules, episode)
    if rules.inps_denied:
        inps = inps.apart(episode.episode_id)
    stays = episode.hospital_stays or ()
    first, last = span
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
        treated = (treatment, limit)
        part = paid_share(rules, episode, day)
        kind = _classify(
            index, day, rules, inps, treated, extra, hospital=stay, share=part
        )
        yield day, index, denied_day(kind, index, day, rules)


def classify_days(
    episode: SicknessEpisode,
    span: tuple[date, date],
    history: SicknessHistory,
    rules: SickPayRules,
) -> tuple[SickDaySegment, ...]:
    """Return the sick days of ``span`` grouped by treatment.

    Returns:
        The segments of ``span`` in day order, using ``history`` and ``rules``.
    """
    history.check(episode, span[0])
    inps = used_before(episode, span[0], history, rules, _walk)
    segments: list[SickDaySegment] = []
    for day, index, treatment in _walk(episode, span, history, rules, inps):
        last = segments[-1] if segments else None
        if (
            last is not None
            and all(getattr(last, k) == v for k, v in vars(treatment).items())
            and not gross_holiday_boundary(
                rules.ccnl.holiday, rules.holidays, day, last.last
            )
        ):
            segments[-1] = replace(last, last=day)
            continue
        segments.append(SickDaySegment(day, day, index, **vars(treatment)))
    return tuple(segments)


def segment_units(
    segments: tuple[SickDaySegment, ...],
    method: DailyDivisorMethod,
    divisor: Decimal,
    daily_hours: Decimal | None = None,
) -> tuple[Decimal, ...]:
    """Return the payable units of each segment under the CCNL divisor.

    Days are counted as the CCNL counts a partial month
    (:func:`~ccnl_engine.compensation.proration.rules.payable_days`), from the
    first sick day; hours for ``by_hourly``.  The running total never
    exceeds ``divisor``: a month of sickness is worth one monthly pay.

    Returns:
        One unit count per segment, in segment order.
    """
    if not segments:
        return ()
    start = segments[0].first
    per_day = daily_hours or Decimal(1)

    def cumulative(last: date) -> Decimal:
        if last < start:
            return _ZERO
        return min(Decimal(payable_days(method, start, last)) * per_day, divisor)

    return tuple(
        cumulative(s.last) - cumulative(s.first - timedelta(days=1)) for s in segments
    )
