"""Research agreement: 2006 art. 19 c. 10, p. 61; 2026 C3, p. 24."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.working_time.week.rules import with_week_days
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

pytestmark = pytest.mark.census("enti-ricerca-aran")


@pytest.mark.parametrize(
    ("level", "annual_2026", "annual_2027"),
    [
        ("IV", "31148.85", "31646.97"),
        ("V", "28301.78", "28754.30"),
        ("VI", "26041.51", "26457.91"),
        ("VII", "23853.54", "24234.90"),
        ("VIII", "22563.12", "22923.96"),
    ],
)
@pytest.mark.parametrize("year", [2026, 2027])
def test_tabella_c3_monthly_base(
    level: str, annual_2026: str, annual_2027: str, year: int
) -> None:
    """C3 p. 24: annual table over 12, plus a separate thirteenth month."""
    annual = Decimal(annual_2026 if year == 2026 else annual_2027)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 27),
            employment=Employment(
                ccnl_id="enti-ricerca-aran",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(year, 1, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )
    assert sum(
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("base_salary_")
    ) == (annual / 12).quantize(Decimal("0.01"))


@pytest.mark.parametrize(
    ("week", "months", "expected"),
    [(5, 0, "41"), (5, 36, "43"), (6, 0, "45"), (6, 36, "47")],
)
def test_radiation_recovery_entitlement(week: int, months: int, expected: str) -> None:
    """Art. 6 c. 16 p. 32: 15 extra days, taken as one block by the caller."""
    contract = with_week_days(load_ccnl("enti-ricerca-aran"), week)
    assert contract.work_rules is not None
    rules = contract.work_rules.leave_rules
    assert rules is not None
    assert rules.annual_days(
        months, date(2026, 3, 31), frozenset({"radiation_recovery"})
    ) == Decimal(expected)


def test_vertical_week_prorates_days_not_horizontal_hours() -> None:
    """Art. 19 c. 10 p. 61: 28 x 3/5 / 12 = 1.4 days in March.

    Horizontal 22.2 hours over five days keeps 28/12 days, with reduced pay.
    """
    results = []
    for hours in (
        (Decimal("7.4"),) * 3 + (Decimal(0),) * 4,
        (Decimal("4.44"),) * 5 + (Decimal(0),) * 2,
    ):
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 3),
                payment_date=date(2026, 3, 27),
                employment=Employment(
                    ccnl_id="enti-ricerca-aran",
                    level_code="VI",
                    category=WorkerCategory.IMPIEGATO,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(date(2020, 1, 1)),
                    weekly_hours=WeeklyHours(Decimal("22.2")),
                    full_time_weekly_hours=WeeklyHours(Decimal(37)),
                    full_time_week_days=5,
                    work_pattern=WorkPattern(weekday_hours=hours),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EMPLOYER,
                facts=PeriodFacts(),
            )
        )
        (balance,) = result.closing_state.accrual.leave.balances
        results.append(balance.accrued)
    assert results == [Decimal("1.4"), Decimal(28) / 12]
