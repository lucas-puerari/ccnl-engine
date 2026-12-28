"""What a closed month of the employment worked, kept for a later run.

A clause may price a run on the months before it (Prevedi: the fourth month of
an operaio pays the first three on their own ordinary hours; Commercio: the
average commissions of the last twelve).  The state keeps those months, one
:class:`ClosedMonth` each, only while a clause reads them.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import final

from ccnl_engine.validators import reject, require_date, require_decimal

__all__ = ["ClosedMonth"]

_FEATURE = "accrual_state"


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

    Raises:
        InvalidInputError: When the month is not a first day or an amount is
            negative.
    """

    month: date
    ordinary_hours: Decimal | None = None
    commissions: Decimal | None = None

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
