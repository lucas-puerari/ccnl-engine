"""The Fon.Te. enrolment fee in the contributions of the run.

Fon.Te., operating instructions of 28 November 2025, p. 11: 11.88 EUR of the
employer and 3.62 of the worker, once, "al momento dell'iscrizione [...]
nella prima distinta di contribuzione utile".  Commercio level 4 in 2026,
1783.75 a month on the TFR base, Fon.Te. 1.55% and 0.55%:

- a month without the fee: employer 27.65, worker 9.81, solidarity 2.77;
- the month of joining: employer 27.65 + 11.88 = 39.53, worker 9.81 + 3.62
  = 13.43, solidarity 10% of 39.53 = 3.953 -> 3.95, all 52.96 deducted.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import CompetenceYearPlan, Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
)
from italian_payroll_engine.results import CalculationStatus
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import (
    EMPLOYER,
    ENGINE,
    regular_period,
)

if TYPE_CHECKING:
    from italian_payroll_engine import CompetenceYearResult, PeriodResult
    from italian_payroll_engine.results import CalculationDecision

pytestmark = pytest.mark.legal_scenario

_CAPABILITY = "pension_fund_contribution"


def _employment(
    enrolled_on: date | None, period: EmploymentPeriod | None = None
) -> Employment:
    return Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        seniority=new_hire(),
        pension_fund=PensionFundEnrolment(
            "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=enrolled_on
        ),
        contract_type=Permanent(),
        employment_period=period,
    )


def _entry(result: PeriodResult, account: str) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),
        Decimal(0),
    )


def _decision(result: PeriodResult) -> CalculationDecision:
    return next(d for d in result.decisions if d.capability == _CAPABILITY)


def test_the_month_of_joining_charges_both_shares() -> None:
    """January, joined on the 10th: the fee on top of the rates."""
    result = regular_period(employment=_employment(date(2026, 1, 10)))
    decision = _decision(result)
    assert _entry(result, "pension_fund_employer") == Decimal("39.53")
    assert _entry(result, "pension_fund_employee") == Decimal("13.43")
    assert decision.inputs["solidarity"] == Decimal("3.95")
    assert decision.inputs["deductible"] == Decimal("52.96")
    assert decision.inputs["contractual"] == Decimal("11.88")
    assert decision.inputs["enrolment_fee_employer"] == Decimal("11.88")
    assert decision.inputs["enrolment_fee_employee"] == Decimal("3.62")


def test_a_month_after_joining_charges_none() -> None:
    """February, joined in January: the rates alone, no fee inputs."""
    result = regular_period(employment=_employment(date(2026, 1, 10)), month=2)
    decision = _decision(result)
    assert _entry(result, "pension_fund_employer") == Decimal("27.65")
    assert _entry(result, "pension_fund_employee") == Decimal("9.81")
    assert decision.inputs["solidarity"] == Decimal("2.77")
    assert decision.inputs["contractual"] == Decimal(0)
    assert "enrolment_fee_employer" not in decision.inputs
    assert "enrolment_fee_employee" not in decision.inputs


def test_the_month_of_hiring_without_the_day_is_a_missing_fact() -> None:
    """Hired on 1 January, the day of joining not stated: a blocker."""
    hired = EmploymentPeriod(date(2026, 1, 1))
    result = regular_period(employment=_employment(None, hired))
    issues = [i for i in result.issues if i.code == "pension_fund_enrolled_on_unknown"]
    assert [(i.fact, i.blocks) for i in issues] == [("enrolled_on", True)]
    (issue,) = issues
    assert issue.capability == _CAPABILITY
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.message.startswith("the fund charges a fee once at the enrolment")
    assert issue.message.endswith("state PensionFundEnrolment.enrolled_on")
    assert _entry(result, "pension_fund_employer") == Decimal("27.65")


def test_a_later_month_without_the_day_is_not() -> None:
    """March, two months after the hiring: no issue of the fee."""
    hired = EmploymentPeriod(date(2026, 1, 1))
    result = regular_period(employment=_employment(None, hired), month=3)
    assert "pension_fund_enrolled_on_unknown" not in {i.code for i in result.issues}


@cache
def _december_year() -> CompetenceYearResult:
    plan = CompetenceYearPlan(
        year=2026, employment=_employment(date(2026, 12, 3)), employer=EMPLOYER
    )
    return ENGINE.calculate_competence_year(plan)


@pytest.mark.parametrize(
    ("kind", "fee"), [(RunKind.REGULAR, True), (RunKind.THIRTEENTH, False)]
)
def test_only_the_regular_run_of_the_month_charges_it(kind: RunKind, fee: bool) -> None:
    """Joined on 3 December: the regular run charges it, the 13th does not."""
    (result,) = (
        r
        for r in _december_year().period_results
        if r.run is not None and r.run.run_kind is kind and r.run.month == 12
    )
    inputs = _decision(result).inputs
    assert ("enrolment_fee_employer" in inputs) is fee
    assert inputs["contractual"] == (Decimal("11.88") if fee else Decimal(0))
