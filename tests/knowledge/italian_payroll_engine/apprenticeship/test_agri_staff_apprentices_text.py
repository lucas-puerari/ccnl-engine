"""A021 annexes E and F, PDF pp. 72-74 and 86-88.

Annex E: professional apprentice for fourth category is two levels below
(1217.23) for 12 months, one below (1278.60) for the next 12, then
fourth category (1335.93). Seasonal apprentices cannot be paid below
fourth category. Annex F: 55% and 70% of the attributed conventional
level for work, 10% of that rate for company training; school is unpaid.

Annex F point 5 (p. 88): the third-level apprentice has 70% of the level on a
path longer than a year, 80% otherwise.  Level 3, 1417.89, for a month of work:
992.52 and 1134.31.
"""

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
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def _gross(
    level: str, apprentice: Apprentice, hired: date = date(2025, 1, 1)
) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code=level,
                contract_type=apprentice,
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return result.period_gross


@pytest.mark.parametrize(
    ("months", "expected"), [(6, "1217.23"), (18, "1278.60"), (30, "1335.93")]
)
def test_professional_apprentice_three_periods(months: int, expected: str) -> None:
    """Annex E, pp. 72-73: fourth category at -2, -1, 0 levels."""
    assert _gross("4", Apprentice(months_elapsed=months)) == Decimal(expected)


def test_an_apprentice_has_the_increment_of_the_level() -> None:
    """Art. 34, p. 36: after two years 1335.93 + 24.79 at category 4."""
    pay = _gross("4", Apprentice(months_elapsed=26), hired=date(2024, 1, 1))
    assert pay == Decimal("1360.72")


def test_seasonal_apprentice_fourth_category_floor() -> None:
    """Annex E, p. 74: even a level 3 first period earns at least 1335.93."""
    assert _gross("3", Apprentice(months_elapsed=6, fixed_term=True)) == Decimal(
        "1335.93"
    )


@pytest.mark.parametrize(
    ("track", "year", "expected"),
    [("qualifica", 3, "0.55"), ("diploma", 5, "0.70")],
)
def test_first_level_apprentice_work_and_training(
    track: str, year: int, expected: str
) -> None:
    """At level 6: (80 work + 20/10 training) / 169 * 1217.23 * rate."""
    rate = Decimal(expected)
    expected_pay = round(Decimal("1217.23") / 169 * 82 * rate, 2)
    assert (
        _gross(
            "6",
            Apprentice(
                months_elapsed=6,
                programme=ApprenticeshipProgramme.FIRST_LEVEL,
                track=track,
                school_year=year,
                hours=DualHours(
                    school=Decimal(69), company_training=Decimal(20), work=Decimal(80)
                ),
            ),
        )
        == expected_pay
    )


@pytest.mark.parametrize(
    ("months", "expected"), [(13, "992.52"), (12, "1134.31")], ids=["long", "short"]
)
def test_third_level_apprentice_pay(months: int, expected: str) -> None:
    """The hours of work alone: 169 of them are the whole month."""
    apprentice = Apprentice(
        months_elapsed=3,
        programme=ApprenticeshipProgramme.THIRD_LEVEL,
        programme_months=months,
        hours=DualHours(
            school=Decimal(0), company_training=Decimal(0), work=Decimal(169)
        ),
    )

    assert _gross("3", apprentice, hired=date(2026, 1, 1)) == Decimal(expected)
