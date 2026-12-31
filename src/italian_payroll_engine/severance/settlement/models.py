"""Rules of the separate taxation of the TFR paid at the termination."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.ruleset.models import RulesetIdentity
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import Bracket

__all__ = [
    "TfrCessationDeduction",
    "TfrReferenceIncome",
    "TfrSeparateTaxation",
    "TfrServicePeriod",
    "TfrSettlementRules",
]


class TfrSeparateTaxation(BaseModel):
    """The TFR is taxed apart from the ordinary IRPEF (art. 17 c. 1 lett. a TUIR)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    provenance: RuleProvenance | None = None


class TfrReferenceIncome(BaseModel):
    """Reference income and average rate of the TFR (art. 19 c. 1 TUIR).

    Attributes:
        multiplier: The TFR net of the revaluations already taxed, over the
            years of service, times ``multiplier`` (12) is the income whose
            average IRPEF rate taxes the TFR.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    multiplier: Decimal = Field(gt=Decimal(0))
    provenance: RuleProvenance | None = None


class TfrSafeguardScale(BaseModel):
    """The dated historical IRPEF scale used when it gives a lower tax."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    as_of: date
    brackets: tuple[Bracket, ...] = Field(min_length=1)
    provenance: RuleProvenance


class TfrServicePeriod(BaseModel):
    """How the years of service are counted (art. 2120 c. 1 c.c.).

    Attributes:
        month_minimum_days: A fraction of month of at least this many days
            counts as a whole month of service.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    month_minimum_days: int = Field(ge=1, le=31)
    provenance: RuleProvenance | None = None


class TfrFixedTermDeduction(BaseModel):
    """The tax deduction of a short fixed term (art. 19 c. 1-ter TUIR).

    Attributes:
        per_year: Deduction from the tax for each year of a fixed term of
            at most ``max_months``, by the month for a shorter period and
            in proportion to the hours of a part time.
        max_months: Longest effective fixed term that takes it (two years).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    per_year: Decimal = Field(gt=Decimal(0))
    max_months: int = Field(ge=1)
    provenance: RuleProvenance | None = None


class TfrCessationDeduction(BaseModel):
    """The deduction of the tax on a TFR paid at a cessation (D.M. 20 March 2008).

    L. 244/2007 art. 2 c. 514, implemented by D.M. 20 March 2008 art. 1:
    the tax is reduced by ``full`` up to a reference income of ``lower``;
    ``floor`` plus ``span`` times the share of (``middle`` - income) over
    (``middle`` - ``lower``) up to ``middle``; ``floor`` times the share of
    (``upper`` - income) over (``upper`` - ``middle``) up to ``upper``;
    nothing above.  The shares are taken to four decimals (c. 2).

    Attributes:
        full: Deduction up to ``lower`` (70 EUR).
        floor: Deduction at ``middle`` (50 EUR).
        span: What the deduction adds from ``middle`` down to ``lower``.
        lower: Reference income of the full deduction.
        middle: Reference income of the floor.
        upper: Reference income above which nothing is due.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    full: Decimal = Field(gt=Decimal(0))
    floor: Decimal = Field(gt=Decimal(0))
    span: Decimal = Field(gt=Decimal(0))
    lower: Decimal = Field(gt=Decimal(0))
    middle: Decimal = Field(gt=Decimal(0))
    upper: Decimal = Field(gt=Decimal(0))
    provenance: RuleProvenance | None = None


class TfrSettlementRules(BaseModel):
    """Separate taxation of the TFR of the employments ending in one year.

    Attributes:
        year: Year of the termination: art. 19 c. 1 takes the brackets of
            the year the right to the TFR matured.
        separate_taxation: The TFR is taxed apart from the ordinary IRPEF.
        reference_income: Multiplier of the reference income.
        safeguard_scale: Historical scale to compare, if applicable.
        service_period: Counting of the months of service.
        fixed_term_deduction: Deduction of a fixed term of up to two years.
        cessation_deduction: Deduction of D.M. 20 March 2008, ``None`` in a
            year it is not in force.
        ruleset: Identity of the data file.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    year: int
    separate_taxation: TfrSeparateTaxation
    reference_income: TfrReferenceIncome
    service_period: TfrServicePeriod
    fixed_term_deduction: TfrFixedTermDeduction
    safeguard_scale: TfrSafeguardScale | None = None
    cessation_deduction: TfrCessationDeduction | None = None
    ruleset: RulesetIdentity | None = None
