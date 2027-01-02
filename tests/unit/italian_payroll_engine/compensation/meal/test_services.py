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
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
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


def _voucher_context(
    days: int | None,
    *,
    headcount: int = 11,
    ccnl: str = "ced-assoced",
    extra_month: bool = False,
) -> RunContext:
    """Use a December hire with ten employed calendar days in the month.

    Returns:
        The run context with the verified voucher days, if known.
    """
    request = PeriodCalculationRequest(
        ccnl_id=ccnl,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        period_id=PeriodId(2026, 12),
        payment_date=date(2026, 12, 27),
        employer=EmployerProfile(headcount=Headcount(headcount)),
        employment_period=EmploymentPeriod(date(2026, 12, 22)),
        run=PayrollRun.thirteenth(2026, 12)
        if extra_month
        else PayrollRun.regular(2026, 12),
        meal_benefit_days=days,
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(
    ("headcount", "ccnl", "extra_month", "days", "words"),
    [
        (
            10,
            "ced-assoced",
            False,
            1,
            "requires an employer with at least 11 employees",
        ),
        (11, "ced-assoced", True, 1, "belong to a regular or termination run"),
        (
            11,
            "commercio-confcommercio",
            False,
            1,
            "no contractual daily meal benefit rate",
        ),
        (11, "ced-assoced", False, 11, "exceeds employed days in the competence month"),
    ],
)
def test_a_declared_voucher_day_needs_an_eligible_employer_run_and_employment_span(
    headcount: int,
    ccnl: str,
    *,
    extra_month: bool,
    days: int,
    words: str,
) -> None:
    """Declared days cannot bypass any of the voucher rule's prerequisites."""
    ctx = _voucher_context(
        days, headcount=headcount, ccnl=ccnl, extra_month=extra_month
    )
    with pytest.raises(InvalidInputError, match=words) as caught:
        meal_benefit(ctx)
    assert caught.value.feature == "meal_benefit"
    assert caught.value.field is None


@pytest.mark.parametrize(("headcount", "days"), [(11, 9), (11, 10), (12, 10)])
def test_assoced_vouchers_value_each_employed_eligible_day(
    headcount: int, days: int
) -> None:
    """From 11 employees, each verified day from Dec 22-31 pays €8 in vouchers."""
    ctx = _voucher_context(days, headcount=headcount)
    (benefit,) = meal_benefit(ctx)
    assert (benefit.event_date, benefit.amount) == (
        date(2026, 12, 1),
        Decimal(8) * days,
    )
    assert meal_benefit_issue(ctx) is None
    (decision,) = meal_benefit_decisions(ctx)
    assert decision.status is CalculationStatus.FINAL
    assert decision.capability == "welfare"
    assert decision.reason_code == "contractual_meal_benefit"
    assert decision.amount == Decimal(8) * days
    assert decision.inputs == {"eligible_days": str(days), "daily_rate": "8.00"}
    assert decision.source is not None
    assert decision.source.page == "32"


@pytest.mark.parametrize(
    ("headcount", "days", "blocks", "extra_month"),
    [
        (10, None, False, False),
        (11, None, True, False),
        (11, 0, False, False),
        (11, None, False, True),
    ],
)
def test_only_an_eligible_run_needs_an_unknown_day_count(
    headcount: int,
    days: int | None,
    *,
    blocks: bool,
    extra_month: bool,
) -> None:
    """No inferred vouchers: zero is a known count; an eligible unknown blocks."""
    ctx = _voucher_context(days, headcount=headcount, extra_month=extra_month)
    assert meal_benefit(ctx) == ()
    assert meal_benefit_decisions(ctx) == ()
    issue = meal_benefit_issue(ctx)
    if blocks:
        assert issue is not None
        assert issue.code == "meal_benefit_days_unknown"
        assert issue.capability == "welfare"
        assert issue.status is CalculationStatus.INCOMPLETE
        assert issue.fact == "meal_benefit_days"
        assert issue.blocks
        assert "including zero when none are due" in issue.message
    else:
        assert issue is None
