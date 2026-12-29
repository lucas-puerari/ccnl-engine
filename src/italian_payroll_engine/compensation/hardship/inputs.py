"""Hours worked in conditions of hardship, as the caller states them."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.types import FrozenDict
from italian_payroll_engine.validators import require_date, require_decimal, require_int

if TYPE_CHECKING:
    from datetime import date

__all__ = ["HardshipWorkEvent"]

_FEATURE = "hardship_allowance"
_NAME = "HardshipWorkEvent"
_CODE = re.compile(r"[a-z][a-z0-9_]*")
#: Hours of a month of 31 days: no event of a month can exceed them.
_HOURS_IN_A_MONTH = Decimal(31 * 24)


def _reject(path: str, msg: str) -> None:
    raise InvalidInputError(msg, field=f"{_NAME}.{path}", feature=_FEATURE)


@dataclass(frozen=True)
class HardshipWorkEvent:
    """Hours worked under the same conditions of hardship.

    One event is a block of hours during which its conditions held
    together: the highest percentage absorbs the others but the cumulative
    ones (Edilizia Art. 20: the rain or snow, stated only when the work
    goes on past its first half hour, which it then includes).  Conditions on different
    hours are separate events, each paid.

    Attributes:
        event_date: A day of the month the hours were worked in.
        hours: Hours actually worked under the conditions, above 0 and at
            most 744 (a month of 31 days).
        conditions: Codes of the CCNL conditions
            (``hourly_pay.hardship.items``), at least one, none repeated.
        local_rates: Shares the territorial organisations set for a
            condition the CCNL gives no national rate (Art. 20 B: the
            gallerie; Art. 23: the alta montagna), by its code.
        dives: Dives of the day of a palombaro (Art. 20 D); ``None`` when
            not stated.
        dive_hours: Their total duration in hours; ``None`` when not stated.

    Raises:
        InvalidInputError: When a field is not of its type or out of range.
    """

    event_date: date
    hours: Decimal
    conditions: tuple[str, ...]
    local_rates: Mapping[str, Decimal] = field(default_factory=FrozenDict)
    dives: int | None = None
    dive_hours: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, f"{_NAME}.event_date", feature=_FEATURE)
        require_decimal(
            self.hours,
            f"{_NAME}.hours",
            feature=_FEATURE,
            positive=True,
            maximum=_HOURS_IN_A_MONTH,
        )
        conditions = (
            tuple(self.conditions) if isinstance(self.conditions, (list, tuple)) else ()
        )
        if (
            not conditions
            or not all(isinstance(c, str) and _CODE.fullmatch(c) for c in conditions)
            or len(set(conditions)) != len(conditions)
        ):
            _reject(
                "conditions",
                f"{_NAME}.conditions must be distinct lower snake case codes, "
                "at least one",
            )
        object.__setattr__(self, "conditions", conditions)
        rates = self.local_rates
        if not isinstance(rates, Mapping) or not all(
            isinstance(code, str)
            and code in conditions
            and isinstance(rate, Decimal)
            and rate.is_finite()
            and 0 < rate <= 2
            for code, rate in rates.items()
        ):
            _reject(
                "local_rates",
                f"{_NAME}.local_rates must map codes of its conditions to Decimal "
                "shares above 0 and at most 2",
            )
        object.__setattr__(self, "local_rates", FrozenDict(rates))
        require_int(
            self.dives, f"{_NAME}.dives", feature=_FEATURE, minimum=1, optional=True
        )
        require_decimal(
            self.dive_hours,
            f"{_NAME}.dive_hours",
            feature=_FEATURE,
            positive=True,
            maximum=Decimal(24),
            optional=True,
        )
