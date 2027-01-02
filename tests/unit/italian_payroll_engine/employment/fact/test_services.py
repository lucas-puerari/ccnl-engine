"""Missing employment facts affect only the decisions that need them."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.services import (
    fact_issues,
    full_time_issue,
    level_service_issue,
    level_start_issue,
    no_pay_issue,
)
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_JANUARY = date(2026, 1, 1)
_ABSENCE = date(2026, 1, 12)
_SHOP = "commercio-confcommercio"
_HOME = "lavoro-domestico-non-convivente"


def _context(
    ccnl: str,
    level: str,
    *,
    hire: date | None = None,
    level_start: date | None = None,
    hours: int | None = None,
    full: int | None = None,
    absence: AbsenceEvent | None = None,
) -> RunContext:
    """Resolve the January terms of an employment with selected facts missing.

    Returns:
        The run context, before fact issues are gathered.
    """
    return build_context(
        PeriodCalculationRequest(
            ccnl_id=ccnl,
            level_code=level,
            period_id=PeriodId(2026, 1),
            payment_date=date(2026, 1, 27),
            employer=EmployerProfile(
                headcount=Headcount(10), provincial_pay_element=False
            ),
            employment_period=None if hire is None else EmploymentPeriod(hire),
            level_started_on=level_start,
            weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=None if full is None else WeeklyHours(Decimal(full)),
            events=() if absence is None else (absence,),
        ),
        bundled_repository(),
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("hire", "asked"),
    [
        (date(2024, 6, 30), True),
        (date(2024, 7, 1), True),
        (date(2024, 7, 2), False),
    ],
)
def test_stepped_level_needs_the_start_once_hire_could_allow_promotion(
    hire: date, asked: bool
) -> None:
    """ASSIV level 5: at 18 completed months hire alone no longer fixes the step."""
    ctx = _context("vigilanza-privata-assiv", "5", hire=hire)
    issue = level_start_issue(ctx)
    if not asked:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "entry_level_start_unknown"
    assert issue.fact == "level_started_on"
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert "the junior minimum shown is provisional" in issue.message


@pytest.mark.parametrize(
    ("hire", "start", "asked"),
    [
        (date(2017, 12, 31), None, True),
        (date(2018, 1, 1), None, True),
        (date(2018, 1, 2), None, False),
        (date(2018, 1, 1), _JANUARY, False),
        (None, None, True),
    ],
)
def test_maritime_tenure_allowance_depends_on_possible_96_months_at_level(
    hire: date | None,
    start: date | None,
    asked: bool,
) -> None:
    """Level IV only asks for the date when 96 months cannot be ruled out by hire."""
    ctx = _context(
        "marittimi-industria-armatoriale", "IV", hire=hire, level_start=start
    )
    issue = level_service_issue(ctx)
    if not asked:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "level_service_unknown"
    assert issue.fact == "level_started_on"
    assert issue.capability == "base_salary"
    assert issue.blocks
    assert issue.status is CalculationStatus.INCOMPLETE
    assert "state Employment.level_started_on" in issue.message


@pytest.mark.parametrize(
    ("ccnl", "level", "no_pay", "asked"),
    [
        (_SHOP, "4", None, True),
        (_SHOP, "4", True, False),
        (_SHOP, "4", False, False),
        (_HOME, "B", None, False),
    ],
)
def test_deduction_days_need_no_pay_fact_only_for_a_withholding_employer(
    ccnl: str,
    level: str,
    no_pay: bool | None,
    asked: bool,
) -> None:
    """Art. 13 TUIR counts deduction days only for employers who withhold IRPEF."""
    absence = AbsenceEvent(_ABSENCE, Decimal(8), working_days=1, no_pay_due=no_pay)
    issue = no_pay_issue(_context(ccnl, level, absence=absence))
    if not asked:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "deduction_days_unknown"
    assert issue.fact == "no_pay_due"
    assert issue.capability == "irpef"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert "state AbsenceEvent.no_pay_due" in issue.message


@pytest.mark.parametrize(
    ("ccnl", "level", "hours", "full", "asked"),
    [
        (_SHOP, "4", 20, None, True),
        (_SHOP, "4", 20, 40, False),
        (_SHOP, "4", None, None, False),
        ("lavoro-domestico-convivente-orario-ridotto", "B", 20, None, False),
    ],
    ids=["missing-full-time", "known-full-time", "no-contracted-hours", "flat-pay"],
)
def test_part_time_fraction_requires_the_full_time_denominator(
    ccnl: str,
    level: str,
    hours: int | None,
    full: int | None,
    asked: bool,
) -> None:
    """D.Lgs. 81/2015 art. 7: 20 hours alone do not define a proportional salary.

    Domestic work art. 14: the reduced live-in regime instead pays a flat minimum
    through 30 weekly hours, without a full-time denominator.
    """
    issue = full_time_issue(_context(ccnl, level, hours=hours, full=full))
    if not asked:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "full_time_hours_unknown"
    assert issue.fact == "full_time_weekly_hours"
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert "20 weekly hours but not the full time of the contract" in issue.message


def test_fact_issue_collection_includes_both_hours_and_absence_in_order() -> None:
    """A missing denominator and an unstated absence both get their own blocker."""
    ctx = _context(
        _SHOP, "4", hours=20, absence=AbsenceEvent(_ABSENCE, Decimal(8), working_days=1)
    )
    wanted = {"full_time_hours_unknown", "deduction_days_unknown"}
    assert [
        (issue.code, issue.blocks)
        for issue in fact_issues(ctx)
        if issue is not None and issue.code in wanted
    ] == [
        ("full_time_hours_unknown", True),
        ("deduction_days_unknown", True),
    ]
