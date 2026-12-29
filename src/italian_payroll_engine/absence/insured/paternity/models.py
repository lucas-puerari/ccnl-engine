"""Paternity days a CCNL adds to the compulsory leave, paid by the employer.

Tessile PMI Uniontessile, renewal of 2025, art. 58: the ten working days of
the compulsory paternity leave (art. 27-bis D.Lgs. 151/2001) are "incrementat[i],
a far data dal 1° marzo 2025 di una giornata retribuita a carico azienda".
INPS pays the statutory days (ten, twenty for a multiple birth); the days
after them are the employer's.
"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["PaternityRules", "statutory_days"]


class PaternityRules(BaseModel):
    """The employer-paid days a CCNL adds to the compulsory paternity leave.

    Attributes:
        employer_days: Working days the employer pays after the statutory
            ones.
        effective_from: First day of leave the added days apply to.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employer_days: int = Field(ge=1)
    effective_from: date
    provenance: RuleProvenance


def statutory_days(multiple_birth: bool) -> int:
    """Return the working days of leave INPS pays (art. 27-bis c. 1).

    Returns:
        Twenty for a multiple birth, ten otherwise.
    """
    return 20 if multiple_birth else 10
