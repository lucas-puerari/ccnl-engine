"""Compensation, allowance, and level models for CCNL contracts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.apprenticeship.unsourced.models import UnsourcedDestination
from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison as AccrualComparison,  # noqa: PLC0414
)
from italian_payroll_engine.compensation.accrual_rule.models import (
    ExtraMonthAccrualRule,
)
from italian_payroll_engine.compensation.allowance.models import Allowance as Allowance  # noqa: PLC0414
from italian_payroll_engine.compensation.attendance.models import AttendanceAward
from italian_payroll_engine.compensation.cohort.models import ClassTable, CohortSalary
from italian_payroll_engine.compensation.entry.models import (
    LevelPassage,
    RoleTransition,
    TransitionHireBand,
)
from italian_payroll_engine.compensation.entry.profile.rules import ProfileGrade
from italian_payroll_engine.compensation.equalisation.models import EqualisationElement
from italian_payroll_engine.compensation.fixed_term.models import FixedTermPay
from italian_payroll_engine.compensation.fourteenth.models import FourteenthHours
from italian_payroll_engine.compensation.hardship.models import HardshipAllowances
from italian_payroll_engine.compensation.holiday_bonus.models import HolidayBonus
from italian_payroll_engine.compensation.home_work.models import HomeWorkRules
from italian_payroll_engine.compensation.hourly.models import HourlyPay
from italian_payroll_engine.compensation.individual.award.models import IndividualAward
from italian_payroll_engine.compensation.individual.promotion.models import (
    PromotionAbsorption,
)
from italian_payroll_engine.compensation.individual.step.models import (
    RelativeAbsorption,
)
from italian_payroll_engine.compensation.intermittent.models import IntermittentPay
from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
from italian_payroll_engine.compensation.meal.models import MealContribution
from italian_payroll_engine.compensation.payment_day.models import (
    AccrualYear,
    ExtraMonthPay,
    PaymentDay,
)
from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance
from italian_payroll_engine.compensation.provincial_pay.models import ProvincialPay
from italian_payroll_engine.compensation.renewal_minimum.models import RenewalAgreement
from italian_payroll_engine.compensation.season_end.models import SeasonEndBonus
from italian_payroll_engine.compensation.seasonal.models import SeasonalSupplement
from italian_payroll_engine.compensation.service_percentage.models import (
    ServicePercentage,
)
from italian_payroll_engine.compensation.task.models import TaskAllowances
from italian_payroll_engine.compensation.una_tantum.models import UnaTantum
from italian_payroll_engine.compensation.welfare.models import WelfareCredit
from italian_payroll_engine.contribution.fpls.models import FplsDiscontinuousWorkers
from italian_payroll_engine.contribution.occupational_fund.models import (
    OccupationalFund,
)
from italian_payroll_engine.contribution.special_fund.models import SpecialPensionFund
from italian_payroll_engine.employer.option.models import EmployerOption, check_declared
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.extra_month.offset.models import FourteenthPriorExtraOffset
from italian_payroll_engine.extra_month.parental.models import ParentalLeaveAccrual
from italian_payroll_engine.extra_month.probation.models import ProbationExitExclusion
from italian_payroll_engine.extra_month.reduced_pay.models import ReducedPayRule
from italian_payroll_engine.fund.assistance.models import AssistanceContribution
from italian_payroll_engine.fund.health.models import ContractualFund, check_share
from italian_payroll_engine.fund.models import ContractualFundContribution, EmployerFund
from italian_payroll_engine.fund.solidarity.models import SolidarityFund
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.territorial.condition.models import TerritorialCondition
from italian_payroll_engine.variable_pay.project.models import ProjectPayCap
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod


class RaccordoElement(BaseModel):
    """Frozen annual amount the CCNL pays with the tredicesima.

    The Elemento di Raccordo Contrattuale of the CCNL grafici editoriali
    (renewal of 19 January 2021): an amount per worker, stated by
    ``Employment.erc_amount``, that accrues by month as the tredicesima
    and has "alcuna incidenza su alcun istituto contrattuale o di legge".
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    provenance: RuleProvenance


class CCNLParameters(BaseModel):
    """Contract-wide parameters.

    ``accrual_rule``: month threshold of an extra-month window; ``*_payment_day``: their
    pay days; ``fourteenth_accrual``: its twelve months, a run of another month refused;
    ``extra_month_pay``: the month whose pay an extra month is;
    ``fourteenth_hours``: one of more hours than a month (Alimentari, sugar: 226);
    ``additional_months_by_category``: the payments of a category;
    ``hourly_divisor_by_category``: its divisor (Grafica Parte terza art. 3: 170);
    ``accrual_rule_by_category``: the clause on the fraction of a month of a
    category, ``accrual_rule`` holding that of the categories not listed;
    ``accrual_rule_fixed_term``: the clause of the fixed terms (Terme art. 37 III).
    ``nurse_overtime``: statutory overtime coverage; ``nurse_overtime_levels``:
    levels with nursing profiles in the classification, empty if not known;
    ``flat_pay_max_weekly_hours``: hours at the full minimum (domestic: 30);
    ``solidarity_fund``: D.Lgs. 148/2015 art. 26, ``solidarity_funds`` the
    funds by INPS sector and date the run selects it from; ``raccordo_element``: ERC;
    ``holiday_bonus``: a yearly share of the minimo (Ceramica gratifica feriale);
    ``season_end_bonus``: an amount by month of a season (Terme art. 38);
    ``enam_levels``: ex ENAM; ``enam_iis_monthly``: the IIS conglobata in the tabellare
    of a level, which the ENAM stipendio leaves out; ``renewals``: L. 199/2025;
    ``health_funds``, with their elemento distinto; ``hourly_pay``, ``fixed_term_pay``
    (operai edilizia, OTD); ``intermittent_pay``; ``loyalty_premium`` (fedeltà);
    ``seasonal_supplement`` (seasonal fixed terms, Pubblici esercizi art. 95).
    ``fpls_discontinuity``: the workers whose fixed term owes the FPLS
    discontinuity regime (D.Lgs. 175/2023 art. 7); ``special_pension_fund``:
    the INPS fund that replaces the FPLD (Fondo di quiescenza ex IPOST).
    ``daily_presence_allowances``: rates paid per counted qualifying day,
    rather than a fraction of monthly pay; ``presence_part_time_proration``:
    apportion daily presence allowances, turn allowances and the attendance
    award by hours per attended day, and the award thresholds by contracted
    days (AIOP/ARIS Art. 22).
    ``meal_benefit_daily``: the
    non-remunerative meal voucher value per eligible day;
    ``meal_indennity_daily``: the valore convenzionale of a meal owed and not given;
    ``meal_benefit_min_headcount``: the employees the employer needs for it.
    ``equalisation_element``: yearly; ``equalisation_elements``: others.
    ``apprenticeship_unsourced``: unsourced apprenticeship destinations.
    ``apprentice_net_cap``: an apprentice's net pay capped at the qualified worker's
    (Turismo art. 58 c. 3); ``net_cap_after_training``: the worker kept on too.
    ``employer_options``: the alternatives the employer chooses
    (``EmployerProfile.options``), by option code.
    ``thirteenth_reduced_pay``: a sourced opt-in for day-weighted ratei during
    reduced-pay periods, absent or disabled for the unreduced default.
    ``parental_leave_accrual``: the extra months a parental leave accrues
    only from a day (Turismo art. 161 c. 6).
    ``territorial_conditions``: the conditions of a provincial element, noticed.
    ``site_meal_codes``: the allowances that are the indennità sostitutiva di
    mensa of a site worker, exempt up to a daily cap (TUIR art. 51 c. 2 lett. c).
    ``cassa_edile_inps_base_share``: the share of the sums paid to the Cassa Edile
    other than the accrual in the INPS base (L. 153/1969 art. 12 c. 6: 15%), on the
    provincial fund rates and ``BilateralFundEvent``; ``None`` without a Cassa Edile.
    ``welfare_credit``: yearly welfare, noticed by the run (Autoscuole art. 51).
    ``individual_elements_whole_at_part_time``: employer-stated element codes
    that the agreement keeps whole at reduced hours, with their sources.

    ``minimum_not_absorbed_from``: the increases of the minimo from this day on
    do not reduce an absorbable individual element (Studi art. 141 bis c. 1).
    ``absorb_seniority_steps``: also offset new salary positions earned after
    an individual element was granted (university technologists, art. 7).
    ``task_allowances``: tasks of a building; ``provincial_pay``: a provincial pay.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hourly_divisor: TimeSeries
    additional_months: TimeSeries
    apprentice_net_cap: RuleProvenance | None = None
    net_cap_after_training: bool = False
    apprenticeship_unsourced: tuple[UnsourcedDestination, ...] = ()
    fourteenth_prior_extra_offset: FourteenthPriorExtraOffset | None = None
    parental_leave_accrual: ParentalLeaveAccrual | None = None
    thirteenth_reduced_pay: ReducedPayRule | None = None
    # A signed clause excluding unpaid ratei on a disciplinary dismissal only.
    thirteenth_disciplinary_exit: RuleProvenance | None = None
    additional_months_by_category: dict[WorkerCategory, TimeSeries] = Field(
        default_factory=dict
    )
    hourly_divisor_by_category: dict[WorkerCategory, TimeSeries] = {}
    seniority_increments: SeniorityIncrements
    seniority_increments_by_subsector: dict[str, SeniorityIncrements] = Field(
        default_factory=dict
    )
    employer_funds: tuple[EmployerFund, ...] = Field(default=())
    probation_exit_exclusion: ProbationExitExclusion | None = None
    accrual_rule: ExtraMonthAccrualRule | None = None
    accrual_rule_by_category: dict[WorkerCategory, ExtraMonthAccrualRule] = Field(
        default_factory=dict
    )
    accrual_rule_fixed_term: ExtraMonthAccrualRule | None = None
    thirteenth_payment_day: PaymentDay | None = None
    fourteenth_payment_day: PaymentDay | None = None
    fourteenth_accrual: AccrualYear | None = None
    extra_month_pay: tuple[ExtraMonthPay, ...] = ()
    fourteenth_hours: FourteenthHours | None = None
    assistance_contribution: AssistanceContribution | None = None
    flat_pay_max_weekly_hours: int | None = Field(default=None, ge=1)
    contractual_fund_contribution: ContractualFundContribution | None = None
    raccordo_element: RaccordoElement | None = None
    enam_levels: tuple[str, ...] = ()
    enam_iis_monthly: dict[str, TimeSeries] = Field(default_factory=dict)
    solidarity_fund: SolidarityFund | None = None
    solidarity_funds: tuple[SolidarityFund, ...] = ()
    hourly_pay: HourlyPay | None = None
    monthly_duty_hours: RuleProvenance | None = None
    hardship: HardshipAllowances | None = None
    service_percentage: ServicePercentage | None = None
    home_work: HomeWorkRules | None = None
    fixed_term_pay: FixedTermPay | None = None
    intermittent_pay: IntermittentPay | None = None
    seasonal_supplement: SeasonalSupplement | None = None
    fpls_discontinuity: FplsDiscontinuousWorkers | None = None
    special_pension_fund: SpecialPensionFund | None = None
    occupational_fund: OccupationalFund | None = None
    renewals: tuple[RenewalAgreement, ...] = ()
    nurse_overtime: Literal["ssn", "accredited_private"] | None = None
    nurse_overtime_levels: tuple[str, ...] = ()
    health_funds: tuple[ContractualFund, ...] = ()
    una_tantum: tuple[UnaTantum, ...] = ()
    task_allowances: TaskAllowances | None = None
    welfare_credit: WelfareCredit | None = None
    minimum_not_absorbed_from: date | None = None
    individual_elements_whole_at_part_time: dict[str, RuleProvenance] = Field(
        default_factory=dict
    )
    absorb_seniority_steps: bool = False
    relative_individual_absorption: RelativeAbsorption | None = None
    provincial_pay: ProvincialPay | None = None
    equalisation_element: EqualisationElement | None = None
    equalisation_elements: tuple[EqualisationElement, ...] = ()
    loyalty_premium: LoyaltyPremium | None = None
    holiday_bonus: HolidayBonus | None = None
    season_end_bonus: SeasonEndBonus | None = None
    attendance_award: AttendanceAward | None = None
    entry_profiles: dict[str, tuple[ProfileGrade, ...]] = Field(default_factory=dict)
    individual_awards: dict[str, IndividualAward] = Field(default_factory=dict)
    promotion_absorption: PromotionAbsorption | None = None
    daily_presence_allowances: tuple[DailyPresenceAllowance, ...] = ()
    presence_part_time_proration: bool = False
    meal_benefit_daily: TimeSeries | None = None
    meal_employee_contribution: MealContribution | None = None
    project_pay_cap: ProjectPayCap | None = None
    foreign_iis_deduction: RuleProvenance | None = None
    meal_benefit_min_headcount: int | None = Field(default=None, ge=1)
    meal_indennity_daily: TimeSeries | None = None
    employer_options: dict[str, EmployerOption] = Field(default_factory=dict)
    territorial_conditions: tuple[TerritorialCondition, ...] = ()
    site_meal_codes: tuple[str, ...] = ()
    cassa_edile_inps_base_share: TimeSeries | None = None

    @model_validator(mode="after")
    def _check_positive_params(self) -> Self:
        """Reject a non-positive hourly_divisor or additional_months: both divide.

        Returns:
            The validated instance.

        Raises:
            ValueError: If any non-gap period in either series has value <= 0,
                or an employer option is not one the engine applies.
        """
        check_declared(self.employer_options)
        check_share(self.cassa_edile_inps_base_share)
        missing = set(self.enam_levels) - set(self.enam_iis_monthly)
        if missing:
            msg = f"enam_levels {sorted(missing)} need their enam_iis_monthly"
            raise ValueError(msg)
        for field_name, series in (
            ("hourly_divisor", self.hourly_divisor),
            *(
                (f"hourly_divisor_by_category.{c}", d)
                for c, d in self.hourly_divisor_by_category.items()
            ),
            ("additional_months", self.additional_months),
        ):
            for p in series.periods:
                if p.value is not None and p.value <= 0:
                    msg = (
                        f"{field_name} values must be > 0; "
                        f"period starting {p.valid_from} has value {p.value}"
                    )
                    raise ValueError(msg)
        return self


class Level(BaseModel):
    """A single classification level (*livello di inquadramento*).

    The ``base_salary`` minimum excludes individual pay and role floors.

    Attributes:
        code, order, description: Code (``"D3"``), rank (1 = lowest), name.
        base_salary: Time-series of monthly base salaries for this level.
        hourly_divisor: Optional level-specific monthly hourly divisor; without
            it the contract-wide divisor applies.
        hourly_base_method: Optional level-specific hourly pay elements.
        hourly_base_provenance: Verified source for the level's ordinary hourly
            pay elements when they differ from the contract-wide policy.
        valid_until: First date the level no longer exists, exclusive; for example,
            a level absent from the July 2026 table may end on 2026-07-01.
        reparametrised_on: Day the level takes a lower parametro, the worker
            keeping the difference as assegno ad personam; ``None`` for never.
        base_salary_by_subsector, subsectors: Sub-sector pay and eligibility.
        default_subsector: Level material if unstated; otherwise absent.
        absent_subsectors: Sub-sectors whose table does not print the level,
            a run of theirs rejected (Tessile-moda artigianato, July 2024).
        base_salary_by_cohort, class_tables: Hired-worker or seniority-class tables.
        transition_to, transition_after_months, transition_hire_bands,
            transition_by, transition_apprentice_months: Entry promotion; an
            apprentice's comes after its months of apprenticeship.
        transition_category_months, transition_category_months_by_subsector: Months
            of the entry promotion by category, and those of a sub-sector.
        transition_service_months: Entry promotion after these months of
            effective service from the hire date, pushed later by the days
            not of effective service
            (:mod:`~italian_payroll_engine.compensation.entry.service.rules`).
        transition_hire_optional: Whether a run without the hire date pays this
            level with a notice, instead of being rejected.
        passages: Passages to a higher level the run notices and does not apply.
        role_transitions: Mandatory promotions of explicitly stated jobs.
        fixed_allowances, category, category_open_in: Fixed allowances and optional
            worker category, not fixed for the sub-sectors named.
        flat_pay_max_weekly_hours: As the CCNL parameter, for this level alone
            (lavoro domestico Tabelle D and E).
        ladder: Career ladder of its own the level sits on, apart from the
            ordinary levels (``operatori_vendita``); ``None`` on the ordinary one.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    order: int
    description: str
    base_salary: TimeSeries
    hourly_divisor: TimeSeries | None = None
    hourly_base_method: HourlyBaseMethod | None = None
    hourly_base_provenance: RuleProvenance | None = None
    valid_until: date | None = None
    reparametrised_on: date | None = None
    base_salary_by_subsector: dict[str, TimeSeries] = Field(default_factory=dict)
    base_salary_by_cohort: tuple[CohortSalary, ...] = ()
    class_tables: tuple[ClassTable, ...] = ()
    subsectors: tuple[str, ...] = ()
    default_subsector: str | None = None
    absent_subsectors: tuple[str, ...] = ()
    fixed_allowances: tuple[Allowance, ...] = Field(default=())
    category: WorkerCategory | None = None
    category_open_in: tuple[str, ...] = ()
    flat_pay_max_weekly_hours: int | None = Field(default=None, ge=1)
    ladder: str | None = None
    transition_to: str | None = None
    transition_after_months: int | None = Field(default=None, gt=0)
    transition_hire_bands: tuple[TransitionHireBand, ...] = ()
    transition_by: date | None = None
    transition_apprentice_months: int | None = Field(default=None, gt=0)
    transition_service_months: int | None = Field(default=None, gt=0)
    transition_hire_optional: bool = False
    transition_category_months: dict[WorkerCategory, int] = Field(default_factory=dict)
    transition_category_months_by_subsector: dict[str, dict[WorkerCategory, int]] = {}
    passages: tuple[LevelPassage, ...] = ()
    role_transitions: tuple[RoleTransition, ...] = ()
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check_salary_non_decreasing(self) -> Self:
        periods = [p for p in self.base_salary.periods if p.value is not None]
        values: list[Decimal] = [p.value for p in periods if p.value is not None]
        for i in range(len(values) - 1):
            if periods[i + 1].valid_from == self.reparametrised_on:
                continue
            if values[i + 1] < values[i]:
                msg = (
                    f"base_salary must be non-decreasing over time: "
                    f"period {i} value {values[i]} > "
                    f"period {i + 1} value {values[i + 1]}"
                )
                raise ValueError(msg)
        return self
