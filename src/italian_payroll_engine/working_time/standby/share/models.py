"""The standby a CCNL pays as a share of the normal hour."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.agreement.validity.rules import TimeSeries

__all__ = ["StandbyHourShares"]


class StandbyHourShares(BaseModel):
    """Shares of the normal hour an hour of standby is paid.

    Informatica PMI (Unimatica) art. 98: "un compenso specifico pari al 7% se
    feriale e al 10 % se festivo", "per ogni ora di reperibilità [...] da
    calcolarsi sullo stipendio spettante".

    The same shares price a call (``StandbyRules.call_shares``), in normal hours
    for each.

    Attributes:
        workday: Share for an hour on a working day.
        holiday: Share for an hour on a holiday.
        month: Share of the monthly pay for a whole month of standby (Farmacie
            art. 20: "10% della retribuzione di fatto mensile"); ``None`` when
            the CCNL has none.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    workday: TimeSeries
    holiday: TimeSeries
    month: TimeSeries | None = None
