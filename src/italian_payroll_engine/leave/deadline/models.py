"""When the permits of a year not taken by their deadline are paid."""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.leave.types import LeaveBucket  # noqa: TC001
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["PermitDeadline"]


class PermitDeadline(BaseModel):
    """When the permits not taken within their year are paid.

    Commercio Art. 158: "I permessi non fruiti entro l'anno di maturazione
    decadranno e verranno pagati con la retribuzione di fatto [...] oppure
    potranno essere fruiti entro e non oltre il 30 giugno dell'anno
    successivo".  The employer chooses (``EmployerProfile.permit_carryover``):
    the residual of a year is paid with the December pay, or with the pay of
    :attr:`carry_until_month` of the next year.

    Attributes:
        carry_until_month: Month of the next year by whose end the permits of
            a year may still be taken (Commercio 6, 30 June; Studi 7).
        buckets: Permit buckets the deadline covers.
        carry_fixed: Whether the CCNL itself carries the permits to the
            deadline, with no choice of the employer (Pulizia artigianato
            Art. 23: "potranno essere utilizzati entro il 30 settembre
            dell'anno successivo; qualora ciò non avvenga decadranno e
            saranno pagati"); ``EmployerProfile.permit_carryover`` is then
            not read.
        carry_by_agreement: Whether the permits are carried only when the
            parties agree on it (Portieri art. 84 c. 6: "decadranno e saranno
            pagati [...]. Con l'accordo delle parti, è ammesso il cumulo"):
            with no choice stated they are paid at the end of the year.
        permits_hourly: Whether the hours left at the deadline are paid at
            the hourly quota of the monthly pay whatever the basis of the
            termination (Federmeccanica: "liquidate con la retribuzione in
            atto", the hourly pay of Tit. IV art. 3 "ai fini dei vari
            istituti contrattuali").
        hourly_elements: Whether the hourly quota also includes caller-stated
            hourly remuneration elements at the deadline.
        extra_months: Whether the hour has its part of the extra months too, a
            thirteenth of a year of twelve months (Tessile-moda artigianato art.
            49: "con la retribuzione globale di fatto in atto al momento della
            loro scadenza", which by art. 33 holds the "gratifica natalizia").
        carry_years: Years after the year of the permits whose
            ``carry_until_month`` ends the carry (Federmeccanica Sez. IV Tit.
            III art. 5: "un ulteriore periodo di 24 mesi", 2); 0 pays them
            with the pay of that month of their own year (Logistica art. 9).
        year_end_pay: Price carried permits at the December salary of their
            competence year (ABI art. 61 c. 3), not at the settlement salary.
        apart: The deadline of other buckets, in another month (Pulizia
            artigianato art. 21: the 16 hours "in tutto o in parte
            inutilizzati saranno direttamente retribuiti" within their year,
            while the hours of art. 23 last to 30 September of the next).
        provenance: Source of the clause.

    Raises:
        ValueError: When :attr:`apart` shares a month or a bucket, or leaves
            the employer a choice; when :attr:`carry_fixed` and
            :attr:`carry_by_agreement` are both set.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    carry_until_month: int = Field(ge=1, le=12)
    carry_years: int = Field(default=1, ge=0, le=3)
    year_end_pay: bool = False
    permits_hourly: bool = False
    hourly_elements: bool = False
    extra_months: bool = False
    buckets: tuple[LeaveBucket, ...] = Field(min_length=1)
    carry_fixed: bool = False
    carry_by_agreement: bool = False
    apart: PermitDeadline | None = None
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _apart_is_of_others(self) -> Self:
        other = self.apart
        if other is not None and (
            other.carry_until_month == self.carry_until_month
            or set(other.buckets) & set(self.buckets)
            or not (self.carry_fixed and other.carry_fixed)
        ):
            msg = "a deadline apart is fixed, of another month and of other buckets"
            raise ValueError(msg)
        if self.carry_fixed and self.carry_by_agreement:
            msg = "a deadline the CCNL fixes leaves nothing to the parties"
            raise ValueError(msg)
        return self

    @property
    def every_bucket(self) -> frozenset[LeaveBucket]:
        """The buckets of this deadline and of the one apart."""
        others = () if self.apart is None else self.apart.buckets
        return frozenset((*self.buckets, *others))

    def of_month(self, month: int) -> PermitDeadline:
        """Return the deadline that falls in ``month``.

        Returns:
            :attr:`apart` in its own month, else this one.
        """
        other = self.apart
        return other if other and other.carry_until_month == month else self
