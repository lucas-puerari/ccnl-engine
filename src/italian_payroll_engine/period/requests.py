"""Request of one period-first payroll calculation."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.employer.inputs import EmployerProfile
from italian_payroll_engine.employment.category.models import roles_with_category
from italian_payroll_engine.employment.entrusted.inputs import EntrustedWork
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import (
    PublicEndOfService,
    WeeklyHours,
    WorkPattern,
    check_pattern_hours,
    check_within_full_time,
)
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.employment.level_start.validators import check_level_start
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.employment.week_days.inputs import check_week_days
from italian_payroll_engine.employment.withheld.inputs import WithheldSums
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.opening.requests import validate_tax_year
from italian_payroll_engine.period.request.opening_state.services import stated_opening
from italian_payroll_engine.period.request.types import period_field_specs
from italian_payroll_engine.period.request.validators import (
    check_day_counts,
    check_employment_fit,
    check_prior_extra_amount,
)
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact
from italian_payroll_engine.severance.provision.models import TfrFundBalance
from italian_payroll_engine.surtax.jurisdiction.types import check_surtax_codes
from italian_payroll_engine.territorial.province.validators import check_province_code
from italian_payroll_engine.validators import require_decimal, require_instances
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.calendar.payment.models import PaymentId
    from italian_payroll_engine.compensation.attendance.models import AnnualAttendance
    from italian_payroll_engine.compensation.change.rules import MonthSegment
    from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
    from italian_payroll_engine.compensation.individual.inputs import IndividualElement
    from italian_payroll_engine.contribution.exemption.inputs import (
        ContributionExemption,
        MothersExemption,
    )
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.extra_month.days.rules import PlanAccrualDays
    from italian_payroll_engine.family.inputs import FamilyComposition
    from italian_payroll_engine.pension_fund.inputs import (
        NoPensionFund,
        PensionFundEnrolment,
    )
    from italian_payroll_engine.run.models import PayrollRun, PayrollRunId
    from italian_payroll_engine.withholding.schedule.models import WithholdingSchedule


@dataclass(frozen=True)
class PeriodCalculationRequest(EntrustedWork, WithheldSums):
    """Input for a single period-first payroll calculation.

    Attributes:
        period_id: The competence period (year, month).  Governs the
            contractual lookups: salary table, seniority, allowances.
        payment_date: Date on which the payment is made, not before the
            first day of ``period_id``.  Selects the tax year, hence the tax
            rules and INPS rates
            (:class:`~italian_payroll_engine.calendar.tax_year.rules.TaxYearPolicy`),
            and is propagated to every ledger entry and pay item.
        ccnl_id: Slug (``metalmeccanico-federmeccanica``) or CNEL code (``C011``).
        level_code: Contractual level code, e.g. ``C3``.
        level_started_on: Date the worker entered the level, if known.
        opening_state: State entering this period, with the history of the
            employment: :meth:`PeriodState.zero` only for the first run of an
            employment whose start is stated, ``close_tax_year`` for the first
            of a later tax year; else a ``missing_fact opening_state``.
        employer: The employer: headcount for INPS rates, activity for regimes.
        contribution_history: Pension history of the IVS massimale; ``None``
            unknown, a ``missing_fact`` blocker when the base crosses it.
        events: Variable work events of the period (overtime, absences...).
        regione: ISO 3166-2:IT region code for the regional surtax (``"IT-45"``,
            ``"IT-BZ"``); ``None`` unknown, a ``requirement_unresolved`` blocker
            on ``addizionale_regionale`` when the employer withholds.
        comune_belfiore: Belfiore code of the municipal surtax, ``None`` as ``regione``.
        work_province: ISO 3166-2:IT province of work (``"IT-RG"``), ``None`` unknown.
        weekly_hours: Contracted weekly hours, positive: the INPS bracket of
            a domestic CCNL, the part time below ``full_time_weekly_hours``.
        contributable_hours: Hours worked and paid subject to INPS (domestic CCNLs);
            ``ordinary_hours_worked`` for ``hourly_pay`` and Prevedi, by month in
            ``earlier_ordinary_hours``; ``paid_holiday_days`` the paid holidays.
        full_time_weekly_hours: Full-time weekly hours, at least ``weekly_hours``;
            ``full_time_week_days`` its days, 4 to 6; ``rota`` a guard's rota.
        qualifying_shifts: Worker in a rotation of 15 ``weekly_shifts``, if known.
        legacy_pay_element: Whether it keeps an element of a past day, if known.
        work_pattern: Vertical or mixed part time: weekday hours summing to
            ``weekly_hours`` and the months worked.  A regular or termination run of a
            month not worked posts no monthly pay, and the months not worked accrue no
            extra-month rateo.  ``None`` for a horizontal part time or a full time.
        employment_period: Start and optional end of the employment (``None``: not
            tracked); a regular run must fall in a month with a day of it.
        weekly_rest_day: Day of the weekly rest, for a CCNL paying a holiday on it.
        seniority: Recognised seniority, aged to the competence month; ``None``
            unknown, a ``missing_fact`` blocker when the level pays on seniority.
        roles: Role codes of allowances and former-worker pay; ``None`` unknown.
        fund_opt_ins: Funds whose optional worker share the worker pays, or
            it joins; ``Employment`` documents the other ``funds_*`` fields.
        presence_days: Days at work, ``site_presence_days`` on site; ``None`` unknown.
        allowance_eligible_days: Count under the daily allowance's eligibility rule.
        cash_duty_days: Certified (desk hours, scheduled day hours) pairs;
            ``None`` means unknown and empty means no cash-desk assignment.
        qualifying_presence_days: Certified day quantities by allowance code;
            an omitted code is unknown.
        annual_attendance: Certified days for an annual attendance award, in its
            month or in the last run.
        meal_benefit_days: Days of electronic meal vouchers; ``None`` is unknown.
        hourly_pay_elements: Additional hourly remuneration elements; ``None`` unknown.
        commission: Averages of commissions; as ``agreed_diaria_*``, ``home_work``,
            ``piecework_*``, ``service_percentage_*``, ``holidays_as_permit``:
            PeriodFacts.
        days_without_commissions: Set by the run, never by a caller.
        category: Worker category declared on the employment; ``None`` takes the one
            the level fixes.  Required when the level's increments differ by it.
        withholding_schedule: Withholding slots of the tax year, one per payment, used
            by the IRPEF projection and conguaglio.  A year or tax-year plan passes the
            schedule of its payments.  ``None`` builds it from the payments closed,
            this one and ``planned_payments``.
        planned_payments: Payments of the tax year still planned after this one, in
            payment order; ``()`` makes this payment the conguaglio.  ``None`` projects
            the runs of the CCNL standard calendar that follow this run.
        extra_month_accrual: Rateo of an extra-month run, from ``calculate_year``;
            ``None`` counts it from ``employment_period`` over the 12 months ending
            in the run month, with the absences this run states. Ignored on a
            regular run.
        thirteenth_reduced_ratei: Lost ratei from earlier months whose reduced
            pay this standalone run cannot observe; ``None`` asks for the fact.
        plan_accrual_days: Accrual days of the whole year plan; ``None`` alone.
        month_segments: Terms from each day of the month, in order, when they
            change inside it (year plan); ``()`` for one set of terms.
        extra_month_settlements: Ratei the run liquidates at the end of the employment,
            as extra-month earnings; ``None`` derives them
            (:mod:`~italian_payroll_engine.extra_month.liquidation.services`).
        sector: Private or public sector, ``None`` unknown; read by one-sector regimes.
        private_nurse_overtime: Declaration of nursing employment at an accredited
            private facility; ``None`` when unknown.
        prior_year: Prior-year income and written waivers, for the tax regimes.
        current_year: Income of the tax year beyond this employment (family
            deductions, somma esente); ``None`` unknown.  When its tax year is the
            run's competence year, its INPS base of other employments is stated in
            ``opening_state`` for that year, in place of the one the state carries.
        pension_fund: Enrolment in a CCNL pension fund (``NoPensionFund``: none).
        uncovered_runs: Runs of the competence year the year calculation left out
            because the bundle holds no pay rules on their date: a run after one, or
            the conguaglio of the year, misses them (``missing_fact opening_state``),
            and the closing state keeps them in ``PeriodState.uncomputed_runs``.
        tfr_fund: TFR fund on 31 December before; ``tfr_treasury_fund``: to Tesoreria.
        holiday_company_offset: Former-worker holiday pay already paid; zero none.
        una_tantum_reduced_months: Full-time months of an una tantum period lost.
        una_tantum_advance: Employer-confirmed advance to offset in this run.
        elastic_clause_allowance: Yearly allowance in place of clause premiums.
        prior_extra_month_amount: Extra monthly pay at entry; ``Employment``.
        erc_amount: Annual ERC of the CCNL grafici editoriali, if known;
            ``public_end_of_service`` the regime of a public employee.
        contribution_exemption: As the other employment facts, on
            :class:`~italian_payroll_engine.employment.inputs.Employment`.
    """

    period_id: PeriodId
    payment_date: date
    ccnl_id: str
    level_code: str
    employer: EmployerProfile
    opening_state: PeriodState = field(default_factory=PeriodState.zero)
    contract_type: Permanent | Apprentice | FixedTerm = field(default_factory=Permanent)
    contribution_history: ContributionHistory | None = None
    events: tuple[WorkEvent, ...] = field(default_factory=tuple)
    regione: str | None = None
    comune_belfiore: str | None = None
    work_province: str | None = None
    family_composition: FamilyComposition | None = None
    run: PayrollRun | None = None
    weekly_hours: WeeklyHours | None = None
    contributable_hours: ContributableHours | None = None
    ordinary_hours_worked: ContributableHours | None = None
    earlier_ordinary_hours: tuple[Decimal, ...] | None = None
    paid_holiday_days: PaidHolidayDays | None = None
    hourly_pay_elements: Decimal | None = None
    commission: CommissionFacts | None = None
    days_without_commissions: frozenset[date] = frozenset()
    agreed_diaria_average: Decimal | None = None
    agreed_diaria_days: Decimal | None = None
    shift_premium_average: Decimal | None = None
    supplementary_average: Decimal | None = None
    prior_year_work_allowances: Decimal | None = None
    thirteenth_presence_average: Decimal | None = None
    service_percentage_pay: Decimal | None = None
    home_work: HomeWorkFacts | None = None
    solidarity_lost_tfr_pay: Decimal | None = None
    thirteenth_shift_months: int | None = None
    thirteenth_reduced_ratei: Decimal | None = None
    fourteenth_shift_months: int | None = None
    ferie_shift_share: Decimal | None = None
    piecework_hourly_average: Decimal | None = None
    full_time_weekly_hours: WeeklyHours | None = None
    full_time_week_days: int | None = None
    rota: Rota | None = None
    qualifying_shifts: bool | None = None
    legacy_pay_element: bool | None = None
    weekly_shifts: int | None = None
    work_pattern: WorkPattern | None = None
    weekly_rest_day: Weekday = Weekday.SUNDAY
    employment_period: EmploymentPeriod | None = None
    level_started_on: date | None = None
    seniority: SeniorityFact | None = None
    roles: frozenset[str] | None = None
    fund_opt_ins: frozenset[str] | None = None
    funds_joined_before: frozenset[str] | None = None
    funds_paid_this_year: frozenset[str] | None = None
    paid_into_fund_before: bool | None = None
    presence_days: int | None = None
    site_presence_days: int | None = None
    allowance_eligible_days: int | None = None
    cash_duty_days: tuple[tuple[Decimal, Decimal], ...] | None = None
    qualifying_presence_days: Mapping[str, Decimal] | None = None
    annual_attendance: AnnualAttendance | None = None
    holidays_as_permit: tuple[str, ...] = ()
    weekly_rest_days: frozenset[date] | None = None
    agile_work_days: tuple[date, ...] = ()
    meal_benefit_days: int | None = None
    meal_voucher_count: int | None = None
    meal_voucher_cost: Decimal | None = None
    standard_meal_cost: Decimal | None = None
    qualifying_second_level_paid: Decimal | None = None
    project_paid_ytd: Decimal | None = None
    annual_cap_salary: Decimal | None = None
    foreign_service: bool = False
    foreign_iis_monthly: Decimal | None = None
    individual_elements: tuple[IndividualElement, ...] = ()
    category: WorkerCategory | None = None
    extra_month_accrual: ExtraMonthAccrual | None = None
    extra_month_settlements: tuple[ExtraMonthAccrual, ...] | None = None
    plan_accrual_days: PlanAccrualDays | None = None
    month_segments: tuple[MonthSegment, ...] = ()
    withholding_schedule: WithholdingSchedule | None = None
    planned_payments: tuple[PaymentId, ...] | None = None
    sector: EmploymentSector | None = None
    private_nurse_overtime: bool | None = None
    prior_year: PriorYearTaxFacts = field(default_factory=PriorYearTaxFacts)
    current_year: CurrentYearTaxFacts | None = None
    pension_fund: PensionFundEnrolment | NoPensionFund | None = None
    uncovered_runs: tuple[PayrollRunId, ...] = ()
    tfr_fund: TfrFundBalance | None = None
    tfr_treasury_fund: bool | None = None
    erc_amount: Decimal | None = None
    prior_extra_month_amount: Decimal | None = None
    holiday_company_offset: Decimal | None = None
    una_tantum_reduced_months: Decimal | None = None
    una_tantum_advance: Decimal | None = None
    elastic_clause_allowance: Decimal | None = None
    public_end_of_service: PublicEndOfService | None = None
    contribution_exemption: ContributionExemption | None = None
    mothers_exemption: MothersExemption | None = None
    type_b_disadvantaged: bool | None = None
    type_b_detainee: bool | None = None
    impatriati: ImpatriatiRegime | None = None

    def __post_init__(self) -> None:
        """Guard dates, cross-year state or schedule and hours above full time.

        Payment date determines the tax year; the opening state must match.
        The checks refuse with ``InvalidInputError`` malformed fields, a
        regular run or an event outside the employment, an invalid level
        start, payment before competence, conflicting tax years and
        malformed jurisdiction codes.
        """
        require_instances(
            "PeriodCalculationRequest", self._field_specs(), feature="period_request"
        )
        for name in (
            "hourly_pay_elements",
            "solidarity_lost_tfr_pay",
            "holiday_company_offset",
            "una_tantum_reduced_months",
            "una_tantum_advance",
            "elastic_clause_allowance",
            "union_dues_amount",
            "foreign_iis_monthly",
            "meal_voucher_cost",
            "standard_meal_cost",
            "qualifying_second_level_paid",
            "project_paid_ytd",
            "annual_cap_salary",
        ):
            require_decimal(
                getattr(self, name),
                f"PeriodCalculationRequest.{name}",
                feature="period_request",
                minimum=Decimal(0),
                optional=True,
            )
        check_level_start(
            self.level_started_on,
            self.employment_period,
            (self.period_id.year, self.period_id.month),
        )
        check_employment_fit(self)
        check_within_full_time(self.weekly_hours, self.full_time_weekly_hours)
        check_week_days(self.full_time_week_days)
        check_pattern_hours(self.weekly_hours, self.work_pattern)
        check_surtax_codes(self.regione, self.comune_belfiore)
        check_province_code(self.work_province)
        check_prior_extra_amount(self.prior_extra_month_amount)
        check_day_counts(self)
        validate_tax_year(
            self.period_id,
            self.payment_date,
            self.opening_state,
            self.withholding_schedule,
        )
        object.__setattr__(self, "opening_state", stated_opening(self))

    @property
    def held_roles(self) -> frozenset[str]:
        """The roles stated, with the one the stated category stands for."""
        return roles_with_category(self.roles, self.category)

    _field_specs = period_field_specs
