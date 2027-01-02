"""When the CCNL pays an extra month, and the twelve months it accrues over."""

from __future__ import annotations

from datetime import date
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

__all__ = ["AccrualYear", "ExtraMonthPay", "PaymentDay"]


class AccrualYear(BaseModel):
    """The twelve months the CCNL accrues an extra month over.

    Attributes:
        first_month: Month they start with, 1-12: 7 for "riferita al periodo
            dal 1° luglio al 30 giugno" (Logistica art. 19).
        pay_month: Month whose pay the extra month is, when it is paid from
            then on and the clause names no other: the pay in force on the day
            of the payment.  ``None`` for that of the last of the twelve.
        advance_payment_month: Competence month of a payment before accrual ends.
        late_hire_cutoff: Last eligible hire date (month, day) for the advance;
            later hires are paid when the window closes. Defaults to the last
            day of the advance competence month.
        advance_requires_month_end: Settle earlier departures in the final
            pay rather than the ordinary extra run, even if it is paid early.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    first_month: int = Field(ge=1, le=12)
    pay_month: int | None = Field(default=None, ge=1, le=12)
    advance_payment_month: int | None = Field(default=None, ge=1, le=12)
    late_hire_cutoff: tuple[int, int] | None = None
    advance_requires_month_end: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_advance(self) -> Self:
        advance = self.advance_payment_month
        if advance is not None and (self.first_month != 1 or advance == 12):
            msg = "advance requires a calendar-year window and payment before December"
            raise ValueError(msg)
        if self.late_hire_cutoff is not None:
            date(2001, *self.late_hire_cutoff)
        return self

    @property
    def last_month(self) -> int:
        """Month they end with, that of the run of the extra month."""
        return (self.first_month - 2) % 12 + 1


class ExtraMonthPay(BaseModel):
    """The month whose pay an extra month is, whenever it is paid.

    Distribuzione cooperativa art. 190 c. 1: the tredicesima "nella misura dovuta
    al lavoratore nel mese di novembre": an increase, a step or a level from 1
    December is not in it.  A clause that names the last day of a month ("in
    godimento al 30 giugno") names the pay of that month.

    Attributes:
        kind: The extra month.
        month: The month whose pay it is, 1-12; of the year before when it
            follows the month of the run.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: Literal["thirteenth", "fourteenth"]
    month: int = Field(ge=1, le=12)
    provenance: RuleProvenance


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
