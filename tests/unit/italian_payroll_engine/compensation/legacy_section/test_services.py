"""Logistica requires the applicable section only when the rules differ for the run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.legacy_section.services import (
    section_issues,
    section_quota_issue,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRE = date(2026, 1, 1)
_AUGUST = date(2026, 8, 1)


def _context(
    *,
    absence: AbsenceEvent | None = None,
    hire: date = _HIRE,
    legacy: bool | None = None,
    week: int = 5,
) -> RunContext:
    """Resolve August for non-travelling Logistica staff.

    Returns:
        The run context with the chosen hire, absence and employer section.
    """
    request = PeriodCalculationRequest(
        ccnl_id="logistica-trasporto-confetra",
        level_code="3S",
        period_id=PeriodId(2026, 8),
        payment_date=date(2026, 8, 27),
        employer=EmployerProfile(
            headcount=Headcount(20), legacy_section_applicable=legacy
        ),
        employment_period=EmploymentPeriod(hire),
        seniority=SeniorityFact.since(hire, SenioritySource.EMPLOYER_RECORDS),
        full_time_week_days=week,
        events=() if absence is None else (absence,),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _off(
    first: int, last: int, days: int, hourly: Decimal | None = None
) -> AbsenceEvent:
    """State an unpaid absence without suspending accrual.

    Returns:
        The corresponding absence event for August.
    """
    return AbsenceEvent(
        date(2026, 8, first),
        Decimal(8 * days),
        end_date=date(2026, 8, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=True,
        hourly_rate=hourly,
    )


@pytest.mark.parametrize(
    ("absence", "hire", "legacy", "week", "asks"),
    [
        (None, _HIRE, None, 5, False),
        (_off(5, 5, 1, Decimal(12)), _HIRE, None, 5, False),
        (_off(1, 31, 26), _HIRE, None, 5, False),
        (_off(3, 31, 25), _HIRE, None, 5, True),
        (_off(5, 5, 1), _HIRE, None, 5, True),
        (_off(5, 5, 1), _HIRE, False, 5, False),
        (_off(5, 5, 1), _HIRE, True, 5, False),
        (_off(5, 5, 1), _HIRE, None, 6, False),
        (None, _AUGUST, None, 5, False),
        (None, date(2026, 8, 3), None, 5, False),
        (None, date(2026, 8, 4), None, 5, True),
    ],
)
def test_dividing_the_month_only_asks_if_the_sections_use_different_divisors(
    absence: AbsenceEvent | None,
    hire: date,
    legacy: bool | None,
    week: int,
    asks: bool,
) -> None:
    """Art. 61: six days use 26; a covered or unpaid month need not be divided."""
    issue = section_quota_issue(
        _context(absence=absence, hire=hire, legacy=legacy, week=week)
    )
    if not asks:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "missing_fact"
    assert issue.fact == "legacy_section_applicable"
    assert issue.capability == "absence"
    assert issue.cause is IssueCause.FACT
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert "divides the month by_22, the section in force, not by_26" in issue.message
    assert issue.message.startswith(
        "the CCNL sets the pay of a day by the section of the employer "
        "(EmployerProfile.legacy_section_applicable)"
    )


def test_older_staff_can_need_the_section_for_both_pay_and_daily_absence() -> None:
    """Art. 60/71: the 2011 EDR has its own blocker, separate from the quota."""
    ctx = _context(absence=_off(5, 5, 1), hire=date(2005, 1, 1))
    elements, quota = section_issues(ctx)
    assert elements is not None
    assert elements.code == "missing_fact"
    assert elements.fact == "legacy_section_applicable"
    assert elements.capability == "base_salary"
    assert elements.blocks
    assert "sets EDR_2011 by the section" in elements.message
    assert quota is not None
    assert quota.code == "missing_fact"
    assert quota.fact == "legacy_section_applicable"
    assert quota.capability == "absence"
    assert quota.blocks


@pytest.mark.parametrize("change", ["promotion", "segments"])
def test_a_midmonth_change_needs_a_daily_quota_even_without_absences(
    change: str,
) -> None:
    """A change on 17 August splits the complete month at the section's quota."""
    ctx = _context()
    day = date(2026, 8, 17)
    seniority = SeniorityFact.since(_HIRE, SenioritySource.EMPLOYER_RECORDS)
    request = (
        replace(
            ctx.request,
            seniority=replace(seniority, promotion=SeniorityPromotion(day, "4")),
        )
        if change == "promotion"
        else replace(
            ctx.request,
            month_segments=(MonthSegment(_AUGUST, "4"), MonthSegment(day, "3S")),
        )
    )
    issue = section_quota_issue(replace(ctx, request=request))
    assert issue is not None
    assert issue.fact == "legacy_section_applicable"
    assert "by_22, the section in force, not by_26" in issue.message


def test_no_quota_issue_without_work_rules() -> None:
    """A missing work clause cannot provide competing daily divisors."""
    ctx = _context(absence=_off(5, 5, 1))
    contract = replace(
        ctx.contract, ccnl=ctx.contract.ccnl.model_copy(update={"work_rules": None})
    )
    assert section_quota_issue(replace(ctx, contract=contract)) is None


def test_calendar_day_legacy_divisor_counts_an_uncovered_sunday() -> None:
    """30 of 31 days are absent; the calendar quota still pays Sunday, 2 August."""
    ctx = _context()
    ccnl = ctx.contract.ccnl
    work = ccnl.work_rules
    assert work is not None
    old = work.legacy_section_absence_rules
    assert old is not None
    old = old.model_copy(update={"daily_divisor_method": DailyDivisorMethod.BY_30})
    work = work.model_copy(update={"legacy_section_absence_rules": old})
    contract = replace(ctx.contract, ccnl=ccnl.model_copy(update={"work_rules": work}))
    request = replace(ctx.request, events=(_off(1, 1, 1), _off(3, 31, 25)))
    issue = section_quota_issue(replace(ctx, request=request, contract=contract))
    assert issue is not None
    assert "not by_30, the legacy one" in issue.message
