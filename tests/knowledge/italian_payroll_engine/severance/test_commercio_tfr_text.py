"""Commercio Confcommercio art. 253, the TFR (2026 text, PDF pp. 245-246).

The yearly pay of the TFR leaves out "i compensi per lavoro straordinario
e per lavoro festivo", and for a suspension of art. 2110 c.c. counts "in
luogo delle indennità economiche corrisposte dagli istituti assistenziali
[...] l'equivalente della retribuzione".  Level 4, March 2026: the base is
1,781.68 in each case, 1,781.68 / 13.5 = 131.98 less 0.50% of the INPS
base (L. 297/1982 art. 3): 1,782 alone, 1,806 with two weekday overtime
hours (24.39), 1,096 with ten days of paternity leave paid by INPS.
"""

from __future__ import annotations

from datetime import date, timedelta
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
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    PaternityLeaveEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)
_PATERNITY = tuple(
    d
    for d in (date(2026, 3, 2) + timedelta(days=i) for i in range(12))
    if d.weekday() < 5
)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("events", "ivs_base", "accrued"),
    [
        ((), Decimal(1782), Decimal("123.07")),
        (
            (OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=OvertimeKind.WEEKDAY),),
            Decimal(1806),
            Decimal("122.95"),
        ),
        ((PaternityLeaveEvent(_PATERNITY),), Decimal(1096), Decimal("126.50")),
    ],
    ids=["month", "overtime", "paternity"],
)
def test_the_tfr_base_of_art_253(
    events: tuple[WorkEvent, ...], ivs_base: Decimal, accrued: Decimal
) -> None:
    """The base stays the monthly pay; only the 0.50% follows the INPS base."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    (item,) = [i for i in result.pay_items if type(i).__name__ == "TfrAccrualItem"]

    assert (
        decision.inputs["base"],
        decision.inputs["additional_ivs_base"],
        item.amount,
    ) == (Decimal("1781.68"), ivs_base, accrued)
