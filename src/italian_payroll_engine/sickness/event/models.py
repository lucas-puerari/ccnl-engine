"""Sick pay a CCNL sets by the number of the event in the calendar year.

Logistica, cooperative section art. 63 A cc. 14-15 (p. 101).
"""

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.sickness.event.year.models import YearBandPay

__all__ = ["EventPay", "SicknessEvent", "YearBandPay"]


class SicknessEvent(BaseModel):
    """The pay of one sickness event of the year.

    Attributes:
        rate: Share of the daily pay the integration reaches.
        from_day: First day of the event the employer pays; nothing before.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=0, le=1)
    from_day: int = Field(ge=1)


class EventPay(BaseModel):
    """The integration by the number of the event in the calendar year.

    Attributes:
        events: The pay of the first event of the year, of the second and so
            on; the last holds for every later one.
        year_days: Sick days of the calendar year the employer integrates,
            the exempt cases left out.
        exempt_days: Days of an exempt case (a hospital stay, day hospital,
            dialysis, a serious illness) paid at ``exempt_rate``.
        exempt_rate: Their rate; a run lowers it with those of ``events`` to
            the pay the clause measures on.
        normal_pay: Whether the rates are of the minimum, the seniority and
            the individual increases, not of the whole monthly pay.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    events: tuple[SicknessEvent, ...] = Field(min_length=1)
    year_days: int = Field(ge=1)
    exempt_days: int = Field(ge=1)
    exempt_rate: Decimal = Field(default=Decimal(1), gt=0, le=1)
    normal_pay: bool = False

    @model_validator(mode="after")
    def _in_order(self) -> Self:
        """Require events that never pay more than the one before.

        Returns:
            The rule.

        Raises:
            ValueError: When a later event has a higher rate or pays sooner.
        """
        pairs = zip(self.events, self.events[1:], strict=False)
        if any(b.rate > a.rate or b.from_day < a.from_day for a, b in pairs):
            msg = "a later sickness event of the year never pays more"
            raise ValueError(msg)
        return self

    def rate_of(self, number: int, day: int) -> Decimal:
        """Return the rate of ``day`` of the ``number``-th event of the year.

        Returns:
            The rate of the event, zero before its first paid day.
        """
        event = self.events[min(number, len(self.events)) - 1]
        return event.rate if day >= event.from_day else Decimal(0)

    def lowered(self, share: Decimal) -> Self:
        """Return the rule with its rates times ``share``.

        Returns:
            The rule on a pay that is ``share`` of the daily pay.
        """
        events = tuple(
            e.model_copy(update={"rate": e.rate * share}) for e in self.events
        )
        exempt = self.exempt_rate * share
        return self.model_copy(update={"events": events, "exempt_rate": exempt})
