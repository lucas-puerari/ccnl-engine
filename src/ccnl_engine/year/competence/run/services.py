"""Runs of a competence year: selection and requests."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from ccnl_engine.calendar.schedule.models import PayrollSchedule
from ccnl_engine.employment.change.services import month_segments, rateo_scale
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.extra_month.balance.models import (
    prior_weight,
    window_days,
    with_window_balance,
)
from ccnl_engine.extra_month.days import PlanAccrualDays
from ccnl_engine.extra_month.leave_share import (
    LeaveShare,
    leave_share,
    with_leave_share,
)
from ccnl_engine.extra_month.models import (
    DEFAULT_MONTH_ACCRUAL_RULE,
    ExtraMonthAccrual,
    MonthAccrualRule,
)
from ccnl_engine.extra_month.parental.services import kind_non_accruing
from ccnl_engine.extra_month.qualification.services import (
    non_accruing_days,
    termination_settlements,
    unknown_accrual_days,
)
from ccnl_engine.period.inputs import PeriodInput
from ccnl_engine.period.request.opening_state import with_other_employers
from ccnl_engine.year.competence.run.validators import (
    reject_facts_of_unpaid_runs,
    reject_unknown_runs,
)

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from ccnl_engine.balance.models import PeriodState
    from ccnl_engine.calendar.models import WorkCalendar
    from ccnl_engine.calendar.payment.models import PaymentId
    from ccnl_engine.employment.period.inputs import EmploymentPeriod
    from ccnl_engine.extra_month.parental.models import ParentalLeaveAccrual
    from ccnl_engine.extra_month.parental.services import KindDays
    from ccnl_engine.extra_month.schedule.models import (
        ExtraMonthKind,
        ExtraMonthSchedule,
    )
    from ccnl_engine.irpef.other_income.inputs import CurrentYearTaxFacts
    from ccnl_engine.period.requests import PeriodCalculationRequest
    from ccnl_engine.run.models import PayrollRun, PayrollRunId
    from ccnl_engine.withholding.schedule.models import WithholdingSchedule
    from ccnl_engine.year.competence.inputs import CompetenceYearPlan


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
        kind_days: Days that accrue no rateo of one extra month only.
    """

    schedule: PayrollSchedule
    non_accruing: frozenset[date]
    extra_months: dict[tuple[str, int], ExtraMonthSchedule]
    settlements: dict[str, tuple[ExtraMonthAccrual, ...]]
    accrual_rule: MonthAccrualRule = DEFAULT_MONTH_ACCRUAL_RULE
    unknown_accrual: frozenset[date] = frozenset()
    leave_share: LeaveShare | None = None
    kind_days: KindDays = field(default_factory=dict)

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
) -> YearPlan:
    """Select the runs of the year and the ratei their requests carry.

    The ratei are counted with ``accrual_rule``, the CCNL rule of the year;
    the parental leave days ``parental`` names accrue none of its extra
    months.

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
    stated, unstated = window_days(
        ()
        if plan.opening_state is None
        else plan.opening_state.accrual.extra_month_windows
    )
    non_accruing = non_accruing_days(events) | stated
    unknown_days = unknown_accrual_days(events) | unstated
    kind_days = kind_non_accruing(parental, events)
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
        kind_days=kind_days,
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
    period = plan.employment.employment_period
    extra_sched = year_plan.extra_months.get((run.run_kind, run.month))
    employment = plan.employment_for(run, payment.payment_date)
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

    # A plan opened on a state reads the hours-weighted ratei from the state
    # the run opens with: it holds the opening state's and those of the
    # runs computed since, a December of the year before paid in the same
    # call included.  A plan from scratch weighs its own timeline.
    history = None if plan.opening_state is None else state

    def accrual(
        schedule: ExtraMonthSchedule, year: int, outside: frozenset[date]
    ) -> ExtraMonthAccrual:
        return ExtraMonthAccrual.of(
            schedule,
            year,
            period,
            non_accruing_days=year_plan.without(schedule.kind) | outside,
            rule=year_plan.accrual_rule,
            unknown_days=year_plan.unknown_accrual,
            pattern=plan.employment.work_pattern,
        )

    def scaled(schedule: ExtraMonthSchedule, year: int) -> ExtraMonthAccrual:
        scale = rateo_scale(
            lambda outside: accrual(schedule, year, outside),
            plan.timeline,
            employment,
            prior_weight(history, schedule.kind, year),
        )
        scaled_accrual = replace(accrual(schedule, year, frozenset()), scale=scale)
        return with_leave_share(
            scaled_accrual,
            year_plan.without(schedule.kind),
            year_plan.leave_share,
            plan.employment.work_pattern,
        )

    def settled(s: ExtraMonthAccrual) -> ExtraMonthAccrual:
        def counted(outside: frozenset[date]) -> ExtraMonthAccrual:
            days = year_plan.without(s.kind) | outside
            return replace(
                s,
                months=s.rule.qualifying_months(
                    s.window, ended_on=s.ended_on, non_accruing_days=days
                ),
                day_units=s.rule.day_units(
                    s.window, ended_on=s.ended_on, non_accruing_days=days
                ),
            )

        prior = prior_weight(history, s.kind, s.window.end.year)
        scale = rateo_scale(counted, plan.timeline, employment, prior)
        return with_leave_share(
            replace(s, scale=scale),
            year_plan.without(s.kind),
            year_plan.leave_share,
            plan.employment.work_pattern,
        )

    windows = state.accrual.extra_month_windows
    settlements = tuple(
        with_window_balance(settled(s), windows)
        for s in year_plan.settlements.get(run.run_id, ())
    )
    return period_input.calculation_request(
        extra_month_accrual=(
            with_window_balance(scaled(extra_sched, plan.year), windows)
            if extra_sched is not None
            else None
        ),
        extra_month_settlements=settlements,
        plan_accrual_days=PlanAccrualDays(
            year_plan.non_accruing, year_plan.unknown_accrual
        ),
        month_segments=month_segments(plan.timeline, run),
        withholding_schedule=withholding_schedule,
        uncovered_runs=uncovered,
    )
