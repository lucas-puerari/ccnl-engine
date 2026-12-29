"""When the sick pay of a CCNL starts, in the service and in the illness."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from datetime import date

__all__ = ["SicknessEntitlement"]


class SicknessEntitlement(BaseModel):
    """The first day a CCNL pays, for a new hire and for a short illness.

    Attributes:
        service_months: Months of service before the treatment (Proprietari di
            fabbricati art. 106 c. 5: "decorre dal 1° giorno successivo al
            terzo mese dell'assunzione"): the CCNL pays no earlier day, INPS
            its own; an illness under way is paid from that day.  ``None``
            pays from the hire.
        short_unpaid_days: First days an illness within ``carenza_min_days``
            leaves unpaid, the other waiting days being paid (art. 106 c. 1
            lett. a: "decorrerà dal 3° giorno di malattia"); ``None`` leaves
            every waiting day unpaid.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    service_months: int | None = Field(default=None, ge=1)
    short_unpaid_days: int | None = Field(default=None, ge=1)

    def before_service(self, day: date, hired_on: date | None) -> bool:
        """Return whether ``day`` comes before the service the CCNL asks.

        Returns:
            ``False`` without such a service, or with a hire not stated.
        """
        if self.service_months is None or hired_on is None:
            return False
        return day < day_after_months(hired_on, self.service_months)
