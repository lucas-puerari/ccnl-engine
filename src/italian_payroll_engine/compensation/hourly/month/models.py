"""How the hours to pay of a month are counted from the week of the worker."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["MonthHours"]


class MonthHours(BaseModel):
    """The hours to pay of a month, counted from the calendar.

    Portieri arts. 122 and 124: the monthly amounts "saranno riportati al valore
    orario, utilizzando il coefficiente 173 [...] e moltiplicati per le ore da
    retribuire".  The hours are those of the week of the worker on the days
    employed, less the holidays and the time an absence leaves without pay
    (:mod:`italian_payroll_engine.compensation.proration.month.rules`): the ferie and
    the
    paid permits stay in them (art. 81 c. 3: "una retribuzione corrispondente a
    quella che percepirebbe se prestasse servizio").

    Attributes:
        holiday_week_days: Days the pay of a week is divided by for a holiday
            (art. 79 c. 3 b: "1/6 della normale retribuzione settimanale").
        base_places: Decimal places the hourly value of the base salary is cut
            to in the printed table; ``None`` for the exact quotient.
        provenance: Source of the hours to pay.
        holiday_provenance: Source of the pay of a holiday.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    holiday_week_days: int = Field(ge=5, le=6)
    base_places: int | None = Field(default=None, ge=2)
    provenance: RuleProvenance
    holiday_provenance: RuleProvenance
