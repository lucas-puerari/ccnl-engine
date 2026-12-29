"""Art. 36, signed A021, PDF p. 37: 45 EUR cashier risk pay, twelve months.

Only ongoing cash handling qualifies, whether it is the worker's sole job or
combined with other work. The payment is indivisible in a month and is not
part of remuneration. For an absence exceeding a month the caller omits the role.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def _run(*, cashier: bool, extra: bool = False) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.fourteenth(2026, 8)
            if extra
            else PayrollRun.regular(2026, 3),
            payment_date=date(2026, 8, 10) if extra else date(2026, 3, 27),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2024, 1, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset({"cassiere"}) if cashier else frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return result.period_gross


def test_cashier_receives_forty_five_only_in_regular_month() -> None:
    """Art. 36: 45 EUR monthly; twelve payments, not fourteen."""
    assert _run(cashier=True) - _run(cashier=False) == Decimal("45.00")
    assert _run(cashier=True, extra=True) - _run(cashier=False, extra=True) == 0


def test_a_month_of_long_absence_without_cashier_role() -> None:
    """The caller omits the role for this month; none of EUR 45 is paid."""
    assert _run(cashier=False) == Decimal("1217.23")
