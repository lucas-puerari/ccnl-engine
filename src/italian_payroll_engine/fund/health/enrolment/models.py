"""The quota una tantum a fund charges the employer at the enrolment."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.agreement.validity.rules import TimeSeries

__all__ = ["EnrolmentFee"]


class EnrolmentFee(BaseModel):
    """Fee the employer owes once when the worker joins the fund.

    Attributes:
        employer: Fee of a full-time worker, by the day of hiring.
        part_time: Fee of a part-timer when the fund sets one of its own
            (FIPE art. 186 c. 4: eight euro); ``None`` charges ``employer``.
        first_only: The fee is owed at the first enrolment of the worker in
            the fund, not at a new hiring (Turismo art. 144 c. 3: "all'atto
            della prima iscrizione del Quadro"): a worker who states the fund
            in ``Employment.funds_joined_before`` owes none.
        firm_joining: The fee is owed once, when the firm first joins the
            fund, for the staff in force that month, and not at a later hiring
            (Fondo Est regulation par. 4.1.7: "esclusivamente all'atto della
            prima iscrizione dell'azienda al Fondo"): the employer states the
            day in ``EmployerProfile.funds_joined_on``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employer: TimeSeries
    part_time: TimeSeries | None = None
    first_only: bool = False
    firm_joining: bool = False
