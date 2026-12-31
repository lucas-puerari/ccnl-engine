"""Pay-only restart counts with a separate calendar-year full-pay budget."""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field
from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.restart.rules import (
    hospital_restart_dates,
)
from italian_payroll_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )


@dataclass
class _Clock:
    """The active pay chain and irrevocably consumed calendar-year full pay."""

    active: deque[date] = field(default_factory=deque)
    full_by_year: Counter[int] = field(default_factory=Counter)
    last_full_end: date | None = None
    cap_excess: Counter[int] = field(default_factory=Counter)

    def starts_anew(self, rule: SicknessCumulation, day: date, previous: date) -> bool:
        """Check the two elapsed-time restart conditions.

        Returns:
            Whether either qualifying interval has elapsed.
        """
        well, since_full = (
            rule.restart_after_well_months,
            rule.restart_after_full_pay_months,
        )
        return (
            well is not None and day >= months_after(previous + timedelta(days=1), well)
        ) or (
            since_full is not None
            and self.last_full_end is not None
            and day >= months_after(self.last_full_end, since_full)
        )

    def restart(self) -> None:
        """Reset the pay progression, but not the annual budget."""
        self.active.clear()
        self.last_full_end = None

    def count(self, day: date, first: date, full: int, cap: int) -> int:
        """Advance economic progression with the remaining annual budget.

        Returns:
            The band day, shifted into the reduced tier after the cap.
        """
        while self.active and self.active[0] < first:
            self.active.popleft()
        self.active.append(day)
        raw = len(self.active)
        if raw <= full and self.full_by_year[day.year] < cap:
            self.full_by_year[day.year] += 1
            self.last_full_end = (
                day if raw == full or self.full_by_year[day.year] == cap else None
            )
            return raw
        if self.full_by_year[day.year] >= cap:
            self.cap_excess[day.year] += 1
            return max(raw, full + self.cap_excess[day.year])
        return raw


def annual_restart_counts(treatment: CumulativeTreatment) -> dict[date, int]:
    """Replay economic days without changing job protection.

    Returns:
        The economic count by absence date.
    """
    rule, current = treatment.cumulation, treatment.episode
    clock = _Clock()
    result: dict[date, int] = {}
    previous = None
    for episode in (*treatment.earlier, current):
        band = treatment.band_on(episode.started_on)
        cap = band.annual_full_pay_days
        if cap is None:
            continue
        if previous is not None and clock.starts_anew(
            rule, episode.started_on, previous
        ):
            clock.restart()
        nth = rule.hospital_restart_day
        restarts = set() if nth is None else hospital_restart_dates(episode, nth)
        for offset in range(episode.days):
            day = episode.started_on + timedelta(days=offset)
            if day in restarts:
                clock.restart()
            count = clock.count(
                day, treatment.window_first(day), band.full_pay_days, cap
            )
            result[day] = count
        previous = episode.ended_on
    return result
