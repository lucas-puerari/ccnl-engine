"""Direct cases for the hourly quota of a working day and its notice."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import AbsenceRules, DailyDivisorMethod
from italian_payroll_engine.absence.weekly.rules import (
    quota_week_issues,
    weekly_divisor,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.week.assumed.policies import assumed_week_issue


@pytest.mark.parametrize(
    ("day", "hours", "days", "weekly", "method"),
    [
        (date(2025, 12, 31), None, 5, "38.5", DailyDivisorMethod.BY_22),
        (date(2026, 1, 1), None, None, "38", DailyDivisorMethod.BY_26),
        (date(2026, 7, 1), Decimal(40), 6, "40", DailyDivisorMethod.BY_26),
    ],
)
def test_weekly_divisor(
    day: date,
    hours: Decimal | None,
    days: int | None,
    weekly: str,
    method: DailyDivisorMethod,
) -> None:
    """The dated agreement week yields to stated full-time hours."""
    ccnl = load_ccnl("gas-acqua-utilitalia")
    assert ccnl.work_rules is not None
    assert weekly_divisor(
        ccnl, ccnl.work_rules.absence_rules, day, "5", hours, days
    ) == (method, Decimal(167) * (days or 6) / Decimal(weekly))


def test_weekly_divisor_needs_option_and_hours() -> None:
    """Without the option or a known week, the caller keeps its ordinary quota."""
    ccnl = load_ccnl("gas-acqua-utilitalia")
    day = date(2025, 5, 1)
    enabled = AbsenceRules(weekly_daily_quota=True)
    assert weekly_divisor(ccnl, None, day, "5", None, None) is None
    assert weekly_divisor(ccnl, AbsenceRules(), day, "5", Decimal(38), None) is None
    assert weekly_divisor(ccnl, enabled, day, "5", None, None) is None
    assert ccnl.work_rules is not None
    without_week = ccnl.work_rules.model_copy(update={"time_supplements": None})
    for work in (None, without_week, load_ccnl("assicurazioni-ania").work_rules):
        altered = ccnl.model_copy(update={"work_rules": work})
        assert weekly_divisor(altered, enabled, day, "5", None, None) is None


def test_a_level_week_overrides_the_general_week() -> None:
    """The level works 40 hours, so 167 times 6/40 gives 25.05 days."""
    ccnl = load_ccnl("gas-acqua-utilitalia")
    work = present(ccnl.work_rules)
    supplements = present(work.time_supplements)
    normal = present(supplements.normal_week).model_copy(
        update={"level_hours": {"5": Decimal(40)}}
    )
    work = work.model_copy(
        update={
            "time_supplements": supplements.model_copy(update={"normal_week": normal})
        }
    )
    scoped = ccnl.model_copy(update={"work_rules": work})
    assert weekly_divisor(
        scoped, work.absence_rules, date(2026, 1, 1), "5", None, None
    ) == (DailyDivisorMethod.BY_26, Decimal("25.05"))


def test_assumed_week_notice() -> None:
    """An assumed week warns without blocking the absence payment."""
    quota = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))
    assert quota_week_issues(None, "sickness") == ()
    assert quota_week_issues(quota, "sickness") == ()
    assumed = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), week_assumed=True)
    (issue,) = quota_week_issues(assumed, "sickness")
    assert issue.code == "sickness_week_days_assumed"
    assert issue.capability == "sickness"
    assert issue.blocks is False
    notice = assumed_week_issue(
        "termination_notice",
        "notice_week_days_assumed",
        "the notice is in working days",
    )
    assert notice.blocks
    assert notice.code == "notice_week_days_assumed"
