"""The engine refuses the months covered by two historical limits."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.errors import MissingRuleError, UnsupportedTaxYearError
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent


@pytest.mark.parametrize(
    ("agreement", "level", "year", "month", "error"),
    [
        *(
            (
                "turismo-federalberghi-alberghi-minori",
                "4",
                year,
                month,
                MissingRuleError,
            )
            for year, month in [
                (2016, 11),
                (2016, 12),
                *((2017, m) for m in range(1, 13)),
                (2018, 1),
            ]
        ),
        *(
            (
                "marittimi-industria-armatoriale",
                "III",
                year,
                month,
                UnsupportedTaxYearError,
            )
            for year, month in [*((2024, m) for m in range(7, 13)), (2025, 1)]
        ),
    ],
)
def test_no_payslip_in_months_of_historical_limitations(
    agreement: str,
    level: str,
    year: int,
    month: int,
    error: type[MissingRuleError | UnsupportedTaxYearError],
) -> None:
    """Neither the small-hotel ramp nor the maritime arrears can move a result."""
    request = PeriodInput(
        run=PayrollRun.regular(year, month),
        payment_date=date(year, month, 27),
        employment=Employment(
            ccnl_id=agreement,
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2016, 11, 14)),
            pension_fund=NoPensionFund(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
    )
    with pytest.raises(error):
        PayrollEngine.bundled().calculate_period(request)
