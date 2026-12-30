"""Resolved INPS contribution rates, as the contribution engine reads them.

The raw tiered blocks they are resolved from live in
:mod:`~italian_payroll_engine.contribution.headcount.models`; the domestic-work table in
:mod:`~italian_payroll_engine.contribution.domestic.models`.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from italian_payroll_engine.agreement.facade import PublicPensionFund
from italian_payroll_engine.contribution.additional_ivs.models import AdditionalIvsRule
from italian_payroll_engine.contribution.building.models import BuildingReduction
from italian_payroll_engine.contribution.cigs.models import CigsIndotto
from italian_payroll_engine.contribution.cuaf.models import CuafExemption
from italian_payroll_engine.contribution.exemption.models import ReliefExclusion
from italian_payroll_engine.contribution.fis.models import FisReduction
from italian_payroll_engine.contribution.fpls.models import FplsRules
from italian_payroll_engine.contribution.insured_group.models import InsuredGroup
from italian_payroll_engine.contribution.minimum_base.models import MinimumBaseRule
from italian_payroll_engine.contribution.sick_pay_supplement.models import (
    SickPaySupplement,
)
from italian_payroll_engine.contribution.zone.models import ZoneReduction
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import (
    NonNegativeRate,
    PositiveCeiling,
    assert_ivs_le_total,
)


class EndOfServiceRates(BaseModel):
    """Contributions to the end-of-service fund of INPS Gestione Dipendenti Pubblici.

    ENPAS for the employees of the State (DPR 1032/1973 artt. 37-38: 80% of
    the "stipendio, paga o retribuzione annui", the tredicesima left out),
    INADEL for those of the enti locali and of the health service (L.
    152/1968 art. 11: 80% of the pay, the tredicesima included).  Under the
    TFS the worker pays ``tfs_employee_rate`` and the administration
    ``tfs_employer_rate``; under the TFR at INPS the administration pays
    ``tfr_employer_rate`` and the gross is reduced by ``tfs_employee_rate``
    (DPCM 20 dicembre 1999 art. 1 cc. 2-3).

    Attributes:
        base_share: Share of the pay that forms the contribution base.
        tfs_employee_rate: Rate of the worker under the TFS.
        tfs_employer_rate: Rate of the administration under the TFS.
        tfr_employer_rate: Rate of the administration under the TFR.
        thirteenth: Whether the tredicesima forms part of the base.
        provenance: Source of the rates.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    base_share: NonNegativeRate
    tfs_employee_rate: NonNegativeRate
    tfs_employer_rate: NonNegativeRate
    tfr_employer_rate: NonNegativeRate
    thirteenth: bool
    provenance: RuleProvenance | None = None


class PublicNaspiRate(BaseModel):
    """Employer-only ordinary NASpI for fixed terms of public administrations."""

    employer_rate: NonNegativeRate
    provenance: RuleProvenance


class PublicCreditRate(BaseModel):
    """Contribution of a public employee to the Gestione unitaria del credito.

    L. 662/1996 art. 1 cc. 242-243: "Il contributo obbligatorio per il
    credito [...] è pari allo 0,35 per cento della retribuzione contributiva
    e pensionabile", owed by the members of every fund of the Gestione
    Dipendenti Pubblici.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_rate: NonNegativeRate
    provenance: RuleProvenance | None = None


class PublicLifeInsuranceRates(BaseModel):
    """Rates of the Assicurazione Sociale Vita (ex ENPDEP) of a public employee.

    INPS circ. 104/2014 par. 3.1: "la base imponibile è costituita dalla
    retribuzione pensionabile [...] Il contributo è pari allo 0,12% della
    base imponibile e grava in misura pari allo 0,027% sul lavoratore ed
    allo 0,093% sul datore di lavoro".
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_rate: NonNegativeRate
    employer_rate: NonNegativeRate
    provenance: RuleProvenance | None = None


class PublicEnamRate(BaseModel):
    """Contribution of a teacher to the Gestione Assistenza Magistrale (ex ENAM).

    L. 93/1957 art. 3 c. 1 lett. a: the permanent teachers of the scuola
    dell'infanzia and primaria pay 1% of 80% of the stipendio; the INPS
    table lists "ENAM 1 -- 1".
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_rate: NonNegativeRate
    base_share: NonNegativeRate
    provenance: RuleProvenance | None = None


class PublicFundRates(BaseModel):
    """Pension contribution rates of a fund of INPS Gestione Dipendenti Pubblici.

    The whole rate is IVS: the Gestione pays pensions alone.
    ``end_of_service`` is the end-of-service fund of its members.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_rate: NonNegativeRate
    employer_rate: NonNegativeRate
    provenance: RuleProvenance | None = None
    end_of_service: EndOfServiceRates | None = None


class InpsRates(BaseModel):
    """Resolved (flat) INPS contribution rates for a sector and employer size.

    ``employer_rate_by_category`` overrides ``employer_rate`` for levels whose
    ``category`` matches (e.g. lower rates for *impiegati* in artigianato).

    ``employee_ivs_rate`` and ``employer_ivs_rate`` are the IVS portions of
    the respective total rates.  When ``ceiling`` is set and
    ``ivs_ceiling_applies`` is passed to the contribution engine, only these
    portions are capped at the massimale retributivo; the remainder is always
    applied to the full base.

    **Uniform-IVS invariant**: ``employer_ivs_rate`` applies to every worker
    category; a category rate's non-IVS residual is ``category_rate -
    employer_ivs_rate``, non-negative by ``InpsEmployerTier._check_ivs_rate``.
    A sector whose IVS rate varies by category needs ``ivs_rate_by_category``.

    ``employee_additional`` is the 1% IVS charged to the worker on the pay
    above the first pensionable band (art. 3-ter D.L. 384/1992), see
    :class:`~italian_payroll_engine.contribution.additional_ivs.models.AdditionalIvsRule`;
    it is applied on top of the ordinary rate and, being IVS, within the massimale
    when ``ivs_ceiling_applies`` is True.  ``None`` when the sector does not
    model it.

    ``minimum_base`` is the minimale the INPS base of a run is raised to,
    see
    :class:`~italian_payroll_engine.contribution.minimum_base.models.MinimumBaseRule`;
    ``None`` when the sector does not model it.

    ``ceiling_provenance`` backs the massimale, read from another source
    than the rates; ``fis_reduction`` is the cut of the FIS rate of the
    smallest employers (:mod:`~italian_payroll_engine.contribution.fis.models`), and
    ``cigs_indotto`` is the CIGS rate a craft firm of an indotto owes above
    fifteen employees, ``cigs_indotto_open`` flags rates resolved for one
    that may owe it without saying.
    ``fis_reduction_open`` (``cuaf_exemption_open``) flags rates of an employer
    the FIS cut (the CUAF exemption) may apply to that does not say whether it
    does (:mod:`~italian_payroll_engine.contribution.cuaf.models`).  ``base_whole_euro``
    rounds the INPS base of a run to the whole euro (INPS circ. 208/2001).
    ``employer_fixed_term_rate_by_category`` overrides the employer rate of
    a fixed-term worker of a category (the operai agricoli a tempo
    determinato owe no Fondo di garanzia TFR); ``zone_reduction`` is the cut
    of the agricultural zones, ``zone_reduction_open`` flags an unsaid zone;
    ``building_reduction`` the yearly cut of the building firms.
    ``sick_pay_supplements`` are the additional sickness contributions of
    the employers of an INPS sick-pay regime, by regime id;
    ``relief_excluded`` the part of the rate no exemption cuts.
    ``insured_groups`` are the groups of workers the sector table sets apart,
    by id, and ``insured_group`` the one these rates are already lowered for
    (:mod:`~italian_payroll_engine.contribution.insured_group.models`).
    ``wage_integration_employer_rate`` and ``wage_integration_employee_rate``
    are the CIGO, CIGS or FIS shares the rates hold for the headcount, the
    shares apprentices owe too (INPS circ. 76/2022 par. 1): a solidarity fund
    in place of the FIS replaces them.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_rate: NonNegativeRate
    employee_ivs_rate: NonNegativeRate
    employer_rate: NonNegativeRate
    employer_ivs_rate: NonNegativeRate
    ceiling: PositiveCeiling | None
    wage_integration_employer_rate: NonNegativeRate = Decimal(0)
    wage_integration_employee_rate: NonNegativeRate = Decimal(0)
    employer_rate_by_category: dict[WorkerCategory, NonNegativeRate] = {}
    employee_additional: AdditionalIvsRule | None = None
    minimum_base: MinimumBaseRule | None = None
    provenance: RuleProvenance | None = None
    public_funds: dict[PublicPensionFund, PublicFundRates] = {}
    end_of_service: EndOfServiceRates | None = None
    public_credit: PublicCreditRate | None = None
    public_naspi: PublicNaspiRate | None = None
    public_life_insurance: PublicLifeInsuranceRates | None = None
    public_enam: PublicEnamRate | None = None
    ceiling_provenance: RuleProvenance | None = None
    fis_reduction: FisReduction | None = None
    fis_reduction_open: bool = False
    cuaf_exemption: CuafExemption | None = None
    cuaf_exemption_open: bool = False
    relief_excluded: ReliefExclusion | None = None
    cigs_indotto: CigsIndotto | None = None
    cigs_indotto_open: bool = False
    base_whole_euro: bool = True
    employer_fixed_term_rate_by_category: dict[WorkerCategory, NonNegativeRate] = {}
    zone_reduction: ZoneReduction | None = None
    zone_reduction_open: bool = False
    building_reduction: BuildingReduction | None = None
    sick_pay_supplements: dict[str, SickPaySupplement] = {}
    fpls: FplsRules | None = None
    insured_groups: dict[str, InsuredGroup] = {}
    insured_group: InsuredGroup | None = None

    @property
    def ceiling_record(self) -> RuleProvenance | None:
        """The record of the massimale: its own, else that of the rates."""
        return self.ceiling_provenance or self.provenance

    def for_public_fund(
        self, fund: PublicPensionFund | None, *, public_law_employment: bool = False
    ) -> InpsRates:
        """Return the rates of a fund of the Gestione Dipendenti Pubblici.

        Returns:
            These rates with the pension rates of ``fund`` when the year
            gives them apart, else these rates (the tiers hold the CTPS).
        """
        base = (
            self.model_copy(update={"public_naspi": None})
            if public_law_employment
            else self
        )
        rates = None if fund is None else self.public_funds.get(fund)
        if rates is None:
            return base
        return base.model_copy(
            update={
                "employee_rate": rates.employee_rate,
                "employee_ivs_rate": rates.employee_rate,
                "employer_rate": rates.employer_rate,
                "employer_ivs_rate": rates.employer_rate,
                "provenance": rates.provenance,
                "end_of_service": rates.end_of_service,
            }
        )

    @model_validator(mode="after")
    def _check_rates(self) -> Self:
        """Enforce the IVS <= total invariants (``ValueError`` otherwise).

        Returns:
            The validated instance.
        """
        assert_ivs_le_total(
            "employee_ivs_rate",
            self.employee_ivs_rate,
            "employee_rate",
            self.employee_rate,
        )
        assert_ivs_le_total(
            "employer_ivs_rate",
            self.employer_ivs_rate,
            "employer_rate",
            self.employer_rate,
        )
        return self


class ApprenticeRates(BaseModel):
    """Resolved contribution rates for apprentices (L. 296/2006 art. 1 c. 773).

    Employer rates are already resolved for the employer's headcount: firms
    with at most ``small_firm_max_employees`` pay the reduced rates in the
    first two years, all others pay ``employer_rate_after`` throughout.

    ``employee_ivs_rate`` and ``employer_ivs_rate_*`` carry the IVS-only
    portions of the corresponding total rates.  For apprentice employees the
    full rate is IVS (NASpI is employer-only for apprentice contracts).  For
    employers the statutory IVS-only rate is 10 % for large firms and steps
    up from 1.5 % / 3 % for small firms; NASpI (1.31 %) and CIGS (0.30 %)
    are non-IVS and must not be capped.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_rate: NonNegativeRate
    employee_ivs_rate: NonNegativeRate
    employer_rate_months_0_11: NonNegativeRate
    employer_ivs_rate_months_0_11: NonNegativeRate
    employer_rate_months_12_23: NonNegativeRate
    employer_ivs_rate_months_12_23: NonNegativeRate
    employer_rate_after: NonNegativeRate
    employer_ivs_rate_after: NonNegativeRate
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check_ivs_rates(self) -> Self:
        pairs: list[tuple[str, Decimal, str, Decimal]] = [
            (
                "employee_ivs_rate",
                self.employee_ivs_rate,
                "employee_rate",
                self.employee_rate,
            ),
            (
                "employer_ivs_rate_months_0_11",
                self.employer_ivs_rate_months_0_11,
                "employer_rate_months_0_11",
                self.employer_rate_months_0_11,
            ),
            (
                "employer_ivs_rate_months_12_23",
                self.employer_ivs_rate_months_12_23,
                "employer_rate_months_12_23",
                self.employer_rate_months_12_23,
            ),
            (
                "employer_ivs_rate_after",
                self.employer_ivs_rate_after,
                "employer_rate_after",
                self.employer_rate_after,
            ),
        ]
        for ivs_name, ivs_val, total_name, total_val in pairs:
            assert_ivs_le_total(ivs_name, ivs_val, total_name, total_val)
        return self
