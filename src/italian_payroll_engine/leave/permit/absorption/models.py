"""Permit hours a shorter full-time week absorbs."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["WeekAbsorption"]

_ZERO = Decimal(0)


class WeekAbsorption(BaseModel):
    """Permit hours a shorter full-time week absorbs.

    Terziario Art. 133: "b) 39 ore settimanali. Si realizza attraverso
    l'assorbimento di 36 ore di permesso retribuito".

    Attributes:
        weekly_hours: Full-time week of the employment.
        hours: Yearly hours of the bucket the week absorbs.
        subsectors: Sub-sectors of the employer (``EmployerProfile.subsector``)
            whose week absorbs these hours instead of those of the entries
            without one (Commercio Art. 134: the supermercati on a 38-hour
            average); empty for every employer.
        provenance: Source of the absorption.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    weekly_hours: Decimal = Field(gt=_ZERO)
    hours: Decimal = Field(ge=_ZERO)
    subsectors: tuple[str, ...] = ()
    provenance: RuleProvenance | None = None
