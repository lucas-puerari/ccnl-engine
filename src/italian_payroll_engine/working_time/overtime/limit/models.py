"""Yearly limits of the overtime and of the elastic hours: notices, no amount.

Edilizia ANCE art. 19 (testo coordinato 2025, p. 20): "Il lavoro
straordinario è ammesso nei limiti di 250 ore annuali, di cui 150 con il
consenso del lavoratore"; art. 78 (p. 70): "La variazione in aumento della
prestazione è comunque consentita per una quantità annua di ore non superiore
al 30% della normale prestazione a tempo parziale".
Terme art. 20: the supplementary hours "nel limite di 60 ore annuali" (XI) and
the elastic ones "una quantità annua di ore non superiore a 60" (VIII).

The hours are paid as worked: a limit passed is a final notice the result
carries, not a change of amount.  The hours of the year before the event are
facts of the timesheet (``OvertimeEvent.annual_overtime_hours_before``; for
elastic and supplementary hours ``yearly_overtime_hours_before``, of the
event's kind, and ``agreed_annual_hours`` for a share); without them no limit
is checked.

Autoscuole art. 42 c. 17: the supplementary hours "in ragione d'anno" are at
most "il 30% della prestazione concordata"; c. 23: "Nel rapporto di lavoro a
tempo parziale di tipo verticale o misto" the elastic hours stay within 20%.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["AnnualLimits"]


class VerticalOvertimeLimit(BaseModel):
    """Annual overtime hours restricted to the vertical part-time workdays."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours: Decimal = Field(gt=0)
    provenance: RuleProvenance


class AnnualLimits(BaseModel):
    """The yearly limits of the overtime and of the elastic hours.

    Attributes:
        overtime_hours: Overtime hours a worker may work in a calendar year.
        consent_hours: Hours of that limit that need the worker's consent;
            the employer may require the rest.
        elastic_share: Share of the normal annual part-time hours an elastic
            clause may add in a year.
        elastic_hours: Hours an elastic clause may add in a year, for a
            limit that does not depend on the agreed hours.
        supplementary_hours: Supplementary part-time hours of a year.
        elastic_patterned_only: Whether that share limits only a vertical or
            mixed part time (``Employment.work_pattern``).
        supplementary_share: Share of the agreed annual hours the
            supplementary hours of a year stay within.
        provenance: Source of the clauses.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    overtime_hours: Decimal | None = Field(default=None, gt=0)
    consent_hours: Decimal | None = Field(default=None, gt=0)
    elastic_share: Decimal | None = Field(default=None, gt=0, le=1)
    elastic_hours: Decimal | None = Field(default=None, gt=0)
    supplementary_hours: Decimal | None = Field(default=None, gt=0)
    elastic_patterned_only: bool = False
    supplementary_share: Decimal | None = Field(default=None, gt=0, le=1)
    vertical_overtime: VerticalOvertimeLimit | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _consent_within_limit(self) -> Self:
        """Reject consent hours without a limit or above it.

        Returns:
            The limits unchanged.

        Raises:
            ValueError: When the consent hours exceed the limit or have none.
        """
        consent = self.consent_hours
        if consent is not None and (
            self.overtime_hours is None or consent > self.overtime_hours
        ):
            msg = "consent_hours must be within overtime_hours"
            raise ValueError(msg)
        return self
