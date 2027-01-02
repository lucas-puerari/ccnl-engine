"""The monthly pay a run posts: once per competence month, prorated.

The monthly pay of a competence month is posted once, by the run that
closes the month first:

- the regular run;
- a termination run, when the regular run of its month is not closed in
  the opening state (a termination closes the competence year, so no
  regular run of the month can follow it); when it is, the termination run
  posts no monthly pay;
- never an adjustment run, which corrects a run already closed.

When a monthly paid worker misses no scheduled working day at either end
of the month, the run pays the whole month. The ``by_30`` method always uses
commercial calendar days, including holidays and rest days, at hire and exit.
Without explicit weekday hours a rota also keeps the daily quotas.
For a prorated month the daily quotas of the employed days
(:mod:`~italian_payroll_engine.compensation.proration.rules`) come from the
unpaid-absence
rule of the CCNL (``work_rules.absence_rules``) and, for ``by_hourly``, its
hourly divisor.  Without that rule the month is never paid in full: the pay
chain posts nothing, the ``base_salary`` decision carries no amount and an
incomplete issue makes the result not payable.  Extra-month runs keep their
own chain, scaled by the ratei.

A month outside the months of a vertical part time
(:attr:`~italian_payroll_engine.employment.fact.inputs.WorkPattern.months`) is not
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

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.compensation.duties.rules import duties_rules
from italian_payroll_engine.compensation.home_work.policies import home_work_basis
from italian_payroll_engine.compensation.probation_exit.rules import (
    clause_pay_end,
    owed_clause,
    paid_until,
    probation_unknown,
)
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.compensation.proration.hourly.rules import (
    hourly_ratio,
    paid_holiday_hours,
    paid_hourly_rate,
    reject_deducted_absences,
    selected_hourly_rate,
    service_hours,
)
from italian_payroll_engine.compensation.proration.hourly.rules import (
    hourly_rule as _hourly_rule,
)
from italian_payroll_engine.compensation.proration.month.services import (
    counted_month,
    covers_working_days,
)
from italian_payroll_engine.compensation.proration.policies import (
    PAYING_KINDS,
    partial_span,
    unposted,
)
from italian_payroll_engine.compensation.proration.results import (
    FULL_MONTH,
    RunProration,
)
from italian_payroll_engine.compensation.proration.rules import MonthProration
from italian_payroll_engine.compensation.service_percentage.policies import (
    percentage_basis,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.absence.models import AbsenceRules
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.compensation.probation_exit.models import (
        ProbationExitPay,
    )
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["run_proration"]

_ZERO = Decimal(0)
_HALF = Decimal("0.5")
_MIDDLE = 15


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
    if selected is None and not spec.pays_by_hour(worker_category, request.level_code):
        return None
    if selected is None and spec.month is not None:
        return counted_month(request, ccnl, spec.month, span)
    reject_deducted_absences(request, "PeriodFacts.ordinary_hours_worked")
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
    paid, rise = paid_hourly_rate(rate, request, spec, name)
    return RunProration(
        span=span,
        rules=(pay, _hourly_rule(ccnl, name, day)[1], *rise, *holiday_rule, *minimum),
        source=provenance.location,
        hourly=HourlyBasis(
            hours,
            divisor,
            holiday_hours,
            paid,
            elements_unknown=rate is not None and request.hourly_pay_elements is None,
            in_cents=printed.allowances if (printed := spec.printed_hour) else None,
        ),
    )


def _probation_exit(
    work_rules: CCNLWorkRules, request: PeriodCalculationRequest
) -> ProbationExitPay | None:
    """Return the probation clause of the sub-sector, or of the contract.

    Returns:
        The clause that binds the employer of ``request``, if any.
    """
    employer = getattr(request, "employer", None)
    sector = work_rules.subsector_rules.get(getattr(employer, "subsector", None) or "")
    if sector is not None and sector.probation_exit is not None:
        return sector.probation_exit
    return work_rules.probation_exit


def _exit_clause(
    clause: ProbationExitPay | None, request: PeriodCalculationRequest
) -> ProbationExitPay | None:
    """Return the clause unless it leaves the apprentice out.

    Returns:
        ``clause``, ``None`` for an apprentice it is not for.
    """
    if clause is None or clause.apprentices:
        return clause
    return None if isinstance(request.contract_type, Apprentice) else clause


def _exit_rule(
    clause: ProbationExitPay | None, name: str, until: date | None
) -> tuple[Rule, ...]:
    if clause is None or until is None:
        return ()
    return ((f"{name}:work_rules.probation_exit", clause.provenance),)


def _clause_quota(
    prorated: MonthProration | None, clause: ProbationExitPay | None, until: date | None
) -> MonthProration | None:
    """Return the quota of a probation clause that pays shares of the month.

    Returns:
        The half of the month to the 15th and the whole of it to its end;
        ``prorated`` under any other clause.
    """
    if prorated is None or until is None or clause is None or not clause.month_shares:
        return prorated
    return prorated.paying(_HALF if until.day == _MIDDLE else Decimal(1))


def _whole_month(span: tuple[date, date]) -> bool:
    first, last = span
    return first.day == 1 and (last + timedelta(days=1)).day == 1


def _scheduled_month(
    table: RunProration,
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    worker_category: WorkerCategory | None,
) -> RunProration:
    """Keep the monthly pay if only non-working dates lie outside employment.

    Returns:
        The proration with full pay for a covered schedule, or the unchanged
        quota, including any specific agreement treatment.
    """
    span, quota = table.span, table.proration
    if span is None or quota is None or quota.method is DailyDivisorMethod.BY_30:
        return table
    rules = present(present(ccnl.work_rules).absence_rules)
    if worker_category in rules.half_month_categories:
        return table
    pattern = request.work_pattern
    explicit = pattern is not None and pattern.weekday_hours is not None
    if request.rota is not None and not explicit:
        return table
    if not covers_working_days(request, ccnl, span):
        return table
    notice = None
    if (
        not quota.full
        and not explicit
        and request.full_time_week_days is None
        and not covers_working_days(request, ccnl, span, week_days=6)
    ):
        notice = CalculationIssue(
            code="missing_fact",
            capability="base_salary",
            message=(
                "the run pays the whole month on the default five-day week, "
                "but a six-day week would leave a working day outside employment; "
                "state Employment.full_time_week_days"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.FACT,
            fact="full_time_week_days",
            blocks=False,
        )
    return replace(table, schedule_covered=True, notice=notice)


def run_proration(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    run_kind: RunKind,
    worker_category: WorkerCategory | None = None,
) -> RunProration:
    """Return the proration of the run of ``request``.

    Returns:
        That of :func:`_table_proration`; on a run that posts the monthly
        pay of a worker paid by the service percentage or at home by the piece,
        with what the worker received in place of the pay of the table.
    """
    table = _table_proration(request, ccnl, run_kind, worker_category)
    duties = duties_rules(request, ccnl)
    table = replace(table, rules=(*table.rules, *duties)) if duties else table
    if run_kind not in PAYING_KINDS or not table.posts_pay:
        return table
    day = date(request.period_id.year, request.period_id.month, 1)
    home = home_work_basis(request, ccnl, day, worker_category)
    basis = home or percentage_basis(request, ccnl, day, table.apply)
    if basis is None:
        return _scheduled_month(table, request, ccnl, worker_category)
    clause = "service_percentage" if home is None else "home_work"
    provenance = present(getattr(ccnl.parameters, clause)).provenance
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    return replace(
        table,
        rules=((f"{name}:{clause}", provenance), *table.rules),
        source=provenance.location,
        hourly=basis,
    )


def _month_quota(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    rules: AbsenceRules,
    name: str,
    paid: tuple[date, date],
    *,
    half_month: bool,
    probation: bool,
) -> tuple[MonthProration | None, tuple[Rule, ...]]:
    """Count the paid span, including any extension for a probation exit.

    Returns:
        The daily or hourly quotas and any additional divisor rule. A
        probation clause paying a whole month needs no hourly divisor.
    """
    whole = _whole_month(paid)
    if rules.daily_divisor_method is not DailyDivisorMethod.BY_HOURLY:
        return MonthProration.of(
            rules.daily_divisor_method,
            paid,
            absent_past_half=half_month or whole,
            rest_day=request.weekly_rest_day.number,
        ), ()
    if probation and whole:
        return MonthProration.of(DailyDivisorMethod.BY_30, paid), ()
    if rules.part_month_thirtieths is not None:
        clause = f"{name}:work_rules.absence_rules.part_month_thirtieths"
        return MonthProration.of(DailyDivisorMethod.BY_30, paid), (
            (clause, rules.part_month_thirtieths),
        )
    divisor, hourly = _hourly_rule(ccnl, name, paid[0])
    prorated = MonthProration.of(
        rules.daily_divisor_method,
        paid,
        hourly_divisor=divisor,
        daily_hours=rules.daily_hours,
        less_hours=rules.part_month_less_hours,
        rest_day=request.weekly_rest_day.number,
    )
    return prorated, (hourly,)


def _table_proration(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    run_kind: RunKind,
    worker_category: WorkerCategory | None,
) -> RunProration:
    """Return the proration of a worker paid by the table or by the hour.

    Returns:
        A proration that posts no monthly pay when another run posts it or
        the month is not worked;
        the hourly basis of a worker paid by the hour on a run that posts
        the monthly pay; :data:`FULL_MONTH` unless the run pays a partly
        employed month.
    """
    other = unposted(request, run_kind)
    if other is not None:
        return other
    span = partial_span(request, run_kind)
    by_hour = (
        _hourly_basis(request, ccnl, span, worker_category)
        if run_kind in PAYING_KINDS
        else None
    )
    if by_hour is not None:
        return by_hour
    if span is None:
        return FULL_MONTH
    return _daily_basis(request, ccnl, span, worker_category)


def _daily_basis(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    span: tuple[date, date],
    worker_category: WorkerCategory | None,
) -> RunProration:
    """Price the employed days, including any probation exit clause.

    Returns:
        The table proration, with a probation notice only if the clause
        could change the share of the monthly pay.
    """
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    work_rules = ccnl.work_rules
    rules = None if work_rules is None else work_rules.absence_rules
    if work_rules is None or rules is None:
        return RunProration(span=span)
    provenance = rules.provenance
    absence: Rule = (f"{name}:work_rules.absence_rules", provenance)
    source = None if provenance is None else provenance.location
    period, roles = request.employment_period, request.roles
    exit_pay = owed_clause(
        _exit_clause(_probation_exit(work_rules, request), request),
        period,
        span[1],
        request.level_code,
        worker_category,
        roles,
    )
    until = paid_until(exit_pay, period, span[1], worker_category, roles)
    notice = probation_unknown(
        exit_pay, period, span[1], worker_category, roles, level=request.level_code
    )
    cited = (absence, *_exit_rule(exit_pay, name, until))
    half_month = worker_category in rules.half_month_categories
    prorated, hourly = _month_quota(
        request,
        ccnl,
        rules,
        name,
        (span[0], until or span[1]),
        half_month=half_month,
        probation=until is not None,
    )
    prorated = _clause_quota(prorated, exit_pay, until)
    if notice is not None and prorated is not None:
        assumed = clause_pay_end(present(exit_pay), span[1])
        alternative, _ = _month_quota(
            request,
            ccnl,
            rules,
            name,
            (span[0], assumed),
            half_month=half_month,
            probation=True,
        )
        other = present(_clause_quota(alternative, exit_pay, assumed))
        if (
            prorated.full
            or other.units * prorated.divisor == prorated.units * other.divisor
        ):
            notice = None
    codes = () if exit_pay is None or until is None else exit_pay.employed_days_only
    employed = None
    if codes:
        employed, _ = _month_quota(
            request, ccnl, rules, name, span, half_month=half_month, probation=False
        )
    return RunProration(
        span=span,
        proration=prorated,
        rules=(*cited, *hourly),
        source=source,
        paid_until=until,
        notice=notice,
        employed=employed,
        employed_codes=codes,
    )
