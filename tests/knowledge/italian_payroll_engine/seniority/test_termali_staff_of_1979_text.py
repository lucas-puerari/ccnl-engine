"""Aziende termali art. 36, norme transitorie: the staff in service in 1979.

"Gli impiegati e gli intermedi in forza alla data del 31 dicembre 1979 [...]
manterranno in cifra gli importi degli scatti già maturati [...] nei limiti di
un numero complessivo [...] pari a 13 scatti se impiegati"; the operai up to
six.  The later staff of level 5 have five increments of 11.36: 56.80.  What
the old staff keep is on the payslip, so the run asks for it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CODE = "frozen_increments_unknown"
_O, _I, _Q = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO
_IN_SERVICE = date(1979, 12, 31)
pytestmark = pytest.mark.census("aziende-termali-federterme")


def _run(
    category: WorkerCategory | None,
    hired: date = _IN_SERVICE,
    earned: EarnedIncrements | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="5",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact(
                    554, date(2026, 3, 1), SenioritySource.PAYSLIP, earned=earned
                ),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )


def _seniority(result: PeriodResult) -> tuple[Decimal | None, str, CalculationStatus]:
    (found,) = (d for d in result.decisions if d.capability == "seniority")
    return found.amount, found.reason_code, found.status


@pytest.mark.parametrize("category", [_O, _I])
def test_the_increments_of_the_staff_of_1979_are_asked(
    category: WorkerCategory,
) -> None:
    """Five increments are not theirs: the run is incomplete and says so."""
    result = _run(category)

    (issue,) = (i for i in result.issues if i.capability == "seniority")
    assert (issue.code, issue.fact) == (_CODE, "earned")
    assert issue.status is CalculationStatus.INCOMPLETE
    assert "Employment.category" not in issue.message
    assert _seniority(result) == (
        None,
        "required_fact_missing",
        CalculationStatus.PROVISIONAL,
    )


def test_one_issue_names_the_category_too() -> None:
    """The maximum goes by category: both facts in one message."""
    (issue,) = (i for i in _run(None).issues if i.capability == "seniority")

    assert issue.code == _CODE
    assert "SeniorityFact.earned" in issue.message
    assert "Employment.category" in issue.message


@pytest.mark.parametrize(
    ("category", "count", "monthly"), [(_I, 13, "147.68"), (_O, 6, "68.16")]
)
def test_the_stated_amount_is_paid_whole(
    category: WorkerCategory, count: int, monthly: str
) -> None:
    """The amount of the payslip, past the five increments of the table."""
    amount = Decimal(monthly)
    kept = _run(category, earned=EarnedIncrements(count, amount))

    assert _seniority(kept) == (amount, "increments_applied", CalculationStatus.FINAL)
    assert _CODE not in {i.code for i in kept.issues}
    assert kept.period_gross == Decimal("1464.11") + amount


def test_a_worker_hired_after_has_the_five_of_the_table() -> None:
    """Hired on 1 January 1980: 5 x 11.36, and nothing is asked."""
    result = _run(_O, date(1980, 1, 1))

    assert _seniority(result)[0] == Decimal("56.80")
    assert _CODE not in {i.code for i in result.issues}
