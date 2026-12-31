"""Select and measure a whole-day wage deduction independently of insured pay."""

from __future__ import annotations

from decimal import ROUND_FLOOR, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod, UnpaidDayMethod
from italian_payroll_engine.absence.unit.rules import DAILY_DIVISORS
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.validators import Unstated

if TYPE_CHECKING:
    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.absence.models import AbsenceRules, UnpaidDay
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms


_FIXED_METHODS = {divisor: method for method, divisor in DAILY_DIVISORS.items()}


def unpaid_day(
    event: AbsenceEvent, rules: AbsenceRules | None, roles: frozenset[str] | None = None
) -> UnpaidDay | None:
    """Select the first clause that matches this whole working day.

    Returns:
        The matching clause if verified, otherwise no independent deduction.
    """
    if rules is None or event.working_days is None:
        return None
    for clause in rules.unpaid_day:
        if not _matches_roles(clause, roles):
            continue
        if clause.reason is None or clause.reason == event.reason:
            if clause.provenance.status is ProvenanceStatus.VERIFIED:
                return clause
            break
    return None


def _matches_roles(clause: UnpaidDay, roles: frozenset[str] | None) -> bool:
    """Check the worker's stated cohort against the clause's limits.

    Returns:
        Whether the required role is present and no excluded role applies.
    """
    required = clause.required_role
    if roles is None:
        return required is None and not clause.excluded_roles
    return (required is None or required in roles) and not roles.intersection(
        clause.excluded_roles
    )


def day_method(clause: UnpaidDay, week_days: int | None) -> DailyDivisorMethod:
    """Select how to count the days for the deduction's monthly limit.

    Returns:
        The existing count convention that matches the clause's schedule.
    """
    match clause.method:
        case UnpaidDayMethod.HOURS:
            return DailyDivisorMethod.BY_HOURLY
        case UnpaidDayMethod.MONTH_HOURS:
            return DailyDivisorMethod.BY_MONTH_HOURS
        case UnpaidDayMethod.FIXED_DAYS:
            return _FIXED_METHODS.get(clause.divisor, DailyDivisorMethod.BY_26)
    return DailyDivisorMethod.BY_22 if week_days == 5 else DailyDivisorMethod.BY_26


def day_units(
    event: AbsenceEvent, terms: HourlyTerms, clause: UnpaidDay, monthly: Decimal
) -> tuple[Decimal, Decimal, Decimal] | Unstated | str:
    """Measure a whole unpaid working day under its own clause.

    Returns:
        Units withheld, divisor and unscaled pay, or the missing fact or scope.
    """
    method = clause.method
    if method is UnpaidDayMethod.HOURS:
        return event.hours, clause.divisor, monthly
    if method is UnpaidDayMethod.MONTH_HOURS:
        if event.contract_month_hours is None:
            return Unstated(
                "AbsenceEvent.contract_month_hours",
                "contractual month hours are unknown",
            )
        return event.hours, event.contract_month_hours * clause.divisor, monthly
    if terms.part_time and terms.vertical:
        return "the day of a vertical part time is not such a quota"
    days = Decimal(present(event.working_days))
    if method is UnpaidDayMethod.FIXED_DAYS:
        return days, clause.divisor, monthly
    return _week_units(event, terms, clause, monthly, days)


def _week_units(
    event: AbsenceEvent,
    terms: HourlyTerms,
    clause: UnpaidDay,
    monthly: Decimal,
    days: Decimal,
) -> tuple[Decimal, Decimal, Decimal] | Unstated:
    """Measure a daily quota that depends on the working week.

    Returns:
        Absent days, the divisor and unscaled pay, or the missing fact.
    """
    week_days = terms.full_time_week_days
    if week_days not in {5, 6}:
        return Unstated(
            "Employment.full_time_week_days", "a five- or six-day week is required"
        )
    if clause.method is UnpaidDayMethod.WEEK_HOURS:
        week = terms.full_time_weekly_hours
        if week is None:
            return Unstated(
                "Employment.full_time_weekly_hours",
                "contractual weekly hours are unknown",
            )
        return days, clause.divisor * week_days / week, monthly
    if event.listed_annual_pay is None:
        return Unstated(
            "AbsenceEvent.listed_annual_pay", "listed annual pay is unknown"
        )
    half_days = (Decimal(week_days * 52) / 6).to_integral_value(rounding=ROUND_FLOOR)
    return days, half_days / 2, event.listed_annual_pay / 12
