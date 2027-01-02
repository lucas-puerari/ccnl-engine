"""The full-time week of a worker by the day of the hire and the firm."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["DefaultWeek"]

type _Hours = Annotated[Decimal, Field(gt=Decimal(0))]


class DefaultWeek(BaseModel):
    """The full-time week a run takes when the employment states none.

    Unlike :class:`~italian_payroll_engine.working_time.week.normal.models.NormalWeek`
    it stands for ``Employment.full_time_weekly_hours``: the divisor, the permits
    and the absences read it.  Distribuzione cooperativa art. 113: 38 hours, 40
    for "i lavoratori assunti successivamente alla data di sottoscrizione".

    Attributes:
        hours: The weekly hours of the CCNL.
        hired_after: Last hire day on ``hours``; a later hire has
            ``later_hire_hours``.  ``None`` for one week whatever the hire.
        later_hire_hours: The weekly hours of a hire after ``hired_after``.
        subsector_hours: The weekly hours of the firms of a sub-sector,
            whatever the hire, by its code.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours: _Hours
    hired_after: date | None = None
    later_hire_hours: _Hours | None = None
    subsector_hours: dict[str, _Hours] = Field(default_factory=dict)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_later_hires(self) -> Self:
        if (self.hired_after is None) != (self.later_hire_hours is None):
            msg = "hired_after and later_hire_hours are stated together"
            raise ValueError(msg)
        return self

    def hours_for(self, hired_on: date | None, subsector: str | None) -> Decimal:
        """Return the full-time week of a worker hired on ``hired_on``.

        Returns:
            The week of the sub-sector, else the one of the hire day; the week
            of the CCNL for an unknown hire day.
        """
        if subsector in self.subsector_hours:
            return self.subsector_hours[subsector]
        later = self.later_hire_hours
        if later is None or self.hired_after is None or hired_on is None:
            return self.hours
        return later if hired_on > self.hired_after else self.hours
