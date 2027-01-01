"""The day the pay of a quattordicesima is read on."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_GUARDS = "vigilanza-privata-federdat-gpg"
_HIRED = date(2024, 1, 1)
_PAID = date(2026, 7, 15)
_WORKER = Employment(
    ccnl_id=_GUARDS,
    level_code="IV",
    roles=frozenset(),
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(_HIRED),
    seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
    pension_fund=NoPensionFund(),
    tfr_treasury_fund=False,
)
_EMPLOYER = EmployerProfile(headcount=Headcount(20))


def _fourteenth(paid: date) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.fourteenth(2026, 6),
            payment_date=paid,
            employment=_WORKER,
            employer=_EMPLOYER,
            facts=PeriodFacts(),
            opening_state=PeriodState.zero(),
        )
    )


@pytest.mark.parametrize(
    ("paid", "gross", "table"),
    [(_PAID, "1468.88", "2026-07-01"), (date(2026, 6, 30), "1338.85", "2023-06-01")],
    ids=["july", "june"],
)
def test_the_pay_and_the_table_it_cites(paid: date, gross: str, table: str) -> None:
    """The amount and the rule named are those of the same table."""
    result = _fourteenth(paid)
    (rule,) = (
        d.rule
        for d in result.decisions
        if d.capability == "base_salary" and d.amount is not None
    )

    assert result.period_gross == Decimal(gross)
    assert rule.endswith(f".base_salary[{table}]")


def test_a_year_pays_it_on_the_day_of_the_clause() -> None:
    """By 15 July, at the pay of July; the months on their own tables."""
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(year=2026, employment=_WORKER, employer=_EMPLOYER)
    )
    paid = {r.run.run_id: r for r in year.period_results if r.run}

    assert paid["2026-06-fourteenth"].payment_date == _PAID
    assert paid["2026-06-fourteenth"].period_gross == Decimal("1468.88")
    assert paid["2026-06-regular"].period_gross == Decimal("1338.85")
