"""The facts of a damage a CCNL measures its charge on."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, final

from italian_payroll_engine.validators import (
    parse_enum,
    require_bool,
    require_decimal,
    require_int,
)

if TYPE_CHECKING:
    from decimal import Decimal

__all__ = ["DamageClaim", "DamagedThing"]

_FEATURE = "personal_withholdings"


class DamagedThing(StrEnum):
    """What the worker damaged, which sets the measure of the charge.

    Attributes:
        HEAVY_VEHICLE: The vehicle driven, with a laden mass over 35 q.
        LIGHT_VEHICLE: The vehicle driven, with a laden mass up to 35 q.
        OTHER: Anything else.
    """

    HEAVY_VEHICLE = "heavy_vehicle"
    LIGHT_VEHICLE = "light_vehicle"
    OTHER = "other"


@final
@dataclass(frozen=True, slots=True)
class DamageClaim:
    """The facts of a damage, ``PersonalWithholding.total_due`` its cost.

    Attributes:
        thing: What was damaged (Logistica art. 32 B c. 2: up to 3,000 EUR
            whole for a vehicle over 35 q, 1,000 for the rest).  ``None``
            means not known: the lower measure, with a notice.
        gross_fault: Whether the worker acted with intent or gross fault,
            which charges the whole damage.  ``None`` means not known: the
            limited charge, with a notice.
        excess: Excess of the insurance that covers the damage, in EUR: the
            charge is measured on it when it is lower.  ``None`` states no
            such insurance.
        event_in_year: Number of the damage in the calendar year, 1 the
            first, for a light vehicle whose first damages of the year the
            CCNL charges less; 3 or more also for a worker out of that regime
            (three damages or more in the year before).  ``None`` means not
            known: the full measure, with a notice.

        acknowledged: Whether the worker signed for a small damage before the
            union, in place of the disciplinary procedure, which charges less
            (Logistica art. 32 B c. 13).

    Raises:
        InvalidInputError: When a field is not of its type, ``excess`` is not
            above zero or ``event_in_year`` is below 1.
    """

    thing: DamagedThing | None = None
    gross_fault: bool | None = None
    excess: Decimal | None = None
    event_in_year: int | None = None
    acknowledged: bool = False

    def __post_init__(self) -> None:  # noqa: D105
        if self.thing is not None:
            thing = parse_enum(
                self.thing, DamagedThing, "DamageClaim.thing", feature=_FEATURE
            )
            object.__setattr__(self, "thing", thing)
        if self.gross_fault is not None:
            require_bool(self.gross_fault, "DamageClaim.gross_fault", feature=_FEATURE)
        require_bool(self.acknowledged, "DamageClaim.acknowledged", feature=_FEATURE)
        require_decimal(
            self.excess,
            "DamageClaim.excess",
            feature=_FEATURE,
            positive=True,
            optional=True,
        )
        require_int(
            self.event_in_year,
            "DamageClaim.event_in_year",
            feature=_FEATURE,
            minimum=1,
            optional=True,
        )
