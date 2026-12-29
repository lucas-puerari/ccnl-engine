"""When the CCNL pays an extra month, and the twelve months it accrues over."""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

__all__ = ["AccrualYear", "PaymentDay"]


class AccrualYear(BaseModel):
    """The twelve months the CCNL accrues an extra month over.

    Attributes:
        first_month: Month they start with, 1-12: 7 for "riferita al periodo
            dal 1° luglio al 30 giugno" (Logistica art. 19).
        pay_month: Month whose pay the extra month is, when it is paid from
            then on and the clause names no other: the pay in force on the day
            of the payment.  ``None`` for that of the last of the twelve.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    first_month: int = Field(ge=1, le=12)
    pay_month: int | None = Field(default=None, ge=1, le=12)
    provenance: RuleProvenance

    @property
    def last_month(self) -> int:
        """Month they end with, that of the run of the extra month."""
        return (self.first_month - 2) % 12 + 1


class PaymentDay(BaseModel):
    """Calendar day on which the CCNL pays an extra month.

    Attributes:
        month: Month of the payment, 1-12.
        day: Day of the month, 1-28 so that every month has it; ``None``
            pays the extra month with the ordinary pay of ``month``, on its
            day (FIPE art. 184 c. 2: "con la retribuzione del mese di
            luglio"), the competence and its base staying in the month of
            the extra month.
        provenance: Source of the clause; ``missing`` is not allowed, a
            day without a source is left out of the data instead.

    Raises:
        ValueError: When the provenance is ``missing``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    month: int = Field(ge=1, le=12)
    day: int | None = Field(default=None, ge=1, le=28)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_source(self) -> Self:
        if self.provenance.status is ProvenanceStatus.MISSING:
            msg = "a stored payment day needs a source; omit it when missing"
            raise ValueError(msg)
        return self
