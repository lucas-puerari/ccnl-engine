"""The monthly pay a run posts: once per competence month, prorated.

The monthly pay of a competence month is posted once, by the run that
closes the month first:

- the regular run;
- a termination run, when the regular run of its month is not closed in
  the opening state (a termination closes the competence year, so no
  regular run of the month can follow it); when it is, the termination run
  posts no monthly pay;
- never an adjustment run, which corrects a run already closed.

The run that posts it for a month the employment covers only in part pays
the daily quotas of its employed days
(:mod:`~ccnl_engine.compensation.proration.rules`), read from the unpaid-absence
rule of the CCNL (``work_rules.absence_rules``) and, for ``by_hourly``, its
hourly divisor.  Without that rule the month is never paid in full: the pay
chain posts nothing, the ``base_salary`` decision carries no amount and an
incomplete issue makes the result not payable.  Extra-month runs keep their
own chain, scaled by the ratei.

A month outside the months of a vertical part time
(:attr:`~ccnl_engine.employment.fact.inputs.WorkPattern.months`) is not
worked: the run that would post its monthly pay posts nothing, whatever the
CCNL rules (D.Lgs. 81/2015 art. 7 c. 1: the pay is proportioned to the work
done).

A worker of a category the CCNL pays by the hour (``parameters.hourly_pay``)
is paid the chain over the hourly divisor times the ordinary hours worked
(:class:`HourlyBasis`), whatever the days employed: the hours already leave
out the days not employed.  Without the hours the chain posts nothing and the
run has the same ``missing_fact`` blocker as the Prevedi amount per hour.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.agreement.validity.rules import rule_scope
from ccnl_engine.compensation.probation_exit.rules import (
    paid_until,
    probation_unknown,
)
from ccnl_engine.compensation.proration.hourly import HourlyBasis
from ccnl_engine.compensation.proration.hourly_rules import (
    hourly_ratio,
    paid_holiday_hours,
    reject_hourly_absences,
    selected_hourly_rate,
    service_hours,
)
from ccnl_engine.compensation.proration.hourly_rules import (
    hourly_rule as _hourly_rule,
)
from ccnl_engine.compensation.proration.results import FULL_MONTH, RunProration
from ccnl_engine.compensation.proration.rules import MonthProration
from ccnl_engine.run.models import PayrollRun, RunKind
from ccnl_engine.types import present

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.capability.rule.services import Rule
    from ccnl_engine.compensation.probation_exit.models import ProbationExitPay
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.employment.period.inputs import EmploymentPeriod
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["run_proration"]

#: Who posts the monthly pay of an adjustment run's month.
_CORRECTED_RUN = "corrected_run"
_ZERO = Decimal(0)
#: Kinds of run that may post the monthly pay of their month.
_PAYING_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


def _posted_by(request: PeriodCalculationRequest, run_kind: RunKind) -> str | None:
    """Return the run that posts the monthly pay instead of this one.

    Returns:
        ``corrected_run`` for an adjustment, the regular run of the month
        for a termination run after it, ``None`` otherwise.
    """
    if run_kind is RunKind.ADJUSTMENT:
        return _CORRECTED_RUN
    if run_kind is not RunKind.TERMINATION:
        return None
    month = request.period_id
    regular = PayrollRun.regular(month.year, month.month).identifier
    closed = request.opening_state.accrual.competence_runs
    return str(regular) if regular in closed else None


def _unposted(
    request: PeriodCalculationRequest, run_kind: RunKind
) -> RunProration | None:
    """Return the proration of a run that posts no monthly pay, if it is one.

    Returns:
        A proration naming the run that posts the monthly pay, or marking a
        month not worked; ``None`` when the run may post it.
    """
    posted_by = _posted_by(request, run_kind)
    if posted_by is not None:
        return RunProration(span=None, posted_by=posted_by)
    if _idle(request, run_kind):
        return RunProration(span=None, idle=True)
    return None


def _idle(request: PeriodCalculationRequest, run_kind: RunKind) -> bool:
    """Return whether the run would post the pay of a month not worked.

    Returns:
        ``True`` for a regular or termination run of a month outside the
        months of the work pattern; ``False`` for an extra-month run, whose
        rateo already leaves out the months not worked.
    """
    pattern = request.work_pattern
    return (
        run_kind in _PAYING_KINDS
        and pattern is not None
        and not pattern.works_in(request.period_id.month)
    )


def _partial_span(
    request: PeriodCalculationRequest, run_kind: RunKind
) -> tuple[date, date] | None:
    """Return the employed span of a partly employed month the run pays.

    Returns:
        ``None`` for an extra-month run, an untracked employment or a fully
        employed month.
    """
    period: EmploymentPeriod | None = request.employment_period
    month = request.period_id
    if (
        run_kind not in _PAYING_KINDS
        or period is None
        or period.covers_month(month.year, month.month)
    ):
        return None
    return period.span_in_month(month.year, month.month)


def _hourly_basis(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    span: tuple[date, date] | None,
    worker_category: WorkerCategory | None,
) -> RunProration | None:
    """Return the proration of a worker the CCNL pays by the hour.

    Returns:
        The hours and divisor with the ``hourly_pay`` and divisor rules;
        ``None`` for a worker paid by the month.
    """
    spec = ccnl.parameters.hourly_pay
    if spec is None:
        return None
    selected = (
        selected_hourly_rate(spec, request.roles, request.level_code)
        if spec.rates
        else None
    )
    if selected is None and worker_category not in spec.categories:
        return None
    reject_hourly_absences(request)
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    month = request.period_id
    day = date(month.year, month.month, 1)
    with rule_scope(ruleset=ccnl.meta.ccnl_id, feature="base_salary"):
        divisor = ccnl.parameters.hourly_divisor.value_at(day)
        rate = None if selected is None else selected.rate.value_at(day)
    ratio = hourly_ratio(request.weekly_hours, request.full_time_weekly_hours)
    divisor *= ratio
    hours, minimum = service_hours(request, spec if selected else None, name)
    period = None if selected is None else present(selected.rate.period_at(day))
    provenance = (
        spec.provenance
        if period is None or period.provenance is None
        else period.provenance
    )
    pay: Rule = (
        f"{name}:hourly_pay"
        if selected is None
        else f"{name}:hourly_pay.rates[{selected.role},{selected.level}]",
        provenance,
    )
    holiday_hours, holiday_rule = paid_holiday_hours(request, spec, ratio, name)
    elements = request.hourly_pay_elements
    return RunProration(
        span=span,
        rules=(pay, _hourly_rule(ccnl, name, day)[1], *holiday_rule, *minimum),
        source=provenance.location,
        hourly=HourlyBasis(
            hours,
            divisor,
            holiday_hours,
            None if rate is None else rate + (elements or _ZERO),
            elements_unknown=rate is not None and elements is None,
        ),
    )


def _exit_rule(
    clause: ProbationExitPay | None, name: str, until: date | None
) -> tuple[Rule, ...]:
    if clause is None or until is None:
        return ()
    return ((f"{name}:work_rules.probation_exit", clause.provenance),)


def _whole_month(span: tuple[date, date]) -> bool:
    first, last = span
    return first.day == 1 and (last + timedelta(days=1)).day == 1


def run_proration(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    run_kind: RunKind,
    worker_category: WorkerCategory | None = None,
) -> RunProration:
    """Return the proration of the run of ``request``.

    Returns:
        A proration that posts no monthly pay when another run posts it or
        the month is not worked;
        the hourly basis of a worker paid by the hour on a run that posts
        the monthly pay; :data:`FULL_MONTH` unless the run pays a partly
        employed month.
    """
    unposted = _unposted(request, run_kind)
    if unposted is not None:
        return unposted
    span = _partial_span(request, run_kind)
    by_hour = (
        _hourly_basis(request, ccnl, span, worker_category)
        if run_kind in _PAYING_KINDS
        else None
    )
    if by_hour is not None:
        return by_hour
    if span is None:
        return FULL_MONTH
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    work_rules = ccnl.work_rules
    rules = None if work_rules is None else work_rules.absence_rules
    if work_rules is None or rules is None:
        return RunProration(span=span)
    provenance = rules.provenance
    absence: Rule = (f"{name}:work_rules.absence_rules", provenance)
    source = None if provenance is None else provenance.location
    exit_pay = work_rules.probation_exit
    period = request.employment_period
    until = paid_until(exit_pay, period, span[1])
    notice = probation_unknown(exit_pay, period, span[1])
    cited = (absence, *_exit_rule(exit_pay, name, until))
    paid = (span[0], until or span[1])
    if rules.daily_divisor_method is not DailyDivisorMethod.BY_HOURLY:
        return RunProration(
            span=span,
            proration=MonthProration.of(
                rules.daily_divisor_method,
                paid,
                absent_past_half=worker_category in rules.half_month_categories
                or _whole_month(paid),
            ),
            rules=cited,
            source=source,
            paid_until=until,
            notice=notice,
        )
    divisor, hourly = _hourly_rule(ccnl, name, span[0])
    return RunProration(
        span=span,
        proration=MonthProration.of(
            rules.daily_divisor_method,
            paid,
            hourly_divisor=divisor,
            daily_hours=rules.daily_hours,
        ),
        rules=(*cited, hourly),
        source=source,
        paid_until=until,
        notice=notice,
    )
