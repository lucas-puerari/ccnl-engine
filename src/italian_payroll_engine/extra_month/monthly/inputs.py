"""The month whose extra-month ratei are paid with it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import require_date

if TYPE_CHECKING:
    from datetime import date

__all__ = ["FEATURE", "MonthlyRateiEvent"]

#: Capability the ratei of the month are decided under.
FEATURE = "base_salary"


@dataclass(frozen=True, slots=True)
class MonthlyRateiEvent:
    """The 13th and 14th ratei of a month, paid with it by written consent.

    Logistica, craft section art. 8 (p. 111): "le aziende artigiane, previo
    consenso reso per iscritto del lavoratore interessato, potranno erogare
    mensilmente i ratei relativi alle predette mensilità supplementari".  State
    one for each month the consent is in force: the worker can withdraw it at
    any time, and the months after are paid with the extra month again.

    Attributes:
        event_date: A day of the month whose ratei are paid.

    Raises:
        InvalidInputError: When the day is not a date.
    """

    event_date: date

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, "MonthlyRateiEvent.event_date", feature=FEATURE)
