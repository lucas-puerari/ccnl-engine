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

    Metalmeccanica Federmeccanica art. 7 pays every hour outside the working
    hours "un importo pari all'85 per cento", with no first hours whole: zero.
    It is a "compenso per il tempo di viaggio", apart from the "indennità di
    trasferta" of the same article, so it is read as wage; the other reading
    puts it under the exempt cap of the trasferta.

    Attributes:
        whole_hours: Hours of travel of the day paid whole, those travelled
            within the working hours (``travel_hours_at_work``) first; the
            later ones are paid ``CcnlTravelAllowance.travel_hours_share``;
            zero when that share pays them all.
        excluded_role: Role (``Employment.roles``) without that pay
            (Federmeccanica: "ad esclusione del personale direttivo").
        quiet_levels: Levels of that personnel for sure: hours not stated
            raise no notice, hours stated are paid unless the role is held.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    whole_hours: Decimal = Field(ge=0)
    excluded_role: str | None = None
    quiet_levels: tuple[str, ...] = ()
