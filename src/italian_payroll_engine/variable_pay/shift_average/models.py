"""The clause that puts the pay of the shifts in other institutes."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ShiftAverage"]

type _Rates = Mapping[str, Annotated[Decimal, Field(gt=0, lt=1)]]


class ShiftAverage(BaseModel):
    """The average premium of the shift cycle, by the role of the worker.

    Chimica art. 10: the shift premiums enter "la retribuzione agli effetti delle
    festività, delle ferie fruite, del trattamento di malattia e infortunio sulla
    base della maggiorazione media relativa al ciclo completo dei turni al quale il
    lavoratore partecipa", and the tredicesima.

    Attributes:
        rates: Average premium over the cycle by role (``Employment.roles``), of
            the holidays not worked, the ferie taken or left at the end, the
            sickness, the injury, the maternity and the notice indemnity: two
            day shifts at 4% and a night at 46% are 18%.  Empty when the clause is
            of the tredicesima alone.
        thirteenth_rates: The same in the tredicesima; empty when the premium is not
            in it.
        ferie_rates: The same in the ferie taken or left, in place of ``rates``, where
            the clause counts them "in ragione di tanti dodicesimi" of the year they
            mature in (Tessile-moda artigianato arts. 43 and 46): the part of
            ``PeriodFacts.ferie_shift_share``.  Empty for a clause that pays them as
            the other days not worked.  The premium is then a continuous one of the
            notice indemnity too (art. 2121 c.c.).
        monthly_allowances: Codes of the shift indemnities paid each month, whose
            part of the tredicesima and of the quattordicesima is a twelfth for
            each month on shifts (Chimica, Lubrificanti e GPL artt. 9/10: "in
            proporzione ai dodicesimi interi di permanenza ai turni").  One of the
            three parts is stated.
        excluded: Allowance codes the premium is not measured on.
        minimum_roles: Roles whose premium is a share of the minimo alone.
        subsectors: Sub-sectors of the clause; empty for every employer.
        excluded_subsectors: Sub-sectors whose own chapter replaces it.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rates: _Rates = Field(default_factory=dict)
    thirteenth_rates: _Rates = Field(default_factory=dict)
    ferie_rates: _Rates = Field(default_factory=dict)
    monthly_allowances: frozenset[str] = frozenset()
    excluded: frozenset[str] = frozenset()
    minimum_roles: frozenset[str] = frozenset()
    subsectors: tuple[str, ...] = ()
    excluded_subsectors: tuple[str, ...] = ()
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_part(self) -> Self:
        """Refuse a clause that states none of its parts.

        Returns:
            The clause.

        Raises:
            ValueError: When it has no rate and no monthly allowance.
        """
        if not (self.rates or self.thirteenth_rates or self.monthly_allowances):
            msg = "a shift average needs rates, thirteenth_rates or monthly_allowances"
            raise ValueError(msg)
        return self

    def holds(self, subsector: str | None) -> bool:
        """Return whether the clause is that of an employer of ``subsector``.

        Returns:
            ``True`` in a listed sub-sector, or outside the excluded ones when
            none is listed.
        """
        if self.subsectors:
            return subsector in self.subsectors
        return subsector not in self.excluded_subsectors
