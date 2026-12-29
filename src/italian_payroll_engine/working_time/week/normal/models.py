"""The normal week of the CCNL, when its divisor holds for every week."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["NormalWeek"]


class NormalWeek(BaseModel):
    """The contractual week an employment has when it states no other.

    The INAIL daily base takes a sixth of it.  Unlike
    ``hourly_divisor_weekly_hours`` it refuses no other week: Elettrico
    art. 27 has 38 hours and 40 for the turnisti, all on the divisor of
    168.60 "a tutti gli effetti".

    Attributes:
        hours: The weekly hours, from the day the text sets them; before the
            series the week is unknown.
        level_hours: The week of the levels that have another one, by level
            code (Sanità privata AIOP-ARIS art. 18: 38 hours for D4 and
            above DS3, 36 for the others); its divisor is in
            ``week_divisors``.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours: TimeSeries
    level_hours: dict[str, Annotated[Decimal, Field(gt=Decimal(0))]] = Field(
        default_factory=dict
    )
    provenance: RuleProvenance

    def hours_at(self, level_code: str | None, day: date) -> Decimal | None:
        """Return the normal week of ``level_code`` on ``day``.

        Returns:
            The week of the level, else that of the CCNL; ``None`` before
            the text sets one.
        """
        if level_code in self.level_hours:
            return self.level_hours[level_code]
        period = self.hours.period_at(day)
        return None if period is None else period.value
