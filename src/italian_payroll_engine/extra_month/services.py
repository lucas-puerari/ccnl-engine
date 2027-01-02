"""Extra-month rateo of a run: what an extra-month run pays of a monthly pay.

An extra-month run pays its accrued share of a monthly pay: the months of
the 12 ending in the payment month that qualify under the CCNL rule, with
the CCNL fraction of that extra month.  The ratei paid at termination are
selected in :mod:`._extra_month_qualification` and paid by
:mod:`._extra_month_settlement`.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.calendar.services import standard_calendar
from italian_payroll_engine.compensation.fixed_term.rules import covers
from italian_payroll_engine.compensation.home_work.rules import home_work_clause
from italian_payroll_engine.compensation.hourly.inclusive.rules import all_inclusive
from italian_payroll_engine.compensation.intermittent.rules import intermittent_clause
from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import (
    window_days,
    window_scale,
)
from italian_payroll_engine.extra_month.balance.rules import (
    window_matured,
    with_window_balance,
)
from italian_payroll_engine.extra_month.liquidation.rules import (
    disciplinary_exit,
)
from italian_payroll_engine.extra_month.probation.rules import excludes_ordinary
from italian_payroll_engine.extra_month.qualification.services import (
    worker_accrual_rule,
    worker_probation_exit,
)
from italian_payroll_engine.extra_month.reduced_pay.rules import with_reduced_pay
from italian_payroll_engine.extra_month.reduced_pay.services import reduced_shares
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.extra_month.schedule.rules import check_accrual_month
from italian_payroll_engine.sickness.cumulation.worker.models import worker_facts

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.run.models import PayrollRun

__all__ = ["run_accrual", "run_fraction", "run_schedule"]


def run_accrual(
    request: PeriodCalculationRequest, ccnl: CCNL, competence: date
) -> ExtraMonthAccrual | None:
    """Return the rateo an extra-month run pays.

    Args:
        request: The period request.  Its ``extra_month_accrual`` is used
            when given; otherwise an extra-month run counts its rateo from
            ``employment_period`` over the 12 months ending in the run month,
            with the CCNL fraction of that extra month and the CCNL
            month-qualification rule; the months its ``work_pattern`` does
            not work accrue nothing.
        ccnl: The contract, whose standard calendar gives the fraction.
        competence: Date the CCNL entitlement is read at.

    Returns:
        The accrual of an extra-month run, ``None`` for any other run.
    """
    run = request.run
    if run is None or run.run_kind not in {k.value for k in ExtraMonthKind}:
        return None
    kind = ExtraMonthKind(run.run_kind.value)
    accrual = request.extra_month_accrual
    if accrual is None:
        accrual = _standalone_accrual(request, ccnl, competence, kind, run)
    if _thirteenth_forfeited(request, ccnl, kind) or excludes_ordinary(
        worker_probation_exit(request, ccnl), kind
    ):
        return replace(
            accrual,
            months=0,
            day_units=Decimal(0),
            partial_months=0,
            undetermined=False,
        )
    return accrual


def _thirteenth_forfeited(
    request: PeriodCalculationRequest, ccnl: CCNL, kind: ExtraMonthKind
) -> bool:
    """Apply forfeiture only once the disciplinary dismissal has occurred.

    Returns:
        Whether the current extra-month payment is forfeited, not recovered.
    """
    period = request.employment_period
    day = None if period is None else period.ended_on
    return (
        kind is ExtraMonthKind.THIRTEENTH
        and day is not None
        and day <= request.payment_date
        and disciplinary_exit(ccnl, period) is True
    )


def _standalone_accrual(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    competence: date,
    kind: ExtraMonthKind,
    run: PayrollRun,
) -> ExtraMonthAccrual:
    """Validate the calendar and count a standalone extra-month run.

    Returns:
        The accrual before any probation exit exclusion.

    Raises:
        InvalidInputError: For an extra-month run, without its stated
            ``extra_month_accrual``, of an extra month the CCNL does not grant
            in the year (a quattordicesima of Federmeccanica), or of a month
            that does not end the accrual of the clause: nothing is paid or
            recorded.
    """
    _reject_folded(request, ccnl, kind)
    standard = standard_calendar(ccnl, run.year, competence, request.employment_period)
    extra = next((s for s in standard.extra_months if s.kind is kind), None)
    if extra is None:
        msg = (
            f"the CCNL {ccnl.meta.ccnl_id} grants no {kind.value} in {run.year}: "
            "an extra month of an individual or company agreement is paid by a "
            "plan with a CalendarOverride (more_favourable_treatment) or with "
            "the extra_month_accrual of the request"
        )
        raise InvalidInputError(msg, field="run", feature="extra_month")
    check_accrual_month(ccnl, kind, run.year, run.month, field="run")
    clause = ccnl.parameters.fourteenth_accrual
    if (
        kind is ExtraMonthKind.FOURTEENTH
        and clause is not None
        and clause.advance_payment_month is not None
    ):
        if run.month != extra.payment_month:
            msg = (
                f"the employment's fourteenth is payable in month {extra.payment_month}"
            )
            raise InvalidInputError(msg, field="run", feature="extra_month")
        schedule = extra
    else:
        schedule = run_schedule(kind, run.month, extra.max_fraction)
    windows = request.opening_state.accrual.extra_month_windows
    stated, unstated = window_days(windows)
    own = frozenset(
        d for w in windows if w.kind is kind for d in w.kind_non_accruing_days
    )
    counted = ExtraMonthAccrual.of(
        schedule,
        run.year,
        request.employment_period,
        non_accruing_days=stated | own,
        rule=worker_accrual_rule(ccnl, request.level_code, request.category),
        unknown_days=unstated,
        pattern=request.work_pattern,
    )
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    ratio = Decimal(1) if hours is None or full is None else hours.value / full.value
    matured = window_matured(counted, windows)
    scale = window_scale(windows, kind, run.year, ratio, matured)
    balanced = replace(with_window_balance(counted, windows), scale=scale)
    reduced = ccnl.parameters.thirteenth_reduced_pay
    if kind is not ExtraMonthKind.THIRTEENTH or reduced is None or not reduced.enabled:
        return balanced
    return with_reduced_pay(
        balanced,
        reduced_shares(
            ccnl,
            request.events,
            request.level_code,
            worker=worker_facts(request, load_national_holidays()),
            recorded=request.opening_state.accrual.sickness_episodes,
        ),
        stated | own,
        request.thirteenth_reduced_ratei or Decimal(0),
    )


def _reject_folded(
    request: PeriodCalculationRequest, ccnl: CCNL, kind: ExtraMonthKind
) -> None:
    """Refuse an extra month the CCNL pays in a percentage on the hours.

    Raises:
        OutOfScopeError: For a worker paid by the fixed-term pay of the
            CCNL (operai agricoli OTD: in the terzo elemento) or by its
            intermittent pay (Studi art. 58: with the hours), and for a home
            worker (Comunicazione art. 54: with the tariffs).
    """
    if home_work_clause(ccnl, request.roles) is not None:
        msg = f"'{ccnl.meta.ccnl_id}' pays a home worker no {kind.value} of its own"
        raise OutOfScopeError(
            msg,
            reason="extra_month_in_percentage",
            feature="base_salary",
            ruleset=ccnl.meta.ccnl_id,
            remediation=(
                "Do not run the extra month: the percentage paid with each run "
                "(home_work.indirect_share) stands for it."
            ),
        )
    level = next((lv for lv in ccnl.levels if lv.code == request.level_code), None)
    category = request.category or (None if level is None else level.category)
    if (
        covers(ccnl, category, request.contract_type)
        or all_inclusive(ccnl, request.roles, request.level_code)
        or intermittent_clause(ccnl, request.roles) is not None
    ):
        msg = f"'{ccnl.meta.ccnl_id}' pays this worker's {kind.value} in a percentage"
        raise OutOfScopeError(
            msg,
            reason="extra_month_in_percentage",
            feature="base_salary",
            ruleset=ccnl.meta.ccnl_id,
            remediation="Do not run the extra month: the hours already pay it.",
        )


def run_schedule(
    kind: ExtraMonthKind, payment_month: int, max_fraction: Decimal
) -> ExtraMonthSchedule:
    """Return the schedule of an extra month paid in ``payment_month``.

    Returns:
        The schedule whose accrual window is the 12 months ending in the
        payment month.
    """
    return ExtraMonthSchedule(
        kind=kind,
        name=kind.value,
        payment_month=payment_month,
        accrual_window_start_month=payment_month % 12 + 1,
        max_fraction=max_fraction,
    )


def run_fraction(accrual: ExtraMonthAccrual | None) -> Decimal:
    """Return the share of a monthly pay the run pays.

    Args:
        accrual: The rateo of an extra-month run from :func:`run_accrual`,
            ``None`` for any other run.

    Returns:
        ``1`` for a regular run, the accrued fraction for an extra run.
    """
    return Decimal(1) if accrual is None else accrual.fraction
