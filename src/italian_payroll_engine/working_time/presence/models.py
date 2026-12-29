"""What a CCNL pays for the work asked for in a night of presence."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["PresenceWork"]


class PresenceWork(BaseModel):
    """The hourly pay of the work done in a night of presence.

    Lavoro domestico art. 11 c. 2: "queste non saranno considerate lavoro
    straordinario, bensì retribuite aggiuntivamente sulla base delle
    retribuzioni previste per i lavoratori non conviventi, come da tabella C
    [...], con le eventuali maggiorazioni contrattuali".

    Attributes:
        presence_levels: Levels paid for the presence alone.
        hourly_rates: Hourly pay by the level of the work done.
        night_rate: Premium on the hours between 22 and 6.
        rest_day_or_holiday_rate: Premium on the hours of a weekly rest or
            of a holiday, in place of ``night_rate``.
        provenance: The clauses.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    presence_levels: tuple[str, ...] = Field(min_length=1)
    hourly_rates: Mapping[str, TimeSeries]
    night_rate: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    rest_day_or_holiday_rate: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    provenance: RuleProvenance
