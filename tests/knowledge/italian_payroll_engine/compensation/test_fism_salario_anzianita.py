"""FISM art. 46: the salario di anzianità, by the day of the hire.

- CCNL 2021-2023 (CNEL, PDF p. 32), table: 27.00 from 31 December 2018 for who was
  hired before that day, 15.00 from 1 September 2023 for who was hired by 31 August
  2023.  The table asks no two years of service, the text above it does: the table
  is followed.
- CCNL 2024-2027 (PDF pp. 35-36): from 1 September 2025, for who had two years of
  service on that day, 15.00 at the levels I-IV and 20.00 at V-VIII held then.

Thirteen payments, in proportion to the hours.  The scatti frozen on 31 December
2015 are on the payslip of each worker: 93.00 for three biennia of a level VI.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.earned.models import EarnedIncrements
from tests.knowledge.italian_payroll_engine.fism_cases import (
    NO_ROLES,
    item,
    items,
    school,
)

pytestmark = pytest.mark.census("scuole-materne-fism")

_I_IV = frozenset({"salario_anzianita_2025_i_iv"})
_V_VIII = frozenset({"salario_anzianita_2025_v_viii"})
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2018, 12, 30), ["27.00", "15.00", "20.00"]),
        (date(2018, 12, 31), ["15.00", "20.00"]),
        (date(2023, 8, 31), ["15.00", "20.00"]),
        (date(2023, 9, 1), ["20.00"]),
        (date(2023, 9, 2), []),
    ],
    ids=["before-2019", "31-december-2018", "31-august-2023", "two-years", "later"],
)
def test_the_sums_of_the_three_renewals(hired: date, paid: list[str]) -> None:
    """Level VI: 62.00 a month for who was hired before 2019."""
    assert items(school(hired=hired), "SALARIO_ANZIANITA") == [
        Decimal(amount) for amount in paid
    ]


@pytest.mark.parametrize(
    ("level", "roles", "paid"),
    [
        ("IV", NO_ROLES, "15.00"),
        ("V", NO_ROLES, "20.00"),
        ("V", _I_IV, "15.00"),
        ("IV", _V_VIII, "20.00"),
        ("IV", _I_IV, "15.00"),
        ("V", None, "20.00"),
    ],
    ids=["iv", "v", "raised-since", "lowered-since", "same-group", "roles-unknown"],
)
def test_the_sum_of_2025_is_of_the_level_held_on_the_day(
    level: str, roles: frozenset[str] | None, paid: str
) -> None:
    """The level of the run stands for it, unless a role states the other group."""
    result = school(level=level, week=37, hired=date(2023, 9, 1), roles=roles)

    assert items(result, "SALARIO_ANZIANITA") == [Decimal(paid)]


def test_the_thirteenth_and_the_part_time() -> None:
    """The 13th holds the three sums, half the hours half of them."""
    hired = date(2018, 1, 1)
    december = school(hired=hired, run=_THIRTEENTH, month=12)

    assert december.period_gross == Decimal("1761.55")
    assert school(hired=hired, hours=16).period_gross == Decimal("860.78")


def test_the_run_asks_the_day_of_the_hire() -> None:
    """Without it the sums are left out, and the run is not payable."""
    seniority = SeniorityFact.since(date(2018, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    result = school(employment_period=None, seniority=seniority)
    (issue,) = (i for i in result.issues if i.code == "allowance_hire_date_unknown")

    assert result.period_gross == Decimal("1659.55")
    assert "SALARIO_ANZIANITA_2018, SALARIO_ANZIANITA_2023" in issue.message
    assert issue.blocks


def test_the_frozen_scatti_are_those_of_the_payslip() -> None:
    """In service on 31 December 2015: 93.00 as stated, or a missing fact."""
    hired = date(2009, 9, 1)
    since = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    stated = replace(since, earned=EarnedIncrements(3, Decimal("93.00")))
    paid = school(hired=hired, seniority=stated)
    codes = {
        day: {i.code for i in school(hired=day).issues}
        for day in (date(2015, 12, 31), date(2016, 1, 1))
    }

    assert item(paid, "seniority") == Decimal("93.00")
    assert paid.period_gross == Decimal("1814.55")
    assert "frozen_increments_unknown" in codes[date(2015, 12, 31)]
    assert "frozen_increments_unknown" not in codes[date(2016, 1, 1)]
