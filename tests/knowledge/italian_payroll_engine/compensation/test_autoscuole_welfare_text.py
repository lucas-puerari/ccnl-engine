"""Autoscuole UNASCA: the welfare of the year.

CCNL of 28 February 2023, art. 51 (p. 60): "a decorrere dal 1° gennaio 2022 le
autoscuole dovranno mettere a disposizione dei lavoratori strumenti di welfare
per un valore di 200,00 euro", to the workers in service on 1 January.
"""

from __future__ import annotations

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
    WeeklyHours,
)


def _notices(month: int, hours: int = 39) -> list[tuple[str, bool]]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 2)),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
        )
    )
    assert not [i for i in result.pay_items if "welfare" in i.item_id]
    return [
        (i.message, i.blocks) for i in result.issues if i.code == "welfare_credit_due"
    ]


@pytest.mark.census("autoscuole-unasca")
def test_the_january_run_names_the_welfare_of_the_year() -> None:
    """200 euro, the same for a part time, in January alone."""
    ((message, blocks),) = _notices(1)
    assert "200.00 euro of welfare available for 2026" in message
    assert not blocks
    assert _notices(1, hours=20) == _notices(1)
    assert _notices(2) == []
