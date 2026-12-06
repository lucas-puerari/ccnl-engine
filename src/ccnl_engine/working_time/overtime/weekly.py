"""Resolve weekly or yearly overtime thresholds against the hours before an event.

A weekly threshold is the hours already worked in the week
(``OvertimeEvent.weekly_hours_before``); a yearly one the overtime hours
already worked in the calendar year
(``OvertimeEvent.yearly_overtime_hours_before``, Igiene ambientale art. 19
c. 3).  Yearly thresholds take precedence when the event states the yearly
hours and a band of its kind has one.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRuleError

if TYPE_CHECKING:
    from ccnl_engine.event.facade import OvertimeEvent
    from ccnl_engine.working_time.models import OvertimeBand

__all__ = ["TierPosition", "tier_position", "weekly_rate"]


@dataclass(frozen=True)
class TierPosition:
    """Where an event starts among the tiers of its kind.

    Attributes:
        start: Hours already worked before the event, in the week or year.
        yearly: Whether the tiers are the yearly ones.
    """

    start: Decimal
    yearly: bool = False

    def threshold(self, band: OvertimeBand) -> Decimal | None:
        """Return the threshold of ``band`` on this position's scale.

        Returns:
            Its yearly or weekly threshold; ``None`` without one.
        """
        value = (
            band.hour_threshold_per_year
            if self.yearly
            else band.hour_threshold_per_week
        )
        return None if value is None else Decimal(value)

    def holds(self, band: OvertimeBand) -> bool:
        """Whether ``band`` is a tier of this scale (no other threshold).

        Returns:
            ``True`` for a band without a daily threshold nor one of the
            other scale.
        """
        other = (
            band.hour_threshold_per_week
            if self.yearly
            else band.hour_threshold_per_year
        )
        return band.hour_threshold_per_day is None and other is None


def tier_position(
    event: OvertimeEvent, matching: list[tuple[OvertimeBand, Decimal]]
) -> TierPosition | None:
    """Return the position of ``event`` among the tiers of its bands.

    Returns:
        The yearly position when the event states its yearly hours and a
        band has a yearly threshold, else the weekly one when it states its
        weekly hours; ``None`` without bands or without a stated position.
    """
    if not matching:
        return None
    yearly = event.yearly_overtime_hours_before
    if yearly is not None and any(
        b.hour_threshold_per_year is not None for b, _ in matching
    ):
        return TierPosition(yearly, yearly=True)
    weekly = event.weekly_hours_before
    return None if weekly is None else TierPosition(weekly)


def weekly_rate(
    event: OvertimeEvent,
    matching: list[tuple[OvertimeBand, Decimal]],
    position: TierPosition,
) -> tuple[Decimal, tuple[tuple[OvertimeBand, Decimal, Decimal], ...]]:
    """Return the weighted multiplier and (band, supplement, hours) slices.

    A threshold is the number of hours already worked, not the ordinal of
    the first hour in the higher tier. An unconditional band covers hours
    before the first threshold. A gap in coverage must not be guessed.

    Returns:
        The effective multiplier and the slices that determine it.

    Raises:
        MissingRuleError: If no band covers part of the event.
    """
    start = position.start
    end = start + event.hours
    tiers = sorted(
        ((b, r) for b, r in matching if position.holds(b)),
        key=lambda entry: position.threshold(entry[0]) or Decimal(-1),
    )
    slices: list[tuple[OvertimeBand, Decimal, Decimal]] = []
    current = start
    while current < end:
        eligible = [
            (b, r)
            for b, r in tiers
            if (limit := position.threshold(b)) is None or limit <= current
        ]
        if not eligible:
            msg = "No overtime band covers the start of the event"
            raise MissingRuleError(
                msg,
                as_of=event.event_date,
                feature="overtime",
                remediation="Supply covered overtime hours or a multiplier.",
            )
        band, supplement = eligible[-1]
        next_start = min(
            (
                limit
                for b, _ in tiers
                if (limit := position.threshold(b)) is not None and limit > current
            ),
            default=end,
        )
        hours = min(end, next_start) - current
        slices.append((band, supplement, hours))
        current += hours
    multiplier = (
        Decimal(1)
        + sum((r * hours for _, r, hours in slices), Decimal(0)) / event.hours
    )
    return multiplier, tuple(slices)
