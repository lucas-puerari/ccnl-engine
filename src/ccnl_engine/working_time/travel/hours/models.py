"""The hours of travel a CCNL pays whole before a share of the pay."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["TravelHoursTiers"]


class TravelHoursTiers(BaseModel):
    """Hours of travel of a day paid as wage, the first ones whole.

    Terme Federterme art. 40 II: "Le ore di effettivo viaggio saranno
    compensate con la normale retribuzione fino ad un massimo di otto ore; le
    ore di effettivo viaggio eccedenti le otto ore, saranno compensate con il
    50% della retribuzione normale".  The pay is the "normale retribuzione",
    not an "indennità" of art. 51 c. 5 TUIR: none of it is exempt, and it
    enters no TFR base.

    Attributes:
        whole_hours: Hours of travel of the day paid whole, those travelled
            within the working hours (``travel_hours_at_work``) first; the
            later ones are paid ``CcnlTravelAllowance.travel_hours_share``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    whole_hours: Decimal = Field(gt=0)
