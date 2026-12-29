"""Ordinary contribution of the bilateral solidarity fund of a CCNL.

D.Lgs. 148/2015 art. 26 has the sectors outside the CIGO and CIGS set up a
solidarity fund at INPS by collective agreement; the decree of each fund
sets its ordinary contribution on the INPS taxable pay, split between the
employer and the worker.  The fund belongs to the CCNL, not to the INPS
sector: in credito the bancari ABI and the BCC have funds of their own.

A fund comes in one of two shapes.  A fund of a sector whose INPS rates
hold no wage-integration share (the credito) charges one rate on top of
them, to the workers its decree covers.  A fund of a sector that would
otherwise be in the FIS (the Fondo di solidarietà bilaterale per le
attività professionali), or of an industrial sector outside the CIGO and
CIGS (the Fondo del trasporto pubblico), charges a rate by headcount in
place of the wage-integration shares (CIGO, CIGS, FIS) of the sector rates,
to every worker the sector rates apply to.
A fund of D.Lgs. 148/2015 art. 27 (the FSBA of the artigianato) charges a
rate by headcount on top of sector rates that hold no such share.

A CCNL whose employers sit in more than one INPS sector, or whose fund
changes its rates, lists its funds in ``CCNLParameters.solidarity_funds``,
each with the sectors and dates it holds for (Telecomunicazioni: on top of
the CIGO, or in place of the FIS); the run takes the one of its employer.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import PercentageRate

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.sector.models import YearRules

__all__ = [
    "SolidarityFund",
    "SolidarityTier",
    "select_solidarity_fund",
    "with_solidarity_headcount",
    "with_solidarity_tiers",
]


class SolidarityTier(BaseModel):
    """Ordinary contribution of a fund for employers up to a headcount.

    Attributes:
        max_employees: Largest average headcount of the tier; ``None`` is
            the open tier.
        employer_rate: Share the employer pays.
        employee_rate: Share the worker pays, withheld from the pay.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    max_employees: int | None = Field(default=None, ge=1)
    employer_rate: PercentageRate
    employee_rate: PercentageRate


class SolidarityFund(BaseModel):
    """Ordinary contribution of a solidarity fund on the INPS base.

    Attributes:
        code: Short name of the fund.
        employer_rate: Share of a fund on top of the sector rates the
            employer pays, charged to the permanent workers.
        employee_rate: Share of that fund the worker pays.
        wage_integration_tiers: Rates by headcount of a fund in place of
            the wage-integration shares (FIS, CIGS) of the sector rates:
            the tier of the employer replaces those shares in the INPS rates
            of every worker, apprentices and fixed terms included.
        top_up_tiers: Rates by headcount of a fund on top of the sector
            rates (FSBA): the tier of the employer is charged as the flat
            rates are.
        covers_fixed_term: Whether a fund on top of the sector rates also
            charges the fixed-term workers (FSBA: every employee).
        requires_employer_coverage: Whether the employer must confirm its
            eligibility for this fund independently of its choice of CCNL.
        covers_executives: Whether the ordinary contribution includes executives.
        permanent_monthly: Fixed employer amount a month for each permanent
            worker, apprentices included, out of the probation, on the
            monthly runs (Fondo servizi ambientali, D.I. 103594/2019 art. 9
            c. 4: "un ulteriore contributo in cifra fissa di euro 10 mensili
            per dodici mensilità per ciascun dipendente a tempo
            indeterminato non in prova"); ``None`` for none.
        additional_rate: Employer-only rate on lost wages under a qualifying
            fund suspension, supplied as a bilateral-fund event (ABI art. 6).
        additional_provenance: Signed source of that separate rate.
        wage_integration_permanent_only: Whether a fund in place of the FIS
            charges only the permanent workers and apprentices, not the
            fixed terms nor the executives, who then lose the FIS and CIGS
            shares and pay nothing (Telecomunicazioni, D.I. 4 agosto 2023
            art. 7); false for every worker the sector rates apply to.
        sectors: INPS sectors of the employers the fund holds for, when the
            CCNL lists several funds; ``None`` for every sector.
        valid_from: First day the rates hold, ``None`` for always.
        valid_until: Day the rates stop holding, ``None`` for never.
        provenance: Source of the rates and of the workers they cover.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    employer_rate: PercentageRate | None = None
    employee_rate: PercentageRate | None = None
    wage_integration_tiers: tuple[SolidarityTier, ...] = ()
    top_up_tiers: tuple[SolidarityTier, ...] = ()
    covers_fixed_term: bool = False
    requires_employer_coverage: bool = False
    covers_executives: bool = True
    permanent_monthly: Decimal | None = Field(default=None, gt=0)
    additional_rate: PercentageRate | None = None
    additional_provenance: RuleProvenance | None = None
    wage_integration_permanent_only: bool = False
    sectors: frozenset[TaxSector] | None = None
    valid_from: date | None = None
    valid_until: date | None = None
    provenance: RuleProvenance

    def holds(self, sector: TaxSector, day: date) -> bool:
        """Whether the fund holds for an employer of ``sector`` on ``day``.

        Returns:
            True in one of its sectors (any, without) and within its dates.
        """
        return (
            (self.sectors is None or sector in self.sectors)
            and (self.valid_from is None or day >= self.valid_from)
            and (self.valid_until is None or day < self.valid_until)
        )

    @model_validator(mode="after")
    def _check_shape(self) -> Self:
        flat = self.employer_rate is not None and self.employee_rate is not None
        partial = (self.employer_rate is None) != (self.employee_rate is None)
        shapes = flat + bool(self.wage_integration_tiers) + bool(self.top_up_tiers)
        if partial or shapes != 1:
            msg = (
                "a solidarity fund has either an employer and an employee rate, "
                "wage_integration_tiers or top_up_tiers"
            )
            raise ValueError(msg)
        tiers = self.wage_integration_tiers or self.top_up_tiers
        if tiers and sum(t.max_employees is None for t in tiers) != 1:
            msg = "the tiers of a solidarity fund need exactly one open tier"
            raise ValueError(msg)
        return self

    def tier(self, headcount: int) -> SolidarityTier:
        """Return the tier of an employer of ``headcount`` employees.

        Returns:
            The narrowest tier whose ``max_employees`` covers the headcount,
            else the open tier.
        """
        tiers = self.wage_integration_tiers or self.top_up_tiers
        bounded = sorted(
            (t for t in tiers if t.max_employees is not None),
            key=lambda t: t.max_employees or 0,
        )
        for tier in bounded:
            if tier.max_employees is not None and headcount <= tier.max_employees:
                return tier
        return next(t for t in tiers if t.max_employees is None)

    def for_headcount(self, headcount: int) -> Self:
        """Return a fund on top of the sector rates as the flat rates it charges.

        Returns:
            The fund itself unless it has ``top_up_tiers``; else a copy with
            the employer and employee rates of the employer's tier.
        """
        if not self.top_up_tiers:
            return self
        tier = self.tier(headcount)
        return self.model_copy(
            update={
                "employer_rate": tier.employer_rate,
                "employee_rate": tier.employee_rate,
                "top_up_tiers": (),
            }
        )


def select_solidarity_fund(ccnl: CCNL, day: date) -> CCNL:
    """Return ``ccnl`` with the fund of its INPS sector on ``day``.

    Returns:
        ``ccnl`` unchanged without ``solidarity_funds``; else a copy whose
        ``solidarity_fund`` is the listed fund that holds, ``None`` when
        none does.
    """
    funds = ccnl.parameters.solidarity_funds
    if not funds:
        return ccnl
    sector = ccnl.meta.tax_sector
    fund = next((f for f in funds if f.holds(sector, day)), None)
    params = ccnl.parameters.model_copy(update={"solidarity_fund": fund})
    return ccnl.model_copy(update={"parameters": params})


def with_solidarity_tiers(
    rules: YearRules,
    fund: SolidarityFund | None,
    headcount: int,
    *,
    covered: bool = True,
) -> YearRules:
    """Return ``rules`` with the fund's tier in place of the wage-integration shares.

    The shares of the sector rates and the tier of the fund are both
    unreduced: the cut of art. 29 c. 8-bis D.Lgs. 148/2015 that
    ``EmployerProfile.fis_reduction`` applies to the rates is the cut the
    fund grants too (INPS circ. 5/2025 p. 3: 0.50% down to 0.30% for the
    Fondo delle attività professionali), so it stays right after the swap.

    A worker the fund does not cover (``covered`` false: a fixed term or an
    executive its decree leaves out) loses the FIS and CIGS shares and pays
    no tier: the employer left the FIS for the fund.

    Returns:
        ``rules`` unchanged without a tiered fund or INPS rates; else the
        employee, employer and apprentice rates moved by the tier less the
        wage-integration shares of the headcount.
    """
    if fund is None or not fund.wage_integration_tiers or rules.inps is None:
        return rules
    tier = fund.tier(headcount)
    if not covered:
        tier = tier.model_copy(update={"employer_rate": 0, "employee_rate": 0})
    inps = rules.inps
    employer = tier.employer_rate - inps.wage_integration_employer_rate
    employee = tier.employee_rate - inps.wage_integration_employee_rate
    swapped = inps.model_copy(
        update={
            "employee_rate": inps.employee_rate + employee,
            "employer_rate": inps.employer_rate + employer,
            "employer_rate_by_category": {
                category: rate + employer
                for category, rate in inps.employer_rate_by_category.items()
            },
            "wage_integration_employer_rate": tier.employer_rate,
            "wage_integration_employee_rate": tier.employee_rate,
            "relief_excluded": None
            if inps.relief_excluded is None
            else inps.relief_excluded.with_fund(tier.employer_rate),
        }
    )
    apprentice = rules.apprentice
    if apprentice is not None:
        apprentice = apprentice.model_copy(
            update={
                "employee_rate": apprentice.employee_rate + employee,
                "employer_rate_months_0_11": apprentice.employer_rate_months_0_11
                + employer,
                "employer_rate_months_12_23": apprentice.employer_rate_months_12_23
                + employer,
                "employer_rate_after": apprentice.employer_rate_after + employer,
            }
        )
    return rules.model_copy(update={"inps": swapped, "apprentice": apprentice})


def with_solidarity_headcount(ccnl: CCNL, headcount: int) -> CCNL:
    """Return ``ccnl`` with a fund on top of the sector rates at its tier.

    Returns:
        ``ccnl`` unchanged unless its fund has ``top_up_tiers``; else a copy
        whose fund charges the flat rates of the employer's tier.
    """
    fund = ccnl.parameters.solidarity_fund
    if fund is None or not fund.top_up_tiers:
        return ccnl
    params = ccnl.parameters.model_copy(
        update={"solidarity_fund": fund.for_headcount(headcount)}
    )
    return ccnl.model_copy(update={"parameters": params})
