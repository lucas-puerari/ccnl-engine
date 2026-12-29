"""The renewals of a CCNL that raised its minimo tabellare."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from italian_payroll_engine.provenance.source.models import SourceLocation

__all__ = ["RenewalAgreement", "RenewalAllowance"]


class RenewalAllowance(BaseModel):
    """An allowance that carries increments of a renewal beside the minimo.

    Attributes:
        code: Code of the allowance in ``Level.fixed_allowances``.
        created: Whether the renewal created it: the whole of it is an
            increment.  Otherwise it is measured on the minimo and rises
            with it.
        source: The clause that creates it or sets its measure, quoted.
        reading: Why the renewal regime covers it, with the words of the tax
            authority, and what the other reading would give.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    created: bool = False
    source: SourceLocation
    reading: str

    @model_validator(mode="after")
    def _check_quote(self) -> Self:
        if self.source.quote is None:
            msg = f"the renewal allowance {self.code!r} must quote its clause"
            raise ValueError(msg)
        return self


class RenewalAgreement(BaseModel):
    """A renewal agreement and the first table of the minimo it set.

    The tables of the minimo record their values, not the agreement that set
    them.  A renewal names the date it was signed and the first day of its
    first tranche: every table from that day on carries its increments, and
    the table in force the day before is the minimo before the renewal.

    Attributes:
        signed_on: Day the agreement was signed (the ipotesi di accordo,
            when the tranches run from it).
        tables_from: First day of the first tranche of the minimo it set.
        source: The agreement: document, page and the quote of the tranche.
        minimum_before: Full-time minimo before the renewal by level code,
            when it is not the table in force the day before the first
            tranche: the bundle has no such table, or the first tranche
            also pays the last tranche of an earlier renewal (Chimica 2025
            p. 46).  A renewal that lists it leaves the levels it omits
            unmeasured.
        minimum_before_by_subsector: The same minimo for the levels whose
            table differs in a sub-sector (``Level.base_salary_by_subsector``),
            by sub-sector code and level code; ``minimum_before`` holds in
            the other sub-sectors.
        minimum_before_source: Where the two are read, required with them.
        allowances: Allowances the renewal created or raised, none twice.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    signed_on: date
    tables_from: date
    source: SourceLocation
    minimum_before: dict[str, Decimal] = {}
    minimum_before_by_subsector: dict[str, dict[str, Decimal]] = {}
    minimum_before_source: SourceLocation | None = None
    allowances: tuple[RenewalAllowance, ...] = ()

    @property
    def states_minimum_before(self) -> bool:
        """Whether the renewal lists the minimo before it."""
        return bool(self.minimum_before or self.minimum_before_by_subsector)

    def stated_minimum_before(
        self, level_code: str, subsector: str | None
    ) -> Decimal | None:
        """Return the minimo before the renewal the renewal lists.

        Returns:
            The value of ``level_code`` in ``subsector``, else in the rest
            of the CCNL; ``None`` for a level neither table lists.
        """
        apart = self.minimum_before_by_subsector.get(subsector or "", {})
        return apart.get(level_code, self.minimum_before.get(level_code))

    @model_validator(mode="after")
    def _check_quote(self) -> Self:
        if self.source.quote is None:
            msg = "a renewal must quote its first tranche"
            raise ValueError(msg)
        if self.states_minimum_before != (self.minimum_before_source is not None):
            msg = "minimum_before and minimum_before_source go together"
            raise ValueError(msg)
        tables = (self.minimum_before, *self.minimum_before_by_subsector.values())
        if any(v <= 0 for table in tables for v in table.values()):
            msg = "a minimum_before value must be above zero"
            raise ValueError(msg)
        if len({a.code for a in self.allowances}) != len(self.allowances):
            msg = "a renewal names an allowance twice"
            raise ValueError(msg)
        return self
