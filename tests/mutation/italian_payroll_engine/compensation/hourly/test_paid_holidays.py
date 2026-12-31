"""Art. 17 holiday quotas of an hourly worker, with Art. 5 and 18 accruals."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    InvalidInputError,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import (
    WeeklyHours,
)
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.facts.inputs import PeriodFacts
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.legal_scenario


def _run(holidays: int | None, *, part_time: bool = False) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="1",
                category=WorkerCategory.OPERAIO,
                seniority=new_hire(),
                pension_fund=NoPensionFund(),
                contract_type=Permanent(),
                weekly_hours=WeeklyHours(Decimal(20)) if part_time else None,
                full_time_weekly_hours=WeeklyHours(Decimal(40)) if part_time else None,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(
                    Decimal(80 if part_time else 160)
                ),
                paid_holiday_days=(
                    None if holidays is None else PaidHolidayDays(holidays)
                ),
            ),
            opening_state=PeriodState.zero(),
            current_year=employment_only(),
        )
    )


def test_one_weekday_holiday_is_paid_in_addition_to_worked_hours() -> None:
    """160 worked + one January holiday x 8 = 168 paid: 1,903.61 gross.

    Base 1,036.56, contingenza 497.28, EDR 10.08; 4.95% of 1,533.84
    is 75.93 and 18.5% is 283.76, with 217.81 remitted net and the
    quota nazionale of 0.22221%, 3.41: 221.22.
    The holiday adds 90.65 gross over 160 worked hours without a holiday.
    """
    result = _run(1)
    assert result.period_gross == Decimal("1903.61")
    assert {
        i.kind: i.amount for i in result.pay_items if i.kind == "base_salary_earning"
    }["base_salary_earning"] == Decimal("1036.56")
    assert sum(
        (i.amount for i in result.pay_items if i.kind == "hourly_percentage_earning"),
        Decimal(0),
    ) == Decimal("359.69")
    assert sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account == "bilateral_fund_employee"
        ),
        Decimal(0),
    ) == Decimal("221.22")
    assert any(
        d.inputs.get("paid_holiday_hours") == Decimal(8) for d in result.decisions
    )
    assert sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account == "pension_fund_employer"
        ),
        Decimal(0),
    ) == Decimal(11)


def test_month_without_eligible_holidays_pays_worked_hours_only() -> None:
    """160 worked + zero holidays: base 987.20 and gross 1,812.96.

    Base of both percentages: 987.20 + 473.60 = 1,460.80;
    riposi 72.31, Cassa Edile 270.25, net accrual 207.43, quota nazionale 3.25.
    """
    result = _run(0)
    assert result.period_gross == Decimal("1812.96")
    assert sum(
        (i.amount for i in result.pay_items if i.kind == "hourly_percentage_earning"),
        Decimal(0),
    ) == Decimal("342.56")
    assert sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account == "bilateral_fund_employee"
        ),
        Decimal(0),
    ) == Decimal("210.68")
    assert any(
        d.inputs.get("paid_holiday_hours") == Decimal(0) for d in result.decisions
    )
    assert sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account == "pension_fund_employer"
        ),
        Decimal(0),
    ) == Decimal(11)


def test_horizontal_part_time_holiday_is_proportional() -> None:
    """20/40 hours: 80 worked + 4 holiday, half the 160+8 full-time pay.

    At 84/86.5 of half-month pay: minimo 518.28, contingenza 248.64,
    EDR 5.04; 4.95% and 18.5% of 766.92 are 37.96 and 141.88.
    Gross is 951.80; without the holiday 906.47 (increment 45.33).
    """
    result = _run(1, part_time=True)
    assert result.period_gross == Decimal("951.80")
    assert any(
        d.inputs.get("paid_holiday_hours") == Decimal(4) for d in result.decisions
    )
    assert _run(0, part_time=True).period_gross == Decimal("906.47")


def test_missing_holiday_count_is_reported_not_treated_as_zero() -> None:
    """160 worked without a holiday count: 1,812.96 shown, not payable.

    Stating zero confirms the same 1,812.96 with no missing holiday issue.
    """
    result = _run(None)
    assert result.period_gross == Decimal("1812.96")
    assert any(issue.fact == "paid_holiday_days" for issue in result.issues)
    assert not any(issue.fact == "paid_holiday_days" for issue in _run(0).issues)


def test_invalid_holiday_count_is_rejected() -> None:
    """A negative count must not create a negative eight-hour quota."""
    with pytest.raises(InvalidInputError):
        PaidHolidayDays(-1)
