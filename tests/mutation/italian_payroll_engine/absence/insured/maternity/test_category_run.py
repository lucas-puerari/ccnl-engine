"""A run of a leave whose top-up is of some categories alone (Multiservizi)."""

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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory


@pytest.mark.parametrize(
    ("category", "top_up", "asked"),
    [
        (WorkerCategory.IMPIEGATO, "51.30", 0),
        (WorkerCategory.OPERAIO, "0", 0),
        (None, "0", 1),
    ],
    ids=["impiegata", "operaia", "unknown"],
)
def test_the_leave_is_topped_up_by_category(
    category: WorkerCategory | None, top_up: str, asked: int
) -> None:
    """1,442.86 less 80% of its 14 / 12, 31 days: 51.30, to the impiegata alone."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="multiservizi-anip",
                level_code="4",
                category=category,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31)),)
            ),
        )
    )

    (decision,) = [d for d in result.decisions if d.capability == "maternity_leave"]
    codes = [i.code for i in result.issues]
    assert decision.inputs["integration"] == Decimal(top_up)
    assert codes.count("maternity_category_unknown") == asked
    assert "insured_absence_ccnl_not_modelled" not in codes
