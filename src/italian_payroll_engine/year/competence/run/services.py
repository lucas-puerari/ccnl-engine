"""Runs of a competence year: selection and requests."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.named.rules import with_named_leaves
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.calendar.schedule.models import PayrollSchedule
from italian_payroll_engine.compensation.payment_day.rules import pay_until
from italian_payroll_engine.employment.category.models import parse_worker_category
from italian_payroll_engine.employment.change.services import (
    hours_ratio,
    month_segments,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import window_days
from italian_payroll_engine.extra_month.balance.rules import with_weighted_balance
from italian_payroll_engine.extra_month.days.rules import PlanAccrualDays
from italian_payroll_engine.extra_month.leave_share.rules import (
    LeaveShare,
    leave_share,
)
from italian_payroll_engine.extra_month.models import (
    DEFAULT_MONTH_ACCRUAL_RULE,
    MonthAccrualRule,
)
from italian_payroll_engine.extra_month.monthly.services import year_ratei
from italian_payroll_engine.extra_month.parental.services import (
    kind_non_accruing,
    with_maternity,
)
from italian_payroll_engine.extra_month.qualification.services import (
    non_accruing_days,
    termination_settlements,
)
from italian_payroll_engine.extra_month.reduced_pay.services import reduced_shares
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.period.inputs import PeriodInput
from italian_payroll_engine.period.request.opening_state.services import (
    with_other_employers,
)
from italian_payroll_engine.sickness.cumulation.worker.models import worker_facts
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.year.competence.run.accrual.rules import plan_unpaid_days
from italian_payroll_engine.year.competence.run.accrual.services import PlanRatei
from italian_payroll_engine.year.competence.run.validators import (
    reject_facts_of_unpaid_runs,
    reject_unknown_runs,
)

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.calendar.models import WorkCalendar
    from italian_payroll_engine.calendar.payment.models import PaymentId
    from italian_payroll_engine.compensation.payment_day.models import ExtraMonthPay
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.extra_month.parental.models import ParentalLeaveAccrual
    from italian_payroll_engine.extra_month.parental.services import KindDays
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule
    from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.run.models import PayrollRun, PayrollRunId
    from italian_payroll_engine.withholding.schedule.models import WithholdingSchedule
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan


def select_runs(
    calendar: WorkCalendar, employment_period: EmploymentPeriod | None
) -> PayrollSchedule:
    """Return the runs of the year the employment overlaps.

    Returns:
        :meth:`PayrollSchedule.from_calendar` restricted to the employment.

    Raises:
        InvalidInputError: When the employment has no day in the year.
    """
    schedule = PayrollSchedule.from_calendar(calendar, employment_period)
    if not schedule.runs:
        msg = (
            f"employment period {employment_period} has no day in "
            f"{calendar.year}: there is no payroll run to compute"
        )
        raise InvalidInputError(msg, feature="employment_facts")
    return schedule


@dataclass(frozen=True)
class YearPlan:
    """Runs of a competence year with what each run request is built from.

    Attributes:
        schedule: Runs of the year the employment overlaps.
        non_accruing: Days that accrue no extra-month ratei.
        unknown_accrual: Days of absences whose suspension of accrual is
            not stated.
        extra_months: Extra-month schedule by ``(run kind, payment month)``.
        settlements: Ratei paid on a run before the termination, by run id.
        accrual_rule: Month-qualification rule of the CCNL ratei.
        leave_share: Days of the compulsory maternity leave the CCNL pays
            the ratei of at a share, with the share; ``None`` otherwise.
        kind_days: Days that accrue no rateo of one extra month only, the
            months that pay their own ratei included.
        monthly: The ratei of those months, by run id.
        extra_month_pay: The months whose pay the extra months are.
    """

    schedule: PayrollSchedule
    non_accruing: frozenset[date]
    extra_months: dict[tuple[str, int], ExtraMonthSchedule]
    settlements: dict[str, tuple[ExtraMonthAccrual, ...]]
    accrual_rule: MonthAccrualRule = DEFAULT_MONTH_ACCRUAL_RULE
    unknown_accrual: frozenset[date] = frozenset()
    leave_share: LeaveShare | None = None
    reduced_pay_days: dict[date, Decimal] = field(default_factory=dict)
    kind_days: KindDays = field(default_factory=dict)
    monthly: dict[str, tuple[ExtraMonthAccrual, ...]] = field(default_factory=dict)
    extra_month_pay: tuple[ExtraMonthPay, ...] = ()

    def without(self, kind: ExtraMonthKind) -> frozenset[date]:
        """Return the days that accrue no rateo of the extra month ``kind``.

        Returns:
            ``non_accruing`` with the days of ``kind_days`` for ``kind``.
        """
        return self.non_accruing | self.kind_days.get(kind, frozenset())


def plan_year(
    plan: CompetenceYearPlan,
    year_calendar: WorkCalendar,
    accrual_rule: MonthAccrualRule = DEFAULT_MONTH_ACCRUAL_RULE,
    extra_month_share: Decimal | None = None,
    parental: ParentalLeaveAccrual | None = None,
    extra_payment_dates: dict[str, date] | None = None,
    ccnl: CCNL | None = None,
) -> YearPlan:
    """Select the runs of the year and the ratei their requests carry.

    The ratei are counted with ``accrual_rule``, the CCNL rule of the year;
    the parental leave days ``parental`` names accrue none of its extra
    months, nor the days of a work injury past the last day the injury
    clause of ``ccnl`` lets accrue.

    ``plan.periods`` or ``plan.payment_dates`` naming a run the year does
    not compute (an adjustment or an extra month the calendar lacks, or a
    month outside the employment) raises an ``InvalidInputError``: facts of
    such a run would count toward the ratei of the year without any payslip
    applying their pay items.  So does ``plan.periods`` naming an extra
    month whose contractual payment falls after the termination; the error
    names the last payslip of the employment, which settles its ratei.

    Returns:
        The plan of the year.
    """
    period = plan.employment.employment_period
    schedule = select_runs(year_calendar, period)
    reject_unknown_runs(plan, schedule.runs)
    events = tuple(
        event for facts in plan.facts_by_run.values() for event in facts.events
    )
    events = (
        events
        if ccnl is None
        else with_named_leaves(events, ccnl, plan.employment.level_code)
    )
    ended_on = None if period is None else period.ended_on
    if ended_on is not None and extra_payment_dates is not None:
        paid = tuple(
            run
            for run in schedule.runs
            if run.run_kind not in extra_payment_dates
            or extra_payment_dates[run.run_kind] <= ended_on
        )
        reject_facts_of_unpaid_runs(plan, schedule.runs, paid, ended_on)
        schedule = PayrollSchedule(schedule.year, paid)
    opening = plan.opening_state
    windows = () if opening is None else opening.accrual.extra_month_windows
    stated, unstated = window_days(windows)
    recorded = () if opening is None else opening.accrual.sickness_episodes
    worker = plan.employment
    own_rules = ccnl and with_sickness_variant(
        ccnl,
        parse_worker_category(worker.category),
        worker.contract_type,
        worker.level_code,
        worker.roles,
    )
    kind = worker_facts(worker, load_national_holidays())
    unpaid, unknown = plan_unpaid_days(plan, schedule.runs, own_rules)
    non_accruing = (
        non_accruing_days(events, own_rules, kind, recorded) | unpaid | stated
    )
    unknown_days = unknown | unstated
    kind_days = with_maternity(kind_non_accruing(parental, events), ccnl, events)
    monthly, monthly_paid = year_ratei(plan, year_calendar, accrual_rule, non_accruing)
    kind_days = {
        kind: kind_days.get(kind, frozenset()) | monthly_paid for kind in ExtraMonthKind
    }
    return YearPlan(
        schedule=schedule,
        non_accruing=non_accruing,
        extra_months={
            (s.kind.value, s.payment_month): s for s in year_calendar.extra_months
        },
        settlements=termination_settlements(
            year_calendar,
            period,
            non_accruing,
            accrual_rule,
            unknown_days,
            pattern=plan.employment.work_pattern,
            kind_days=kind_days,
            payment_dates=extra_payment_dates,
        ),
        accrual_rule=accrual_rule,
        unknown_accrual=unknown_days,
        leave_share=leave_share(extra_month_share, events),
        reduced_pay_days={}
        if ccnl is None
        else reduced_shares(
            ccnl,
            events,
            plan.employment.level_code,
            worker=kind,
            recorded=recorded,
        ),
        kind_days=kind_days,
        monthly=monthly,
        extra_month_pay=() if ccnl is None else ccnl.parameters.extra_month_pay,
    )


def run_request(
    plan: CompetenceYearPlan,
    year_plan: YearPlan,
    run: PayrollRun,
    payment: PaymentId,
    state: PeriodState,
    withholding_schedule: WithholdingSchedule | None,
    planned_payments: tuple[PaymentId, ...] | None = None,
    uncovered: tuple[PayrollRunId, ...] = (),
    cash_year_facts: CurrentYearTaxFacts | None = None,
) -> PeriodCalculationRequest:
    """Return the calculation request of ``run``, opening with ``state``.

    Returns:
        The request with the facts and payment date of the run, its
        extra-month rateo and settlements, the withholding schedule of its
        tax year or the payments planned after it, and the runs of the year
        left out as ``uncovered``.
    """
    extra_sched = year_plan.extra_months.get((run.run_kind, run.month))
    until = pay_until(year_plan.extra_month_pay, run, plan.employment.employment_period)
    employment = plan.employment_for(run, payment.payment_date, until)
    # A run of the year before paid late (December in January) records its
    # absences in the state after the plan was prepared: they count too.
    stated, unstated = window_days(state.accrual.extra_month_windows)
    year_plan = replace(
        year_plan,
        non_accruing=year_plan.non_accruing | stated,
        unknown_accrual=year_plan.unknown_accrual | unstated,
    )
    period_input = PeriodInput(
        run=run,
        payment_date=payment.payment_date,
        employment=employment,
        employer=plan.employer,
        facts=plan.facts_for(run),
        prior_year=plan.prior_year,
        current_year=cash_year_facts
        if cash_year_facts is not None
        else plan.current_year,
        opening_state=with_other_employers(
            state,
            cash_year_facts
            if payment.tax_year == run.year and cash_year_facts is not None
            else plan.current_year,
            run.year,
        ),
        planned_payments=planned_payments,
    )

    # Opened on a state: the weight of the ratei so far is in the run's state.
    ratei = PlanRatei(
        plan, year_plan, employment, None if plan.opening_state is None else state
    )
    windows = state.accrual.extra_month_windows

    def balanced(accrual: ExtraMonthAccrual) -> ExtraMonthAccrual:
        return with_weighted_balance(
            accrual, windows, ratei.history, hours_ratio(employment)
        )

    settlements = tuple(
        balanced(ratei.settlement(s)) for s in year_plan.settlements.get(run.run_id, ())
    ) + year_plan.monthly.get(run.run_id, ())
    return period_input.calculation_request(
        extra_month_accrual=(
            balanced(ratei.rateo(extra_sched, plan.year))
            if extra_sched is not None
            else None
        ),
        extra_month_settlements=settlements,
        plan_accrual_days=PlanAccrualDays(
            year_plan.non_accruing,
            year_plan.unknown_accrual,
            tuple(year_plan.extra_months.values()),
            tuple((day, hours_ratio(e)) for day, e in plan.timeline),
        ),
        month_segments=month_segments(plan.timeline, run),
        withholding_schedule=withholding_schedule,
        uncovered_runs=uncovered,
    )
