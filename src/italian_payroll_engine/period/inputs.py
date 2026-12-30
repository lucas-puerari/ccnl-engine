"""Public inputs of one payroll run.

:class:`PeriodInput` describes one payroll run; the year plans
(:class:`~italian_payroll_engine.year.competence.inputs.CompetenceYearPlan`,
:class:`~italian_payroll_engine.year.tax_year.inputs.TaxYearPlan`) every run of
a tax year.  Both group
the facts by owner: :class:`~italian_payroll_engine.employment.inputs.Employment`
for the contract and the worker,
:class:`~italian_payroll_engine.employer.inputs.EmployerProfile` for the
employer, :class:`~italian_payroll_engine.irpef.declaration.inputs.PriorYearTaxFacts`
for what the tax regimes read once a year, and :class:`PeriodFacts` for what
holds in one run.  Every input is validated on construction.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.collection.validators import items_of_type, tuple_of
from italian_payroll_engine.employer.inputs import EmployerProfile
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.apprentice.rules import on_month
from italian_payroll_engine.employment.inputs import Employment
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.period.facts.inputs import PeriodFacts as PeriodFacts  # noqa: PLC0414
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.validators import reject, require_date, require_instances

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.compensation.change.rules import MonthSegment
    from italian_payroll_engine.employment.contract.types import Permanent
    from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
    from italian_payroll_engine.extra_month.days import PlanAccrualDays
    from italian_payroll_engine.extra_month.models import ExtraMonthAccrual
    from italian_payroll_engine.run.models import PayrollRunId
    from italian_payroll_engine.withholding.schedule.models import WithholdingSchedule

__all__ = ["PeriodFacts", "PeriodInput"]


@dataclass(frozen=True)
class PeriodInput:
    """Input of one payroll run.

    Attributes:
        run: The run: its month, year and kind.
        payment_date: Date the run is paid.  Selects the tax year
            (:class:`~italian_payroll_engine.calendar.tax_year.rules.TaxYearPolicy`).
        employment: Contract, level and worker facts.
        employer: The employer.  Required: its headcount selects the INPS
            rate tier.
        facts: Facts of the run.  Defaults to a run with no event and no
            surtax jurisdiction.
        prior_year: Prior-year income and waivers.  Defaults to unknown
            income and no waiver.
        current_year: Income of the tax year beyond this employment, which
            the family deductions add to the employment income of the year
            to get the reddito complessivo, and the INPS base of the other
            employments of the year.  ``None`` means not known: with a
            dependent that gives right to a deduction, or INPS rules with a
            massimale or a 1% threshold and no base of other employments in
            ``opening_state``, the result is not payable.
        opening_state: State entering the run, with the history of the
            employment.  The default
            :meth:`~italian_payroll_engine.balance.models.PeriodState.zero`
            is the fact only for the first run of an employment whose
            ``employment_period`` starts in the run month; pass the
            ``closing_state`` of the previous run within a tax year,
            ``close_tax_year()`` of the last run of the previous year, or
            imported balances.  A state that misses the history gives a
            ``missing_fact opening_state`` blocker.
        planned_payments: Payments of the same tax year still planned after
            this one, in payment order, when they differ from the CCNL
            standard calendar.  ``()`` makes this payment the conguaglio:
            pass it on the last payment of a tax year whose December is
            paid after 12 January.  ``None`` (the default) projects the
            standard runs that follow this run and are not yet paid.
        opening_net_pay_debt: Optional non-negative payroll debt to
            import. ``None`` adds no amount. Do not supply it alongside an
            opening state already carrying payroll debt.

    Raises:
        InvalidInputError: When a field is not of its type, a regular run
            falls outside the employment, the payment precedes the run month,
            or ``opening_state`` belongs to another tax year.
    """

    run: PayrollRun
    payment_date: date
    employment: Employment
    employer: EmployerProfile
    facts: PeriodFacts = field(default_factory=PeriodFacts)
    prior_year: PriorYearTaxFacts = field(default_factory=PriorYearTaxFacts)
    current_year: CurrentYearTaxFacts | None = None
    opening_state: PeriodState = field(default_factory=PeriodState.zero)
    planned_payments: tuple[PaymentId, ...] | None = None
    opening_net_pay_debt: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_instances(
            "PeriodInput",
            (
                ("run", self.run, PayrollRun, False),
                ("employment", self.employment, Employment, False),
                ("employer", self.employer, EmployerProfile, False),
                ("facts", self.facts, PeriodFacts, False),
                ("prior_year", self.prior_year, PriorYearTaxFacts, False),
                ("current_year", self.current_year, CurrentYearTaxFacts, True),
                ("opening_state", self.opening_state, PeriodState, False),
            ),
            feature="period_input",
        )
        require_date(
            self.payment_date, "PeriodInput.payment_date", feature="period_input"
        )
        if self.planned_payments is not None:
            planned = tuple_of(
                self.planned_payments,
                "PeriodInput.planned_payments",
                items_of_type(PaymentId, feature="period_input"),
                feature="period_input",
            )
            object.__setattr__(self, "planned_payments", planned)
        if self.facts.weekly_rest_days is not None:
            for day in self.facts.weekly_rest_days:
                if (day.year, day.month) != (self.run.year, self.run.month):
                    reject(
                        "PeriodFacts.weekly_rest_days",
                        "dates in the run month",
                        day,
                        feature="period_input",
                    )
        self.employment.check_seniority_in(self.run.year, self.run.month)
        self.calculation_request()

    def calculation_request(
        self,
        *,
        extra_month_accrual: ExtraMonthAccrual | None = None,
        extra_month_settlements: tuple[ExtraMonthAccrual, ...] | None = None,
        plan_accrual_days: PlanAccrualDays | None = None,
        month_segments: tuple[MonthSegment, ...] = (),
        withholding_schedule: WithholdingSchedule | None = None,
        uncovered_runs: tuple[PayrollRunId, ...] = (),
    ) -> PeriodCalculationRequest:
        """Map this input to the request of the period calculation.

        The only mapping from the public input to the internal request, used
        by both the single-run and the year calculation.

        Args:
            extra_month_accrual: Rateo of an extra-month run, supplied by the
                year calculation.
            extra_month_settlements: Ratei liquidated on this run because the
                employment ends before their payment month, supplied by the
                year calculation.  ``None`` derives them from the CCNL
                calendar.
            plan_accrual_days: Non-accruing and unknown days of the whole
                year plan, supplied by the year calculation.
            month_segments: Terms from each day of a month whose terms change
                inside it, supplied by the year calculation.
            withholding_schedule: Withholding slots of the tax year.
                ``None`` uses the standard calendar of the CCNL.
            uncovered_runs: Runs of the year the year calculation left out
                because the bundle holds no pay rules on their date.

        Returns:
            The validated request.
        """
        employment, facts = self.employment, self.facts
        return PeriodCalculationRequest(
            period_id=PeriodId(year=self.run.year, month=self.run.month),
            payment_date=self.payment_date,
            ccnl_id=employment.ccnl_id,
            level_code=employment.level_code,
            employer=self.employer,
            opening_state=self._opening_with_debt(),
            contract_type=_on_month(employment.contract_type, self.run),
            contribution_history=employment.contribution_history,
            events=facts.events,
            regione=facts.regione,
            comune_belfiore=facts.comune_belfiore,
            work_province=facts.work_province,
            family_composition=facts.family_composition,
            run=self.run,
            weekly_hours=employment.weekly_hours,
            contributable_hours=facts.contributable_hours,
            ordinary_hours_worked=facts.ordinary_hours_worked,
            earlier_ordinary_hours=facts.earlier_ordinary_hours,
            paid_holiday_days=facts.paid_holiday_days,
            hourly_pay_elements=facts.hourly_pay_elements,
            commission=facts.commission,
            agreed_diaria_average=facts.agreed_diaria_average,
            agreed_diaria_days=facts.agreed_diaria_days,
            shift_premium_average=facts.shift_premium_average,
            supplementary_average=facts.supplementary_average,
            thirteenth_presence_average=facts.thirteenth_presence_average,
            thirteenth_shift_months=facts.thirteenth_shift_months,
            thirteenth_reduced_ratei=facts.thirteenth_reduced_ratei,
            fourteenth_shift_months=facts.fourteenth_shift_months,
            service_percentage_pay=facts.service_percentage_pay,
            home_work=facts.home_work,
            solidarity_lost_tfr_pay=facts.solidarity_lost_tfr_pay,
            piecework_hourly_average=facts.piecework_hourly_average,
            full_time_weekly_hours=employment.full_time_weekly_hours,
            full_time_week_days=employment.full_time_week_days,
            rota=employment.rota,
            qualifying_shifts=employment.qualifying_shifts,
            legacy_pay_element=employment.legacy_pay_element,
            weekly_shifts=employment.weekly_shifts,
            work_pattern=employment.work_pattern,
            weekly_rest_day=employment.weekly_rest_day,
            employment_period=employment.employment_period,
            level_started_on=employment.level_started_on,
            higher_duties=employment.higher_duties,
            seniority=employment.seniority,
            roles=employment.roles,
            fund_opt_ins=employment.fund_opt_ins,
            funds_joined_before=employment.funds_joined_before,
            funds_paid_this_year=employment.funds_paid_this_year,
            paid_into_fund_before=employment.paid_into_fund_before,
            presence_days=facts.presence_days,
            site_presence_days=facts.site_presence_days,
            cash_duty_days=facts.cash_duty_days,
            holidays_as_permit=facts.holidays_as_permit,
            weekly_rest_days=facts.weekly_rest_days,
            meal_benefit_days=facts.meal_benefit_days,
            meal_voucher_count=facts.meal_voucher_count,
            meal_voucher_cost=facts.meal_voucher_cost,
            standard_meal_cost=facts.standard_meal_cost,
            project_paid_ytd=facts.project_paid_ytd,
            foreign_service=facts.foreign_service,
            foreign_iis_monthly=facts.foreign_iis_monthly,
            individual_elements=employment.individual_elements,
            category=employment.category,
            sector=employment.sector,
            pension_fund=employment.pension_fund,
            tfr_fund=employment.tfr_fund,
            tfr_treasury_fund=employment.tfr_treasury_fund,
            erc_amount=employment.erc_amount,
            prior_extra_month_amount=employment.prior_extra_month_amount,
            holiday_company_offset=employment.holiday_company_offset,
            una_tantum_reduced_months=employment.una_tantum_reduced_months,
            una_tantum_advance=employment.una_tantum_advance,
            elastic_clause_allowance=employment.elastic_clause_allowance,
            public_end_of_service=employment.public_end_of_service,
            personal_withholdings=employment.personal_withholdings,
            union_dues_from=employment.union_dues_from,
            union_dues_amount=employment.union_dues_amount,
            tax_returns=employment.tax_returns,
            contribution_exemption=employment.contribution_exemption,
            mothers_exemption=employment.mothers_exemption,
            type_b_disadvantaged=employment.type_b_disadvantaged,
            type_b_detainee=employment.type_b_detainee,
            service_lodging=employment.service_lodging,
            assigned_tasks=employment.assigned_tasks,
            impatriati=employment.impatriati,
            prior_year=self.prior_year,
            current_year=self.current_year,
            extra_month_accrual=extra_month_accrual,
            extra_month_settlements=extra_month_settlements,
            plan_accrual_days=plan_accrual_days,
            month_segments=month_segments,
            withholding_schedule=withholding_schedule,
            uncovered_runs=uncovered_runs,
            planned_payments=self.planned_payments,
        )

    def _opening_with_debt(self) -> PeriodState:
        """Import the caller's debt into the opening state once.

        Returns:
            The existing state or a copy carrying the caller's opening debt.
        """
        state = self.opening_state
        if self.opening_net_pay_debt is None:
            return state
        obligations = state.cash.obligations
        if obligations.net_pay_debt:
            reject(
                "PeriodInput.opening_net_pay_debt",
                "None when the opening state already carries payroll debt",
                self.opening_net_pay_debt,
                feature="net_pay_debt",
            )
        obligations = replace(obligations, net_pay_debt=self.opening_net_pay_debt)
        return replace(state, cash=replace(state.cash, obligations=obligations))


def _on_month(
    contract: Permanent | Apprentice | FixedTerm, run: PayrollRun
) -> Permanent | Apprentice | FixedTerm:
    """Return the contract with the apprenticeship months of the run month.

    Returns:
        An apprentice whose ``months_elapsed`` counts the months to the run
        from ``months_as_of``; any other contract unchanged.
    """
    if isinstance(contract, Apprentice):
        return on_month(contract, run.year, run.month)
    return contract
