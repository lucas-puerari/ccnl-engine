"""A disciplinary fine the employer imposed on the worker."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ccnl_engine.validators import require_bool, require_date, require_decimal

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

__all__ = ["FEATURE", "DisciplinaryFineEvent"]

#: Capability the fine is decided and withheld under.
FEATURE = "disciplinary_fine"


@dataclass(frozen=True, slots=True)
class DisciplinaryFineEvent:
    """A fine of the disciplinary code, withheld from the net pay of the run.

    The fine is a sanction on pay already earned: it lowers neither the
    taxable income nor the INPS base, and the run withholds it from the net
    its other lines leave (:mod:`~ccnl_engine.personal_withholding.fine.services`).
    The employer pays it to the INPS pension fund (Commercio art. 242, last
    paragraph).  The law caps it at four hours of base pay (art. 7 c. 4 L.
    300/1970), a CCNL may set a lower cap (Commercio, operatori di vendita
    arts. 7 and 22); the run withholds no more than either.

    Attributes:
        event_date: Day the fine was imposed, in the month of the run.
        amount: Amount of the fine, above zero.
        unjustified_absence: Whether the fine is for an unjustified absence,
            read by a CCNL that caps that fine apart (Commercio, operatori di
            vendita art. 7 a); ``None`` when not stated: the cap of the other
            fines applies, with a notice when the fine is above that one.

    Raises:
        InvalidInputError: When ``event_date`` is not a date or ``amount``
            is not above zero, or ``unjustified_absence`` not a boolean.
    """

    event_date: date
    amount: Decimal
    unjustified_absence: bool | None = None

    def __post_init__(self) -> None:  # noqa: D105
        owner = "DisciplinaryFineEvent"
        require_date(self.event_date, f"{owner}.event_date", feature=FEATURE)
        require_decimal(self.amount, f"{owner}.amount", feature=FEATURE, positive=True)
        if self.unjustified_absence is not None:
            require_bool(
                self.unjustified_absence,
                f"{owner}.unjustified_absence",
                feature=FEATURE,
            )
