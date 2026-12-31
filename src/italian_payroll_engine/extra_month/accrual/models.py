"""Accrued portions of an extra month and their valuation fraction."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.models import (
    _MONTHS_PER_WINDOW,
    DEFAULT_MONTH_ACCRUAL_RULE,
    partial_months,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.extra_month.models import MonthAccrualRule
    from italian_payroll_engine.extra_month.schedule.models import (
        AccrualWindow,
        ExtraMonthKind,
        ExtraMonthSchedule,
    )

__all__ = ["ExtraMonthAccrual"]


@dataclass(frozen=True)
class ExtraMonthAccrual:
    """Rateo of one extra month accrued by an employment.

    Attributes:
        kind: Which extra month accrues.
        window: Accrual window, its start clipped to the hire date.
        months: Qualifying months of the window, 0 to 12.
        day_units: Months accrued by days under a day-based rule, beyond
            the whole months; zero for a threshold rule.
        max_fraction: Share of a monthly pay the extra month is worth at
            full accrual (``0.5`` for half a quattordicesima).
        ended_on: Last day of employment when it ends inside the window,
            otherwise ``None``.
        rule: The month-qualification rule the months were counted with.
        partial_months: Months of the window accrued for part of their
            days, whose counting the threshold of ``rule`` decided.
        undetermined: Whether absences that may suspend accrual, their
            suspension not stated, change ``months``: ``months`` counts
            them as accruing.
        scale: Factor of the hours of the months accrued over the hours of
            the run that pays them, ``1`` when the hours did not change in
            the window (see
            :func:`~italian_payroll_engine.extra_month.weight.rules.window_weight`).
        idle_days: The days of the window a vertical part time does not
            work, which accrue nothing: a window imported up to a day is
            reconciled on the same days
            (:func:`~italian_payroll_engine.extra_month.balance.rules.window_matured`).

    Raises:
        ValueError: When ``months`` is outside ``[0, 12]``,
            ``max_fraction`` outside ``(0, 1]`` or ``scale`` not above zero.
    """

    kind: ExtraMonthKind
    window: AccrualWindow
    months: int
    day_units: Decimal = field(default_factory=Decimal)
    max_fraction: Decimal = field(default_factory=lambda: Decimal(1))
    ended_on: date | None = None
    rule: MonthAccrualRule = DEFAULT_MONTH_ACCRUAL_RULE
    partial_months: int = 0
    undetermined: bool = False
    scale: Decimal = field(default_factory=lambda: Decimal(1))
    idle_days: frozenset[date] = field(default_factory=frozenset)

    def __post_init__(self) -> None:  # noqa: D105
        if not 0 <= self.months <= self.accrued <= _MONTHS_PER_WINDOW:
            msg = f"accrued months must be 0-12; got {self.months} + {self.day_units}"
            raise ValueError(msg)
        if not Decimal(0) < self.max_fraction <= Decimal(1):
            msg = f"max_fraction must be in (0, 1]; got {self.max_fraction}"
            raise ValueError(msg)
        if self.scale <= 0:
            msg = f"scale must be above zero; got {self.scale}"
            raise ValueError(msg)

    @property
    def accrued(self) -> Decimal:
        """Months accrued: qualifying months plus the day units."""
        return self.months + self.day_units

    @property
    def fraction(self) -> Decimal:
        """Share of a monthly pay due: ``accrued / 12 * max_fraction * scale``."""
        return self.accrued / _MONTHS_PER_WINDOW * self.max_fraction * self.scale

    @classmethod
    def of(
        cls,
        schedule: ExtraMonthSchedule,
        payment_year: int,
        employment: EmploymentPeriod | None = None,
        *,
        non_accruing_days: frozenset[date] = frozenset(),
        rule: MonthAccrualRule = DEFAULT_MONTH_ACCRUAL_RULE,
        unknown_days: frozenset[date] = frozenset(),
        pattern: WorkPattern | None = None,
    ) -> ExtraMonthAccrual:
        """Count the rateo of ``schedule`` paid in ``payment_year``.

        Args:
            schedule: The extra month and its window.
            payment_year: Year in which the extra month is (or would be) paid.
            employment: Employment period, or ``None`` for a worker employed
                over the whole window.
            non_accruing_days: Days of absences that suspend accrual.
            rule: Month-qualification rule.
            unknown_days: Days of absences whose suspension of accrual is
                not stated, counted as accruing.
            pattern: Work pattern of a vertical part time, whose months not
                worked accrue nothing; ``None`` for every month worked.

        Returns:
            The accrual, with the window clipped to the hire date and
            counted up to the termination date.
        """
        if schedule.kind.value == "fourteenth" and rule.fourteenth is not None:
            rule = rule.fourteenth
        started_on = employment.started_on if employment is not None else None
        ended_on = employment.ended_on if employment is not None else None
        window = schedule.accrual_window(payment_year, started_on)
        if ended_on is not None and ended_on >= window.end:
            ended_on = None
        idle = (
            frozenset()
            if pattern is None
            else frozenset(pattern.idle_days(window.start, window.end))
        )
        non_accruing_days |= idle
        months = rule.qualifying_months(
            window, ended_on=ended_on, non_accruing_days=non_accruing_days
        )
        units = rule.day_units(
            window, ended_on=ended_on, non_accruing_days=non_accruing_days
        )
        suspended = non_accruing_days | unknown_days
        suspended_months = rule.qualifying_months(
            window, ended_on=ended_on, non_accruing_days=suspended
        )
        suspended_units = rule.day_units(
            window, ended_on=ended_on, non_accruing_days=suspended
        )
        return cls(
            kind=schedule.kind,
            window=window,
            months=months,
            day_units=units,
            max_fraction=schedule.max_fraction,
            ended_on=ended_on,
            rule=rule,
            partial_months=partial_months(
                window, ended_on=ended_on, non_accruing_days=non_accruing_days
            ),
            undetermined=(suspended_months, suspended_units) != (months, units),
            idle_days=idle,
        )
