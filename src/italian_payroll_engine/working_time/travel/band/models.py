"""A span of hours away and the daily travel allowance the CCNL pays for it."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.pay_item.rounding.policies import money

__all__ = ["FrozenPayRises", "TravelAllowanceBand"]


class FrozenPayRises(BaseModel):
    """The rises of the monthly pay a diaria of a share of it leaves out.

    Autoferrotranvieri, 28 November 2015 art. 30 A: "restano congelati gli
    importi attualmente riconosciuti a titolo di trasferta".  The rises are
    set at one parametro, in proportion for the others.

    Attributes:
        amount: Monthly rises since the freeze at :attr:`parametro`.
        parametro: The parametro, the level code, the amount is of (175).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    amount: TimeSeries
    parametro: Decimal = Field(gt=Decimal(0))

    def at(self, level_code: str, day: date) -> Decimal:
        """Return the rises of a level on ``day``.

        Returns:
            The amount in proportion to the parametro ``level_code`` states,
            to the cent.
        """
        return money(self.amount.value_at(day) * Decimal(level_code) / self.parametro)


class TravelAllowanceBand(BaseModel):
    """Daily travel allowance of the CCNL for a span of hours away.

    Attributes:
        hours_from: First hour of the span (at least this many hours).
        hours_until: Hours the span stays below; ``None`` for no limit.
        hours_from_exclusive: Whether the span starts above ``hours_from``
            (Studi art. 115: a mission "superiore alle 8 ore").
        hours_until_inclusive: Whether the span includes ``hours_until``.
        italy: Daily amount of a trasferta in Italy.
        abroad: Daily amount abroad; ``None`` when the CCNL sets none (Autostrade).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours_from: Decimal = Field(ge=Decimal(0))
    hours_until: Decimal | None = None
    hours_from_exclusive: bool = False
    hours_until_inclusive: bool = False
    italy: TimeSeries
    abroad: TimeSeries | None = None

    def holds(self, hours: Decimal) -> bool:
        """Return whether ``hours`` away fall in the span.

        Returns:
            Whether ``hours`` is past ``hours_from`` (or at it, unless
            exclusive) and below ``hours_until`` (or at it, if inclusive).
        """
        lower = (
            hours > self.hours_from
            if self.hours_from_exclusive
            else hours >= self.hours_from
        )
        upper = self.hours_until is None or (
            hours <= self.hours_until
            if self.hours_until_inclusive
            else hours < self.hours_until
        )
        return lower and upper
