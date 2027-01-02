"""A week of a yearly programme of flexible working time."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import require_date, require_decimal, require_int

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

__all__ = ["FlexibilityWeekEvent"]

_FEATURE = "leave"


@dataclass(frozen=True)
class FlexibilityWeekEvent:
    """A week of the employer's programme of flexibility and its hours.

    The hours of the week are paid as the normal week (the pay of the month
    does not change); a week over the normal hours earns the permit of the
    CCNL band it falls in (``LeaveRules.flexibility``), credited to the
    ``flessibilita`` bucket of the programme year
    (``EmployerProfile.flexibility_programme_month``).

    Attributes:
        event_date: First day of the week, within the period.
        hours_worked: Hours worked in the week.  Must be > 0.
        programme_hours: Weekly limit of the programme the week belongs to,
            for a CCNL that sets the permit by the programme and not by the
            hours of the week (``FlexibilityPermits.by_programme``; Commercio
            FIMAA: 44 or 48); one of the limits of its bands, not below
            ``hours_worked``.  ``None`` when not stated.
        programme_weeks: Weeks a year the programme may reach, for a CCNL
            whose programmes of the same limit owe different permits
            (Commercio arts. 140-142: 48 hours for 16 or for 24 weeks).
            ``None`` when not stated. For a schedule with a separate upper
            period it can instead certify whole weeks in that period.
        programme_high_months: Certified total calendar months of above-normal
            scheduling in the year (AIOP/ARIS Art. 18); ``None`` if not stated.

    Raises:
        InvalidInputError: When a field is not of its type or not above 0.
    """

    event_date: date
    hours_worked: Decimal
    programme_hours: Decimal | None = None
    programme_weeks: int | None = None
    programme_high_months: int | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(
            self.event_date, "FlexibilityWeekEvent.event_date", feature=_FEATURE
        )
        require_decimal(
            self.hours_worked,
            "FlexibilityWeekEvent.hours_worked",
            feature=_FEATURE,
            positive=True,
        )
        if self.programme_hours is not None:
            require_decimal(
                self.programme_hours,
                "FlexibilityWeekEvent.programme_hours",
                feature=_FEATURE,
                positive=True,
            )
        require_int(
            self.programme_weeks,
            "FlexibilityWeekEvent.programme_weeks",
            feature=_FEATURE,
            minimum=1,
            optional=True,
        )
        require_int(
            self.programme_high_months,
            "FlexibilityWeekEvent.programme_high_months",
            feature=_FEATURE,
            minimum=1,
            maximum=12,
            optional=True,
        )
