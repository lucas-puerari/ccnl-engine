"""Sequence art. 6, PDF pp. 6-7: evaluated steps start next January."""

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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("universita-tecnologi-aran")


@pytest.mark.parametrize(
    ("start", "adjustment", "year", "month", "expected"),
    [
        (date(2020, 3, 1), 0, 2026, 12, "0"),
        (date(2020, 3, 1), 0, 2027, 1, "367.35"),
        (date(2020, 12, 31), 0, 2026, 12, "0"),
        (date(2020, 12, 31), 0, 2027, 1, "367.35"),
        (date(2020, 1, 1), 0, 2026, 12, "0"),
        (date(2020, 1, 1), 0, 2027, 1, "367.35"),
        (date(2019, 3, 1), -12, 2026, 12, "0"),
        (date(2019, 3, 1), -12, 2027, 1, "367.35"),
        (date(2018, 3, 1), -24, 2026, 12, "0"),
        (date(2018, 3, 1), -24, 2027, 1, "367.35"),
        (date(1995, 1, 1), 0, 2026, 12, "1374.53"),
        (date(1995, 1, 1), 0, 2027, 1, "1836.80"),
        (date(2020, 3, 1), None, 2026, 12, "0"),
        (date(2020, 3, 1), None, 2027, 1, "367.35"),
        (date(2020, 3, 1), -12, 2027, 1, "0"),
    ],
)
def test_steps_after_december_evaluation(
    start: date, adjustment: int | None, year: int, month: int, expected: str
) -> None:
    """Six-year first step, then 6+6+6+6+7 years; Table B2 prices steps.

    December 2026 first band has no step. January 2027 first increment
    is EUR 367.35; the four March 2026 steps total 343.63 + 343.64 +
    343.63 + 343.63 = 1,374.53; five January 2027 steps total
    367.35 + 367.37 + 367.35 + 367.36 + 367.37 = 1,836.80.
    Caller-stated negative evaluation and suspensions move eligibility.
    """
    fact = SeniorityFact(
        months=0,
        as_of=start,
        source=SenioritySource.EMPLOYER_RECORDS,
        step_months_adjustment=adjustment,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="universita-tecnologi-aran",
                level_code="TECNOLOGO",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(start),
                seniority=fact,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert sum(
        (i.amount for i in result.pay_items if i.kind == "seniority_earning"),
        Decimal(0),
    ) == Decimal(expected)
    notices = [
        issue for issue in result.issues if issue.code == "step_assessment_assumed"
    ]
    if adjustment is None and Decimal(expected):
        (notice,) = notices
        assert not notice.blocks
        assert notice.fact == "step_months_adjustment"
    else:
        assert not notices
