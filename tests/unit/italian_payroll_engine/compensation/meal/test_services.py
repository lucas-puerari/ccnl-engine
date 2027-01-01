"""Daily contractual meal benefits on caller-verified eligible days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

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
from italian_payroll_engine.compensation.meal.services import (
    meal_benefit,
    meal_benefit_decisions,
    meal_benefit_issue,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult


def _run(
    *,
    year: int,
    month: int,
    days: int | None,
    headcount: int = 11,
    level: str = "4",
    ccnl_id: str = "ced-assoced",
    run: PayrollRun | None = None,
    started_on: date | None = None,
    ended_on: date | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(year=year, month=month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=(
                    WorkerCategory.QUADRO
                    if level in {"Q", "QDIR"}
                    else WorkerCategory.IMPIEGATO
                ),
                seniority=new_hire(year),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    started_on or date(year, month, 1), ended_on
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(headcount)),
            facts=PeriodFacts(
                meal_benefit_days=days, regione="IT-25", comune_belfiore="A005"
            ),
        )
    )


def test_daily_rate_change_is_dated() -> None:
    """The 2022 daily EUR 6 becomes EUR 8 on 1 September 2025."""
    ccnl = BundledKnowledgeRepository().load_ccnl("ced-assoced")
    rates = ccnl.parameters.meal_benefit_daily
    assert rates is not None
    assert rates.value_at(date(2025, 8, 31)) == Decimal("6.00")
    assert rates.value_at(date(2025, 9, 1)) == Decimal("8.00")
    renewed = rates.period_at(date(2025, 9, 1))
    assert renewed is not None
    assert renewed.provenance is not None
    location = renewed.provenance.location
    assert location is not None
    assert location.page == "32"
    assert location.source_document.sha256 == (
        "e197c24e9028d8f0924893d9bab708107b1ffb015d963ee06c8c2ddbe87a772e"
    )


def test_unknown_days_before_dated_rate_do_not_raise_issue() -> None:
    """Before the first EUR 6 rate there is no EUR 6 or EUR 8 entitlement."""
    ccnl = BundledKnowledgeRepository().load_ccnl("ced-assoced")
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                meal_benefit_days=None,
                employer=EmployerProfile(headcount=Headcount(11)),
                run=PayrollRun.regular(2022, 1),
            ),
            contract=SimpleNamespace(
                ccnl=ccnl, tctx=SimpleNamespace(competence=date(2022, 1, 1))
            ),
        ),
    )
    assert meal_benefit_issue(ctx) is None


def test_direct_request_without_employment_span_can_post() -> None:
    """Without a tracked span, 1 verified day * EUR 8 posts EUR 8 on Oct 1."""
    ccnl = (
        BundledKnowledgeRepository()
        .load_ccnl("ced-assoced")
        .model_copy(update={"ruleset": None})
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                meal_benefit_days=1,
                employer=EmployerProfile(headcount=Headcount(11)),
                run=PayrollRun.regular(2026, 10),
                employment_period=None,
            ),
            contract=SimpleNamespace(
                ccnl=ccnl, tctx=SimpleNamespace(competence=date(2026, 10, 1))
            ),
        ),
    )
    (benefit,) = meal_benefit(ctx)
    assert (benefit.event_date, benefit.amount) == (date(2026, 10, 1), Decimal("8.00"))
    (decision,) = meal_benefit_decisions(ctx)
    assert (decision.rule, decision.rule_version, decision.amount) == (
        "ccnl/ced-assoced:parameters.meal_benefit_daily",
        "2026",
        Decimal("8.00"),
    )
    assert decision.inputs == {"eligible_days": "1", "daily_rate": "8.00"}
    rates = ccnl.parameters.meal_benefit_daily
    assert rates is not None
    period = rates.period_at(date(2026, 10, 1))
    assert period is not None
    assert period.provenance is not None
    assert decision.source is period.provenance.location


def test_declared_days_without_employed_span_are_rejected() -> None:
    """No employed October days cannot earn EUR 8 * 1 = EUR 8."""
    ccnl = BundledKnowledgeRepository().load_ccnl("ced-assoced")
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                meal_benefit_days=1,
                employer=EmployerProfile(headcount=Headcount(11)),
                run=PayrollRun.regular(2026, 10),
                employment_period=SimpleNamespace(span_in_month=lambda _y, _m: None),
            ),
            contract=SimpleNamespace(
                ccnl=ccnl, tctx=SimpleNamespace(competence=date(2026, 10, 1))
            ),
        ),
    )
    with pytest.raises(InvalidInputError) as caught:
        meal_benefit(ctx)
    assert (caught.value.code, caught.value.feature) == (
        "invalid_input",
        "meal_benefit",
    )


def test_days_must_fit_competence_month() -> None:
    """February 2026 cannot include 30 eligible EUR 8 voucher days."""
    with pytest.raises(InvalidInputError, match="meal_benefit_days"):
        _run(year=2026, month=2, days=30)


@pytest.mark.parametrize("days", [-1, 32, True, 2.5])
def test_invalid_eligible_days_are_rejected(days: object) -> None:
    """Only integral eligible counts from 0 through 31 can generate benefits."""
    with pytest.raises(InvalidInputError):
        PeriodFacts(meal_benefit_days=days)  # type: ignore[arg-type]
