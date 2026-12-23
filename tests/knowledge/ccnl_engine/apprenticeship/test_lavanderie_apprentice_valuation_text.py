"""Lavanderie industriali art. 45: the apprentice for level A2.

Renewal of 19 May 2026 (PDF pp. 6-7): "due periodi, di cui il primo di 20 mesi
ed il secondo di 4 mesi", with a valuation of "l'idoneità a passare al modulo
superiore al termine di 12 mesi".  Without the outcome the run pays the 20
months and a notice gives both amounts.

March 2026: A1 1,523.77; A2 1,723.06 and 52.68 of incentive, 1,775.74.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from ccnl_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.ccnl_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult

pytestmark = pytest.mark.census("lavanderie-industriali-assosistema")

_CODE = "apprentice_valuation_unknown"


def _run(contract: Apprentice | Permanent, level: str = "A2") -> PeriodResult:
    hired = date(2026, 1, 1)
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="lavanderie-industriali-assosistema",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=contract,
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )


@pytest.mark.parametrize(
    ("months", "passed", "pay", "noticed"),
    [
        (0, None, "1523.77", False),
        (11, None, "1523.77", False),
        (12, None, "1523.77", True),
        (19, None, "1523.77", True),
        (20, None, "1775.74", False),
        (11, True, "1523.77", False),
        (12, True, "1775.74", False),
        (19, True, "1775.74", False),
        (20, True, "1775.74", False),
        (12, False, "1523.77", False),
        (19, False, "1523.77", False),
        (20, False, "1775.74", False),
    ],
)
def test_the_passage_to_a2(
    months: int,
    passed: bool | None,
    pay: str,
    noticed: bool,
) -> None:
    """After 20 months, after 12 for who is found fit."""
    result = _run(Apprentice(months, valuation_passed=passed))

    assert result.period_gross == Decimal(pay)
    assert (_CODE in {i.code for i in result.issues}) is noticed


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
def test_the_other_levels_have_no_valuation(level: str, months: int, pay: str) -> None:
    """Their periods last 12 months, whatever the caller states."""
    for passed in (None, True):
        result = _run(Apprentice(months, valuation_passed=passed), level)
        assert result.period_gross == Decimal(pay)
        assert _CODE not in {i.code for i in result.issues}


def test_a_qualified_worker_has_no_notice() -> None:
    """The valuation belongs to the apprenticeship."""
    assert _CODE not in {i.code for i in _run(Permanent()).issues}
