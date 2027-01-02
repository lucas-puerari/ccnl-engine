"""Contractual boundaries for the first payment of a seniority increment."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pay_item.facade import SeniorityEarning


def _scatti(slug: str, level: str, hired: date, year: int, month: int) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=slug,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact(0, hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, SeniorityEarning)
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(("day", "march"), [(15, "33.10"), (16, "0")])
@pytest.mark.census("autorimesse-ic35")
def test_autorimesse_art_42(day: int, march: str) -> None:
    """A1: 16 days of March remain after the 15th, but only 15 after the 16th."""
    hired = date(2024, 3, day)
    assert _scatti("autorimesse-ic35", "A1", hired, 2026, 3) == Decimal(march)
    assert _scatti("autorimesse-ic35", "A1", hired, 2026, 4) == Decimal("33.10")


@pytest.mark.parametrize(("day", "march"), [(15, "24.17"), (16, "0")])
@pytest.mark.census("autostrade-trafori")
def test_autostrade_art_36(day: int, march: str) -> None:
    """D: a whole EUR 24.17 if more than 15 calendar days remain."""
    hired = date(2024, 3, day)
    assert _scatti("autostrade-trafori", "D", hired, 2026, 3) == Decimal(march)
    assert _scatti("autostrade-trafori", "D", hired, 2026, 4) == Decimal("24.17")


@pytest.mark.parametrize(
    ("hire_year", "day", "march", "april"),
    [
        (2024, 1, "26.60", "53.20"),
        (2024, 15, "26.60", "53.20"),
        (2024, 16, "0", "53.20"),
        (2022, 15, "79.80", "106.40"),
        (2022, 16, "53.20", "106.40"),
    ],
)
@pytest.mark.census("consorzi-agrari-assocap")
def test_consorzi_art_34(hire_year: int, day: int, march: str, april: str) -> None:
    """Level 1: EUR 53.20 per step; only the new step is halved in March."""
    hired = date(hire_year, 3, day)
    assert _scatti("consorzi-agrari-assocap", "1", hired, 2026, 3) == Decimal(march)
    assert _scatti("consorzi-agrari-assocap", "1", hired, 2026, 4) == Decimal(april)
