"""Calzaturiero apprentices by the area of the workplace, March 2026.

Art. 23 (pp. 51-52 of the CCNL 17 July 2024): 80%, 90% and 100% of the
minimo in the three periods, 70%, 80% and 90% in the Objective 1 areas; the
periods are 12, 12 and 12 months for levels 5 to 2s, 11, 11 and 14 for
levels 8-7 and 6.  Level 4 minimo 1930.50, level 6 minimo 2109.29.

- level 4, Objective 1, month 11: 1930.50 x 0.70 = 1351.35;
- level 4, Objective 1, month 12: 1930.50 x 0.80 = 1544.40;
- level 4, Objective 1, month 30: 1930.50 x 0.90 = 1737.45;
- level 4, elsewhere, month 11: 1930.50 x 0.80 = 1544.40;
- level 4, elsewhere, month 12: 1930.50 x 0.90 = 1737.45;
- level 6, elsewhere, month 11: 2109.29 x 0.90 = 1898.361 -> 1898.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    MissingRequiredFactError,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, NoPensionFund


def _base(level: str, months: int, area: bool | None) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="calzaturiero-assocalzaturifici",
                level_code=level,
                contract_type=Apprentice(
                    months_elapsed=months, objective_one_area=area
                ),
                employment_period=EmploymentPeriod(date(2025, 1, 1), None),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )
    (item,) = (i for i in result.pay_items if i.item_id.startswith("base_salary"))
    return item.amount


@pytest.mark.census("calzaturiero-assocalzaturifici")
@pytest.mark.parametrize(
    ("level", "months", "area", "amount"),
    [
        ("4", 11, True, "1351.35"),
        ("4", 12, True, "1544.40"),
        ("4", 30, True, "1737.45"),
        ("4", 11, False, "1544.40"),
        ("4", 12, False, "1737.45"),
        ("6", 11, False, "1898.36"),
    ],
)
def test_the_percentage_of_the_area_and_period(
    level: str, months: int, area: bool, amount: str
) -> None:
    """The minimo of the level at the percentage of the area and period."""
    assert _base(level, months, area) == Decimal(amount)


def test_an_unstated_area_is_a_missing_fact() -> None:
    """The CCNL pays the Objective 1 areas apart: the area must be stated."""
    with pytest.raises(MissingRequiredFactError, match="objective_one_area"):
        _base("4", 11, None)
