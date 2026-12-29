"""Pubblici esercizi FIPE art. 131 c. 4, a festività on the weekly rest.

2018 text: "A tutto il personale assente nelle giornate di festività, per
riposo settimanale [...] dovrà essere corrisposta una giornata di
retribuzione contrattuale senza alcuna maggiorazione", a 26th of the month
(art. 159).  Level IV: 1 November 2026 is a Sunday, 1,692.69 / 26 = 65.10;
a worker resting on Monday has Easter Monday 2026 on the rest, 1,652.69 /
26 = 63.57 in April; with the rest on Sunday, April has none.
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
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _holiday_pay(month: int, rest: Weekday) -> list[Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_rest_day=rest,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return [
        e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("sunday_holiday")
    ]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("month", "rest", "paid"),
    [
        (11, Weekday.SUNDAY, [Decimal("65.10")]),
        (4, Weekday.MONDAY, [Decimal("63.57")]),
        (4, Weekday.SUNDAY, []),
    ],
    ids=["november-sunday", "easter-monday-rest", "april-sunday-rest"],
)
def test_a_day_of_pay_for_the_festivita_on_the_rest(
    month: int, rest: Weekday, paid: list[Decimal]
) -> None:
    """One 26th of the month for each festività on the weekly rest."""
    assert _holiday_pay(month, rest) == paid
