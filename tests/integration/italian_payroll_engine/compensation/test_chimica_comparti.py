"""Published Federchimica comparto TEM tables, selected through the public API."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.period.results import PeriodResult

_ID = "chimica-farmaceutica-federchimica"
_ENGINE = PayrollEngine.bundled()


def _run(level: str, subsector: str | None, year: int, month: int) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                employment_period=EmploymentPeriod(date(2024, 7, 1), None),
                pension_fund=NoPensionFund(),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(50),
                subsector=subsector,
                second_level_premium=True,
            ),
        )
    )


@pytest.mark.parametrize(
    ("level", "sector", "year", "month", "expected"),
    [
        ("D1", "fibre", 2026, 1, "2300.26"),
        ("D1", "fibre", 2026, 7, "2356.26"),
        ("C3", "abrasivi", 2026, 1, "2164.97"),
        ("Q1", "lubrificanti", 2026, 1, "3559.00"),
        ("Q1", "lubrificanti", 2026, 7, "3652.00"),
    ],
)
def test_comparto_monthly_tem(
    level: str, sector: str, year: int, month: int, expected: str
) -> None:
    """The selected sector's monthly base earning matches the published table."""
    result = _run(level, sector, year, month)
    (base,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    assert base.amount == Decimal(expected)


def test_sector_only_level_and_missing_positions() -> None:
    """A sector-only level needs its sector; absent levels cannot be selected."""
    with pytest.raises(InvalidInputError, match="exists only"):
        _run("C3", None, 2026, 1)
    with pytest.raises(InvalidInputError, match="not in the table"):
        _run("A2", "abrasivi", 2026, 1)
    with pytest.raises(InvalidInputError, match="not in the table"):
        _run("D1", "lubrificanti", 2026, 1)
