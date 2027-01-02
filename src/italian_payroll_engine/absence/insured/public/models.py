"""The clause by which a public administration pays a leave itself.

D.Lgs. 151/2001 art. 2 c. 2: "Le indennità di cui al presente testo unico
corrispondono, per le pubbliche amministrazioni, ai trattamenti economici
previsti, ai sensi della legislazione vigente, da disposizioni normative e
contrattuali."  No insurer stands behind the pay: the agreement says which
share of it each leave keeps.
"""

from __future__ import annotations

from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["AllowancesNotPaid", "EmployerPaidLeave", "PublicLeave"]


class PublicLeave(StrEnum):
    """A leave whose pay the agreement of a public administration sets."""

    MATERNITY = "maternity_leave"
    PATERNITY = "paternity_leave"
    PARENTAL = "parental_leave"
    CHILD_SICKNESS = "child_sickness"
    GENDER_VIOLENCE = "gender_violence_leave"
    DISABILITY_PERMITS = "disability_permits"
    MARRIAGE = "marriage_leave"
    MEDICAL = "medical_permit"


#: Leaves the agreement pays for a number of days only.
_CAPPED = frozenset({
    PublicLeave.PARENTAL,
    PublicLeave.CHILD_SICKNESS,
    PublicLeave.MARRIAGE,
})


class AllowancesNotPaid(BaseModel):
    """The allowances of the monthly pay a leave does not keep.

    Attributes:
        codes: Their codes in the agreement.
        provenance: The words that leave them out.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    codes: tuple[str, ...] = Field(min_length=1)
    provenance: RuleProvenance


class EmployerPaidLeave(BaseModel):
    """What the administration pays in a leave.

    Attributes:
        leave: The leave.
        share: Share of the pay the days deduct that the administration pays.
        max_days: Calendar days paid so: of the parental leave of a child, of
            both parents together; of the sickness of a child, a year.  The
            days after them have the share of the law, none for the sickness
            of a child; a marriage leave longer than them is refused.  Of the
            violence leave, the working days it lasts when the agreement gives
            more than the 90 of the law.  ``None`` for the other leaves, paid
            so throughout.
        child_age_years: Birthday of the child the sickness of a child stops
            being paid on; ``None`` for the other leaves.
        not_paid: Allowances out of the pay of ``share``; ``None`` when the
            leave keeps them all.  The days at the share of the law are of
            the whole pay.
        working_days: Whether ``max_days`` of the sickness of a child are
            working days (``AbsenceEvent.working_days``; Forze di polizia,
            D.P.R. 39/2018 art. 8 c. 3) and not calendar ones.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    leave: PublicLeave
    share: Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]
    max_days: int | None = Field(default=None, ge=1)
    child_age_years: int | None = Field(default=None, ge=1)
    not_paid: AllowancesNotPaid | None = None
    working_days: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _limits(self) -> Self:
        if self.leave is not PublicLeave.GENDER_VIOLENCE and (
            self.max_days is not None
        ) != (self.leave in _CAPPED):
            msg = f"max_days is for {sorted(_CAPPED)}; got {self.leave}"
            raise ValueError(msg)
        aged = self.leave is PublicLeave.CHILD_SICKNESS
        if (self.child_age_years is not None) != aged:
            msg = f"child_age_years is for the sickness of a child; got {self.leave}"
            raise ValueError(msg)
        return self
