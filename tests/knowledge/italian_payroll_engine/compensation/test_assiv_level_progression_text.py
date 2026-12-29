"""2013 art. 31 p. 39; 2023 renewal p. 2: 18 months at each GPG level.

The 2023 text shortens the former 24 months from 1 June 2023. The 2013
article counts effective service; a guard already serving in June 2023 does
not restart the clock. Passage takes effect the first day of the next month.
At April 2026 the level-six, five and four minima are EUR 1,293.87,
1,393.87 and 1,468.88 respectively.
"""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.seniority.inputs import EarnedIncrements

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _base(level: str, started: date, year: int, month: int) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="vigilanza-privata-assiv",
                roles=frozenset(),
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(started),
                seniority=(
                    replace(
                        SeniorityFact.since(started, SenioritySource.EMPLOYER_RECORDS),
                        earned=EarnedIncrements(1, Decimal("19.66")),
                    )
                    if started.year in {2013, 2023}
                    else SeniorityFact.since(started, SenioritySource.EMPLOYER_RECORDS)
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                level_started_on=started,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return sum(
        (item.amount for item in result.pay_items if item.item_id.startswith("base_")),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("level", "started", "year", "month", "expected"),
    [
        ("6", date(2024, 10, 1), 2026, 3, "1246.73"),
        ("6", date(2024, 10, 1), 2026, 4, "1393.87"),
        ("5", date(2024, 10, 1), 2026, 3, "1346.73"),
        ("5", date(2024, 10, 1), 2026, 4, "1468.88"),
        ("6", date(2023, 5, 1), 2026, 4, "1393.87"),
        ("6", date(2023, 5, 1), 2026, 5, "1468.88"),
    ],
    ids=[
        "sixth-last-month",
        "sixth-promoted",
        "fifth-last-month",
        "fifth-promoted",
        "already-in-service-2023",
        "second-passage",
    ],
)
def test_the_guard_advances_after_eighteen_months(
    level: str, started: date, year: int, month: int, expected: str
) -> None:
    """The signed minimum changes at the first day after the completed term."""
    assert _base(level, started, year, month) == Decimal(expected)


def test_protected_pre_2013_junior_cohort_cannot_be_advanced_by_new_rule() -> None:
    """Art. 31 p. 39 preserves earlier progression terms, not supplied here.

    A 2012 hire reported at level 5 must not silently receive the 2023
    18-month advancement. The caller must determine the correct level from
    the old personnel record; a stated level 4 pays EUR 1,468.88 in April.
    """
    for hire in (date(2012, 1, 1), date(2013, 4, 8)):
        with pytest.raises(
            InvalidInputError, match="does not cover a hire before its first cohort"
        ):
            _base("5", hire, 2026, 4)
    assert _base("5", date(2013, 4, 9), 2026, 4) == Decimal("1468.88")
    assert _base("4", date(2012, 1, 1), 2026, 4) == Decimal("1468.88")
