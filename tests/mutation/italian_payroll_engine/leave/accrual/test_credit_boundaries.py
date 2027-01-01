"""Boundaries of monthly leave credits and the historic-hours basis."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.accrual.models import MonthService
from italian_payroll_engine.leave.accrual.rules import (
    _abolished_credit,
    _ferie,
    _month,
    _permit,
    accrue_month,
    worked_weeks,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.hours.models import PeriodHours
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import WorkedWeekHours
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from tests.mutation.italian_payroll_engine.leave.accrual.test_rules import (
    _EX_FEST,
    _RULES,
    _WHOLE,
    _facts,
)


@pytest.mark.parametrize(
    ("year", "fixed", "weekly", "before", "expected"),
    [
        (2026, False, 37, 0, (0, 1)),
        (2026, False, 37, 1, (3, 2)),
        (2026, False, 40, 0, (3, 0)),
        (2026, True, 37, 0, (3, 0)),
        (2027, False, 37, 0, (3, 0)),
    ],
)
def test_abolished_first_holiday_is_withheld_only_in_the_covered_week_and_year(
    year: int, fixed: bool, weekly: int, before: int, expected: tuple[int, int]
) -> None:
    """One of two holidays is scheduled; its usual credit is three twelfths."""
    permit = _EX_FEST.model_copy(
        update={
            "abolished_festivities": True,
            "abolished_scheduled_only": True,
            "abolished_reduction_weeks": frozenset({Decimal(37)}),
            "abolished_quadro_reduction_through": 2026,
        }
    )
    facts = _facts(
        year=year,
        fixed_term=fixed,
        full_time_week=Decimal(weekly),
        festivities=2,
        scheduled_festivities=1,
    )
    credit, exact, retained = _abolished_credit(permit, facts, _WHOLE, before)
    assert (credit, exact, retained) == (Decimal(expected[0]), True, expected[1])


@pytest.mark.parametrize("limited", [False, True])
def test_ferie_credits_the_sickness_adjustment_even_with_restricted_service(
    limited: bool,
) -> None:
    """A credited 26-day twelfth plus half a twelfth gives 39."""
    accrual = FerieAccrual(
        month_credit=MonthCredit.CUMULATED,
        whole_month_absence=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    )
    rules = LeaveRules(default_annual_days=Decimal(26), ferie_accrual=accrual)
    facts = _facts(
        employment=_WHOLE,
        service=MonthService(4, 31),
        unpaid_share=Decimal("0.5"),
        sick_twelfths=Decimal("0.5"),
        ferie_service=MonthService(10, 31) if limited else None,
    )
    assert _ferie(rules, facts, 10) == (Decimal(39), True, 10)


@pytest.mark.parametrize("measure", ["worked_days_only", "absences_by_day", "plain"])
def test_permit_month_keeps_days_carried_from_an_earlier_fraction(measure: str) -> None:
    """Ten previous and ten new days cross 15, with half excluded in day-share mode."""
    permit = _EX_FEST.model_copy(
        update={"month_credit": MonthCredit.CUMULATED, measure: True}
    )
    partial = MonthService(10, 31)
    facts = _facts(employment=partial, worked=partial, unpaid_share=Decimal("0.5"))
    expected = Decimal("0.5") if measure == "absences_by_day" else Decimal(1)
    assert _month(permit, facts, partial, 10) == (expected, True, 20)


@pytest.mark.parametrize(("first", "expected"), [(True, 10), (False, 56)])
def test_permit_first_level_ratio_or_weekly_credit(first: bool, expected: int) -> None:
    """First-level gets 10 twelfths; ordinary gets 8 plus 48 for two weeks."""
    permit = _EX_FEST.model_copy(
        update={
            "first_level_hours": Decimal(40),
            "worked_week_hours": WorkedWeekHours(role="shift", hours=Decimal(2)),
            "month_credit": MonthCredit.CALENDAR_DAYS,
        }
    )
    facts = _facts(
        service=MonthService(15, 30, month_weekdays=22),
        month=4,
        first_level=first,
        part_time_ratio=Decimal("0.5"),
        worked_weeks=2,
        roles=frozenset({"shift"}),
    )
    assert _permit(permit, facts, 0) == (Decimal(expected), True, 0)


@pytest.mark.parametrize("keep", [False, True])
def test_only_day_buckets_keep_the_period_hours_ratio(keep: bool) -> None:
    """Historic hours scale 21 ferie twelfths to 10.5; ROL is unaffected."""
    rules = _RULES.model_copy(update={"period_hours": PeriodHours() if keep else None})
    account = accrue_month(LeaveAccount(), rules, _facts(hours_ratio=Decimal("0.5")))
    assert account.balance(LeaveBucket.FERIE, 2026).hours_twelfths == (
        Decimal("10.5") if keep else None
    )
    assert account.balance(LeaveBucket.ROL, 2026).hours_twelfths is None


@pytest.mark.parametrize(("saturday", "weeks"), [(True, 5), (False, 0)])
def test_sunday_ending_weeks_count_one_hour_on_saturday_not_sunday(
    saturday: bool, weeks: int
) -> None:
    """May 2026 has five Sunday-ending weeks, including May 31."""
    hours = tuple(Decimal(int(n == (5 if saturday else 6))) for n in range(7))
    assert worked_weeks(2026, 5, None, frozenset(), hours) == weeks
