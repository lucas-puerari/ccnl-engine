"""Lavanderie industriali art. 45: the apprentice for level A2.

Renewal of 19 May 2026 (PDF pp. 6-7): "due periodi, di cui il primo di 20 mesi
ed il secondo di 4 mesi", with a valuation of "l'idoneità a passare al modulo
superiore al termine di 12 mesi".  Without the outcome the run pays the 20
months and a notice gives both amounts.

The clause starts on 1 January 2026.  Who was hired before keeps the text of 28
March 2023 (PDF pp. 63-64): "decorrenza dall'inizio del secondo periodo", and
the table prints "-" as the first one, so A2 from the hire.

March 2026: A1 1,523.77; A2 1,723.06 and 52.68 of incentive, 1,775.74.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("lavanderie-industriali-assosistema")

_CODE = "apprentice_valuation_unknown"
_HIRE = "hire_cohort_unknown"


def _run(
    contract: Apprentice | Permanent,
    level: str = "A2",
    *,
    hired: date | None = date(2026, 1, 1),
    month: tuple[int, int] = (2026, 3),
) -> PeriodResult:
    year, number = month
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, number),
            payment_date=date(year, number, 27),
            employment=Employment(
                ccnl_id="lavanderie-industriali-assosistema",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=contract,
                employment_period=None if hired is None else EmploymentPeriod(hired),
                seniority=None
                if hired is None
                else SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("hired", "months", "pay"),
    [
        (date(2025, 12, 31), 2, "1775.74"),
        (date(2026, 1, 1), 2, "1523.77"),
        (date(2025, 4, 1), 11, "1775.74"),
        (date(2025, 3, 1), 12, "1775.74"),
        (date(2024, 8, 1), 19, "1775.74"),
        (date(2024, 7, 1), 20, "1775.74"),
    ],
)
def test_the_day_of_the_hire_chooses_the_text(
    hired: date, months: int, pay: str
) -> None:
    """March 2026: A2 from the hire up to 31 December 2025, A1 from the day after."""
    for passed in (None, True, False):
        result = _run(Apprentice(months, valuation_passed=passed), hired=hired)
        assert result.period_gross == Decimal(pay)
        assert not {_CODE, _HIRE} & _codes(result)


@pytest.mark.parametrize(
    ("months", "passed", "pay", "noticed"),
    [
        (11, None, "1523.77", False),
        (12, None, "1523.77", True),
        (19, None, "1523.77", True),
        (20, None, "1775.74", False),
        (11, True, "1523.77", False),
        (12, True, "1775.74", False),
        (19, True, "1775.74", False),
        (12, False, "1523.77", False),
        (19, False, "1523.77", False),
        (20, False, "1775.74", False),
    ],
)
def test_months_from_another_employer(
    months: int,
    passed: bool | None,
    pay: str,
    noticed: bool,
) -> None:
    """Hired on 1 January 2026 with credited months: 20, or 12 when found fit."""
    result = _run(Apprentice(months, valuation_passed=passed))

    assert result.period_gross == Decimal(pay)
    assert (_CODE in _codes(result)) is noticed


@pytest.mark.parametrize(("month", "months"), [((2026, 12), 11), ((2027, 1), 12)])
def test_the_first_notice_of_who_brings_no_months(
    month: tuple[int, int], months: int
) -> None:
    """Hired on 1 January 2026: the thirteenth month is January 2027."""
    result = _run(Apprentice(months), month=month)

    assert (_CODE in _codes(result)) is (months == 12)


def test_the_hire_date_not_stated() -> None:
    """The 20 months, with an issue only for an apprentice to A2."""
    result = _run(Apprentice(2), hired=None)

    assert result.period_gross == Decimal("1523.77")
    (issue,) = (i for i in result.issues if i.code == _HIRE)
    assert (issue.capability, issue.fact) == ("base_salary", "seniority")
    assert "hired by 2025-12-31" in issue.message
    assert _HIRE not in _codes(_run(Apprentice(2), "B1", hired=None))
    assert _HIRE not in _codes(_run(Permanent(), hired=None))


def test_the_notice_names_the_input_and_both_amounts() -> None:
    """It does not block the payslip."""
    (issue,) = (i for i in _run(Apprentice(12)).issues if i.code == _CODE)

    assert issue.message == (
        "an apprentice for level A2 found fit passes to level A2 after 12 months, "
        "1775.74 a month full time; the outcome of the valuation is not stated, and "
        "the amounts shown pay level A1, 1523.77 a month: state "
        "Apprentice.valuation_passed"
    )
    assert issue.fact == "valuation_passed"
    assert issue.capability == "base_salary"
    assert issue.blocks is False
    assert issue.source is not None
    assert issue.source.page == "6"


@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("A3", 11, "1523.77"),
        ("A3", 12, "1775.74"),
        ("B1", 11, "1775.74"),
        ("B1", 12, "1871.16"),
        ("C3", 11, "2552.44"),
        ("C3", 12, "2980.35"),
    ],
)
def test_the_other_levels_have_one_text(level: str, months: int, pay: str) -> None:
    """Periods of 12 months, whatever the hire and the valuation."""
    for hired in (date(2025, 12, 31), date(2026, 1, 1)):
        result = _run(Apprentice(months, valuation_passed=True), level, hired=hired)
        assert result.period_gross == Decimal(pay)
        assert _CODE not in _codes(result)


def test_a_qualified_worker_has_no_notice() -> None:
    """The valuation belongs to the apprenticeship."""
    assert _CODE not in _codes(_run(Permanent()))
