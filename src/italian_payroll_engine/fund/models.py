"""Contributions a CCNL sets to its funds: rates of an enrolment, fixed amounts."""

from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.fund.contractual.deferral.models import ContributionDeferral
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class FundContributionBase(StrEnum):
    """Pay the rates of a contractual fund are computed on.

    Attributes:
        INPS_BASE: The INPS contribution base of the run (gross minus the
            allowances excluded from contributions).
        TFR_BASE: The pay counted for the TFR of the run (*retribuzione
            utile ai fini del TFR*, art. 2120 c.c.): the gross minus the
            allowances excluded from the TFR, with the TFR-relevant events.
        CONTRACTUAL_MINIMUM: The contractual minimum of the level the run
            pays (*minimi contrattuali*, e.g. of Cometa): the base salary of
            the pay chain, prorated and scaled as the run pays it.
        FIXED_BY_LEVEL: A fixed monthly base printed for each contractual level,
            independent of the current wage and supplied by the fund rules.
        CONVENTIONAL: A fixed monthly base the fund applies to the worker,
            stated by ``PensionFundEnrolment.conventional_base``
            (Previambiente: the base pay of the level at 1 January 1997,
            its contingenza and one scatto).
    """

    INPS_BASE = "inps_base"
    TFR_BASE = "tfr_base"
    CONTRACTUAL_MINIMUM = "contractual_minimum"
    CONVENTIONAL = "conventional"
    FIXED_BY_LEVEL = "fixed_by_level"


class EmployerRateTier(BaseModel):
    """Employer rate due once the worker contributes at least a rate.

    Attributes:
        employee_from: Least employee rate of the tier.
        rate: Employer rate of the tier.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_from: Decimal = Field(ge=0, le=1)
    rate: TimeSeries


class SeniorityConversion(BaseModel):
    """Seniority increments a worker converts into fund contributions.

    Previambiente art. 65 lett. A) bis: a new hire who opts for it is paid
    no seniority increment; the employer pays the fund, on 12 monthly
    payments, an amount per increment matured "maggiorato del 10% e
    riproporzionato su 12 mensilità", up to ``maximum_count`` of them.

    Attributes:
        by_level: Amount a month per increment matured, for each level.
        maximum_count: Increments the conversion counts at most.
        cadence_months: Months of service of one amount, when the clause sets
            its own (Elettrici art. 46: one a year, up to ten); each
            increment kept in the pay takes the amounts of its own months.
            ``None``: that of the increments.
        hired_from: First day of the hirings the conversion is the rule for,
            unless the worker opts for the increments (Elettrici art. 39 c.
            5-6: 1 January 2020).  It is then due to a member who confers
            the TFR alone too (art. 46 c. 3: every member).  ``None``: the
            conversion is only an option.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    by_level: dict[str, TimeSeries]
    maximum_count: int = Field(ge=1)
    cadence_months: int | None = Field(default=None, ge=1)
    hired_from: date | None = None
    provenance: RuleProvenance


class EnrolmentFeeTiming(StrEnum):
    """Month whose pay carries the enrolment fee, the first contribution's.

    Attributes:
        JOINING_MONTH: The month the worker joins the fund (Fon.Te.).
        NEXT_MONTH: The month after it, when the contributions start
            (Fonchim, manuale operativo aziende 2026, pp. 6-7).
        QUARTERLY_WINDOW: The month after it for a worker who joins in the
            month of the hiring; for one already in service the first of
            January, April, July and October at least two months later
            (Cometa, vademecum aziende, p. 12: December to February pay it
            in April).
    """

    JOINING_MONTH = "joining_month"
    NEXT_MONTH = "next_month"
    QUARTERLY_WINDOW = "quarterly_window"


class PensionEnrolmentFee(BaseModel):
    """Fee the fund charges once when the worker joins it.

    Fon.Te. (istruzioni operative alle aziende, 28 November 2025, p. 11):
    "Le spese di adesione da pagare una tantum, al momento dell'iscrizione
    per ciascun iscritto esplicito o tacito [...] 15,50 EUR, di cui 11,88 a
    carico del datore di lavoro ed 3,62 a carico del lavoratore".  The
    employer share is a contribution to the fund as the rates are (10%
    solidarity, the deduction cap of the worker), the worker share is
    withheld and deducted as the worker's contributions are.

    Attributes:
        employer: Employer share, by the day of enrolment.
        employee: Worker share, by the day of enrolment.
        provenance: Source of the fee.
        timing: Month whose pay carries it.
        contributors_only: Whether a worker who confers the TFR alone owes
            none (Arco, scheda 'I costi').
        paper_only: Charge only for confirmed paper enrolment, using the
            tariff effective on the date of enrolment.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employer: TimeSeries
    employee: TimeSeries
    provenance: RuleProvenance
    timing: EnrolmentFeeTiming = EnrolmentFeeTiming.JOINING_MONTH
    contributors_only: bool = False
    paper_only: bool = False


class EmployerFund(BaseModel):
    """An employer-side contribution to a contractual fund (a pension fund).

    ``rate`` is a fraction of the pay ``contribution_base`` names, as the
    engine computes it: the INPS contribution base (the default) or the TFR
    base.  A fund whose official rate is expressed on another base (e.g.
    the *imponibile Cassa Edile* or the minimum wage alone) is not stored
    with a rate.  ``employee_min_rate`` is the minimum employee contribution
    the CCNL sets on the same base, when the bundle records one.
    ``apprentice_rate`` is the employer rate for apprentices when the fund
    sets one apart (``None`` = ``rate``).
    ``applies_to_categories`` restricts the fund to levels of the given
    categories (``None`` = all).  ``employee_base_above_minimum`` is the
    base of an employee rate the worker chose above the minimum, when the
    fund sets one apart (Cometa: the TFR base).  ``young_member_rate`` is
    the employer rate of a member the CCNL favours for the age at enrolment
    (Cometa: enrolled before turning 35), stated by
    ``PensionFundEnrolment.young_member``; ``pre_1996_rate`` that of a worker
    first insured before 1 January 1996 (Fondenergia: 2.725% instead of
    2.775%), read from ``Employment.contribution_history``;
    ``support_contract_rate`` that
    of a sostegno all'occupazione contract (DMO art. 70 c. 8: 1.05%), stated
    by ``PensionFundEnrolment.support_contract``.  ``employer_rate_tiers`` raise
    the employer rate when the worker chooses a higher rate (Fondapi on the
    chemical PMI: 2.00% from an employee 1.60%); the highest tier reached
    replaces ``rate``.  ``erc_holder_rate`` is the employer rate of a worker
    who holds the Elemento di Raccordo Contrattuale of the CCNL grafici
    editoriali (Byblos: 1.4% instead of 1.9%), stated by
    ``Employment.erc_amount``.  ``extra_months`` is false when the contributions are
    due on the twelve monthly payments alone (Byblos on the CCNL Esercizi
    cinematografici, art. 43: "per 12 mensilità annue").
    ``enrolled_monthly`` is a fixed employer amount a month for a worker
    enrolled voluntarily, on the monthly payments the rates are due on
    (Previambiente: 22 EUR, 30.50 EUR from January 2027).
    ``enrolled_proportional`` takes it, and the converted increments, in the
    proportion of the part-time hours and of the ratei of an extra month
    (Elettrici art. 15 c. 4).  ``paid_month_only``
    is true when the rates and that amount are due only on the pay of the
    month: none for a month without pay, and on a month paid in part (an
    unpaid absence, sickness, a partial month) in the share of the pay the
    month pays (Previambiente art. 65 c. 8: "commisurato alla retribuzione
    corrisposta").
    ``seniority_conversion`` is the conversion of the seniority increments
    a worker may opt for (``PensionFundEnrolment.seniority_to_fund``).
    ``minimum_allowances`` names the allowances a ``CONTRACTUAL_MINIMUM``
    base counts with the minimum (Fondapi: the indennità di funzione quadri);
    ``minimum_seniority`` adds the seniority increments of the run (Pelli
    art. 105: the ERN, which the increments are part of);
    ``minimum_individual`` the individual elements of the worker
    (superminimi, assegni ad personam: Logistica art. 50);
    ``minimum_events`` follows the pay of the run: the absences take their
    share of it off, arrears and settled ratei add to it (Espero).
    ``minimum_leaves_out`` holds, by level, the part of the base salary that is not
    the minimum its base is of (Panificazione artigianato art. 66: the
    "retribuzione tabellare", without the indennità speciale of art. 33); the
    fund is then on the contractual minimum and has no ``universal_rate``.
    ``fixed_base_by_level`` holds dated fixed monthly bases for funds whose
    contribution base is ``FIXED_BY_LEVEL``; each level has its own source.
    ``universal_rate`` is a rate the employer owes for every worker, enrolled
    or not, beside ``rate`` (Autoscuole art. 35: 1%).
    ``enrolment_fee`` is the fee the fund charges once at the enrolment
    (``PensionFundEnrolment.enrolled_on``); ``minimum_service_months`` the
    service with the employer before contributions and fee are due.
    ``cash_suspension`` records a right to stop voluntary cash shares while
    keeping membership; it does not stop compulsory shares or move TFR.
    ``paid_absence_carry`` records when the previous regular shares apply
    instead of recomputing contributions on the current month's pay.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    rate: TimeSeries
    employee_min_rate: TimeSeries | None = None
    apprentice_rate: TimeSeries | None = None
    contribution_base: FundContributionBase = FundContributionBase.INPS_BASE
    applies_to_categories: tuple[WorkerCategory, ...] | None = None
    provenance: RuleProvenance | None = None
    employee_base_above_minimum: FundContributionBase | None = None
    young_member_rate: TimeSeries | None = None
    pre_1996_rate: TimeSeries | None = None
    support_contract_rate: TimeSeries | None = None
    employer_rate_tiers: tuple[EmployerRateTier, ...] = ()
    extra_months: bool = True
    erc_holder_rate: TimeSeries | None = None
    enrolled_monthly: TimeSeries | None = None
    enrolled_proportional: bool = False
    paid_month_only: bool = False
    seniority_conversion: SeniorityConversion | None = None
    minimum_allowances: tuple[str, ...] = ()
    minimum_seniority: bool = False
    minimum_individual: bool = False
    minimum_leaves_out: dict[str, TimeSeries] = Field(default_factory=dict)
    minimum_events: bool = False
    fixed_base_by_level: dict[str, TimeSeries] = Field(default_factory=dict)
    enrolment_fee: PensionEnrolmentFee | None = None
    minimum_service_months: int | None = Field(default=None, ge=1)
    universal_rate: TimeSeries | None = None
    cash_suspension: RuleProvenance | None = None
    paid_absence_carry: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check_left_out(self) -> Self:
        on_minimum = self.contribution_base is FundContributionBase.CONTRACTUAL_MINIMUM
        if self.minimum_leaves_out and (not on_minimum or self.universal_rate):
            msg = f"fund {self.code}: minimum_leaves_out is for a voluntary minimum"
            raise ValueError(msg)
        return self

    def rate_series(self) -> tuple[tuple[str, TimeSeries | None], ...]:
        """Return the series of the fund a run may read, by key.

        Returns:
            The employer and employee rates, the rates of a young member,
            of a worker insured before 1996 and of an ERC holder, and the
            fixed amount of an enrolled one.
        """
        return (
            ("rate", self.rate),
            ("employee_min_rate", self.employee_min_rate),
            ("young_member_rate", self.young_member_rate),
            ("pre_1996_rate", self.pre_1996_rate),
            ("support_contract_rate", self.support_contract_rate),
            ("erc_holder_rate", self.erc_holder_rate),
            ("enrolled_monthly", self.enrolled_monthly),
        )


class ContractualFundContribution(BaseModel):
    """Monthly employer contribution owed to a fund whatever the enrolment.

    Some CCNLs charge the employer a fixed amount a month per worker, which
    enrols the worker in the fund by contract (e.g. the 5 EUR "riparametrati
    sul base 100" the CCNL Materiali da costruzione owes Fondapi from 1
    January 2022).  It is an employer contribution to a pension fund: outside
    the INPS base with the 10% solidarity contribution and within the
    deduction cap of the worker's contributions.

    Attributes:
        code: Code of the fund it is paid to.
        description: Name of the fund.
        monthly_by_level: Amount a month for each level code, in EUR; a
            level without one is not covered by this model.
        provenance: Source of the clause.
        categories: Worker categories the amounts are for, ``None`` for
            all; another category (e.g. the operai the Prevedi pays per hour
            worked) is not covered by this model.
        apprentice_monthly: Amount a month of an apprentice, when the CCNL
            sets one apart.
        minimum_days_in_month: Calendar days worked in the month below
            which nothing is owed, sickness and days without pay left out
            (15 for Prevedi); ``None`` when the clause sets none.
        extra_months: Whether an extra-month run owes the amount in
            proportion to its ratei.
        part_time_proportional: Whether a part-time worker owes the amount
            in proportion to the weekly hours; ``None`` when the clause
            gives no rule (the full amount, with an open limitation).
        whole_in_partial_month: Whether a partly employed month owes the
            full amount, a rule rather than an open limitation (Materiali da
            costruzione art. 39, by maintainer decision).
        permanent_only: Whether a worker not enrolled voluntarily owes it
            only on a permanent contract or an apprenticeship (Previambiente
            art. 65 c. 11).
        not_enrolled_monthly: Amount a month added for a worker not enrolled
            voluntarily (Previambiente: the 10 EUR of c. 11, beside the 5
            EUR insurance of c. 13 every member owes).
        deferral: Start of the contribution of a new hire past the first
            months; ``None`` when it is owed from the first one.
        hourly_by_level: Amount per ordinary hour worked for each level, for
            the ``hourly_categories`` (Prevedi: the operai), rounded to the
            euro a month; ``apprentice_hourly`` the one of an apprentice.

    Raises:
        ValueError: When an amount is negative.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    monthly_by_level: dict[str, TimeSeries]
    provenance: RuleProvenance
    categories: tuple[WorkerCategory, ...] | None = None
    apprentice_monthly: TimeSeries | None = None
    minimum_days_in_month: int | None = Field(default=None, ge=1, le=31)
    extra_months: bool = False
    part_time_proportional: bool | None = None
    whole_in_partial_month: bool = False
    deferral: ContributionDeferral | None = None
    hourly_by_level: dict[str, TimeSeries] | None = None
    hourly_categories: tuple[WorkerCategory, ...] | None = None
    apprentice_hourly: TimeSeries | None = None
    permanent_only: bool = False
    not_enrolled_monthly: TimeSeries | None = None

    @model_validator(mode="after")
    def _check_non_negative(self) -> Self:
        for level, series in self.monthly_by_level.items():
            for period in series.periods:
                if period.value is not None and period.value < 0:
                    msg = (
                        f"monthly_by_level[{level}] must be >= 0; period "
                        f"starting {period.valid_from} has {period.value}"
                    )
                    raise ValueError(msg)
        return self
