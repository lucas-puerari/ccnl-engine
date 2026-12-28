"""What a closed month of the employment worked, kept for a later run.

A clause may price a run on the months before it (Prevedi: the fourth month of
an operaio pays the first three on their own ordinary hours; Commercio: the
average commissions of the last twelve) or count the hours of the year (Igiene
ambientale: 13% on the first 75).  The state keeps those months, one
:class:`ClosedMonth` each, only while a clause reads them.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import final

from ccnl_engine.validators import reject, require_date, require_decimal

__all__ = ["ClosedMonth", "ExtraHours"]

_FEATURE = "accrual_state"


@final
@dataclass(frozen=True)
class ExtraHours:
    """The hours worked beyond the ordinary ones, by what a yearly rule counts.

    Attributes:
        overtime: Overtime of every kind.
        weekday: The part of it by day, on no holiday nor rest day.
        supplementary: Part-time supplementary hours.
        elastic: Part-time hours added under an elastic clause.

    Raises:
        InvalidInputError: When an amount is negative.
    """

    overtime: Decimal = Decimal(0)
    weekday: Decimal = Decimal(0)
    supplementary: Decimal = Decimal(0)
    elastic: Decimal = Decimal(0)

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("overtime", "weekday", "supplementary", "elastic"):
            require_decimal(
                getattr(self, name),
                f"ExtraHours.{name}",
                feature=_FEATURE,
                minimum=Decimal(0),
            )


@final
@dataclass(frozen=True)
class ClosedMonth:
    """A regular month the engine closed.

    Attributes:
        month: First day of the month.
        ordinary_hours: Ordinary hours the run stated; ``None`` when it stated
            none, which is not zero.
        commissions: Commissions the month paid, on its sales and for its days
            off; ``None`` when they are unknown, which is not zero.
        extra_hours: Hours beyond the ordinary ones the runs of the month
            paid or banked; ``None`` when no rule of the CCNL counts them.

    Raises:
        InvalidInputError: When the month is not a first day or an amount is
            negative.
    """

    month: date
    ordinary_hours: Decimal | None = None
    commissions: Decimal | None = None
    extra_hours: ExtraHours | None = None

    def __post_init__(self) -> None:  # noqa: D105
        path = "ClosedMonth.month"
        require_date(self.month, path, feature=_FEATURE)
        if self.month.day != 1:
            reject(path, "the first day of a month", self.month, feature=_FEATURE)
        for name in ("ordinary_hours", "commissions"):
            require_decimal(
                getattr(self, name),
                f"ClosedMonth.{name}",
                feature=_FEATURE,
                minimum=Decimal(0),
                optional=True,
            )
        if self.extra_hours is not None and type(self.extra_hours) is not ExtraHours:
            reject(
                "ClosedMonth.extra_hours",
                "ExtraHours",
                self.extra_hours,
                feature=_FEATURE,
            )
