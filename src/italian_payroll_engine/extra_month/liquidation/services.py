"""Extra-month ratei liquidated at the termination on a single run.

A year plan passes the ratei each run liquidates.  A run computed on its own
(``PeriodCalculationRequest.extra_month_settlements`` left ``None``) derives
them from the CCNL calendar with the same rule
(:func:`~italian_payroll_engine.extra_month.qualification.\
services.termination_settlements`): the
run that pays the termination month
liquidates every extra month whose next payment falls outside the
employment, so chained runs pay what the year plan pays.  An extra-month run
those ratei cover is refused: it would pay them a second time.

Two cases a run computed on its own cannot settle, each an issue that
blocks payment: an extra month of the window already paid by an earlier
run of the state (only the residual would be due, and the state does not
record the amount paid), and the absences of the earlier months of the
window, which suspend the accrual but are not in the state.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.calendar.services import effective_calendar
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.balance.models import (
    absences_unknown,
    window_days,
)
from italian_payroll_engine.extra_month.balance.rules import with_weighted_balance
from italian_payroll_engine.extra_month.leave_share.rules import (
    leave_share,
    maternity_share,
)
from italian_payroll_engine.extra_month.liquidation.rules import (
    disciplinary_exit,
    disciplinary_on_or_after_exit,
    excluding_thirteenth,
)
from italian_payroll_engine.extra_month.liquidation.weight.rules import (
    run_ratio,
    weighted_settlements,
)
from italian_payroll_engine.extra_month.monthly.services import run_ratei
from italian_payroll_engine.extra_month.parental.services import (
    kind_non_accruing,
    with_maternity,
    with_recorded,
)
from italian_payroll_engine.extra_month.qualification.services import (
    run_non_accruing_days,
    termination_settlements,
    unknown_accrual_days,
    worker_accrual_rule,
)
from italian_payroll_engine.extra_month.reduced_pay.rules import with_reduced_pay
from italian_payroll_engine.extra_month.reduced_pay.services import reduced_shares
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.schedule.rules import (
    extra_payment_date,
    settlement_payment_date,
)
from italian_payroll_engine.run.models import (
    PayrollRun,
    PayrollRunId,
    RunKind,
    run_identifier,
)
from italian_payroll_engine.sickness.cumulation.worker.models import worker_facts

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.calendar.models import WorkCalendar
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["ABSENCES_UNKNOWN", "run_settlements", "settlement_issues"]

#: The ratei liquidated count the absences of the run only.
ABSENCES_UNKNOWN = "termination_window_absences_unknown"

_EXTRA_MONTHS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def run_settlements(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> tuple[ExtraMonthAccrual, ...]:
    """Return the ratei the run liquidates at the termination.

    Args:
        request: The period request.  Its ``extra_month_settlements`` are
            used when given; ``None`` derives them from the CCNL calendar.
        ccnl: The contract, whose calendar and accrual rule count the ratei.

    Returns:
        The ratei of the extra months the run liquidates: on the regular run
        of the termination month, or on a termination run of that month
        when its regular run is not closed; those of the month alone on a run
        paid by consent (:func:`run_ratei`); empty on any other run.
    A standalone extra-month run cannot pay installments settled on termination.
    """
    if request.extra_month_settlements is not None:
        return excluding_thirteenth(
            request.extra_month_settlements,
            disciplinary_on_or_after_exit(request, ccnl),
        )
    month = request.period_id
    run_id = run_identifier(request.run, month.year, month.month)
    period = request.employment_period
    ended_on = None if period is None else period.ended_on
    monthly = run_ratei(request, ccnl)
    if ended_on is None or ended_on.year != run_id.year:
        return monthly
    calendar = effective_calendar(ccnl, run_id.year, None, period)
    state = request.opening_state
    windows = state.accrual.extra_month_windows
    stated, unstated = window_days(windows)
    non_accruing = run_non_accruing_days(request, ccnl) | stated
    clause = ccnl.parameters.parental_leave_accrual
    lost = kind_non_accruing(clause, request.events)
    own = with_recorded(with_maternity(lost, ccnl, request.events), windows)
    rule = worker_accrual_rule(
        ccnl,
        request.level_code,
        request.category,
        apprentice=isinstance(request.contract_type, Apprentice),
    )
    settled = termination_settlements(
        calendar,
        period,
        non_accruing,
        rule,
        unknown_days=unknown_accrual_days(request.events, ccnl, request) | unstated,
        pattern=request.work_pattern,
        kind_days=own,
        payment_dates=_extra_payment_dates(ccnl, calendar, request.payment_date.day),
    )
    regular = PayrollRun.regular(run_id.year, ended_on.month).identifier
    share = leave_share(maternity_share(ccnl), request.events)

    def days(kind: ExtraMonthKind) -> frozenset[date]:
        return non_accruing | own.get(kind, frozenset())

    due = excluding_thirteenth(settled[str(regular)], disciplinary_exit(ccnl, period))
    accruals = weighted_settlements(due, request, days, share)
    reduced_clause = ccnl.parameters.thirteenth_reduced_pay
    if reduced_clause is not None and reduced_clause.enabled:
        shares = reduced_shares(
            ccnl,
            request.events,
            request.level_code,
            worker=worker_facts(request, load_national_holidays()),
            recorded=state.accrual.sickness_episodes,
        )
        accruals = tuple(
            with_reduced_pay(
                accrual,
                shares,
                days(accrual.kind),
                request.thirteenth_reduced_ratei or Decimal(0),
            )
            if accrual.kind is ExtraMonthKind.THIRTEENTH
            else accrual
            for accrual in accruals
        )
    if run_id.kind in _EXTRA_MONTHS:
        _check_not_settled(run_id, accruals, ended_on.month)
    if run_id.month != ended_on.month or not _pays_month(request, run_id, regular):
        return monthly
    paid = _paid_early(request, ended_on.month, accruals)
    return tuple(
        with_weighted_balance(accrual, windows, state, run_ratio(request))
        for accrual in accruals
        if accrual.kind not in paid
    )


def settlement_issues(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    settlements: tuple[ExtraMonthAccrual, ...],
) -> tuple[CalculationIssue, ...]:
    """Return the issues of the ratei a run computed on its own liquidates.

    Args:
        request: The period request.
        ccnl: The contract.
        settlements: The ratei :func:`run_settlements` returned.

    Returns:
        An incomplete issue per extra month of the window an earlier run
        already paid, by the name of its kind, and a provisional issue when
        the window holds months closed before this run, whose suspending
        absences the state does not record; empty when a year plan passed
        the ratei.
    """
    if request.extra_month_settlements is not None:
        return ()
    period = request.employment_period
    ended_on = None if period is None else period.ended_on
    month = request.period_id
    if ended_on is None or month.month != ended_on.month:
        return ()
    year = ended_on.year
    regular = PayrollRun.regular(year, ended_on.month).identifier
    calendar = effective_calendar(ccnl, year, None, period)
    settled = termination_settlements(
        calendar,
        period,
        run_non_accruing_days(request, ccnl),
        worker_accrual_rule(
            ccnl,
            request.level_code,
            request.category,
            apprentice=isinstance(request.contract_type, Apprentice),
        ),
        pattern=request.work_pattern,
        payment_dates=_extra_payment_dates(ccnl, calendar, request.payment_date.day),
    ).get(str(regular), ())
    settled = excluding_thirteenth(settled, disciplinary_exit(ccnl, period))
    run_id = run_identifier(request.run, month.year, month.month)
    if not settled or not _pays_month(request, run_id, regular):
        return ()
    paid = _paid_early(request, ended_on.month, settled)
    reconciled = {
        w.kind
        for w in request.opening_state.accrual.extra_month_windows
        if w.payment_year == year and w.advance is not None
    }
    issues = tuple(
        _paid_issue(kind.value)
        for kind in sorted(paid - reconciled, key=lambda k: k.value)
    )
    if absences_unknown(request.opening_state.accrual, settlements, ended_on):
        issues += (_absences_issue(),)
    return issues


def _extra_payment_dates(
    ccnl: CCNL, calendar: WorkCalendar, day: int
) -> dict[str, date]:
    """Return the payment date of each extra month of this year.

    Returns:
        Dates by extra-month kind: the CCNL day, else ``day`` of the
        payment month (:func:`extra_payment_date`).
    """
    return {
        extra.kind.value: settlement_payment_date(
            ccnl,
            extra.kind.value,
            extra.payment_month,
            extra_payment_date(
                ccnl, extra.kind.value, calendar.year, extra.payment_month, day
            ),
        )
        for extra in calendar.extra_months
    }


def _window_months(payment_month: int, ended_month: int) -> range:
    """Return the months of the termination year in the liquidated window.

    Returns:
        The months up to the termination month that the window of the
        extra month's next payment covers.
    """
    first = payment_month + 1 if payment_month < ended_month else 1
    return range(first, ended_month + 1)


def _paid_early(
    request: PeriodCalculationRequest,
    ended_month: int,
    accruals: tuple[ExtraMonthAccrual, ...],
) -> frozenset[ExtraMonthKind]:
    """Return the kinds of the accruals an earlier closed run already paid.

    Returns:
        The kinds with a closed extra-month run of the termination year
        inside the window the termination liquidates.
    """
    year = request.period_id.year
    closed = request.opening_state.accrual.competence_runs
    paid: set[ExtraMonthKind] = set()
    for accrual in accruals:
        months = _window_months(accrual.window.end.month, ended_month)
        if any(
            r.kind.value == accrual.kind.value and r.year == year and r.month in months
            for r in closed
        ):
            paid.add(accrual.kind)
    return frozenset(paid)


def _paid_issue(kind: str) -> CalculationIssue:
    return CalculationIssue(
        code="extra_month_paid_before_termination",
        capability="base_salary",
        message=(
            f"a {kind} run closed earlier in the window already paid ratei the "
            "termination liquidates; the state does not record its amount, so "
            "the residual is not computed: settle the window with a "
            "CompetenceYearPlan or outside the engine"
        ),
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.RULE,
    )


def _absences_issue() -> CalculationIssue:
    return CalculationIssue(
        code=ABSENCES_UNKNOWN,
        capability="base_salary",
        message=(
            "the ratei liquidated at the termination count the absences of this "
            "run only: those of the earlier months of the window, which can "
            "suspend the accrual, are not in the opening state; compute the "
            "employment with a CompetenceYearPlan to count them"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.RULE,
    )


def _pays_month(
    request: PeriodCalculationRequest, run_id: PayrollRunId, regular: PayrollRunId
) -> bool:
    """Return whether the run pays its month: the one that liquidates ratei.

    Returns:
        ``True`` for the regular run, and for a termination run when the
        regular run of the month is not closed.
    """
    if run_id.kind is RunKind.REGULAR:
        return True
    closed = request.opening_state.accrual.competence_runs
    return run_id.kind is RunKind.TERMINATION and regular not in closed


def _check_not_settled(
    run_id: PayrollRunId, accruals: tuple[ExtraMonthAccrual, ...], ended_month: int
) -> None:
    """Refuse an extra-month run whose ratei the termination month liquidates.

    Raises:
        InvalidInputError: When ``run_id`` is at or after the termination
            month and its kind is among ``accruals``.
    """
    kinds = {accrual.kind.value for accrual in accruals}
    if run_id.month < ended_month or run_id.kind.value not in kinds:
        return
    msg = (
        f"run '{run_id}' pays the {run_id.kind} ratei the employment liquidates "
        f"on the run of its termination month ({ended_month:02d}): compute that "
        "run, which pays them as extra-month earnings"
    )
    raise InvalidInputError(msg, field="PayrollRun.run_kind", feature="payroll_run")
