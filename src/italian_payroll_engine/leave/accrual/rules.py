"""Monthly accrual of ferie and permits under the leave rules of a CCNL.

A regular run credits its competence month: a twelfth of the yearly days
of ferie and of the yearly hours of each permit bucket, when the month is
credited under the month rule of the bucket
(:class:`~italian_payroll_engine.leave.models.MonthCredit`).  The days of the month
served are the days of the employment within it, less the days of the
absences that suspend the accrual.  The credit is kept in twelfths (the
yearly entitlement itself), so the accrual of a year is exact.

What the accrual cannot tell from the request is not guessed silently: a
month fraction under a bucket whose month rule the text leaves open
accrues nothing, an unknown seniority gives the days of the default tier,
an unknown hire date the first step of a new-hire ramp, an absence whose
effect on the accrual is not stated counts as served; each of them marks
the balance inexact
(:attr:`~italian_payroll_engine.leave.balance.models.LeaveBalance.exact`).
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.days.rules import week_days
from italian_payroll_engine.leave.accrual.abolished.rules import festivity_twelfths
from italian_payroll_engine.leave.accrual.credit.rules import (
    month_credit,
    paid_month_credit,
)
from italian_payroll_engine.leave.accrual.ferie.hire.rules import hire_year_credit
from italian_payroll_engine.leave.accrual.ferie.rules import leave_year
from italian_payroll_engine.leave.accrual.models import MonthService
from italian_payroll_engine.leave.accrual.ramp.rules import ramp_factor
from italian_payroll_engine.leave.permit.seniority.rules import seniority_hours
from italian_payroll_engine.leave.qualification.rules import ferie_months
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.leave.accrual.models import AccrualFacts
    from italian_payroll_engine.leave.balance.models import LeaveAccount
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.leave.permit.models import PermitRules

__all__ = ["accrue_month", "month_service", "worked_weeks"]

_ZERO = Decimal(0)
_TWELVE = Decimal(12)
_SUNDAY = 6
#: Weeks of ferie of the law (D.Lgs. 66/2003 art. 10), which any sickness matures.
_LEGAL_WEEKS = 4


def month_service(
    year: int,
    month: int,
    period: EmploymentPeriod | None,
    suspended: frozenset[date],
    *,
    known: bool,
) -> MonthService:
    """Return the days of a month served toward the leave accrual.

    Args:
        year: Year of the month.
        month: The month.
        period: The employment, ``None`` when not stated: every day counts.
        suspended: Days of absences that suspend the accrual.
        known: Whether every absence states its effect on the accrual.

    Returns:
        The days served and the days of the month.
    """
    days = calendar.monthrange(year, month)[1]
    first, last = date(year, month, 1), date(year, month, days)
    if period is not None:
        first = max(first, period.started_on)
        last = last if period.ended_on is None else min(last, period.ended_on)
    employed = max(0, (last - first).days + 1)
    off = sum(1 for day in suspended if first <= day <= last)
    working = sum(
        1
        for offset in range(employed)
        if (day := first + timedelta(days=offset)).weekday() != _SUNDAY
        and day not in suspended
    )
    return MonthService(
        served=max(0, employed - off),
        days=days,
        known=known,
        working=working,
        weekdays=week_days(first, last, suspended, 5),
        month_weekdays=week_days(
            date(year, month, 1), date(year, month, days), frozenset(), 5
        ),
    )


def worked_weeks(
    year: int,
    month: int,
    period: EmploymentPeriod | None,
    absent: frozenset[date],
    weekday_hours: tuple[Decimal, ...],
    *,
    close_on_exit: bool = False,
    include_sunday: bool = False,
) -> int:
    """Count weeks ending this month with at least one worked scheduled day.

    Returns:
        The number of Sunday-ending weeks with a scheduled day in employment
        not wholly absent; dates in a preceding month belong to the week
        ending here. With ``close_on_exit`` the last partial week belongs
        to the exit month. With ``include_sunday`` a scheduled Sunday can
        count. A day worked in part still counts.
    """
    first = date(year, month, 1)
    last = date(year, month, calendar.monthrange(year, month)[1])
    exit_day = None if period is None or not close_on_exit else period.ended_on
    if exit_day is not None and exit_day < first:
        return 0
    end = first + timedelta(days=_SUNDAY - first.weekday())
    count = 0
    while end <= last or (exit_day is not None and first <= exit_day <= last < end):
        last_workday = end if include_sunday else end - timedelta(days=1)
        count += _week_worked(
            end - timedelta(days=6), last_workday, period, absent, weekday_hours
        )
        if exit_day is not None and exit_day <= end:
            break
        end += timedelta(days=7)
    return count


def _week_worked(
    first: date,
    last: date,
    period: EmploymentPeriod | None,
    absent: frozenset[date],
    weekday_hours: tuple[Decimal, ...],
) -> bool:
    """Check the days under contract in this week.

    Returns:
        Whether a scheduled day was worked at least in part.
    """
    if period is not None:
        first = max(first, period.started_on)
        if period.ended_on is not None:
            last = min(last, period.ended_on)
    days = (first + timedelta(days=offset) for offset in range((last - first).days + 1))
    return any(weekday_hours[day.weekday()] > 0 and day not in absent for day in days)


def ferie_month_service(facts: AccrualFacts, *, whole_absence: bool) -> MonthService:
    """Keep employment days under a rule that cuts only wholly unpaid months.

    Returns:
        The ferie service preserving employment month rules and absence certainty.
    """
    if not whole_absence or facts.employment is None:
        return facts.service
    if facts.unpaid_share == 1:
        return replace(facts.service, served=0, working=0, weekdays=0)
    return replace(facts.employment, known=facts.service.known)


def _ferie(
    rules: LeaveRules, facts: AccrualFacts, before: int
) -> tuple[Decimal, bool, int] | None:
    """Return the twelfths of ferie the month accrues, whether exact, days summed.

    Returns:
        The twelfths of the days served, each day that suspends the accrual a
        twenty-sixth under that rule; in a month with sick days past the
        comporto that stop the ferie of the CCNL, no less than the four weeks of
        the law on every day served; ``None`` when the CCNL states no accrual of
        the ferie.
    """
    accrual = rules.ferie_accrual
    if accrual is None:
        return None
    service = ferie_month_service(
        facts, whole_absence=accrual.whole_month_absence is not None
    )
    credited, exact, summed = paid_month_credit(
        accrual.month_credit, facts.employment or facts.service, service, before
    )
    day = facts.last_day
    days = rules.annual_days(ferie_months(rules, facts), day, facts.roles)
    days, credited, exact = hire_year_credit(rules, facts, days, credited, exact)
    if rules.vertical_week_prorated and facts.vertical_week_ratio is not None:
        days *= facts.vertical_week_ratio
    known = facts.seniority_months is not None or not rules.days_depend_on_seniority(
        day
    )
    own = facts.ferie_service
    if own is None:
        return days * (credited + facts.sick_twelfths), exact and known, summed
    within, sure, _ = paid_month_credit(
        accrual.month_credit, facts.employment or facts.service, own, before
    )
    legal = min(days, Decimal(_LEGAL_WEEKS * facts.week_days))
    twelfths = legal * credited + (days - legal) * within
    twelfths += days * facts.sick_twelfths
    return twelfths, exact and known and (sure or not own.served), summed


def _month(
    permit: PermitRules, facts: AccrualFacts, service: MonthService, before: int
) -> tuple[Decimal, bool, int]:
    """Return the part of the month a permit bucket credits, by its measure.

    Returns:
        The credit, whether it is exact and the days summed: the month rule on
        the days of ``service``; on the days with a pay under ``unpaid_days_unserved``,
        on those of work under ``worked_days_only``;
        less the share of the days without pay under ``absences_by_day``.
    """
    if permit.worked_days_only and facts.employment and facts.worked:
        return paid_month_credit(
            permit.month_credit, facts.employment, facts.worked, before
        )
    parental = permit.parental_leave_unserved
    if permit.absences_by_day:
        credited, exact, summed = month_credit(permit.month_credit, service, before)
        share = facts.parental_share if parental else facts.unpaid_share
        return credited * (1 - share), exact, summed
    paid = facts.paid_no_parental if parental else facts.paid
    if permit.unpaid_days_unserved and facts.employment and paid:
        return paid_month_credit(permit.month_credit, facts.employment, paid, before)
    return month_credit(permit.month_credit, service, before)


def _permit(
    permit: PermitRules, facts: AccrualFacts, before: int
) -> tuple[Decimal, bool, int]:
    """Return the twelfths of a permit bucket the month accrues, and whether exact.

    Returns:
        The yearly hours of the employer size, times the share of a new
        hire and the part-time ratio of a bucket counted in hours, when the
        month is credited; the hours of a year at once on the patron day of
        a bucket accrued then, an equal share on each abolished festivity.  A
        bucket that counts the absences by day follows the month rule on the
        days of the employment, less the share of the days without pay; one
        that leaves the unpaid days unserved credits the paid ones alone.  A
        first-level apprentice accrues the hours the CCNL names for one.
    """
    if permit.patron_day:
        return (*_patron(permit, facts), before)
    service = facts.permit_service or facts.service
    if permit.absences_by_day:
        service = facts.employment or service
    credited, exact, summed = _month(permit, facts, service, before)
    if facts.permit_service is not None and not service.served:
        exact = service.known
    if permit.abolished_festivities:
        credited, exact, summed = _abolished_credit(permit, facts, service, before)
    ratio = Decimal(1)
    if facts.part_time_ratio is not None and permit.bucket.unit == "hours":
        ratio = facts.part_time_ratio
    if facts.first_level and permit.first_level_hours is not None:
        return permit.first_level_hours * ratio * credited, exact, summed
    hours = permit.hours_for(
        facts.headcount,
        facts.full_time_week,
        facts.subsector,
        day=facts.last_day,
        qualifying_shifts=facts.qualifying_shifts,
        weekly_shifts=facts.weekly_shifts,
        roles=facts.roles,
        hired_on=facts.hired_on,
    )
    more, sure = seniority_hours(
        permit.seniority_hours, facts.seniority_months, facts.last_day
    )
    if _unknown_extra_hours(permit, facts):
        exact = False
    share, known = ramp_factor(permit, facts, facts.months_since_hire())
    weekly, weekly_exact = _weekly_permit(permit, facts)
    return (
        (hours + more) * share * ratio * credited + weekly,
        exact and known and sure and weekly_exact,
        summed,
    )


def _weekly_permit(permit: PermitRules, facts: AccrualFacts) -> tuple[Decimal, bool]:
    """Return weekly hours as twelfths and assignment certainty.

    Returns:
        Twelve twelfths per worked week, or zero without the certified role.
    """
    weekly = permit.worked_week_hours
    if weekly is None:
        return _ZERO, True
    if facts.roles is None:
        return _ZERO, False
    if weekly.role not in facts.roles:
        return _ZERO, True
    ratio = facts.part_time_ratio if weekly.prorate else None
    return weekly.hours * Decimal(facts.worked_weeks) * _TWELVE * (
        Decimal(1) if ratio is None else ratio
    ), True


def _abolished_credit(
    permit: PermitRules, facts: AccrualFacts, service: MonthService, before: int
) -> tuple[Decimal, bool, int]:
    """Credit eligible abolished holidays, including the quadro exclusion.

    Returns:
        Holiday twelfths, service certainty, and cumulative qualifying days.
    """
    served = (
        facts.scheduled_festivities
        if permit.abolished_scheduled_only
        else facts.festivities
    )
    area_waiver = (
        facts.full_time_week in permit.abolished_reduction_weeks
        and not facts.fixed_term
    )
    if (
        (facts.quadro or area_waiver)
        and permit.abolished_quadro_reduction_through is not None
        and facts.year <= permit.abolished_quadro_reduction_through
    ):
        credited = served - int(before == 0 and served > 0)
        return (
            festivity_twelfths(credited, len(permit.abolished_days)),
            service.known,
            before + served,
        )
    return festivity_twelfths(served, len(permit.abolished_days)), service.known, before


def _unknown_extra_hours(permit: PermitRules, facts: AccrualFacts) -> bool:
    """Return whether an additive shift entitlement lacks a required fact.

    Returns:
        True if any ordinary-pay extra has an unknown shift fact.
    """
    return any(
        item.shift_fact_unknown(
            facts.last_day,
            facts.subsector,
            facts.qualifying_shifts,
            facts.weekly_shifts,
            roles=facts.roles,
            hired_on=facts.hired_on,
        )
        for item in permit.extra_hours
        if not item.paid_with_thirteenth
    )


def _patron(permit: PermitRules, facts: AccrualFacts) -> tuple[Decimal, bool]:
    """Return the twelfths the patron day accrues, and whether exact.

    Returns:
        Twelve twelfths of the yearly hours, times the part-time ratio, in
        the month of the patron day; nothing in another month, inexactly
        when the patron day is not stated.
    """
    patron = facts.patron
    if patron is None or patron.day is None:
        return _ZERO, patron is None or patron.stated
    hours = permit.hours_for(facts.headcount, day=facts.last_day) * _TWELVE
    if facts.part_time_ratio is not None:
        hours *= facts.part_time_ratio
    return hours, True


def accrue_month(
    account: LeaveAccount, rules: LeaveRules, facts: AccrualFacts
) -> LeaveAccount:
    """Return ``account`` with the leave the month of ``facts`` accrues.

    Returns:
        The account with every bucket of ``rules`` credited for the month,
        a bucket left at zero when the month does not accrue; the bucket
        accrued on the patron day only for an employer that replaced it.
    """
    year = leave_year(rules, facts.last_day)

    def before(bucket: LeaveBucket) -> int:
        return account.balance(bucket, year).fraction_days

    credited: list[tuple[LeaveBucket, tuple[Decimal, bool, int]]] = []
    ferie = _ferie(rules, facts, before(LeaveBucket.FERIE))
    if ferie is not None:
        credited.append((LeaveBucket.FERIE, ferie))
    credited.extend(
        (p.bucket, _permit(p, facts, before(p.bucket)))
        for p in rules.permits
        if not p.patron_day or facts.patron is not None
    )
    for bucket, (twelfths, exact, summed) in credited:
        account = account.credited(
            bucket,
            year,
            twelfths,
            exact=exact,
            fraction_days=summed,
            ratio=facts.hours_ratio
            if rules.period_hours is not None and bucket.unit == "days"
            else None,
            ferie_ratio=facts.hours_ratio if bucket is LeaveBucket.FERIE else None,
        )
    if account.weekly_absent_days != facts.weekly_absent_days:
        return replace(account, weekly_absent_days=facts.weekly_absent_days)
    return account
