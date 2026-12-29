"""A computed TFR settlement is stated on the last payment of the plan.

Federmeccanica C3, employed through 2026 and dismissed on 31 December, TFR
kept by the employer.  The December ordinary run and the thirteenth are both
paid on the 28th; in run order the thirteenth comes last and adds its quota.
The settlement on the ordinary run would pay 2,065.38 instead of the
2,218.13 accrued (review M21), so the plan refuses it there.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)

_ENGINE = PayrollEngine.bundled()
_START, _END = date(2026, 1, 1), date(2026, 12, 31)
_THIRTEENTH = "2026-12-thirteenth"


def _plan() -> CompetenceYearPlan:
    employment = Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        contract_type=Permanent(),
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            _START, _END, TerminationCause.DISMISSAL, False
        ),
        seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )
    return CompetenceYearPlan(
        year=2026, employment=employment, employer=EmployerProfile(Headcount(50))
    )


def _settlements(plan: CompetenceYearPlan) -> list[Decimal]:
    year = _ENGINE.calculate_competence_year(plan)
    return [
        item.amount
        for result in year.period_results
        for item in result.pay_items
        if item.kind == "tfr_settlement_item"
    ]


def test_the_settlement_on_the_last_payment_takes_every_quota() -> None:
    """On the thirteenth it pays the whole year, 2,218.13."""
    plan = _plan().with_events(_THIRTEENTH, TerminationTFREvent(_END))

    assert _settlements(plan) == [Decimal("2218.13")]


def test_a_computed_settlement_before_the_thirteenth_is_refused() -> None:
    """The error names the run to state it in."""
    plan = _plan().with_events(12, TerminationTFREvent(_END))

    with pytest.raises(
        InvalidInputError, match=f"state the settlement in run '{_THIRTEENTH}'"
    ):
        _ENGINE.plan_payments(plan)


def test_a_thirteenth_paid_earlier_leaves_the_ordinary_run_last() -> None:
    """Thirteenth on 15 December: the ordinary run of the 28th settles it all."""
    plan = replace(_plan(), payment_dates={_THIRTEENTH: date(2026, 12, 15)})

    assert _settlements(plan.with_events(12, TerminationTFREvent(_END))) == [
        Decimal("2218.13")
    ]


def test_a_stated_settlement_is_the_callers() -> None:
    """With an amount the engine computes nothing and checks no order."""
    event = TerminationTFREvent(_END, Decimal(1000), Decimal("0.23"))

    assert _settlements(_plan().with_events(12, event)) == [Decimal(1000)]
