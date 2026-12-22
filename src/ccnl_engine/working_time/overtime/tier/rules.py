"""Split an overtime event across the hour tiers of its kind.

Three scales place an hour among the tiers:

- the week: the hours already worked in it
  (``OvertimeEvent.weekly_hours_before``);
- the year: the overtime hours already worked in it
  (``OvertimeEvent.yearly_overtime_hours_before``, Igiene ambientale art. 19
  c. 3).  It takes the place of the week when the event states the yearly
  hours and a band of its kind has a yearly threshold;
- the day: the overtime hours of the earlier events of its date
  (:mod:`~ccnl_engine.working_time.overtime.day.rules`).

On the weekly or yearly scale an hour takes the last tier it reached, or the
band without a threshold.  A daily tier it also reached replaces that one
when it pays more: the premiums of these tables do not add up.  A band with
both a daily and a weekly threshold needs both reached.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from operator import itemgetter
from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRuleError
from ccnl_engine.working_time.overtime.day.rules import DailyCount, daily_hours_before

if TYPE_CHECKING:
    from ccnl_engine.event.facade import OvertimeEvent
    from ccnl_engine.working_time.models import OvertimeBand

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
    """

    start: Decimal | None
    yearly: bool = False
    daily: Decimal | None = None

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
            and (
                band.hour_threshold_per_day is None
                or (self.daily is not None and band.daily_count is DailyCount.OVERTIME)
            )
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
        if band.hour_threshold_per_day is not None and self.daily is not None:
            after = max(after, band.hour_threshold_per_day - self.daily)
        return after


def tier_position(
    event: OvertimeEvent, matching: list[Tier], events: tuple[OvertimeEvent, ...]
) -> TierPosition | None:
    """Return the position of ``event`` among the tiers of its bands.

    Args:
        event: The event to place.
        matching: The bands of its kind with their supplement.
        events: The overtime events of the run; empty for ``event`` alone.

    Returns:
        The weekly or yearly position when the event states it, with the
        daily one; ``None`` without bands, or without a stated position when
        no daily tier can be placed next to a band without a threshold.
    """
    if not matching:
        return None
    daily = daily_hours_before(event, events or (event,))
    yearly = event.yearly_overtime_hours_before
    if yearly is not None and any(
        b.hour_threshold_per_year is not None for b, _ in matching
    ):
        return TierPosition(yearly, yearly=True, daily=daily)
    position = TierPosition(event.weekly_hours_before, daily=daily)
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
