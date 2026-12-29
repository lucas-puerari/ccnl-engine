"""A021 signed 18 June 2024, PDF pp. 18, 39-40 and 47-48.

Art. 12: first-employment workers outside apprenticeship receive 70%, 80%
and 90% of the contractual monthly salary for five months each; after
fifteen months they receive 100%. The national level 6 minimum is 1217.23:
70% is 852.06, 80% is 973.78, 90% is 1095.51 euros per month.
Art. 51: level 6 resignation requires one calendar month, and the notice
indemnity enters the TFR base. Art. 39: at under five years the first three
months of sickness pay in full, the following three at half pay.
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.ledger.models import AccountKind

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


@pytest.mark.parametrize(
    ("month", "expected"),
    [(2, "852.06"), (6, "973.78"), (11, "1095.51")],
)
def test_first_employment_fifteen_months(month: int, expected: str) -> None:
    """The hire began on 1 January 2026, so February is in the first third."""
    year = 2026 + (month - 1) // 12
    calendar_month = (month - 1) % 12 + 1
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, calendar_month),
            payment_date=date(year, calendar_month, 27),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                contract_type=Permanent(entry_pay=True),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    (pay,) = (i.amount for i in result.pay_items if i.kind == "base_salary_earning")
    assert pay == Decimal(expected)


def test_tfr_accrues_after_june_1982() -> None:
    """Art. 54, PDF p. 50 refers to L. 297/1982.

    On one ordinary level 6 month 1217.23 / 13.5 = 90.17, less 0.5% IVS
    of 1217.23 = 6.09, giving an 84.08 EUR TFR quota. Extra pay accrues separately.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert [
        entry.amount
        for entry in result.ledger_entries
        if entry.account is AccountKind.TFR_ACCRUAL
    ] == [Decimal("84.08")]


def test_notice_and_sickness_thresholds() -> None:
    """The notice indemnity enters TFR; first three sick months pay in full."""
    agreement = load_ccnl("impiegati-tecnici-agricoli")
    assert agreement.work_rules is not None
    assert agreement.work_rules.notice is not None
    assert agreement.work_rules.sickness_rules is not None
    assert agreement.work_rules.sickness_rules.cumulation is not None
    assert agreement.work_rules.notice.tfr_base is True
    assert agreement.work_rules.notice.starts == "first_or_sixteenth"
    band = agreement.work_rules.sickness_rules.cumulation.bands[0]
    assert band.full_pay_days == 90
    assert band.steps[0].integration_rate == Decimal("0.5")
