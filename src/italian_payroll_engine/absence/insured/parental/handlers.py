"""Handler of a parental leave: deduction and INPS indemnity.

The run deducts the days of leave of its month at the CCNL daily quota as
an unpaid absence: out of the INPS and TFR bases, since art. 2120 c. 3
c.c. keeps in the TFR base only the absences of art. 2110 c.c. and the
wage integration.  It pays back the INPS indemnity of each day at its
rate (art. 34 D.Lgs. 151/2001), on the pay of the month before the leave
(art. 23), advanced by the employer and posted as ``maternity_item``.
A CCNL rule supplements eligible days up to its cap; a maternity rule that covers
parental leave in the sixth month also applies in the thirty days after it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.base.rules import leave_base, run_daily_base
from italian_payroll_engine.absence.insured.handlers import _decision, _span
from italian_payroll_engine.absence.insured.issue.rules import no_quota, not_modelled
from italian_payroll_engine.absence.insured.parental.holiday.rules import (
    covered_parental_holidays,
    parental_holiday_extra,
    parental_holiday_units,
    parental_target,
)
from italian_payroll_engine.absence.insured.parental.income.rules import (
    further_days_check,
)
from italian_payroll_engine.absence.insured.parental.parent.rules import (
    parent_issues,
    top_up_of_parent,
)
from italian_payroll_engine.absence.insured.parental.rules import allocate, indemnity
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    company_integration,
    rule_for_child,
    sixth_month_days,
    sixth_month_integration,
    stated_rule,
    top_up_integration,
)
from italian_payroll_engine.absence.insured.parental.unpaid.handlers import (
    post_unpaid_leave,
)
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.rules import InsuredPay, MonthPay
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import ParentalTopUp
    from italian_payroll_engine.absence.insured.parental.inputs import (
        ParentalLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.parental.rules import ParentalDays
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = [
    "PARENTAL",
    "PARENTAL_BASE_UNKNOWN",
    "PARENTAL_INCOME_LIMITATION",
    "PROTECTION_END_UNKNOWN",
    "_handle_parental_leave",
]

#: Capability of a parental leave.
PARENTAL = "parental_leave"
#: INPS pays a parental indemnity and the leave states no base.
PARENTAL_BASE_UNKNOWN = "parental_base_pay_unknown"
#: Days beyond the indemnified months: the income condition is not modelled.
PARENTAL_INCOME_LIMITATION = "parental_income_condition"
#: The unstated end of the protected leave could give more enhanced months.
PROTECTION_END_UNKNOWN = "parental_protection_end_unknown"
_DEDUCTION = "absence_deduction"


def _cohort_issue() -> CalculationIssue:
    return CalculationIssue(
        code=PROTECTION_END_UNKNOWN,
        message=(
            "the months INPS pays at 80% depend on the day the last maternity "
            "or paternity leave of the couple ended "
            "(ParentalLeaveEvent.protection_ended_on), which the leave does not "
            "state; the days are paid on the months the birth day gives"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=PARENTAL,
        fact="protection_ended_on",
    )


def _stated(terms: InsuredTerms, *found: object) -> bool:
    """Return whether a rule of ``found`` or ``parental_none`` is recorded.

    Returns:
        True when the bundle records what the CCNL adds, nothing included.
    """
    if any(rule is not None for rule in found):
        return True
    return terms.rules is not None and terms.rules.parental_none is not None


def _covered_days(
    event: ParentalLeaveEvent,
    days: ParentalDays,
    last: date,
    rules: ParentalTopUp | None,
    standard_rate: Decimal,
) -> list[tuple[date, Decimal | None]]:
    """Select the days of this event the clause covers, earlier months included.

    Returns:
        The days up to ``last`` and their INPS rate, whatever the caps.
    """
    if rules is None or event.prolonged or not rules.takes(event):
        return []
    if rules.requires_history and event.topped_up_days_before is None:
        return []
    return [
        (day, rate)
        for day, rate in days.rates.items()
        if day <= last and rules.covers(day, rate, standard_rate)
    ]


def _top_up_days(
    event: ParentalLeaveEvent,
    days: ParentalDays,
    span: tuple[date, date],
    rules: ParentalTopUp | None,
    standard_rate: Decimal,
) -> list[date]:
    """Select qualifying days, counting previous months of this event.

    Returns:
        Days within the run's span that remain under the cap.
    """
    if rules is None:
        return []
    covered = _covered_days(event, days, span[1], rules, standard_rate)
    counted = enumerate(covered, start=event.topped_up_days_before or 0)
    return [
        day
        for used, (day, _) in counted
        if day >= span[0]
        and ((limit := rules.max_days_on(day)) is None or used < limit)
    ]


def _deducted(
    pay: MonthPay, span: tuple[date, date], leave: list[date]
) -> tuple[Decimal, Decimal]:
    """Return the units and the pay the leave takes from the month.

    The pay of a vertical part time covers the calendar: the days off are not
    leave, yet the days worked alone would deduct less than the leave costs.

    Returns:
        The units and pay of the whole ``span``, nothing without a leave day.
    """
    return pay.taken(*span, equivalent=True) if leave else (Decimal(0), Decimal(0))


def _handle_parental_leave(
    event: ParentalLeaveEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the days of the parental leave in the month of the run.

    Returns:
        The items, deltas, decision, issues and limitations of the leave.
    """
    terms = ctx.insured
    span = _span(event, terms, PARENTAL)
    if terms is None or terms.pay is None:
        return no_quota(PARENTAL)
    if terms.rules is not None and terms.rules.parental_unpaid is not None:
        return post_unpaid_leave(PARENTAL, terms, terms.pay, span, ctx)
    rates = terms.rates.parental
    week = terms.weekday_hours if terms.vertical else None
    days = allocate(event, rates, weekday_hours=week)
    base = leave_base(
        event.parental_base_pay,
        terms,
        event.started_on,
        capability=PARENTAL,
        field="ParentalLeaveEvent.parental_base_pay",
        code=PARENTAL_BASE_UNKNOWN,
    )
    daily = base.rmgg
    if daily is None:
        daily = run_daily_base(terms.pay, rates.daily_divisor)
    in_span = [day for day in days.rates if span[0] <= day <= span[1]]
    units, deduction = _deducted(terms.pay, span, in_span)
    rules = rule_for_child(top_up_of_parent(terms.rules, event.taken_by_father), event)
    maternity = None if terms.rules is None else terms.rules.maternity
    sixth = (
        maternity if maternity is not None and maternity.parental_sixth_month else None
    )
    sixth_days, missing_sixth_end = sixth_month_days(event, in_span, sixth)
    counted = event.topped_up_days_before is not None or event.prolonged is True
    missing_counter = rules is not None and rules.requires_history and not counted
    eligible = _top_up_days(event, days, span, rules, rates.indemnity_rate)
    integration = top_up_integration(eligible, days.rates, daily, rules, terms.pay)
    company, company_pay = company_integration(
        _covered_days(event, days, span[1], rules, rates.indemnity_rate),
        event.topped_up_days_before,
        span[0],
        rules,
        terms.pay,
    )
    integration += company_pay
    integration += sixth_month_integration(
        sixth_days,
        days.rates,
        daily,
        sixth,
        terms.pay,
        event.parental_base_pay,
        base.rmgg,
    )
    holiday = parental_target(maternity)
    has_rule = _stated(terms, stated_rule(rules, span[0]), sixth, holiday)
    holiday_days = covered_parental_holidays(
        holiday,
        *span,
        None if terms.employer is None else terms.employer.patron_saint_day,
    )
    holiday_days = frozenset(day for day in holiday_days if day in days.rates)
    integration += parental_holiday_extra(
        holiday,
        *span,
        terms.pay,
        daily,
        days.rates,
        eligible,
        rules,
        sixth_days,
        sixth,
        holiday_days,
    )
    pay = InsuredPay(
        units, deduction, indemnity(days, *span, daily), len(in_span), integration
    )
    effect = post_lines(
        (
            ("abs", -pay.deduction, _DEDUCTION, pay.units),
            ("inps", terms.advance(pay.indemnity), "maternity_item", Decimal(pay.days)),
            (
                "intg",
                pay.integration,
                "absence_integration_item",
                Decimal(
                    len(eligible)
                    + company
                    + len(sixth_days)
                    + parental_holiday_units(holiday_days, in_span, days.rates, holiday)
                ),
            ),
        ),
        ctx,
    )
    effect.decisions = [
        _decision(
            PARENTAL,
            terms,
            span,
            pay,
            modelled=has_rule and not missing_counter and not missing_sixth_end,
            advanced=terms.inps_advanced,
        )
    ]
    effect.issues = [
        *([] if has_rule else [not_modelled(PARENTAL)]),
        *base.issues,
        *terms.payer(PARENTAL),
        *parent_issues(terms.rules, event.taken_by_father, topped_up=bool(eligible)),
    ]
    effect.issues.extend(
        _fact_issues(missing_counter, missing_sixth_end, days.cohort_unknown)
    )
    limitations, income = _parental_limitations(days, in_span, event)
    effect.cover = day_cover(pay)
    effect.limitations = limitations
    effect.issues.extend(income)
    return effect


def _parental_limitations(
    days: ParentalDays,
    in_span: list[date],
    event: ParentalLeaveEvent,
) -> tuple[tuple[str, ...], list[CalculationIssue]]:
    """Report the unpublished income threshold on the covered days.

    Returns:
        Limitations of the days, and the missing facts past the paid months.
    """
    issues, unpublished = further_days_check(event, days.rates, in_span, PARENTAL)
    return ((PARENTAL_INCOME_LIMITATION,) if unpublished else ()), issues


def _fact_issues(
    missing_counter: bool, missing_sixth_end: bool, cohort_unknown: bool
) -> list[CalculationIssue]:
    """Report the absent facts needed to determine parental integration.

    Returns:
        Issues for an unknown supplement history or protected leave end.
    """
    issues: list[CalculationIssue] = []
    if missing_counter:
        issues.append(
            CalculationIssue(
                code="parental_top_up_history_unknown",
                message=(
                    "ParentalLeaveEvent.topped_up_days_before is required to cap "
                    "the CCNL supplement across runs; no top-up is posted"
                ),
                status=CalculationStatus.INCOMPLETE,
                capability=PARENTAL,
                fact="topped_up_days_before",
                cause=IssueCause.FACT,
            )
        )
    if missing_sixth_end:
        issues.append(
            CalculationIssue(
                code="parental_sixth_month_end_unknown",
                message=(
                    "ParentalLeaveEvent.protection_ended_on is required to determine "
                    "whether this leave falls in the sixth month of maternity absence"
                ),
                status=CalculationStatus.INCOMPLETE,
                capability=PARENTAL,
                fact="protection_ended_on",
                cause=IssueCause.FACT,
            )
        )
    if cohort_unknown:
        issues.append(_cohort_issue())
    return issues
