"""The seniority increments of a level where they go by category.

Servizi postali art. 35 and allegato 1: the operai of level 3 have one premio
of 49.70, the impiegati 56.86 every two years, the first after four.  Cooperative
agricole arts. 49 and 61, level 4: 24.79 to the impiegati and 11.93 to the
operai every two years.  Multiservizi art. 22, level 3: 58.18 once to the
operai.  Without the category the increments that differ are left out and the
run asks for it; in the first months of service both have none.
"""

from __future__ import annotations

from dataclasses import replace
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

_POSTALI, _MULTI = "servizi-postali-appalto-fise", "multiservizi-anip"
_COOP = "cooperative-consorzi-agricoli"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_CODE = "seniority_category_unknown"


def _run(
    ccnl: str,
    level: str,
    category: WorkerCategory | None,
    hired: date = date(2018, 1, 1),
    run: PayrollRun | None = None,
    earned: EarnedIncrements | None = None,
) -> PeriodResult:
    run = run or PayrollRun.regular(2026, 3)
    seniority = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 28),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=replace(seniority, earned=earned),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "operaio", "impiegato", "unknown"),
    [
        (_POSTALI, "3", "1569.12", "1690.00", "1519.42"),
        (_COOP, "4", "1767.45", "1818.89", "1719.73"),
        (_MULTI, "3", "1427.48", "1637.23", "1369.30"),
    ],
)
def test_the_increments_that_differ_are_left_out(
    ccnl: str, level: str, operaio: str, impiegato: str, unknown: str
) -> None:
    """The pay without them, and one issue that names the category."""
    paid = {c: _run(ccnl, level, c) for c in (_O, _I, None)}

    assert paid[_O].period_gross == Decimal(operaio)
    assert paid[_I].period_gross == Decimal(impiegato)
    assert paid[None].period_gross == Decimal(unknown)
    assert _CODE not in {i.code for c in (_O, _I) for i in paid[c].issues}
    (issue,) = (i for i in paid[None].issues if i.code == _CODE)
    assert (issue.fact, issue.capability) == ("category", "seniority")
    assert issue.status is CalculationStatus.INCOMPLETE
    assert "category" in {b.detail for b in paid[None].blockers}
    (decision,) = (d for d in paid[None].decisions if d.capability == "seniority")
    assert decision.reason_code == "required_fact_missing"
    assert decision.amount is None


@pytest.mark.parametrize("ccnl", [_POSTALI, _COOP, _MULTI])
def test_no_category_is_asked_before_the_first_increment(ccnl: str) -> None:
    """Hired in January 2026: neither category has an increment yet."""
    result = _run(ccnl, "4", None, date(2026, 1, 1))

    assert _CODE not in {i.code for i in result.issues}
    (decision,) = (d for d in result.decisions if d.capability == "seniority")
    assert decision.reason_code == "zero_confirmed"
    assert decision.amount == 0


def test_a_category_alone_with_an_increment_is_asked() -> None:
    """Three years at level 3: the operaio has 49.70, the impiegato nothing."""
    result = _run(_POSTALI, "3", None, date(2023, 1, 1))

    assert result.period_gross == Decimal("1519.42")
    assert _CODE in {i.code for i in result.issues}


def test_the_thirteenth_asks_too() -> None:
    """The extra month is paid on the same pay."""
    result = _run(_POSTALI, "3", None, run=PayrollRun.thirteenth(2026, 12))

    assert _CODE in {i.code for i in result.issues}


def test_a_stated_amount_both_categories_keep_is_paid() -> None:
    """Hired in 2025, 49.70 kept from before: the same in either category."""
    result = _run(
        _POSTALI,
        "3",
        None,
        date(2025, 1, 1),
        earned=EarnedIncrements(count=1, monthly=Decimal("49.70")),
    )

    assert result.period_gross == Decimal("1569.12")
    assert _CODE not in {i.code for i in result.issues}
