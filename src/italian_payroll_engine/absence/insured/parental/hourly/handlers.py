"""Handler of a parental leave taken by the hour: deduction and indemnity.

As the leave by the day (:mod:`~italian_payroll_engine.absence.insured.parental.\
handlers`), the run deducts the hours of its month as an unpaid absence,
out of the INPS and TFR bases, at the CCNL hourly base of their day
(:mod:`~italian_payroll_engine.absence.insured.hours.rules`), and pays back the INPS
indemnity, half the daily base at the rate of each day (art. 34 c. 1 D.Lgs.
151/2001; INPS circ. 152/2015 par. 2.2).  A collective rule on the hours
that make a day of leave prevails over the general criterion of art. 32 c.
1-ter: the CCNL hours in force on the first day of leave make the days of
leave (``work_rules.parental_hourly``). If no contract rule is recorded,
the run explains that it uses the general criterion.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.base.rules import leave_base, run_daily_base
from italian_payroll_engine.absence.insured.handlers import _decision, _span
from italian_payroll_engine.absence.insured.hours.rules import hours_pay
from italian_payroll_engine.absence.insured.issue.rules import no_quota, not_modelled
from italian_payroll_engine.absence.insured.parental.handlers import (
    PARENTAL,
    PARENTAL_BASE_UNKNOWN,
    PARENTAL_INCOME_LIMITATION,
    _cohort_issue,
    _stated,
)
from italian_payroll_engine.absence.insured.parental.hourly.agreement.validators import (  # noqa: E501
    agreement_issue,
)
from italian_payroll_engine.absence.insured.parental.hourly.rules import (
    allocate_hours,
    hourly_top_up,
    hours_indemnity,
)
from italian_payroll_engine.absence.insured.parental.income.rules import (
    income_check,
)
from italian_payroll_engine.absence.insured.parental.parent.rules import (
    parent_issues,
    top_up_of_parent,
)
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    rule_for_child,
    stated_rule,
)
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
        HourlyParentalLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.parental.hourly.models import (
        ParentalHourlyClause,
    )
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = ["HOURS_UNDERIVED", "_handle_hourly_parental"]

_GENERAL_CRITERION_NOTICE = CalculationIssue(
    code="parental_hourly_general_criterion",
    message=(
        "No contract rule for converting hourly parental leave into days is recorded. "
        "The calculation uses the general criterion instead."
    ),
    status=CalculationStatus.FINAL,
    capability=PARENTAL,
    cause=IssueCause.CONDITION,
    blocks=False,
)
#: Hours of leave whose CCNL hourly base the engine cannot derive.
HOURS_UNDERIVED = "parental_hours_underived"
_DEDUCTION = "absence_deduction"
_ZERO = Decimal(0)


def _handle_hourly_parental(
    event: HourlyParentalLeaveEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the days of leave by the hour in the month of the run.

    Returns:
        The items, entries, base deltas, decision, issues and limitations.
    """
    terms = ctx.insured
    span = _span(event, terms, PARENTAL)
    if terms is None or terms.pay is None:
        return no_quota(PARENTAL)
    rates = terms.rates.parental
    clause = terms.hourly_clause
    days, unknown = allocate_hours(
        event,
        rates,
        _day_hours(event, terms, None if ctx.hourly is None else ctx.hourly.roles),
        whole=clause is None or clause.month_hours is None,
    )
    base = leave_base(
        event.parental_base_pay,
        terms,
        event.event_date,
        capability=PARENTAL,
        field="HourlyParentalLeaveEvent.parental_base_pay",
        code=PARENTAL_BASE_UNKNOWN,
    )
    daily = base.rmgg
    if daily is None:
        daily = run_daily_base(terms.pay, rates.daily_divisor)
    hours = event.hours_within(*span)
    in_span = [day for day in days.pieces if span[0] <= day <= span[1]]
    deduction = _deduction(event, span, terms, ctx)
    rule = rule_for_child(top_up_of_parent(terms.rules, event.taken_by_father), event)
    stated = _stated(terms, stated_rule(rule, span[0]))
    issues: list[CalculationIssue] = [
        *([] if stated else [not_modelled(PARENTAL)]),
        *base.issues,
        *terms.payer(PARENTAL),
    ]
    if isinstance(deduction, CalculationIssue):
        issues.append(deduction)
        hours, deduction = _ZERO, _ZERO
    indemnity = hours_indemnity(days, *span, daily)
    missing_counter = (
        rule is not None
        and rule.requires_history
        and event.topped_up_days_before is None
    )
    integration, topped_up = hourly_top_up(
        event, days, span, daily, rule, rates.indemnity_rate, terms.pay
    )
    effect = post_lines(
        (
            ("abs", -deduction, _DEDUCTION, hours),
            (
                "inps",
                terms.advance(indemnity),
                "maternity_item",
                days.leave_days(*span),
            ),
            ("intg", integration, "absence_integration_item", topped_up),
        ),
        ctx,
    )
    pay = InsuredPay(hours, deduction, indemnity, len(in_span), integration)
    decision = _decision(
        PARENTAL,
        terms,
        span,
        pay,
        modelled=stated and not missing_counter,
        advanced=terms.inps_advanced,
    )
    if any(i.code == HOURS_UNDERIVED for i in issues):
        incomplete = CalculationStatus.INCOMPLETE
        decision = replace(decision, status=incomplete, reason_code=HOURS_UNDERIVED)
    effect.cover = day_cover(pay)
    effect.decisions = [decision]
    if missing_counter:
        issues.append(
            CalculationIssue(
                code="parental_top_up_history_unknown",
                message=(
                    "HourlyParentalLeaveEvent.topped_up_days_before is required "
                    "to cap the CCNL supplement across runs; no top-up is posted"
                ),
                status=CalculationStatus.INCOMPLETE,
                capability=PARENTAL,
                fact="topped_up_days_before",
                cause=IssueCause.FACT,
            )
        )
    issues.extend(
        parent_issues(terms.rules, event.taken_by_father, topped_up=topped_up > 0)
    )
    if unknown:
        issues.append(_cohort_issue())
    issue, unpublished = income_check(
        days.rates(), in_span, event.individual_income, PARENTAL
    )
    local = (
        None
        if event.local_hourly_agreement is None
        and clause is not None
        and clause.local_agreement_optional
        and not clause.criterion_on(event.hours[0].day)
        else agreement_issue(event.local_hourly_agreement, PARENTAL)
    )
    effect.limitations, notices = _hourly_conditions(clause, unpublished=unpublished)
    effect.issues = [*issues, *(i for i in (issue, local) if i is not None), *notices]
    return effect


def _hourly_conditions(
    clause: ParentalHourlyClause | None, *, unpublished: bool
) -> tuple[tuple[str, ...], tuple[CalculationIssue, ...]]:
    """Report the two independent conditions of hourly parental leave.

    Returns:
        The limitation for the unpublished threshold and a notice when no
        collective conversion rule is recorded, each only when applicable.
    """
    limitations = (PARENTAL_INCOME_LIMITATION,) if unpublished else ()
    notices = (_GENERAL_CRITERION_NOTICE,) if clause is None else ()
    return limitations, notices


def _day_hours(
    event: HourlyParentalLeaveEvent,
    terms: InsuredTerms,
    roles: frozenset[str] | None = None,
) -> Decimal | None:
    """Return the hours of a day of leave the CCNL sets for ``event``.

    Returns:
        The CCNL hours in force on the first day of leave, scaled by the
        part-time ratio when the CCNL scales them; the average daily hours
        of a CCNL that regulates the leave without them; ``None`` for the
        general criterion.

    Raises:
        InvalidInputError: A daily period is shorter than the national minimum.
    """
    clause = terms.hourly_clause
    if clause is None or clause.criterion_on(event.hours[0].day):
        return None
    minimum = clause.minimum_daily_hours
    if minimum is not None and any(piece.hours < minimum for piece in event.hours):
        msg = f"the CCNL requires at least {minimum} hour(s) of leave per day"
        raise InvalidInputError(
            msg, field="HourlyParentalLeaveEvent.hours", feature=PARENTAL
        )
    day_hours = clause.equivalent_day(roles or frozenset())
    if clause.month_hours is not None:
        day_hours = clause.month_hours / terms.rates.parental.month_days
    if day_hours is None:
        return event.average_daily_hours
    ratio = terms.part_time
    if not clause.part_time_scaled or ratio is None:
        return day_hours
    return day_hours * ratio


def _deduction(
    event: HourlyParentalLeaveEvent,
    span: tuple[date, date],
    terms: InsuredTerms,
    ctx: _EventHandlerCtx,
) -> Decimal | CalculationIssue:
    """Return the pay deducted for the hours of leave in ``span``.

    Returns:
        The hours at the CCNL daily quota over the average daily hours when
        the CCNL says so; else each hour at the CCNL hourly base of its day,
        or why it cannot be derived.
    """
    clause, pay = terms.hourly_clause, terms.pay
    if clause is None or not clause.daily_quota_hours or pay is None:
        return hours_pay(event.hours, span, ctx.hourly, PARENTAL, HOURS_UNDERIVED)
    quota = pay.quota
    daily = pay.monthly * (quota.daily_hours or 1) / quota.divisor
    return money(daily * event.hours_within(*span) / event.average_daily_hours)
