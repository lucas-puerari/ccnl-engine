"""Distribuzione cooperativa: tables, cash allowance, addendum, duties, sales.

Renewal of 29 March 2024 (CNEL 183889): art. 185, p. 70, the increases by level;
p. 73, the addendum of January 2026; art. 45, p. 35, higher duties; art. 47,
p. 35, the excess kept "come assegno ad personam".  Text of 2011 (CNEL 92765):
art. 188, p. 102, cash allowance of 5% of the paga base; Allegato 9, p. 156, a
fixed part and commissions at least 5% above the paga base; art. 182 c. 4, p. 98,
the steps take the new amounts "in occasione del nuovo scatto".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentSector,
    HigherDuties,
    IndividualElement,
    PriorYearTaxFacts,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import (
    amount,
    items,
    run,
)

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")

_PART_TIME = {
    "weekly_hours": WeeklyHours(Decimal(24)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}
_ADDENDUM = {"roles": frozenset({"una_tantum_addendum_2024"})}
_CASHIER = {"roles": frozenset({"cassiere"})}


@pytest.mark.parametrize(
    ("year", "month", "base"),
    [
        (2026, 1, "1236.43"),
        (2026, 10, "1236.43"),
        (2026, 11, "1271.43"),
        (2027, 2, "1271.43"),
        (2027, 3, "1311.43"),
    ],
)
def test_the_steps_of_the_level_4_table(year: int, month: int, base: str) -> None:
    """1,071.43 + 30 + 70 + 30 + 35, then 35 in November 2026 and 40 in 2027."""
    result = run(month, year=year)

    assert items(result, "base_salary") == {"base_salary": Decimal(base)}


@pytest.mark.parametrize(
    ("level", "base"),
    [
        ("Q", "2189.52"),
        ("1", "1992.03"),
        ("2", "1734.43"),
        ("3S", "1545.54"),
        ("3", "1433.93"),
        ("4S", "1330.89"),
        ("4", "1236.43"),
        ("5", "1116.20"),
        ("6", "858.62"),
    ],
)
def test_the_nine_levels_of_the_classification(level: str, base: str) -> None:
    """Art. 43 c. 2, p. 22: nine amounts, those of December 2025."""
    result = run(3, level=level)

    assert items(result, "base_salary") == {"base_salary": Decimal(base)}


@pytest.mark.parametrize(
    ("level", "pay"),
    [
        ("Q", "301.04"),
        ("1", "273.89"),
        ("2", "238.47"),
        ("3S", "212.50"),
        ("3", "197.15"),
        ("4S", "182.99"),
        ("4", "170.00"),
        ("5", "153.47"),
        ("6", "118.06"),
    ],
)
def test_the_addendum_of_january_2026(level: str, pay: str) -> None:
    """Paid whole to who is in service; the employer states it is due."""
    assert amount(run(1, level=level, employment=_ADDENDUM), "_evt0") == Decimal(pay)


def test_the_addendum_follows_the_part_time_and_the_statement() -> None:
    """170.00 x 24 / 40 = 102.00; nothing when the employer paid the 30 euro."""
    part_time = run(1, employment={**_PART_TIME, **_ADDENDUM})

    assert amount(part_time, "_evt0") == Decimal("102.00")
    assert not items(run(1), "_evt0")


def test_the_cash_allowance() -> None:
    """1,236.43 x 5% = 61.82; in the 13th of 2026 1,271.43 x 5% = 63.57."""
    thirteenth = PayrollRun.thirteenth(2026, 12)

    assert items(run(3, employment=_CASHIER), "IND_CASSA") == {
        "allowance_IND_CASSA": Decimal("61.82")
    }
    assert items(run(12, payroll=thirteenth, employment=_CASHIER), "IND_CASSA") == {
        "allowance_IND_CASSA": Decimal("63.57")
    }


def test_the_increase_of_the_renewal_is_taxed_at_5_per_cent() -> None:
    """Income of 2025 24,000: 1,236.43 - 1,101.43 = 135.00, at 5% 6.75.

    Law 199/2025 art. 1 c. 7, for a renewal signed in 2024.
    """
    result = run(
        3,
        employment={"sector": EmploymentSector.PRIVATE},
        prior_year=PriorYearTaxFacts(employment_income=Decimal(24000)),
    )
    taxes = [
        e.amount for e in result.ledger_entries if e.account.value == "substitute_tax"
    ]

    assert sum(taxes) == Decimal("6.75")


def test_higher_duties_pay_the_difference_between_the_levels() -> None:
    """Level 3 on top of level 4: 1,965.31 - 1,764.02 = 201.29."""
    duties = (HigherDuties("3", started_on=date(2026, 2, 1)),)
    result = run(3, employment={"higher_duties": duties})

    assert items(result, "HIGHER_DUTIES") == {
        "allowance_HIGHER_DUTIES": Decimal("201.29")
    }


def test_a_promotion_keeps_the_excess() -> None:
    """Level 4 with 300 on top, then level 3: 2,064.02 - 1,965.31 = 98.71 stays.

    The employer states the excess as an individual element.
    """
    before = run(
        3,
        employment={
            "individual_elements": (IndividualElement("superminimo", Decimal(300)),)
        },
    )
    excess = before.period_gross - run(3, level="3").period_gross
    after = run(
        3,
        level="3",
        employment={"individual_elements": (IndividualElement("ad_personam", excess),)},
    )

    assert excess == Decimal("98.71")
    assert after.period_gross == before.period_gross == Decimal("2064.02")


def test_the_steps_keep_their_amount_until_the_next_one() -> None:
    """From 5 to 4 with four steps: 18.84 x 4 = 75.36, not 19.93 x 4 = 79.72."""
    promoted = SeniorityFact(
        months=146,
        as_of=date(2026, 3, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
        promotion=SeniorityPromotion(effective_on=date(2026, 2, 1), from_level="5"),
    )
    result = run(3, hired=date(2014, 1, 1), employment={"seniority": promoted})

    assert items(result, "seniority") == {"seniority": Decimal("75.36")}


def test_the_minimum_of_a_seller_on_commission() -> None:
    """900 fixed and no sale: 1,236.43 x 1.05 - 900 = 398.25."""
    result = run(3, facts={"commission": CommissionFacts(fixed_part=Decimal(900))})

    assert amount(result, "commission_guarantee_2026-03-regular") == Decimal("398.25")
