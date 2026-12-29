"""Split an overtime event across the hour tiers of its kind.

Three scales place an hour among the tiers:

- the week: the hours already worked in it
  (``OvertimeEvent.weekly_hours_before``); for the part-time supplementary
  hours, and for a band that counts the overtime of the week alone
  (``OvertimeBand.weekly_count``), those of the week from the events of the run
  (:mod:`~italian_payroll_engine.working_time.overtime.week.rules`);
- the year: the overtime hours already worked in it
  (``OvertimeEvent.yearly_overtime_hours_before``, Igiene ambientale art. 19
  c. 3).  It takes the place of the week when the event states the yearly
  hours and a band of its kind has a yearly threshold;
- the day: the overtime hours of the earlier events of its date, or every
  hour worked in it, as the band counts them
  (:mod:`~italian_payroll_engine.working_time.overtime.day.rules`).

On the weekly or yearly scale an hour takes the last tier it reached, or the
band without a threshold.  A daily tier it also reached replaces that one
when it pays more: the premiums of these tables do not add up.  A band with
both a daily and a weekly threshold needs both reached.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from operator import itemgetter
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.overtime.day.rules import (
    DailyCount,
    DayEvents,
    daily_hours_before,
    daily_overtime_before,
)
from italian_payroll_engine.working_time.overtime.week.rules import extra_hours_before

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import OvertimeEvent
    from italian_payroll_engine.working_time.models import OvertimeBand

__all__ = ["Slice", "TierPosition", "tier_position", "tier_rate"]

type Tier = tuple[OvertimeBand, Decimal]
type Slice = tuple[OvertimeBand, Decimal, Decimal]


@dataclass(frozen=True)
class TierPosition:
    """Where an event starts among the tiers of its kind.

    Attributes:
        start: Hours already worked before the event, in the week or year;
            ``None`` when the event states neither.
        yearly: Whether ``start`` is on the yearly scale.
        daily: Overtime hours of the day before the event; ``None`` when the
            day has no position.
        worked: Every hour worked in the day before the event; ``None`` when
            not known.
    """

    start: Decimal | None
    yearly: bool = False
    daily: Decimal | None = None
    worked: Decimal | None = None

    def in_day(self, band: OvertimeBand) -> Decimal | None:
        """Return the hours of the day before the event, as ``band`` counts them.

        Returns:
            The overtime hours or every hour worked; ``None`` when not known.
        """
        return self.worked if band.daily_count is DailyCount.WORKED else self.daily

    def threshold(self, band: OvertimeBand) -> Decimal | None:
        """Return the threshold of ``band`` on the weekly or yearly scale.

        Returns:
            Its yearly or weekly threshold; ``None`` without one.
        """
        value = (
            band.hour_threshold_per_year
            if self.yearly
            else band.hour_threshold_per_week
        )
        return None if value is None else Decimal(value)

    def places(self, band: OvertimeBand) -> bool:
        """Whether every threshold of ``band`` is on a scale of this position.

        Returns:
            ``True`` when the event says, hour by hour, whether it reached
            the band; always for a band without a threshold.
        """
        other = (
            band.hour_threshold_per_week
            if self.yearly
            else band.hour_threshold_per_year
        )
        return (
            other is None
            and (self.threshold(band) is None or self.start is not None)
            and (band.hour_threshold_per_day is None or self.in_day(band) is not None)
        )

    def reached_after(self, band: OvertimeBand) -> Decimal:
        """Return the hours of the event worked before it reaches ``band``.

        Returns:
            Zero when the event starts in the tier; the later of the two for
            a band with a daily and a weekly threshold.
        """
        after = Decimal(0)
        limit = self.threshold(band)
        if limit is not None and self.start is not None:
            after = max(after, limit - self.start)
        day = self.in_day(band)
        if band.hour_threshold_per_day is not None and day is not None:
            after = max(after, band.hour_threshold_per_day - day)
        return after


def tier_position(
    event: OvertimeEvent, matching: list[Tier], day: DayEvents
) -> TierPosition | None:
    """Return the position of ``event`` among the tiers of its bands.

    Args:
        event: The event to place.
        matching: The bands of its kind with their supplement.
        day: The work of the run; without overtime for ``event`` alone.

    Returns:
        The weekly or yearly position when the event states it, with the
        daily one; ``None`` without bands, or without a stated position when
        no daily tier can be placed next to a band without a threshold.
    """
    if not matching:
        return None
    placed_in = day if day.overtime else replace(day, overtime=(event,))
    daily = daily_overtime_before(event, placed_in.overtime)
    worked = daily_hours_before(event, placed_in)
    yearly = event.yearly_overtime_hours_before
    if yearly is not None and any(
        b.hour_threshold_per_year is not None for b, _ in matching
    ):
        return TierPosition(yearly, yearly=True, daily=daily, worked=worked)
    start = event.weekly_hours_before
    weekly = [b for b, _ in matching if b.hour_threshold_per_week is not None]
    if event.kind in {
        OvertimeKind.SUPPLEMENTARY,
        OvertimeKind.SUPPLEMENTARY_NIGHT,
    } or any(b.weekly_count is DailyCount.OVERTIME for b in weekly):
        start = extra_hours_before(event, placed_in) if weekly else None
    position = TierPosition(start, daily=daily, worked=worked)
    if position.start is not None:
        return position
    placed = [b.hour_threshold_per_day for b, _ in matching if position.places(b)]
    return position if None in placed and any(placed) else None


def tier_rate(
    event: OvertimeEvent, matching: list[Tier], position: TierPosition
) -> tuple[Decimal, tuple[Slice, ...]]:
    """Return the weighted multiplier and (band, supplement, hours) slices.

    A threshold is the number of hours already worked, not the ordinal of
    the first hour in the higher tier. An unconditional band covers hours
    before the first threshold. A gap in coverage must not be guessed.

    Returns:
        The effective multiplier and the slices that determine it.
    """
    placed = [(b, r) for b, r in matching if position.places(b)]
    starts = [position.reached_after(b) for b, _ in placed]
    slices: list[Slice] = []
    current = Decimal(0)
    while current < event.hours:
        reached = [
            tier for tier, start in zip(placed, starts, strict=True) if start <= current
        ]
        band, supplement = _tier_of_hour(event, reached, position)
        following = min((s for s in starts if s > current), default=event.hours)
        hours = min(event.hours, following) - current
        slices.append((band, supplement, hours))
        current += hours
    multiplier = (
        Decimal(1)
        + sum((r * hours for _, r, hours in slices), Decimal(0)) / event.hours
    )
    return multiplier, tuple(slices)


def _tier_of_hour(
    event: OvertimeEvent, reached: list[Tier], position: TierPosition
) -> Tier:
    """Return the tier an hour is paid at among those it ``reached``.

    Returns:
        The last weekly or yearly tier, or the daily one paying more.

    Raises:
        MissingRuleError: If no band covers the hour but a daily tier.
    """
    scale = [t for t in reached if t[0].hour_threshold_per_day is None]
    if not scale:
        msg = "No overtime band covers the start of the event"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature="overtime",
            remediation="Supply covered overtime hours or a multiplier.",
        )
    scale.sort(key=lambda tier: position.threshold(tier[0]) or Decimal(-1))
    daily = [t for t in reached if t[0].hour_threshold_per_day is not None]
    return max((scale[-1], *daily), key=itemgetter(1))
