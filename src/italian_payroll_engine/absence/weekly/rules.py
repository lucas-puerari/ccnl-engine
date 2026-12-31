"""Daily quotas calculated from a dated contractual working week."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.working_time.week.assumed.policies import (
    SIX_DAY_WEEK,
    assumed_week_issue,
)

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.absence.models import AbsenceRules
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.sickness.term.rules import DailyQuota


def weekly_divisor(
    ccnl: CCNL,
    rules: AbsenceRules | None,
    day: date,
    level: str,
    hours: Decimal | None,
    days: int | None,
) -> tuple[DailyDivisorMethod, Decimal] | None:
    """Compute a daily quota from the full-time weekly schedule.

    Returns:
        The counting convention and effective monthly divisor, or ``None``
        when the rule does not use this method or has no weekly hours.
    """
    if rules is None or not rules.weekly_daily_quota:
        return None
    if hours is None:
        work = ccnl.work_rules
        supplements = None if work is None else work.time_supplements
        normal = None if supplements is None else supplements.normal_week
        hours = None if normal is None else normal.hours_at(level, day)
    if hours is None:
        return None
    days = SIX_DAY_WEEK if days is None else days
    method = DailyDivisorMethod.BY_22 if days == 5 else DailyDivisorMethod.BY_26
    return method, ccnl.parameters.hourly_divisor.value_at(day) * days / hours


def quota_week_issues(
    quota: DailyQuota | None, capability: str
) -> tuple[CalculationIssue, ...]:
    """Report the assumed week without blocking payment of the quota.

    Returns:
        One notice when the working days of the week were assumed.
    """
    if quota is None or not quota.week_assumed:
        return ()
    return (
        assumed_week_issue(
            capability,
            f"{capability}_week_days_assumed",
            "the daily quota uses working days",
            blocks=False,
        ),
    )
