"""The pay of a marriage leave the CCNL does not owe.

Two clauses take a part of the month away from who is on leave:

- the leave of the worker "non in prova" (Telecomunicazioni art. 32 c. 5 and
  Area Tessile/Moda art. 64): the CCNL owes nothing for its days, and what INPS
  owes an operaio who has worked a week (msg. 2951/2023) stays;
- a number of hours in place of the month (Tessile-moda artigianato art. 64: "hanno
  diritto al pagamento di 80 ore di retribuzione di fatto"): fifteen days in a row
  that hold eleven working days are eight hours more, and those are not paid.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.days.rules import deducted_days
from italian_payroll_engine.absence.insured.permit.inputs import FEATURE
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.issue.probation.rules import within_longest

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.permit.models import (
        MarriageLeaveHours,
        MarriageLeaveRules,
    )
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms

__all__ = ["PROBATION_UNKNOWN", "in_probation", "pay_not_owed", "probation_notice"]

#: The CCNL pays the leave after the probation, whose end is not stated.
PROBATION_UNKNOWN = "marriage_leave_probation_unknown"
_ZERO = Decimal(0)
#: Working days of a week the worker does not state.
_SHORT_WEEK = 5


def _requires_completed_probation(
    rules: MarriageLeaveRules, terms: InsuredTerms
) -> bool:
    """Check whether the worker must finish probation to receive contract pay.

    Returns:
        Whether the worker's category or sub-sector is covered by the condition.
    """
    sector = None if terms.employer is None else terms.employer.subsector
    return (
        terms.category in rules.after_probation
        or sector in rules.after_probation_subsectors
    )


def in_probation(rules: MarriageLeaveRules, terms: InsuredTerms, first: date) -> bool:
    """Return whether the CCNL owes nothing for a leave that starts on ``first``.

    Returns:
        ``True`` within the stated probation of a worker the condition reaches.
    """
    until = None if terms.period is None else terms.period.probation_until
    return (
        _requires_completed_probation(rules, terms)
        and until is not None
        and first <= until
    )


def probation_notice(
    rules: MarriageLeaveRules, terms: InsuredTerms, first: date
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a probation not stated that can hold the leave.

    Returns:
        A notice that does not block, for a worker the condition reaches, on
        leave within the longest probation of the law; the pay runs on meanwhile.
    """
    period = terms.period
    if not _requires_completed_probation(rules, terms) or (
        period is not None
        and (
            period.probation_until is not None
            or not within_longest(period.started_on, first)
        )
    ):
        return ()
    return (
        CalculationIssue(
            code=PROBATION_UNKNOWN,
            message=(
                "the CCNL pays the marriage leave after the periodo di prova: state "
                "its end (EmploymentPeriod.probation_until); the pay runs on meanwhile"
            ),
            status=CalculationStatus.PROVISIONAL,
            capability=FEATURE,
            fact="probation_until",
            blocks=False,
        ),
    )


def _reached(clause: MarriageLeaveHours, terms: InsuredTerms) -> bool:
    """Return whether the clause of the hours is of this worker.

    Returns:
        ``True`` for its categories and the apprentices, out of the sub-sectors
        it leaves out.
    """
    sector = None if terms.employer is None else terms.employer.subsector
    worker = terms.apprentice or terms.category in clause.categories
    return worker and sector not in clause.excluded_subsectors


def _hours_beyond(
    clause: MarriageLeaveHours, terms: InsuredTerms, days: tuple[date, ...]
) -> Decimal:
    """Return the full-time hours of ``days`` beyond those of the clause.

    Returns:
        The hours of the working days of the week, the national holidays left
        out, less those of the clause; zero when they are fewer.
    """
    week = terms.week_days or _SHORT_WEEK
    holidays = {d for y in {day.year for day in days} for d in _holidays(y)}
    worked = [day for day in days if day.weekday() < week and day not in holidays]
    return max(len(worked) * terms.weekly_hours / week - clause.hours, _ZERO)


def _holidays(year: int) -> frozenset[date]:
    return frozenset(load_national_holidays().in_year(year))


def pay_not_owed(
    rules: MarriageLeaveRules,
    terms: InsuredTerms,
    pay: MonthPay,
    days: tuple[date, ...],
    span: tuple[date, date],
) -> tuple[Decimal, Decimal]:
    """Return the units of the month the CCNL does not pay, and their pay.

    Args:
        rules: The clause of the CCNL.
        terms: The worker.
        pay: The pay of the month.
        days: Every day of the leave, in order.
        span: First and last day of the leave in the month of the run.

    Returns:
        ``(units, pay)``: the payable days of the leave in the month for a
        worker in probation; the last hours of the leave beyond those of the
        clause, over the hourly divisor; zero otherwise.
    """
    if in_probation(rules, terms, days[0]):
        return deducted_days(pay, tuple(d for d in days if span[0] <= d <= span[1]))
    clause = rules.month_hours
    if clause is None or not _reached(clause, terms):
        return _ZERO, _ZERO
    before = span[0] - timedelta(days=1)
    through, earlier = (
        _hours_beyond(clause, terms, tuple(d for d in days if d <= last))
        for last in (span[1], before)
    )
    hours = through - earlier
    return hours, money(pay.monthly * hours / terms.hourly_divisor)
